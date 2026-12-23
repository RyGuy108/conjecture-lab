"""Independently re-check the recorded P_k^n-covers.

Run from the repo root:
    uv run python problems/k_subset_superstrings/verify.py            # the recorded result
    uv run python problems/k_subset_superstrings/verify.py PATH       # another input, e.g. a control

Input: JSON {"entries": [...]}; each entry has n, k, cover (a string over 0-9 then a, b, c, ...
for 10, 11, 12, ...; n <= 36), length, relation, and optionally cycle. For each entry this script checks, with
integer arithmetic only:

- every symbol of `cover` lies in [n], and len(cover) == length;
- every k-subset of [n] is the symbol set of some window of k consecutive symbols of `cover`;
- `relation` holds against bounds recomputed here:
  "equals_trivial_bound": length == C(n,k) + k - 1 (each window covers at most one subset, so
      this is optimal with no further assumption);
  "equals_beta": length == beta(n,k) (beta as in Proposition 1 of Weissenfels-Iurlano-Raidl,
      re-derived in RESULT.md);
  "improves_table": length < the incumbent of WIR Table 1 hard-coded below;
- if `cycle` is present: it is a universal cycle (its C(n,k) cyclic windows are pairwise
  distinct k-subsets) and cover == cycle + cycle[:k-1].

Exit 0 only if every entry passes. Does not import search.py or other code in this folder.
"""

from __future__ import annotations

import json
import sys
from itertools import combinations
from math import comb
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")

# Table 1 of Weissenfels, Iurlano, Raidl (EUROCAST 2026 preprint, version 2026-06-10):
# (n, k) -> (GLNS incumbent, dual bound beta) for the entries the table leaves open.
WIR_OPEN = {
    (8, 5): (65, 60), (8, 6): (38, 34), (9, 4): (136, 129), (9, 5): (144, 130),
    (9, 6): (102, 91), (10, 4): (229, 213), (10, 5): (294, 260), (10, 6): (256, 215),
    (11, 4): (359, 333), (11, 5): (535, 466), (12, 4): (549, 504), (12, 5): (930, 796),
    (13, 3): (296, 288), (13, 4): (790, 718), (13, 5): (1498, 1291),
}

DIGITS = "0123456789abcdefghijklmnopqrstuvwxyz"  # symbol x is DIGITS[x]; n <= 36


def ceil_div(a: int, b: int) -> int:
    return -((-a) // b)


def beta(n: int, k: int) -> int:
    """k + (n-k) ceil(C/n) + sum_{i=1..k} ceil(C/n - i/k), with C = C(n,k), in integers."""
    c = comb(n, k)
    total = k + (n - k) * ceil_div(c, n)
    for i in range(1, k + 1):
        total += ceil_div(c * k - i * n, n * k)
    return total


def decode(text: object, n: int) -> list[int] | None:
    if not isinstance(text, str):
        return None
    out = []
    for ch in text:
        v = DIGITS.find(ch)
        if v < 0 or v >= n:
            return None
        out.append(v)
    return out


def covered_sets(seq: list[int], k: int, cyclic: bool) -> list[tuple[int, ...]]:
    """Sorted tuples of the windows that have k distinct symbols (all windows if cyclic)."""
    ext = seq + seq[: k - 1] if cyclic else seq
    count = len(seq) if cyclic else len(seq) - k + 1
    found = []
    for p in range(count):
        w = ext[p : p + k]
        if len(set(w)) == k:
            found.append(tuple(sorted(w)))
        elif cyclic:
            found.append(())  # a repeated symbol: cannot be part of a universal cycle
    return found


def check_entry(e: dict) -> str | None:
    n, k = e.get("n"), e.get("k")
    if type(n) is not int or type(k) is not int or not (1 <= k <= n <= 36):
        return "bad n or k"
    s = decode(e.get("cover"), n)
    if s is None:
        return "cover is not a string over [n]"
    if type(e.get("length")) is not int or len(s) != e["length"]:
        return f"length {e.get('length')} does not match the cover ({len(s)})"
    have = set(covered_sets(s, k, cyclic=False))
    for a in combinations(range(n), k):
        if a not in have:
            return f"subset {a} is not covered"
    rel = e.get("relation")
    triv = comb(n, k) + k - 1
    b = beta(n, k)
    if b < triv:
        return "beta below the trivial bound (impossible)"
    if rel == "equals_trivial_bound":
        if len(s) != triv:
            return f"length {len(s)} != C(n,k)+k-1 = {triv}"
    elif rel == "equals_beta":
        if len(s) != b:
            return f"length {len(s)} != beta = {b}"
    elif rel == "improves_table":
        if (n, k) not in WIR_OPEN or len(s) >= WIR_OPEN[(n, k)][0]:
            return "does not improve the WIR table incumbent"
    else:
        return f"unknown relation {rel!r}"
    if (n, k) in WIR_OPEN and WIR_OPEN[(n, k)][1] != b:
        return f"recomputed beta {b} differs from the table's {WIR_OPEN[(n, k)][1]}"
    if "cycle" in e:
        c = decode(e["cycle"], n)
        if c is None or len(c) != comb(n, k):
            return "cycle has the wrong length or symbols"
        ws = covered_sets(c, k, cyclic=True)
        if () in ws or len(set(ws)) != comb(n, k):
            return "cycle is not a universal cycle"
        if s != c + c[: k - 1]:
            return "cover is not the cycle cut open"
    return None


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        data = json.loads(path.read_text())
        entries = data["entries"]
        assert isinstance(entries, list) and entries
    except Exception as exc:  # noqa: BLE001
        print(f"FAIL: cannot read {path}: {exc}")
        return 1
    bad = 0
    for e in entries:
        err = check_entry(e) if isinstance(e, dict) else "entry is not an object"
        tag = f"({e.get('n')},{e.get('k')})" if isinstance(e, dict) else "?"
        if err:
            print(f"FAIL {tag}: {err}")
            bad += 1
        else:
            print(f"ok   {tag}: length {e['length']} ({e['relation']}), beta {beta(e['n'], e['k'])}")
    if not bad:
        for e in entries:
            print(f"CLAIM: m({e['n']},{e['k']}) <= {e['length']}")
            if "cycle" in e:
                print(f"CLAIM: there is a universal cycle for the {e['k']}-element subsets of an {e['n']}-element set")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
