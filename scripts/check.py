"""跑兩種測試：py（tests/ 底下的 unittest）、web（web/*.test.mjs，node 內建的測試）。

環境變數（foreman 跑檢查那格會設，自己跑時都不用設）：
  FOREMAN_CHECKS  只跑這幾種，空白隔開（py、web）；空的就全跑。有不認得的種類名就印出來、結束碼 2
  FOREMAN_ONLY    一個檔，一行一個測試名，只重跑這幾個
  FOREMAN_REPORT  把「共幾個、哪幾個紅、跳過哪幾個」寫成 JSON 到這個檔

測試名：py 是「py <unittest 的 id>」，web 是「web <檔名> <測試名>」。
結束碼：0 全部過；1 有紅的；2 沒跑成（不認得的種類、找不到 node）。
"""
import json
import os
import re
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

KINDS = ("py", "web")


def flatten(suite):
    for t in suite:
        if isinstance(t, unittest.TestSuite):
            yield from flatten(t)
        else:
            yield t


def run_py(only):
    tests = list(flatten(unittest.TestLoader().discover("tests", top_level_dir=".")))
    picked = [t for t in tests if only is None or f"py {t.id()}" in only]
    result = unittest.TextTestRunner(verbosity=2, stream=sys.stdout).run(unittest.TestSuite(picked))
    red = [f"py {t.id()}" for t, _ in result.failures + result.errors]
    skipped = [f"py {t.id()}" for t, _ in result.skipped]
    return len(picked), red, skipped


TAP = re.compile(r"^(not )?ok \d+ - (.*?)(?: # (SKIP|TODO).*)?$")


def run_web(only):
    node = shutil.which("node")
    if node is None:
        print("找不到 node：PATH 裡沒有（網頁的測試要用 node 跑）")
        sys.exit(2)
    total, red, skipped = 0, [], []
    for f in sorted(Path("web").glob("*.test.mjs")):
        names = None
        if only is not None:
            names = [n[len(f"web {f} "):] for n in only if n.startswith(f"web {f} ")]
            if not names:
                continue
        cmd = [node, "--test", "--test-reporter=tap"]
        if names:
            cmd.append("--test-name-pattern=^(" + "|".join(re.escape(n) for n in names) + ")$")
        cmd.append(str(f))
        out = subprocess.run(cmd, capture_output=True, text=True, check=False)
        print(out.stdout, end="")
        print(out.stderr, end="", file=sys.stderr)
        seen = 0
        for ln in out.stdout.splitlines():
            m = TAP.match(ln)
            if not m:
                continue
            name = f"web {f} {m.group(2)}"
            if names is not None and m.group(3) == "SKIP" and m.group(2) not in names:
                continue  # 名字沒挑到而被跳過的，不算
            seen += 1
            if m.group(3) == "SKIP":
                skipped.append(name)
            elif m.group(1):
                red.append(name)
        if seen == 0 and out.returncode != 0:
            red.append(f"web {f} （整個檔跑不起來）")
            seen = 1
        total += seen
    return total, red, skipped


def main():
    want = os.environ.get("FOREMAN_CHECKS", "").split()
    bad = [k for k in want if k not in KINDS]
    if bad:
        print(f"不認得的檢查種類：{' '.join(bad)}（這個專案只有 {'、'.join(KINDS)}）")
        return 2
    kinds = want or list(KINDS)
    only = None
    if os.environ.get("FOREMAN_ONLY"):
        only = {ln.strip() for ln in Path(os.environ["FOREMAN_ONLY"]).read_text(encoding="utf-8").splitlines() if ln.strip()}
    total, red, skipped = 0, [], []
    for k in kinds:
        n, r, s = (run_py if k == "py" else run_web)(only)
        total, red, skipped = total + n, red + r, skipped + s
    if os.environ.get("FOREMAN_REPORT"):
        Path(os.environ["FOREMAN_REPORT"]).write_text(
            json.dumps({"format": 1, "total": total, "red": red, "skipped": skipped}, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
    if red:
        print(f"紅了 {len(red)} 個（共 {total} 個）：")
        for r in red:
            print(f"  {r}")
        return 1
    print(f"全部過（共 {total} 個，跳過 {len(skipped)} 個）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
