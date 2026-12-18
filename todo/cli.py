"""待辦的讀寫與三個指令。待辦存在 todo.json：[{"id": 1, "text": "買牛奶", "done": false}, …]。"""
import json
import os
from pathlib import Path

USAGE = "用法：python3 -m todo add <內容> | list | done <編號>"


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
    print(USAGE)
    return 2
