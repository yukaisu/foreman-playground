"""待辦的讀寫與六十七個指令。待辦存在 todo.json：[{"id": 1, "text": "買牛奶", "done": false}, …]。"""
import csv
import json
import os
from datetime import date, datetime
from pathlib import Path

USAGE = """用法：
  python3 -m todo add <內容>
  python3 -m todo list [--undone]
  python3 -m todo done <編號>
  python3 -m todo export <檔名> [--undone]
  python3 -m todo import <檔名>
  python3 -m todo tally-3
  python3 -m todo tally-4
  python3 -m todo tally-5
  python3 -m todo tally-6
  python3 -m todo tally-7
  python3 -m todo tally-10
  python3 -m todo tally-11
  python3 -m todo tally-12
  python3 -m todo tally-13
  python3 -m todo tally-14
  python3 -m todo tally-15
  python3 -m todo tally-16
  python3 -m todo tally-17
  python3 -m todo tally-18
  python3 -m todo tally-19
  python3 -m todo tally-20
  python3 -m todo tally-21
  python3 -m todo tally-22
  python3 -m todo tally-23
  python3 -m todo tally-24
  python3 -m todo tally-28
  python3 -m todo tally-29
  python3 -m todo tally-31
  python3 -m todo tally-32
  python3 -m todo tally-33
  python3 -m todo tally-34
  python3 -m todo tally-35
  python3 -m todo tally-36
  python3 -m todo tally-37
  python3 -m todo tally-38
  python3 -m todo tally-39
  python3 -m todo tally-41
  python3 -m todo tally-43
  python3 -m todo tally-44
  python3 -m todo tally-45
  python3 -m todo tally-46
  python3 -m todo tally-47
  python3 -m todo tally-48
  python3 -m todo tally-49
  python3 -m todo tally-50
  python3 -m todo tally-51
  python3 -m todo tally-53
  python3 -m todo tally-57
  python3 -m todo tally-58
  python3 -m todo tally-59
  python3 -m todo tally-60
  python3 -m todo tally-61
  python3 -m todo tally-62
  python3 -m todo tally-63
  python3 -m todo tally-64
  python3 -m todo tally-65
  python3 -m todo tally-66
  python3 -m todo tally-67
  python3 -m todo tally-68
  python3 -m todo tally-69
  python3 -m todo tally-70
  python3 -m todo tally-71
  python3 -m todo tally-72
  python3 -m todo tally-73
  python3 -m todo count-1225y
  python3 -m todo longest-1226
  python3 -m todo today-1225p"""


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


def summary_line(items: list[dict]) -> str:
    """計數行。傳全部待辦，不是篩過的：用 --undone 時數字照樣算全部。"""
    undone = sum(1 for i in items if not i["done"])
    return f"共 {len(items)} 件，還有 {undone} 件沒做完"


def tally_lines(items: list[dict]) -> list[str]:
    """tally-3 到 tally-7、tally-10、tally-11、tally-12、tally-13、tally-14、tally-15、tally-16、tally-17、tally-18、tally-19、tally-20、tally-21、tally-22、tally-23、tally-24、tally-28、tally-29、tally-31、tally-32、tally-33、tally-34、tally-35、tally-36、tally-37、tally-38、tally-39、tally-41、tally-43、tally-44、tally-45、tally-46、tally-47、tally-48、tally-49、tally-50、tally-51、tally-53、tally-57、tally-58、tally-59、tally-60、tally-61、tally-62、tally-63、tally-64、tally-65、tally-66、tally-67、tally-68、tally-69、tally-70、tally-71、tally-72、tally-73 印的兩行：沒做完幾件、做完了幾件，沒做完的在前。沒有待辦時兩組都是 0 件。"""
    undone = sum(1 for i in items if not i["done"])
    return [f"沒做完：{undone} 件", f"做完了：{len(items) - undone} 件"]


def today() -> date:
    """預設是電腦當天的日期；測試可以用 TODO_TODAY 指定日期，寫成 20261225 這樣。"""
    raw = os.environ.get("TODO_TODAY")
    return datetime.strptime(raw, "%Y%m%d").date() if raw else date.today()


def today_lines(items: list[dict]) -> list[str]:
    """today-1225p 印的兩行：今天的日期（斜線、月日補滿兩位）、還有幾件沒做完。"""
    undone = sum(1 for i in items if not i["done"])
    return [today().strftime("%Y/%m/%d"), f"還有 {undone} 件沒做完"]


def longest(items: list[dict]) -> dict | None:
    """longest-1226 印的那一件：內容字數最多的，做完的也算；一樣長時回傳先加的，沒有待辦時回傳 None。"""
    return max(items, key=lambda i: len(i["text"]), default=None)


def export_csv(items: list[dict], path: str, undone_only: bool) -> int:
    """把待辦寫成 CSV（檔頭有 UTF-8 記號，Excel 打開中文才不會亂碼），回傳寫了幾筆。檔已存在就蓋掉。"""
    rows = [i for i in items if not (undone_only and i["done"])]
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["編號", "內容", "做完了"])
        for i in rows:
            w.writerow([i["id"], i["text"], "是" if i["done"] else "否"])
    return len(rows)


def read_csv_texts(path: str) -> list[str]:
    """把整個 CSV 讀完，回傳要加成待辦的內容。

    第一列一律當標題；有「內容」欄就讀那欄，沒有就讀第一欄；空的格跳過。
    檔裡有讀不懂的編碼時，UnicodeDecodeError 直接往外丟：要整個檔讀完才回傳，呼叫的人才不會只加到一半。
    """
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))
    if not rows:
        return []
    header = [h.strip() for h in rows[0]]
    col = header.index("內容") if "內容" in header else 0
    return [r[col] for r in rows[1:] if len(r) > col and r[col].strip()]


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
    if cmd == "list" and rest in ([], ["--undone"]):
        if not items:
            print("沒有待辦")
            return 0
        undone_only = rest == ["--undone"]
        for i in items:
            if undone_only and i["done"]:
                continue
            print(line(i))
        print(summary_line(items))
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
        if len(names) == 1 and not names[0].startswith("-"):
            n = export_csv(items, names[0], undone_only)
            print(f"匯出了 {n} 筆到 {names[0]}")
            return 0
    if cmd == "import" and len(rest) == 1:
        path = rest[0]
        if not Path(path).is_file():
            print(f"找不到 {path}")
            return 1
        try:
            texts = read_csv_texts(path)
        except UnicodeDecodeError:
            print("讀不懂這個檔的文字編碼，請存成 CSV UTF-8 再匯入")
            return 1
        for t in texts:
            add(items, t)
        if texts:
            save(items)
        print(f"加了 {len(texts)} 筆")
        return 0
    if cmd == "tally-3" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-4" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-5" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-6" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-7" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-10" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-11" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-12" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-13" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-14" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-15" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-16" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-17" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-18" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-19" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-20" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-21" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-22" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-23" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-24" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-28" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-29" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-31" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-32" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-33" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-34" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-35" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-36" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-37" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-38" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-39" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-41" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-43" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-44" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-45" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-46" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-47" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-48" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-49" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-50" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-51" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-53" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-57" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-58" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-59" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-60" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-61" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-62" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-63" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-64" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-65" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-66" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-67" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-68" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-69" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-70" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-71" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-72" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "tally-73" and not rest:
        for t in tally_lines(items):
            print(t)
        return 0
    if cmd == "count-1225y" and not rest:
        print(summary_line(items))
        return 0
    if cmd == "longest-1226" and not rest:
        item = longest(items)
        print("沒有待辦" if item is None else line(item))
        return 0
    if cmd == "today-1225p" and not rest:
        for t in today_lines(items):
            print(t)
        return 0
    print(USAGE)
    return 2
