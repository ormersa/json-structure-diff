"""Structural diff for parsed JSON documents.

Paths start at ``$``. Object members are joined with a dot when the key is a
plain identifier and use bracket notation otherwise; list items always use
``[index]``.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Iterable

MISSING = object()

ADDED = "added"
REMOVED = "removed"
CHANGED = "changed"
RETYPED = "retyped"

MARKERS = {ADDED: "+", REMOVED: "-", CHANGED: "~", RETYPED: "!"}


@dataclass(frozen=True)
class Diff:
    """One structural difference between two documents."""

    path: str
    kind: str
    left: Any
    right: Any

    def as_dict(self) -> dict[str, Any]:
        return {
            "path": self.path,
            "kind": self.kind,
            "left": None if self.left is MISSING else self.left,
            "right": None if self.right is MISSING else self.right,
        }

    def render(self) -> str:
        marker = MARKERS[self.kind]
        if self.kind == ADDED:
            return f"{marker} {self.path}: {_short(self.right)}"
        if self.kind == REMOVED:
            return f"{marker} {self.path}: {_short(self.left)}"
        return f"{marker} {self.path}: {_short(self.left)} -> {_short(self.right)}"


def _short(value: Any, limit: int = 80) -> str:
    try:
        text = json.dumps(value, sort_keys=True, ensure_ascii=False)
    except TypeError:
        text = repr(value)
    if len(text) > limit:
        return text[: limit - 3] + "..."
    return text


def _join(path: str, key: str) -> str:
    if key.isidentifier():
        return f"{path}.{key}"
    return f"{path}[{key!r}]"


def compare(left: Any, right: Any, ignore_keys: Iterable[str] = ()) -> list[Diff]:
    """Return every difference between ``left`` and ``right``."""
    ignore = frozenset(ignore_keys)
    found: list[Diff] = []
    _walk(left, right, "$", ignore, found)
    return found


def _walk(left: Any, right: Any, path: str, ignore: frozenset, out: list) -> None:
    if isinstance(left, dict) and isinstance(right, dict):
        for key in sorted(set(left) | set(right)):
            if key in ignore:
                continue
            child = _join(path, key)
            if key not in left:
                out.append(Diff(child, ADDED, MISSING, right[key]))
            elif key not in right:
                out.append(Diff(child, REMOVED, left[key], MISSING))
            else:
                _walk(left[key], right[key], child, ignore, out)
        return

    if isinstance(left, list) and isinstance(right, list):
        shared = min(len(left), len(right))
        for index in range(shared):
            _walk(left[index], right[index], f"{path}[{index}]", ignore, out)
        for index in range(shared, len(left)):
            out.append(Diff(f"{path}[{index}]", REMOVED, left[index], MISSING))
        for index in range(shared, len(right)):
            out.append(Diff(f"{path}[{index}]", ADDED, MISSING, right[index]))
        return

    if type(left) is not type(right):
        out.append(Diff(path, RETYPED, left, right))
        return

    if left != right:
        out.append(Diff(path, CHANGED, left, right))
