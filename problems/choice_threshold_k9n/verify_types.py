"""Independently re-check the type T and type S part of the lower bound t_2(7) >= 363671.

Run from the repo root:
    uv run python problems/choice_threshold_k9n/verify_types.py          # the recorded sweeps
    uv run python problems/choice_threshold_k9n/verify_types.py PATH     # one control file

verify.py checks the upper bound and the type C part; this script is split off so that each
stays well inside the lab's per-script time limit. Both rest, as published and cited, on
arXiv:2612.00371 (Allagan, Bobga, Pereyra, Ngwane, Gao): Lemma 2.1, Theorem 2.2 (cov >= 7^7 W,
W = sum over minimal hitting sets T of 7^-|T|), Theorems 7.3 and 7.6 (an extremal family has
one non-trivial component, of type C, T or S, and in type S cov = 7^7 W of the component).
This script, with its own code:
  * type T: enumerates every configuration (a centre list over a triangle of three lists with
    disjoint leaves), computes the triangle weights w and v by direct counts of minimal hitting
    sets, applies the paper's identity (25), checks (25) against a direct count on a fixed
    sample, and checks that min 7^7 W >= 363671;
  * type S: enumerates the 5-list support vectors with supports of size <= 3 and no two
    positive supports covering all 5 lists, and checks that min 7^7 W >= 363671.
The counts must match result.json. A control file has "check": "type_t" and one configuration
(sizes, split, j, d) with its claimed 7^7 W as [numerator, denominator]; the script checks that
the configuration is one of the enumerated ones and that (25) and a direct count both give the
claimed value. Exit 0 only if everything holds.
"""

from __future__ import annotations

import gzip
import itertools
import json
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).parent
L, SMALL, TARGET = 7, 9, 363671


def load_json(path: Path):
    if path.name.endswith(".gz"):
        with gzip.open(path, "rt") as f:
            return json.load(f)
    return json.loads(path.read_text())


# --------------------------------------------------------------- minimal hitting sets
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


def scaled_weight(lists, power, hs=None) -> Fraction:
    """7^power * sum over minimal hitting sets T of 7^-|T|, as a Fraction."""
    if any(not x for x in lists):
        return Fraction(0)
    if hs is None:
        hs = min_hitting_sets(lists)[1]
    return sum((Fraction(L ** power, L ** popcount(t)) for t in hs), Fraction(0))


def subsets_of_size(t: int, k: int):
    bits = []
    rest = t
    while rest:
        low = rest & -rest
        rest -= low
        bits.append(low)
    for drop in itertools.combinations(bits, len(bits) - k):
        yield t - sum(drop)



def type_t_configs():
    for n12, n13, n23 in itertools.product(range(1, L + 1), repeat=3):
        if not n12 >= n13 >= n23 or n12 + n13 > L or n12 + n23 > L or n13 + n23 > L:
            continue
        sizes = (n12, n13, n23, L - n12 - n13, L - n12 - n23, L - n13 - n23)
        for split in itertools.product(*(range(k + 1) for k in sizes)):
            if sum(split) > L:
                continue
            for j in range(L - sum(split) + 1):
                rest = L - sum(split) - j
                for d in itertools.combinations_with_replacement(range(rest + 1), SMALL - 4):
                    if sum(d) == rest:
                        yield sizes, split, j, d


def type_t_lists(sizes, split, j, d):
    supports = ((0, 1), (0, 2), (1, 2), (0,), (1,), (2,))
    counter = itertools.count(500)
    tri = [[], [], []]
    centre = []
    for k, sup, inside in zip(sizes, supports, split):
        cols = [next(counter) for _ in range(k)]
        for i in sup:
            tri[i] += cols
        centre += cols[:inside]
    centre += [next(counter) for _ in range(j)]
    core = (tri, list(centre))
    leaves = []
    for di in d:
        leaf = [next(counter) for _ in range(L)]
        centre += leaf[:di]
        leaves.append(leaf)
    return core, tri + [centre] + leaves


# --------------------------------------------------------------- type S
def type_s_min():
    pairs = list(itertools.combinations(range(5), 2))
    triples = list(itertools.combinations(range(5), 3))
    supports = [(i,) for i in range(5)] + pairs + triples
    sets = [frozenset(s) for s in supports]
    full = frozenset(range(5))
    covers = []
    for k in range(3, 6):  # no cover by <= 2 supports is ever positive, so start at 3
        for combo in itertools.combinations(range(len(sets)), k):
            if frozenset().union(*(sets[i] for i in combo)) != full:
                continue
            if all(sets[i] - frozenset().union(*(sets[x] for x in combo if x != i)) for i in combo):
                covers.append(combo)
    mult = {}
    degree = [0] * 5
    scale = [L ** (L - len(combo)) for combo in covers]
    masks = [sum(1 << i for i in combo) for combo in covers]
    by_mask: dict[int, list[int]] = {}
    state = {"rows": 0, "best": None}

    def allowed(s):
        if len(s) == 3:
            return all(not (mult.get(t, 0) and len(set(t) & set(s)) == 1) for t in triples)
        comp = tuple(sorted(set(range(5)) - set(s)))
        return not mult.get(comp, 0)

    order = triples + pairs

    def evaluate():
        row = [L - degree[i] for i in range(5)] + [mult.get(p, 0) for p in pairs] \
            + [mult.get(t, 0) for t in triples]
        pos = sum(1 << i for i, x in enumerate(row) if x)
        use = by_mask.get(pos)
        if use is None:
            use = by_mask[pos] = [c for c, m in enumerate(masks) if m & pos == m]
        val = 0
        for c in use:
            term = scale[c]
            for i in covers[c]:
                term *= row[i]
            val += term
        state["rows"] += 1
        if state["best"] is None or val < state["best"]:
            state["best"] = val

    def place(k):
        if k == len(order):
            evaluate()
            return
        s = order[k]
        top = min(L - degree[i] for i in s) if allowed(s) else 0
        for m in range(top + 1):
            mult[s] = m
            for i in s:
                degree[i] += m
            place(k + 1)
            for i in s:
                degree[i] -= m
        mult[s] = 0

    place(0)
    return state["rows"], state["best"], len(covers)


# --------------------------------------------------------------- driver
def type_t_value(sizes, split, j, d, cache=None) -> Fraction:
    """7^7 W of a type T family by identity (25): w + (v - w) * prod (7 - d_i) / 7."""
    key = (sizes, split, j)
    if cache is None or key not in cache:
        (tri, centre), _ = type_t_lists(sizes, split, j, d)
        wv = (scaled_weight(tri, L), scaled_weight(tri + [centre], L))
        if cache is None:
            w, v = wv
        else:
            cache[key] = wv
    if cache is not None:
        w, v = cache[key]
    p = Fraction(1)
    for di in d:
        p *= Fraction(L - di, L)
    return w + (v - w) * p


def check_types(record) -> str | None:
    cache: dict = {}
    best = None
    count = 0
    for idx, (sizes, split, j, d) in enumerate(type_t_configs()):
        val = type_t_value(sizes, split, j, d, cache)
        if idx % 8191 == 0 and scaled_weight(type_t_lists(sizes, split, j, d)[1], L) != val:
            return f"type T: identity (25) disagrees with a direct count at {sizes} {split} {j} {d}"
        count += 1
        best = val if best is None else min(best, val)
    if count != record["type_t"]["configurations"]:
        return f"type T: {count} configurations, result.json says {record['type_t']['configurations']}"
    if best <= TARGET:  # a tie would be a possible extremal family
        return f"type T: minimum 7^7 W = {best} <= {TARGET}"
    n, best_s, _ = type_s_min()
    if n != record["type_s"]["vectors"]:
        return f"type S: {n} vectors, result.json says {record['type_s']['vectors']}"
    if best_s <= TARGET:  # a tie would be a possible extremal family
        return f"type S: minimum 7^7 W = {best_s} <= {TARGET}"
    return None


def check_one_t(data) -> str | None:
    try:
        cfg = (tuple(data["sizes"]), tuple(data["split"]), data["j"], tuple(data["d"]))
        num, den = data["scaled_weight"]
        claim = Fraction(num, den)
    except (KeyError, TypeError, ValueError, ZeroDivisionError):
        return "control has no readable configuration and value"
    if cfg not in set(type_t_configs()):
        return f"{cfg} is not a type T configuration"
    val = type_t_value(*cfg)
    if val != claim:
        return f"identity (25) gives {val}, control claims {claim}"
    if scaled_weight(type_t_lists(*cfg)[1], L) != claim:
        return "a direct count disagrees with the claimed value"
    return None


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv:
        data = load_json(Path(argv[0]))
        err = check_one_t(data) if data.get("check") == "type_t" else f"unknown check {data.get('check')!r}"
    else:
        err = check_types(load_json(HERE.joinpath("result.json")))
    if err:
        print("FAIL:", err)
        return 1
    print("OK" if argv else f"OK: every type T and type S family has 7^7 W >= {TARGET}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
