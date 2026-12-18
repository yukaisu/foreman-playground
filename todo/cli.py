"""待辦的讀寫與五個指令。待辦存在 todo.json：[{"id": 1, "text": "買牛奶", "done": false}, …]。"""
import csv
import io
import json
import os
from pathlib import Path

USAGE = "用法：python3 -m todo add <內容> | list | done <編號> | export <檔名> [--undone] | import <檔名>"


def store_path() -> Path:
    """待辦檔的位置：環境變數 TODO_FILE 有設就用它（測試用），否則是目前資料夾的 todo.json。"""
    return Path(os.environ.get("TODO_FILE", "todo.json"))


def load() -> list[dict]:
    p = store_path()
    if not p.exists():
        return []
    return json.loads(p.read_text(encoding="utf-8"))


def save(items: list[dict]) -> None:
    p = store_path()
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(p)


def add(items: list[dict], text: str) -> dict:
    item = {"id": max((i["id"] for i in items), default=0) + 1, "text": text, "done": False}
    items.append(item)
    return item


def mark_done(items: list[dict], n: int) -> dict | None:
    for i in items:
        if i["id"] == n:
            i["done"] = True
            return i
    return None


def line(item: dict) -> str:
    return f"{item['id']}. [{'x' if item['done'] else ' '}] {item['text']}"


def export_csv(items: list[dict], path: str, undone_only: bool) -> int:
    """把待辦寫成 CSV，回傳寫了幾筆。用 utf-8-sig（檔頭帶 BOM），Excel 才會用 UTF-8 打開、中文不亂碼。"""
    rows = [i for i in items if not (undone_only and i["done"])]
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["編號", "內容", "做完了"])
        for i in rows:
            w.writerow([i["id"], i["text"], "是" if i["done"] else "否"])
    return len(rows)


def read_csv_rows(path: str) -> list[list[str]]:
    """讀 CSV 的每一列。先當 UTF-8（有沒有 BOM 都行），讀不懂再當 cp950（Windows 的 Big5）；兩種都不行就讓錯誤冒出來。"""
    data = Path(path).read_bytes()
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = data.decode("cp950")
    return list(csv.reader(io.StringIO(text)))


def import_rows(items: list[dict], rows: list[list[str]]) -> int:
    """第一列一律當標題。抓「內容」那欄，沒有就拿第一欄；「做完了」那欄是「是」就算做完。回傳加了幾筆。"""
    if not rows:
        return 0
    header = [h.strip() for h in rows[0]]
    text_col = header.index("內容") if "內容" in header else 0
    done_col = header.index("做完了") if "做完了" in header else None

    def cell(row: list[str], col: int) -> str:
        return row[col].strip() if col < len(row) else ""

    count = 0
    for row in rows[1:]:
        text = cell(row, text_col)
        if not text:
            continue
        item = add(items, text)
        if done_col is not None and cell(row, done_col) == "是":
            item["done"] = True
        count += 1
    return count


def main(argv: list[str]) -> int:
    if not argv:
        print(USAGE)
        return 2
    cmd, rest = argv[0], argv[1:]
    items = load()
    if cmd == "add" and rest:
        item = add(items, " ".join(rest))
        save(items)
        print(f"加了第 {item['id']} 筆")
        return 0
    if cmd == "list" and not rest:
        if not items:
            print("沒有待辦")
        for i in items:
            print(line(i))
        return 0
    if cmd == "done" and len(rest) == 1 and rest[0].isdigit():
        item = mark_done(items, int(rest[0]))
        if item is None:
            print(f"沒有第 {rest[0]} 筆")
            return 1
        save(items)
        print(f"第 {item['id']} 筆做完了")
        return 0
    if cmd == "export":
        undone_only = "--undone" in rest
        names = [a for a in rest if a != "--undone"]
        if len(names) == 1:
            n = export_csv(items, names[0], undone_only)
            print(f"匯出了 {n} 筆到 {names[0]}")
            return 0
    if cmd == "import" and len(rest) == 1:
        if not Path(rest[0]).exists():
            print(f"找不到 {rest[0]}")
            return 1
        n = import_rows(items, read_csv_rows(rest[0]))
        if n:
            save(items)
        print(f"加了 {n} 筆")
        return 0
    print(USAGE)
    return 2
