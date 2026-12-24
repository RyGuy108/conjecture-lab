"""Independently re-check: a 4-list assignment on K_{7,91} with no proper colouring.

Run from the repo root:
    uv run python problems/choice_threshold_k7n/verify.py            # the recorded result
    uv run python problems/choice_threshold_k7n/verify.py PATH       # another input, e.g. a control

Checks, from the data alone and without the covering theory used by the search:
  * the small side has exactly 7 lists and the large side at most 91, every list has exactly 4
    distinct integer colours;
  * for each of the 4^7 ways f of colouring the small side from its lists, some large-side list
    lies inside the set of colours f uses. A proper colouring would give such an f and then
    leave that large-side vertex with no colour, since it is adjacent to all 7 small-side
    vertices; conversely an f with no such list extends to a proper colouring. So the check
    passing means K_{7,n} is not 4-choosable for this n, hence for every larger n.
Exit 0 only if everything holds.
"""

from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
SMALL, SIZE, MAX_N = 7, 4, 91


def check(data: object) -> str | None:
    if not isinstance(data, dict):
        return "input is not a JSON object"
    small, large = data.get("small_side"), data.get("large_side")
    if not isinstance(small, list) or not isinstance(large, list):
        return "missing small_side or large_side"
    if len(small) != SMALL:
        return f"small side has {len(small)} lists, expected {SMALL}"
    if type(data.get("list_size")) is not int or data["list_size"] != SIZE:
        return f"list_size must be the integer {SIZE}"
    if not 1 <= len(large) <= MAX_N or type(data.get("n")) is not int or data["n"] != len(large):
        return f"large side has {len(large)} lists (n field {data.get('n')}), expected 1..{MAX_N}"
    for x in small + large:
        if not isinstance(x, list) or len(x) != SIZE or len(set(x)) != SIZE:
            return f"list {x} does not have {SIZE} distinct colours"
        if not all(isinstance(c, int) and not isinstance(c, bool) for c in x):
            return f"list {x} has a non-integer colour"
    large_sets = [frozenset(x) for x in large]
    for f in itertools.product(*small):
        used = set(f)
        if not any(s <= used for s in large_sets):
            return f"small-side colouring {f} leaves a colour free for every large-side vertex"
    return None


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError) as e:
        print(f"verify.py: cannot read {path}: {e}", file=sys.stderr)
        return 1
    err = check(data)
    if err:
        print(f"verify.py: FAIL ({path}): {err}", file=sys.stderr)
        return 1
    print(f"verify.py: ok, K_(7,{len(data['large_side'])}) with these 4-lists has no proper colouring")
    print(f"CLAIM: t_3(4) <= {len(data['large_side'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
