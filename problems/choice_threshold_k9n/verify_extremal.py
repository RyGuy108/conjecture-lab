"""Extremal families for t_2(7) = 363671: exactly three 9-list families, up to isomorphism, need
363671 large-side lists, so the extremal family is not unique at list size 7.

Run from the repo root:
    uv run python problems/choice_threshold_k9n/verify_extremal.py          # everything recorded
    uv run python problems/choice_threshold_k9n/verify_extremal.py PATH     # one control file

A control file is an assignment with "check": "upper" (small_side, large_side, n), checked as
below.

The argument. By arXiv:2612.00371 Lemma 2.1, Theorems 2.2, 4.2, 7.3 and 7.6 (as published and
cited), a family attaining t_2(7) has one non-trivial component, of type C, T or S. verify.py,
verify_types.py and verify_dp.py establish that types T and S have cov >= 380985, that every type
C configuration other than the six certified ones has 7^7 W >= 365197 > 363671 (none equals
363671; verify_dp.py), and that the certificates give cov >= the bound recorded for each certified
family. A type C family is determined up to isomorphism by its configuration. So the families with
cov = 363671 are at most the certified configurations whose certificate bound is exactly 363671.
This script checks, with its own code:
  * the certificates with bound exactly 363671 are three configurations, and every other
    certificate's bound is above 363671 (the certificates themselves are checked in verify.py);
  * each of the three has a 363671-list assignment with no proper colouring: F_0 in
    assignment.json.gz (checked in verify.py) and the other two in extremal.json.gz, checked here
    by listing every inclusion-minimal hitting set (MHS) of the small side and finding a
    large-side list inside it; and the small sides have the stated configurations.
So exactly these three families attain 363671. Exit 0 only if everything holds.
"""

from __future__ import annotations

import gzip
import itertools
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
L, SMALL, TARGET = 7, 9, 363671


def load_json(path: Path):
    if path.name.endswith(".gz"):
        with gzip.open(path, "rt") as f:
            return json.load(f)
    return json.loads(path.read_text())


# MHS code: the same method as verify.py, repeated so this script stands alone
def min_hitting_sets(lists):
    """(universe, set of bitmasks of all inclusion-minimal hitting sets)."""
    universe = sorted({c for x in lists for c in x})
    bit = {c: 1 << i for i, c in enumerate(universe)}
    ms = [sum(bit[c] for c in x) for x in lists]
    # lists meeting few others first: fewer duplicate branches; the result does not depend on it
    ms.sort(key=lambda m: (sum(1 for o in ms if o & m), m))
    holders = {bit[c]: [m for m in ms if m & bit[c]] for c in universe}
    found = set()
    stack = [0]
    while stack:
        t = stack.pop()
        for m in ms:
            if not m & t:
                rest = m
                while rest:
                    low = rest & -rest
                    rest -= low
                    stack.append(t | low)
                break
        else:
            rest = t
            while rest:
                low = rest & -rest
                rest -= low
                if not any(m & t == low for m in holders[low]):
                    break
            else:
                found.add(t)
    return universe, found


def popcount(x: int) -> int:
    return bin(x).count("1")


def subsets_of_size(t: int, k: int):
    bits = []
    rest = t
    while rest:
        low = rest & -rest
        rest -= low
        bits.append(low)
    for drop in itertools.combinations(bits, len(bits) - k):
        yield t - sum(drop)


def check_upper(data) -> str | None:
    small, large = data.get("small_side"), data.get("large_side")
    if not isinstance(small, list) or not isinstance(large, list):
        return "missing small_side or large_side"
    if len(small) != SMALL:
        return f"small side has {len(small)} lists, expected {SMALL}"
    if not 1 <= len(large) <= TARGET or data.get("n") != len(large):
        return f"large side has {len(large)} lists (n field {data.get('n')}), expected 1..{TARGET}"
    for x in small + large:
        if not isinstance(x, list) or len(x) != L or len(set(x)) != L:
            return f"list {x} does not have {L} distinct colours"
        if not all(isinstance(c, int) and not isinstance(c, bool) for c in x):
            return f"list {x} has a non-integer colour"
    universe, hs = min_hitting_sets(small)
    bit = {c: 1 << i for i, c in enumerate(universe)}
    largeset = {sum(bit[c] for c in x) for x in large if all(c in bit for c in x)}
    for t in hs:
        if popcount(t) < L or not any(s in largeset for s in subsets_of_size(t, L)):
            cols = sorted(c for c in universe if t & bit[c])
            return f"the minimal hitting set {cols} of the small side contains no large-side list"
    return None


def canon_c(trip, j):
    t1 = tuple(sorted(tuple(x) for x in trip))
    t2 = tuple(sorted((v, u, g) for u, v, g in trip))
    return (min(t1, t2), j)


def config_of_family(lists):
    """Read (trip, j) back from a family whose lists 2..8 are pairwise disjoint."""
    if len(lists) != SMALL:
        return None
    a, d = set(lists[0]), set(lists[1])
    blocks = [set(x) for x in lists[2:]]
    for x, y in itertools.combinations(blocks, 2):
        if x & y:
            return None
    union = set().union(*blocks)
    trip = [(len(a & b), len(d & b), len(a & d & b)) for b in blocks]
    j = len((a & d) - union)
    return canon_c(trip, j)


def config_of_family(lists):
    """Read (trip, j) back from a family whose lists 2..8 are pairwise disjoint."""
    a, d = set(lists[0]), set(lists[1])
    blocks = [set(x) for x in lists[2:]]
    if len(lists) != SMALL or any(x & y for x, y in itertools.combinations(blocks, 2)):
        return None
    union = set().union(*blocks)
    trip = [(len(a & b), len(d & b), len(a & d & b)) for b in blocks]
    return canon_c(trip, len((a & d) - union))


def check_extremal() -> str | None:
    certs = load_json(HERE.joinpath("certificates.json.gz"))["families"]
    if any(c["bound"] < TARGET for c in certs):
        return "a certificate bound is below the target"
    tied = {canon_c([tuple(x) for x in c["trip"]], c["j"]) for c in certs if c["bound"] == TARGET}
    if len(tied) != 3:
        return f"{len(tied)} certified configurations have bound exactly {TARGET}, expected 3"
    canonical = load_json(HERE.joinpath("assignment.json.gz"))["small_side"]
    seen = [config_of_family(canonical[7:] + canonical[:7])]  # assignment.json.gz lists the two centres last
    for fam in load_json(HERE.joinpath("extremal.json.gz"))["families"]:
        small, large = fam["small_side"], fam["large_side"]
        if len(large) != TARGET:
            return f"extremal family {fam['trip']} has {len(large)} large-side lists"
        conf = config_of_family(small)
        if conf != canon_c([tuple(x) for x in fam["trip"]], fam["j"]):
            return f"extremal family {fam['trip']}: small side has configuration {conf}"
        err = check_upper({"small_side": small, "large_side": large, "n": len(large)})
        if err:
            return f"extremal family {fam['trip']}: {err}"
        print(f"  {fam['trip']} j={fam['j']}: {TARGET} lists, every MHS contains one")
        seen.append(conf)
    if len(set(seen)) != len(seen) or set(seen) != tied:
        return f"extremal configurations {seen} differ from the tied ones {sorted(tied)}"
    return None


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv:
        data = load_json(Path(argv[0]))
        err = check_upper(data) if data.get("check") == "upper" else f"unknown check {data.get('check')!r}"
    else:
        err = check_extremal()
    if err:
        print("FAIL:", err)
        return 1
    print("OK" if argv else f"OK: exactly three families attain {TARGET}: F_0, (0,1,0),(1,1,0)^6 and "
          "(0,0,0),(1,1,0)^6")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
