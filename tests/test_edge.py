import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from diffcore import RETYPED, compare


class EdgeCaseTest(unittest.TestCase):
    def test_root_arrays(self):
        diffs = compare([{"a": 1}], [{"a": 2}])
        self.assertEqual([d.path for d in diffs], ["$[0].a"])

    def test_empty_containers(self):
        self.assertEqual(compare({}, {}), [])
        self.assertEqual(compare([], []), [])

    def test_object_versus_array_is_a_retype(self):
        (item,) = compare({"a": {}}, {"a": []})
        self.assertEqual(item.kind, RETYPED)

    def test_unicode_identifier_keys(self):
        (item,) = compare({"café": 1}, {"café": 2})
        self.assertEqual(item.path, "$.café")

    def test_deep_nesting_keeps_full_path(self):
        left = {"a": {"b": {"c": {"d": 1}}}}
        right = {"a": {"b": {"c": {"d": 2}}}}
        (item,) = compare(left, right)
        self.assertEqual(item.path, "$.a.b.c.d")


if __name__ == "__main__":
    unittest.main()
