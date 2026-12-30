import contextlib
import io
import os
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest import mock

from todo import cli


class CliTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        os.environ["TODO_FILE"] = str(Path(self.dir.name) / "todo.json")

    def tearDown(self):
        os.environ.pop("TODO_FILE", None)
        self.dir.cleanup()

    def run_cli(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = cli.main(list(args))
        return code, out.getvalue()

    def test_add_then_list(self):
        self.assertEqual(self.run_cli("add", "買", "牛奶"), (0, "加了第 1 筆\n"))
        self.run_cli("add", "繳電費")
        self.assertEqual(self.run_cli("list"), (0, "1. [ ] 買 牛奶\n2. [ ] 繳電費\n共 2 件，還有 2 件沒做完\n"))

    def test_done_marks_one(self):
        self.run_cli("add", "買牛奶")
        self.assertEqual(self.run_cli("done", "1"), (0, "第 1 筆做完了\n"))
        self.assertEqual(self.run_cli("list"), (0, "1. [x] 買牛奶\n共 1 件，還有 0 件沒做完\n"))

    def test_done_unknown(self):
        self.assertEqual(self.run_cli("done", "9"), (1, "沒有第 9 筆\n"))

    def test_empty_list(self):
        self.assertEqual(self.run_cli("list"), (0, "沒有待辦\n"))

    def make_three(self):
        for t in ("買牛奶", "繳電費", "訂會議室"):
            self.run_cli("add", t)
        self.run_cli("done", "1")

    def test_list_shows_counts(self):
        self.make_three()
        self.assertEqual(
            self.run_cli("list"),
            (0, "1. [x] 買牛奶\n2. [ ] 繳電費\n3. [ ] 訂會議室\n共 3 件，還有 2 件沒做完\n"),
        )

    def test_list_undone_only(self):
        self.make_three()
        self.assertEqual(
            self.run_cli("list", "--undone"),
            (0, "2. [ ] 繳電費\n3. [ ] 訂會議室\n共 3 件，還有 2 件沒做完\n"),
        )

    def test_list_undone_all_done(self):
        self.make_three()
        self.run_cli("done", "2")
        self.run_cli("done", "3")
        self.assertEqual(self.run_cli("list", "--undone"), (0, "共 3 件，還有 0 件沒做完\n"))

    def test_list_undone_empty(self):
        self.assertEqual(self.run_cli("list", "--undone"), (0, "沒有待辦\n"))

    def test_list_bad_option(self):
        for args in (("list", "--foo"), ("list", "--undone", "--undone")):
            code, out = self.run_cli(*args)
            self.assertEqual(code, 2, args)
            self.assertIn("用法", out)

    def test_bad_usage(self):
        code, out = self.run_cli("nope")
        self.assertEqual(code, 2)
        self.assertIn("用法", out)

    # ---- export / import ----

    def path(self, name):
        return str(Path(self.dir.name) / name)

    def use_store(self, name):
        os.environ["TODO_FILE"] = self.path(name)

    def store_bytes(self):
        return Path(os.environ["TODO_FILE"]).read_bytes()

    def make_two(self):
        self.run_cli("add", "買牛奶")
        self.run_cli("add", "繳電費, 水費")
        self.run_cli("done", "1")

    def test_export_all(self):
        self.make_two()
        out_file = self.path("待辦.csv")
        self.assertEqual(self.run_cli("export", out_file), (0, f"匯出了 2 筆到 {out_file}\n"))
        raw = Path(out_file).read_bytes()
        self.assertEqual(raw[:3], b"\xef\xbb\xbf")
        text = Path(out_file).read_text(encoding="utf-8-sig")
        self.assertEqual(text.splitlines(), ["編號,內容,做完了", "1,買牛奶,是", '2,"繳電費, 水費",否'])

    def test_export_undone_only(self):
        self.make_two()
        out_file = self.path("待辦.csv")
        for args in (("export", out_file, "--undone"), ("export", "--undone", out_file)):
            Path(out_file).unlink(missing_ok=True)
            self.assertEqual(self.run_cli(*args), (0, f"匯出了 1 筆到 {out_file}\n"))
            text = Path(out_file).read_text(encoding="utf-8-sig")
            self.assertEqual(text.splitlines(), ["編號,內容,做完了", '2,"繳電費, 水費",否'])

    def test_import_appends(self):
        self.run_cli("add", "甲")
        self.run_cli("add", "乙")
        src = self.path("別人的.csv")
        Path(src).write_text("編號,內容,做完了\n7,訂會議室,是\n8,寄報價單,否\n9,買咖啡豆,是\n", encoding="utf-8")
        self.assertEqual(self.run_cli("import", src), (0, "加了 3 筆\n"))
        self.assertEqual(
            self.run_cli("list"),
            (0, "1. [ ] 甲\n2. [ ] 乙\n3. [ ] 訂會議室\n4. [ ] 寄報價單\n5. [ ] 買咖啡豆\n共 5 件，還有 5 件沒做完\n"),
        )

    def test_import_with_and_without_bom(self):
        content = "編號,內容,做完了\n1,訂會議室,否\n2,寄報價單,是\n"
        outputs = []
        for enc in ("utf-8-sig", "utf-8"):
            src = self.path(f"{enc}.csv")
            Path(src).write_text(content, encoding=enc)
            self.use_store(f"todo-{enc}.json")
            self.assertEqual(self.run_cli("import", src), (0, "加了 2 筆\n"))
            outputs.append(self.run_cli("list")[1])
        self.assertTrue(Path(self.path("utf-8-sig.csv")).read_bytes().startswith(b"\xef\xbb\xbf"))
        self.assertFalse(Path(self.path("utf-8.csv")).read_bytes().startswith(b"\xef\xbb\xbf"))
        self.assertEqual(outputs[0], outputs[1])
        self.assertTrue(outputs[0].startswith("1. [ ] 訂會議室\n"))

    def test_import_without_content_column(self):
        src = self.path("a.csv")
        Path(src).write_text("事項,備註\n訂會議室,週五\n\n,沒有事項\n寄報價單,\n", encoding="utf-8")
        self.assertEqual(self.run_cli("import", src), (0, "加了 2 筆\n"))
        self.assertEqual(self.run_cli("list"), (0, "1. [ ] 訂會議室\n2. [ ] 寄報價單\n共 2 件，還有 2 件沒做完\n"))

    def test_export_then_import_roundtrip(self):
        texts = ["有,逗號", '有"雙引號"', "有\n換行"]
        items = []
        for t in texts:
            cli.add(items, t)
        cli.save(items)
        out_file = self.path("x.csv")
        self.assertEqual(self.run_cli("export", out_file)[0], 0)
        self.use_store("other.json")
        self.assertEqual(self.run_cli("import", out_file), (0, "加了 3 筆\n"))
        self.assertEqual([i["text"] for i in cli.load()], texts)

    def test_import_missing_file(self):
        self.assertEqual(self.run_cli("import", "不存在.csv"), (1, "找不到 不存在.csv\n"))

    def test_import_not_utf8(self):
        self.run_cli("add", "原本的")
        before = self.store_bytes()
        src = self.path("big5.csv")
        Path(src).write_text("編號,內容,做完了\n1,訂會議室,否\n", encoding="big5")
        self.assertEqual(
            self.run_cli("import", src), (1, "讀不懂這個檔的文字編碼，請存成 CSV UTF-8 再匯入\n")
        )
        self.assertEqual(self.store_bytes(), before)

    def test_import_not_utf8_late_row(self):
        self.run_cli("add", "原本的")
        before = self.store_bytes()
        src = self.path("late.csv")
        good = "內容\n" + "".join(f"第 {n} 項\n" for n in range(1, 5001))
        Path(src).write_bytes(good.encode("utf-8") + "訂會議室".encode("big5") + b"\n")
        self.assertEqual(
            self.run_cli("import", src), (1, "讀不懂這個檔的文字編碼，請存成 CSV UTF-8 再匯入\n")
        )
        self.assertEqual(self.store_bytes(), before)
        self.assertEqual(self.run_cli("list"), (0, "1. [ ] 原本的\n共 1 件，還有 1 件沒做完\n"))

    def test_export_import_bad_usage(self):
        for args in (("export",), ("export", self.path("a.csv"), "--foo"), ("import",)):
            code, out = self.run_cli(*args)
            self.assertEqual(code, 2, args)
            self.assertIn("用法", out)
        self.assertFalse(Path(self.path("a.csv")).exists())

    def test_usage_lists_new_commands(self):
        code, out = self.run_cli()
        self.assertEqual(code, 2)
        self.assertIn("export <檔名> [--undone]", out)
        self.assertIn("import <檔名>", out)
        self.assertIn("list [--undone]", out)

    def test_tally_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-3"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally_empty(self):
        self.assertEqual(self.run_cli("tally-3"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally_extra_args(self):
        code, out = self.run_cli("tally-3", "abc")
        self.assertEqual(code, 2)
        self.assertIn("用法", out)
        _, usage = self.run_cli()
        self.assertIn("python3 -m todo tally-3", usage)

    def test_tally4_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-4"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally4_empty(self):
        self.assertEqual(self.run_cli("tally-4"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally4_extra_args(self):
        code, out = self.run_cli("tally-4", "abc")
        self.assertEqual(code, 2)
        self.assertIn("用法", out)
        _, usage = self.run_cli()
        self.assertIn("python3 -m todo tally-4", usage)

    def test_tally5_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-5"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally5_empty(self):
        self.assertEqual(self.run_cli("tally-5"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally5_extra_args(self):
        code, out = self.run_cli("tally-5", "abc")
        self.assertEqual(code, 2)
        self.assertIn("用法", out)
        _, usage = self.run_cli()
        self.assertIn("python3 -m todo tally-5", usage)

    def test_tally6_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-6"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally6_empty(self):
        self.assertEqual(self.run_cli("tally-6"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally6_extra_args(self):
        code, out = self.run_cli("tally-6", "abc")
        self.assertEqual(code, 2)
        self.assertIn("用法", out)
        _, usage = self.run_cli()
        self.assertIn("python3 -m todo tally-6", usage)

    def test_tally7_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-7"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally7_empty(self):
        self.assertEqual(self.run_cli("tally-7"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally7_extra_args(self):
        code, out = self.run_cli("tally-7", "abc")
        self.assertEqual(code, 2)
        self.assertIn("用法", out)
        _, usage = self.run_cli()
        self.assertIn("python3 -m todo tally-7", usage)

    def test_tally10_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-10"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally10_empty(self):
        self.assertEqual(self.run_cli("tally-10"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally10_extra_args(self):
        code, out = self.run_cli("tally-10", "abc")
        self.assertEqual(code, 2)
        self.assertIn("用法", out)
        _, usage = self.run_cli()
        self.assertIn("python3 -m todo tally-10", usage)

    def test_tally11_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-11"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally11_empty(self):
        self.assertEqual(self.run_cli("tally-11"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally11_extra_args(self):
        code, out = self.run_cli("tally-11", "abc")
        self.assertEqual(code, 2)
        self.assertIn("用法", out)
        _, usage = self.run_cli()
        self.assertIn("python3 -m todo tally-11", usage)

    def test_tally12_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-12"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally12_empty(self):
        self.assertEqual(self.run_cli("tally-12"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally12_extra_args(self):
        code, out = self.run_cli("tally-12", "abc")
        self.assertEqual(code, 2)
        self.assertIn("用法", out)
        _, usage = self.run_cli()
        self.assertIn("python3 -m todo tally-12", usage)

    def test_tally13_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-13"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally13_empty(self):
        self.assertEqual(self.run_cli("tally-13"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally13_extra_args(self):
        code, out = self.run_cli("tally-13", "abc")
        self.assertEqual(code, 2)
        self.assertIn("用法", out)
        _, usage = self.run_cli()
        self.assertIn("python3 -m todo tally-13", usage)

    def test_tally14_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-14"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally14_empty(self):
        self.assertEqual(self.run_cli("tally-14"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally14_extra_args(self):
        code, out = self.run_cli("tally-14", "abc")
        self.assertEqual(code, 2)
        self.assertIn("用法", out)
        _, usage = self.run_cli()
        self.assertIn("python3 -m todo tally-14", usage)

    def test_tally15_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-15"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally15_empty(self):
        self.assertEqual(self.run_cli("tally-15"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally15_extra_args(self):
        code, out = self.run_cli("tally-15", "abc")
        self.assertEqual(code, 2)
        self.assertIn("用法", out)
        _, usage = self.run_cli()
        self.assertIn("python3 -m todo tally-15", usage)

    def test_tally16_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-16"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally16_empty(self):
        self.assertEqual(self.run_cli("tally-16"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally16_extra_args(self):
        code, out = self.run_cli("tally-16", "abc")
        self.assertEqual(code, 2)
        self.assertIn("用法", out)
        _, usage = self.run_cli()
        self.assertIn("python3 -m todo tally-16", usage)

    def test_tally17_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-17"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally17_empty(self):
        self.assertEqual(self.run_cli("tally-17"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally17_extra_args(self):
        code, out = self.run_cli("tally-17", "abc")
        self.assertEqual(code, 2)
        self.assertIn("用法", out)
        _, usage = self.run_cli()
        self.assertIn("python3 -m todo tally-17", usage)

    def test_tally18_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-18"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally18_empty(self):
        self.assertEqual(self.run_cli("tally-18"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally18_extra_args(self):
        code, out = self.run_cli("tally-18", "abc")
        self.assertEqual(code, 2)
        self.assertIn("用法", out)
        _, usage = self.run_cli()
        self.assertIn("python3 -m todo tally-18", usage)

    def test_tally19_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-19"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally19_empty(self):
        self.assertEqual(self.run_cli("tally-19"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally19_extra_args(self):
        code, out = self.run_cli("tally-19", "abc")
        self.assertEqual(code, 2)
        self.assertIn("用法", out)
        _, usage = self.run_cli()
        self.assertIn("python3 -m todo tally-19", usage)

    def test_tally20_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-20"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally20_empty(self):
        self.assertEqual(self.run_cli("tally-20"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally20_extra_args(self):
        code, out = self.run_cli("tally-20", "abc")
        self.assertEqual(code, 2)
        self.assertIn("用法", out)
        _, usage = self.run_cli()
        self.assertIn("python3 -m todo tally-20", usage)

    def test_tally21_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-21"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally21_empty(self):
        self.assertEqual(self.run_cli("tally-21"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally21_extra_args(self):
        code, out = self.run_cli("tally-21", "abc")
        self.assertEqual(code, 2)
        self.assertIn("用法", out)
        _, usage = self.run_cli()
        self.assertIn("python3 -m todo tally-21", usage)

    def test_tally22_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-22"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally22_empty(self):
        self.assertEqual(self.run_cli("tally-22"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally23_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-23"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally23_empty(self):
        self.assertEqual(self.run_cli("tally-23"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally23_extra_args(self):
        code, out = self.run_cli("tally-23", "abc")
        self.assertEqual(code, 2)
        self.assertIn("用法", out)
        _, usage = self.run_cli()
        self.assertIn("python3 -m todo tally-23", usage)

    def test_tally24_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-24"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally24_empty(self):
        self.assertEqual(self.run_cli("tally-24"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally24_extra_args(self):
        code, out = self.run_cli("tally-24", "abc")
        self.assertEqual(code, 2)
        self.assertIn("用法", out)
        _, usage = self.run_cli()
        self.assertIn("python3 -m todo tally-24", usage)

    def test_tally28_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-28"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally28_empty(self):
        self.assertEqual(self.run_cli("tally-28"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally28_extra_args(self):
        code, out = self.run_cli("tally-28", "abc")
        self.assertEqual(code, 2)
        self.assertIn("用法", out)
        _, usage = self.run_cli()
        self.assertIn("python3 -m todo tally-28", usage)

    def test_tally29_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-29"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally29_empty(self):
        self.assertEqual(self.run_cli("tally-29"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally29_extra_args(self):
        code, out = self.run_cli("tally-29", "abc")
        self.assertEqual(code, 2)
        self.assertIn("用法", out)
        _, usage = self.run_cli()
        self.assertIn("python3 -m todo tally-29", usage)

    def test_tally31_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-31"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally31_empty(self):
        self.assertEqual(self.run_cli("tally-31"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally31_extra_args(self):
        code, out = self.run_cli("tally-31", "abc")
        self.assertEqual(code, 2)
        self.assertIn("用法", out)
        _, usage = self.run_cli()
        self.assertIn("python3 -m todo tally-31", usage)

    def test_tally32_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-32"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally32_empty(self):
        self.assertEqual(self.run_cli("tally-32"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally32_extra_args(self):
        code, out = self.run_cli("tally-32", "abc")
        self.assertEqual(code, 2)
        self.assertIn("用法", out)
        _, usage = self.run_cli()
        self.assertIn("python3 -m todo tally-32", usage)

    def test_tally33_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-33"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally33_empty(self):
        self.assertEqual(self.run_cli("tally-33"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally33_extra_args(self):
        code, out = self.run_cli("tally-33", "abc")
        self.assertEqual(code, 2)
        self.assertIn("用法", out)
        _, usage = self.run_cli()
        self.assertIn("python3 -m todo tally-33", usage)

    def test_tally34_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-34"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally34_empty(self):
        self.assertEqual(self.run_cli("tally-34"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally34_extra_args(self):
        code, out = self.run_cli("tally-34", "abc")
        self.assertEqual(code, 2)
        self.assertIn("用法", out)
        _, usage = self.run_cli()
        self.assertIn("python3 -m todo tally-34", usage)

    def test_tally35_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-35"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally35_empty(self):
        self.assertEqual(self.run_cli("tally-35"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally35_extra_args(self):
        code, out = self.run_cli("tally-35", "abc")
        self.assertEqual(code, 2)
        self.assertIn("用法", out)
        _, usage = self.run_cli()
        self.assertIn("python3 -m todo tally-35", usage)

    def test_tally36_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-36"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally36_empty(self):
        self.assertEqual(self.run_cli("tally-36"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally36_extra_args(self):
        code, out = self.run_cli("tally-36", "abc")
        self.assertEqual(code, 2)
        self.assertIn("用法", out)
        _, usage = self.run_cli()
        self.assertIn("python3 -m todo tally-36", usage)

    def test_tally37_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-37"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally37_empty(self):
        self.assertEqual(self.run_cli("tally-37"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally37_extra_args(self):
        code, out = self.run_cli("tally-37", "abc")
        self.assertEqual(code, 2)
        self.assertIn("用法", out)
        _, usage = self.run_cli()
        self.assertIn("python3 -m todo tally-37", usage)

    def test_tally38_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-38"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally38_empty(self):
        self.assertEqual(self.run_cli("tally-38"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally38_extra_args(self):
        code, out = self.run_cli("tally-38", "abc")
        self.assertEqual(code, 2)
        self.assertIn("用法", out)
        _, usage = self.run_cli()
        self.assertIn("python3 -m todo tally-38", usage)

    def test_tally39_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-39"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally39_empty(self):
        self.assertEqual(self.run_cli("tally-39"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally39_extra_args(self):
        code, out = self.run_cli("tally-39", "abc")
        self.assertEqual(code, 2)
        self.assertIn("用法", out)
        _, usage = self.run_cli()
        self.assertIn("python3 -m todo tally-39", usage)

    def test_tally41_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-41"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally41_empty(self):
        self.assertEqual(self.run_cli("tally-41"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally41_extra_args(self):
        code, out = self.run_cli("tally-41", "abc")
        self.assertEqual(code, 2)
        self.assertIn("用法", out)
        _, usage = self.run_cli()
        self.assertIn("python3 -m todo tally-41", usage)

    def test_tally43_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-43"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally43_empty(self):
        self.assertEqual(self.run_cli("tally-43"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally43_extra_args(self):
        code, out = self.run_cli("tally-43", "abc")
        self.assertEqual(code, 2)
        self.assertIn("用法", out)
        _, usage = self.run_cli()
        self.assertIn("python3 -m todo tally-43", usage)

    def test_tally44_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-44"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally44_empty(self):
        self.assertEqual(self.run_cli("tally-44"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally44_extra_args(self):
        code, out = self.run_cli("tally-44", "abc")
        self.assertEqual(code, 2)
        self.assertIn("用法", out)
        _, usage = self.run_cli()
        self.assertIn("python3 -m todo tally-44", usage)

    def test_tally45_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-45"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally45_empty(self):
        self.assertEqual(self.run_cli("tally-45"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally45_extra_args(self):
        code, out = self.run_cli("tally-45", "abc")
        self.assertEqual(code, 2)
        self.assertIn("用法", out)
        _, usage = self.run_cli()
        self.assertIn("python3 -m todo tally-45", usage)

    def test_tally46_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-46"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally46_empty(self):
        self.assertEqual(self.run_cli("tally-46"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally46_extra_args(self):
        code, out = self.run_cli("tally-46", "abc")
        self.assertEqual(code, 2)
        self.assertIn("用法", out)
        _, usage = self.run_cli()
        self.assertIn("python3 -m todo tally-46", usage)

    def test_tally47_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-47"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally47_empty(self):
        self.assertEqual(self.run_cli("tally-47"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally47_extra_args(self):
        code, out = self.run_cli("tally-47", "abc")
        self.assertEqual(code, 2)
        self.assertIn("用法", out)
        _, usage = self.run_cli()
        self.assertIn("python3 -m todo tally-47", usage)

    def test_tally48_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-48"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally48_empty(self):
        self.assertEqual(self.run_cli("tally-48"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally48_extra_args(self):
        code, out = self.run_cli("tally-48", "abc")
        self.assertEqual(code, 2)
        self.assertIn("用法", out)
        _, usage = self.run_cli()
        self.assertIn("python3 -m todo tally-48", usage)

    def test_tally49_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-49"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally49_empty(self):
        self.assertEqual(self.run_cli("tally-49"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally49_extra_args(self):
        code, out = self.run_cli("tally-49", "abc")
        self.assertEqual(code, 2)
        self.assertIn("用法", out)
        _, usage = self.run_cli()
        self.assertIn("python3 -m todo tally-49", usage)

    def test_tally50_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-50"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally50_empty(self):
        self.assertEqual(self.run_cli("tally-50"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally50_extra_args(self):
        code, out = self.run_cli("tally-50", "abc")
        self.assertEqual(code, 2)
        self.assertIn("用法", out)
        _, usage = self.run_cli()
        self.assertIn("python3 -m todo tally-50", usage)

    def test_tally51_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-51"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally51_empty(self):
        self.assertEqual(self.run_cli("tally-51"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally51_extra_args(self):
        code, out = self.run_cli("tally-51", "abc")
        self.assertEqual(code, 2)
        self.assertIn("用法", out)
        _, usage = self.run_cli()
        self.assertIn("python3 -m todo tally-51", usage)

    def test_tally53_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-53"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally53_empty(self):
        self.assertEqual(self.run_cli("tally-53"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally53_extra_args(self):
        code, out = self.run_cli("tally-53", "abc")
        self.assertEqual(code, 2)
        self.assertIn("用法", out)
        _, usage = self.run_cli()
        self.assertIn("python3 -m todo tally-53", usage)

    def test_tally57_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-57"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally57_empty(self):
        self.assertEqual(self.run_cli("tally-57"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally57_extra_args(self):
        code, out = self.run_cli("tally-57", "abc")
        self.assertEqual(code, 2)
        self.assertIn("用法", out)
        _, usage = self.run_cli()
        self.assertIn("python3 -m todo tally-57", usage)

    def test_tally58_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-58"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally58_empty(self):
        self.assertEqual(self.run_cli("tally-58"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally58_extra_args(self):
        code, out = self.run_cli("tally-58", "abc")
        self.assertEqual(code, 2)
        self.assertIn("用法", out)
        _, usage = self.run_cli()
        self.assertIn("python3 -m todo tally-58", usage)

    def test_tally59_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-59"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally59_empty(self):
        self.assertEqual(self.run_cli("tally-59"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally59_extra_args(self):
        self.assertEqual(self.run_cli("tally-59", "abc"), (2, cli.USAGE + "\n"))
        _, usage = self.run_cli()
        self.assertIn("  python3 -m todo tally-59", usage.splitlines())

    def test_tally60_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-60"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally60_empty(self):
        self.assertEqual(self.run_cli("tally-60"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally60_extra_args(self):
        self.assertEqual(self.run_cli("tally-60", "abc"), (2, cli.USAGE + "\n"))
        _, usage = self.run_cli()
        self.assertIn("  python3 -m todo tally-60", usage.splitlines())

    def test_tally61_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-61"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally61_empty(self):
        self.assertEqual(self.run_cli("tally-61"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally61_extra_args(self):
        self.assertEqual(self.run_cli("tally-61", "abc"), (2, cli.USAGE + "\n"))
        _, usage = self.run_cli()
        self.assertIn("  python3 -m todo tally-61", usage.splitlines())

    def test_tally62_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-62"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally62_empty(self):
        self.assertEqual(self.run_cli("tally-62"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally62_extra_args(self):
        self.assertEqual(self.run_cli("tally-62", "abc"), (2, cli.USAGE + "\n"))
        _, usage = self.run_cli()
        self.assertIn("  python3 -m todo tally-62", usage.splitlines())

    def test_tally63_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-63"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally63_empty(self):
        self.assertEqual(self.run_cli("tally-63"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally63_extra_args(self):
        self.assertEqual(self.run_cli("tally-63", "abc"), (2, cli.USAGE + "\n"))
        _, usage = self.run_cli()
        self.assertIn("  python3 -m todo tally-63", usage.splitlines())

    def test_tally64_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-64"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally64_empty(self):
        self.assertEqual(self.run_cli("tally-64"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally64_extra_args(self):
        self.assertEqual(self.run_cli("tally-64", "abc"), (2, cli.USAGE + "\n"))
        _, usage = self.run_cli()
        self.assertIn("  python3 -m todo tally-64", usage.splitlines())

    def test_tally65_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-65"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally65_empty(self):
        self.assertEqual(self.run_cli("tally-65"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally65_extra_args(self):
        self.assertEqual(self.run_cli("tally-65", "abc"), (2, cli.USAGE + "\n"))
        _, usage = self.run_cli()
        self.assertIn("  python3 -m todo tally-65", usage.splitlines())

    def test_tally66_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-66"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally66_empty(self):
        self.assertEqual(self.run_cli("tally-66"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally66_extra_args(self):
        self.assertEqual(self.run_cli("tally-66", "abc"), (2, cli.USAGE + "\n"))
        _, usage = self.run_cli()
        self.assertIn("  python3 -m todo tally-66", usage.splitlines())

    def test_tally67_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-67"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally67_empty(self):
        self.assertEqual(self.run_cli("tally-67"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally67_extra_args(self):
        self.assertEqual(self.run_cli("tally-67", "abc"), (2, cli.USAGE + "\n"))
        _, usage = self.run_cli()
        self.assertIn("  python3 -m todo tally-67", usage.splitlines())

    def test_tally68_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-68"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally68_empty(self):
        self.assertEqual(self.run_cli("tally-68"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally68_extra_args(self):
        self.assertEqual(self.run_cli("tally-68", "abc"), (2, cli.USAGE + "\n"))
        _, usage = self.run_cli()
        self.assertIn("  python3 -m todo tally-68", usage.splitlines())

    def test_tally69_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-69"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally69_empty(self):
        self.assertEqual(self.run_cli("tally-69"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally69_extra_args(self):
        self.assertEqual(self.run_cli("tally-69", "abc"), (2, cli.USAGE + "\n"))
        _, usage = self.run_cli()
        self.assertIn("  python3 -m todo tally-69", usage.splitlines())

    def test_tally70_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-70"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally70_empty(self):
        self.assertEqual(self.run_cli("tally-70"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally70_extra_args(self):
        self.assertEqual(self.run_cli("tally-70", "abc"), (2, cli.USAGE + "\n"))
        _, usage = self.run_cli()
        self.assertIn("  python3 -m todo tally-70", usage.splitlines())

    def test_tally71_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-71"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally71_empty(self):
        self.assertEqual(self.run_cli("tally-71"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally71_extra_args(self):
        self.assertEqual(self.run_cli("tally-71", "abc"), (2, cli.USAGE + "\n"))
        _, usage = self.run_cli()
        self.assertIn("  python3 -m todo tally-71", usage.splitlines())

    def test_tally72_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-72"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally72_empty(self):
        self.assertEqual(self.run_cli("tally-72"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally72_extra_args(self):
        self.assertEqual(self.run_cli("tally-72", "abc"), (2, cli.USAGE + "\n"))
        _, usage = self.run_cli()
        self.assertIn("  python3 -m todo tally-72", usage.splitlines())

    def test_tally73_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("tally-73"), (0, "沒做完：2 件\n做完了：1 件\n"))

    def test_tally73_empty(self):
        self.assertEqual(self.run_cli("tally-73"), (0, "沒做完：0 件\n做完了：0 件\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_tally73_extra_args(self):
        self.assertEqual(self.run_cli("tally-73", "abc"), (2, cli.USAGE + "\n"))
        _, usage = self.run_cli()
        self.assertIn("  python3 -m todo tally-73", usage.splitlines())

    def test_count1225y_counts(self):
        self.make_three()
        self.assertEqual(self.run_cli("count-1225y"), (0, "共 3 件，還有 2 件沒做完\n"))
        _, listed = self.run_cli("list")
        self.assertEqual(self.run_cli("count-1225y")[1], listed.splitlines(keepends=True)[-1])

    def test_count1225y_empty(self):
        self.assertEqual(self.run_cli("count-1225y"), (0, "共 0 件，還有 0 件沒做完\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_count1225y_extra_args(self):
        code, out = self.run_cli("count-1225y", "abc")
        self.assertEqual(code, 2)
        self.assertIn("用法", out)
        _, usage = self.run_cli()
        self.assertIn("python3 -m todo count-1225y", usage)

    def test_today1225p_counts(self):
        self.make_three()
        with mock.patch.dict(os.environ, {"TODO_TODAY": "20261225"}):
            self.assertEqual(self.run_cli("today-1225p"), (0, "2026/12/25\n還有 2 件沒做完\n"))

    def test_today1225p_empty(self):
        with mock.patch.dict(os.environ, {"TODO_TODAY": "20261225"}):
            self.assertEqual(self.run_cli("today-1225p"), (0, "2026/12/25\n還有 0 件沒做完\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_today1225p_pads_date(self):
        with mock.patch.dict(os.environ, {"TODO_TODAY": "20270105"}):
            self.assertEqual(self.run_cli("today-1225p"), (0, "2027/01/05\n還有 0 件沒做完\n"))

    def test_today1225p_uses_clock_when_unset(self):
        with mock.patch.dict(os.environ), mock.patch.object(cli, "date") as fake:
            os.environ.pop("TODO_TODAY", None)
            fake.today.return_value = date(2027, 3, 4)
            self.assertEqual(self.run_cli("today-1225p"), (0, "2027/03/04\n還有 0 件沒做完\n"))

    def test_today1225p_extra_args(self):
        code, out = self.run_cli("today-1225p", "abc")
        self.assertEqual(code, 2)
        self.assertIn("用法", out)
        _, usage = self.run_cli()
        self.assertIn("python3 -m todo today-1225p", usage)

    def test_longest1226_picks_longest(self):
        self.run_cli("add", "買牛奶")
        self.run_cli("add", "打電話給房東")
        self.assertEqual(self.run_cli("longest-1226"), (0, "2. [ ] 打電話給房東\n"))
        self.run_cli("add", "繳電費")
        self.assertEqual(self.run_cli("longest-1226"), (0, "2. [ ] 打電話給房東\n"))

    def test_longest1226_tie_prints_first_added(self):
        self.run_cli("add", "買牛奶")
        self.run_cli("add", "繳電費")
        self.assertEqual(self.run_cli("longest-1226"), (0, "1. [ ] 買牛奶\n"))

    def test_longest1226_empty(self):
        self.assertEqual(self.run_cli("longest-1226"), (0, "沒有待辦\n"))
        self.assertFalse(Path(os.environ["TODO_FILE"]).exists())

    def test_longest1226_includes_done(self):
        self.run_cli("add", "買牛奶")
        self.run_cli("add", "打電話給房東")
        self.run_cli("done", "2")
        self.assertEqual(self.run_cli("longest-1226"), (0, "2. [x] 打電話給房東\n"))

    def test_longest1226_counts_every_character(self):
        self.run_cli("add", "買牛奶")
        self.run_cli("add", "a, b")
        self.assertEqual(self.run_cli("longest-1226"), (0, "2. [ ] a, b\n"))

    def test_longest1226_extra_args(self):
        self.assertEqual(self.run_cli("longest-1226", "abc"), (2, cli.USAGE + "\n"))
        _, usage = self.run_cli()
        self.assertIn("  python3 -m todo longest-1226", usage.splitlines())

    def test_leftover_1224c_line(self):
        root = Path(__file__).resolve().parent.parent
        text = (root / "docs" / "leftover-1224c.md").read_text(encoding="utf-8")
        self.assertIn("剩事驗收 1224c", text.splitlines())


if __name__ == "__main__":
    unittest.main()
