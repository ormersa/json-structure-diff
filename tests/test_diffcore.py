import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from diffcore import ADDED, CHANGED, REMOVED, RETYPED, compare


class ScalarTest(unittest.TestCase):
    def test_equal_documents_have_no_diffs(self):
        self.assertEqual(compare({"a": 1}, {"a": 1}), [])

    def test_changed_scalar(self):
        (item,) = compare({"a": 1}, {"a": 2})
        self.assertEqual(item.kind, CHANGED)
        self.assertEqual(item.path, "$.a")

    def test_type_change_is_reported_once(self):
        (item,) = compare({"a": 1}, {"a": "1"})
        self.assertEqual(item.kind, RETYPED)
        self.assertEqual(item.path, "$.a")

    def test_bool_is_not_a_number(self):
        (item,) = compare(True, 1)
        self.assertEqual(item.kind, RETYPED)


class ContainerTest(unittest.TestCase):
    def test_added_and_removed_keys(self):
        diffs = compare({"a": 1}, {"b": 2})
        self.assertEqual([d.kind for d in diffs], [REMOVED, ADDED])
        self.assertEqual([d.path for d in diffs], ["$.a", "$.b"])

    def test_nested_paths(self):
        diffs = compare({"user": {"tags": ["a"]}}, {"user": {"tags": ["a", "b"]}})
        self.assertEqual(diffs[0].path, "$.user.tags[1]")
        self.assertEqual(diffs[0].kind, ADDED)

    def test_list_shrink_reports_tail(self):
        diffs = compare([1, 2, 3], [1])
        self.assertEqual([d.path for d in diffs], ["$[1]", "$[2]"])

    def test_odd_keys_use_brackets(self):
        (item,) = compare({"a b": 1}, {"a b": 2})
        self.assertEqual(item.path, "$['a b']")


class IgnoreTest(unittest.TestCase):
    def test_ignored_key_skipped_at_any_depth(self):
        left = {"ts": 1, "inner": {"ts": 2, "value": 1}}
        right = {"ts": 9, "inner": {"ts": 8, "value": 2}}
        diffs = compare(left, right, ignore_keys=["ts"])
        self.assertEqual([d.path for d in diffs], ["$.inner.value"])


class RenderTest(unittest.TestCase):
    def test_markers(self):
        diffs = compare({"a": 1, "b": 2}, {"b": 3, "c": 4})
        rendered = [d.render() for d in diffs]
        self.assertEqual(rendered[0], "- $.a: 1")
        self.assertEqual(rendered[1], "~ $.b: 2 -> 3")
        self.assertEqual(rendered[2], "+ $.c: 4")

    def test_as_dict_uses_none_for_missing_side(self):
        (item,) = compare({"a": 1}, {})
        self.assertEqual(
            item.as_dict(),
            {"path": "$.a", "kind": "removed", "left": 1, "right": None},
        )


if __name__ == "__main__":
    unittest.main()
