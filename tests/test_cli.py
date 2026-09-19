import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import jsondiff


class CliTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)

    def write(self, name, payload):
        path = self.root / name
        path.write_text(json.dumps(payload), encoding="utf-8")
        return path

    def run_cli(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        code = jsondiff.run(list(argv), stdout=out, stderr=err)
        return code, out.getvalue(), err.getvalue()

    def test_identical_files_exit_zero(self):
        a = self.write("a.json", {"x": 1})
        b = self.write("b.json", {"x": 1})
        code, out, _ = self.run_cli(str(a), str(b))
        self.assertEqual((code, out), (0, ""))

    def test_differences_exit_one(self):
        a = self.write("a.json", {"x": 1})
        b = self.write("b.json", {"x": 2})
        code, out, _ = self.run_cli(str(a), str(b))
        self.assertEqual(code, 1)
        self.assertIn("~ $.x: 1 -> 2", out)

    def test_ignore_keys_flag(self):
        a = self.write("a.json", {"ts": 1, "x": 1})
        b = self.write("b.json", {"ts": 2, "x": 1})
        code, out, _ = self.run_cli(str(a), str(b), "--ignore-keys", "ts")
        self.assertEqual((code, out), (0, ""))

    def test_json_format(self):
        a = self.write("a.json", {"x": 1})
        b = self.write("b.json", {})
        code, out, _ = self.run_cli(str(a), str(b), "--format", "json")
        self.assertEqual(code, 1)
        self.assertEqual(json.loads(out)[0]["kind"], "removed")

    def test_quiet_still_reports_difference(self):
        a = self.write("a.json", {"x": 1})
        b = self.write("b.json", {"x": 2})
        code, out, _ = self.run_cli(str(a), str(b), "--quiet")
        self.assertEqual((code, out), (1, ""))

    def test_missing_file_exits_two(self):
        a = self.write("a.json", {})
        code, _, err = self.run_cli(str(a), str(self.root / "nope.json"))
        self.assertEqual(code, 2)
        self.assertIn("jsondiff:", err)

    def test_invalid_json_exits_two(self):
        bad = self.root / "bad.json"
        bad.write_text("{", encoding="utf-8")
        good = self.write("good.json", {})
        code, _, err = self.run_cli(str(good), str(bad))
        self.assertEqual(code, 2)
        self.assertIn("invalid json", err)


if __name__ == "__main__":
    unittest.main()
