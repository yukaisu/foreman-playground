import contextlib
import io
import os
import tempfile
import unittest
from pathlib import Path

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
        self.assertEqual(self.run_cli("list"), (0, "1. [ ] 買 牛奶\n2. [ ] 繳電費\n"))

    def test_done_marks_one(self):
        self.run_cli("add", "買牛奶")
        self.assertEqual(self.run_cli("done", "1"), (0, "第 1 筆做完了\n"))
        self.assertEqual(self.run_cli("list"), (0, "1. [x] 買牛奶\n"))

    def test_done_unknown(self):
        self.assertEqual(self.run_cli("done", "9"), (1, "沒有第 9 筆\n"))

    def test_empty_list(self):
        self.assertEqual(self.run_cli("list"), (0, "沒有待辦\n"))

    def test_bad_usage(self):
        code, out = self.run_cli("nope")
        self.assertEqual(code, 2)
        self.assertIn("用法", out)


if __name__ == "__main__":
    unittest.main()
