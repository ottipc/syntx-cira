"""Path language of the mapping (S₁.1 v1.1 09.3): a JSONPath subset.

Source paths start with `$` (document root) or `@` (current collection element) and consist of `.name`, `[*]`,
`[n]` and `[?(@.key=='value')]`. Evaluation returns (concrete path, value) pairs so that every read is traceable.
Target paths are dotted names inside the canonical element; a trailing `[]` collects all matches as a list.
"""

from __future__ import annotations

import re
from typing import Any

_TOKEN = re.compile(r"""\.([A-Za-z_][A-Za-z0-9_\-]*)|\[\*\]|\[(\d+)\]|\[\?\(@\.([A-Za-z_][A-Za-z0-9_\-]*)\s*==\s*'([^']*)'\)\]""")


class PathError(ValueError):
    pass


def tokens(path: str) -> list[tuple[str, Any]]:
    rest = path[1:]
    out: list[tuple[str, Any]] = []
    pos = 0
    while pos < len(rest):
        m = _TOKEN.match(rest, pos)
        if not m:
            raise PathError(f"invalid path {path!r} at {rest[pos:]!r}")
        if m.group(1) is not None:
            out.append(("key", m.group(1)))
        elif m.group(0) == "[*]":
            out.append(("all", None))
        elif m.group(2) is not None:
            out.append(("index", int(m.group(2))))
        else:
            out.append(("filter", (m.group(3), m.group(4))))
        pos = m.end()
    return out


def evaluate(path: str, root: Any, element: Any = None, element_path: str = "@") -> list[tuple[str, Any]]:
    if not path or path[0] not in "$@":
        raise PathError(f"path must start with $ or @: {path!r}")
    if path[0] == "@" and element is None:
        raise PathError(f"{path!r}: @ is only valid inside a collection")
    cur: list[tuple[str, Any]] = [("$", root)] if path[0] == "$" else [(element_path, element)]
    for kind, arg in tokens(path):
        nxt: list[tuple[str, Any]] = []
        for p, v in cur:
            if kind == "key" and isinstance(v, dict) and arg in v:
                nxt.append((f"{p}.{arg}", v[arg]))
            elif kind == "all" and isinstance(v, list):
                nxt += [(f"{p}[{i}]", x) for i, x in enumerate(v)]
            elif kind == "index" and isinstance(v, list) and arg < len(v):
                nxt.append((f"{p}[{arg}]", v[arg]))
            elif kind == "filter" and isinstance(v, list):
                k, want = arg
                nxt += [(f"{p}[{i}]", x) for i, x in enumerate(v) if isinstance(x, dict) and str(x.get(k)) == want]
        cur = nxt
    return cur


def leaves(v: Any, p: str = "$", limit: int = 200_000) -> list[str]:
    """Concrete paths of all scalar leaves (for unmapped detection)."""
    out: list[str] = []
    stack = [(p, v)]
    while stack and len(out) < limit:
        q, x = stack.pop()
        if isinstance(x, dict):
            stack += [(f"{q}.{k}", y) for k, y in x.items()]
        elif isinstance(x, list):
            stack += [(f"{q}[{i}]", y) for i, y in enumerate(x)]
        else:
            out.append(q)
    return sorted(out)


def set_path(target: dict[str, Any], dotted: str, value: Any) -> None:
    parts = dotted.split(".")
    cur = target
    for k in parts[:-1]:
        cur = cur.setdefault(k, {})
        if not isinstance(cur, dict):
            raise PathError(f"target path {dotted!r} crosses a non-object")
    cur[parts[-1]] = value
