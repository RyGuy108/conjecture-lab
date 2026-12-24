"""Independently re-check t_2(7) = 363671: K_{9,n} is 7-choosable exactly when n < 363671
(upper bound and the type C part of the lower bound; verify_types.py does types T and S).

Run from the repo root:
    uv run python problems/choice_threshold_k9n/verify.py          # everything recorded
    uv run python problems/choice_threshold_k9n/verify.py PATH     # one control file (.json or .json.gz)

A control file has "check": "upper" (same fields as assignment.json.gz, checks the assignment
only) or "check": "certificate" (one entry of certificates.json.gz, checks that certificate only).

Upper bound (assignment.json.gz). The small side has 9 lists and the large side 363671 lists,
all 7-sets. The script lists every inclusion-minimal hitting set (MHS) of the small side and
checks that each contains some large-side list. Any colouring of the small side from its lists
uses a set of colours meeting every small-side list, so it contains an MHS and hence a whole
large-side list; that large-side vertex, adjacent to all 9 small-side vertices, has no colour
left. So K_{9,363671} is not 7-choosable. (The MHS listing is complete: from the empty set,
repeatedly add a colour of the first list not yet met; for an MHS T, always picking the colour
in T reaches T.)

Lower bound. It uses, as published and cited, arXiv:2612.00371 (Allagan, Bobga, Pereyra,
Ngwane, Gao): Lemma 2.1 (t_2(7) = min cov over admissible 9-list families, cov = least number
of 7-sets with one inside every MHS), Theorem 2.2 (cov >= 7^7 W, W = sum over MHS T of 7^-|T|),
Theorems 7.3 and 7.6 (an extremal family has one non-trivial component, of type C, T or S, and
in type S cov = 7^7 W of the component). This script, with its own code:
  * type C: enumerates the configurations of two lists A, D over seven pairwise disjoint lists,
    evaluates 7^7 W by the paper's eq. (18) written from scratch, checks the formula against a
    direct MHS count on a fixed sample of 5 configurations and on every certified family, and
    checks that exactly the configurations with 7^7 W < 363671 are the ones in certificates.json.gz;
  * checks each certificate: the stored family has the stated configuration and every MHS has
    at least 7 colours; each MHS of size > 7 gets the weight that the certificate lists for its
    signature (how many of its colours lie in each class of colours with the same set of lists),
    zero if unlisted; the load of every 7-set (sum of the weights of the MHS containing it) is
    computed directly and must be at most the capacity; then h_7 + ceil(total / capacity) >=
    363671, since a completion holds the h_7 MHS of size 7 and, as no MHS contains another,
    at least total / capacity further 7-sets.
The type T and type S sweeps are in verify_types.py, split off to keep each script well inside
the lab's per-script time limit; the lower bound needs both scripts to pass.
Exit 0 only if everything holds.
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
SPOT = (8000, 23000, 33000, 48000, 53000)  # fixed sample of configurations for the eq. (18) check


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


# --------------------------------------------------------------- upper bound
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


# --------------------------------------------------------------- type C
def type_c_configs():
    trip_kinds = sorted((u, v, g) for u in range(L + 1) for v in range(L + 1) for g in range(L + 1)
                        if g <= min(u, v) and u + v - g <= L)
    out = []

    def pick(k, chosen, su, sv):
        if len(chosen) == L:
            if su <= sv:
                for j in range(L - sv + 1):
                    out.append((tuple(chosen), j))
            return
        for i in range(k, len(trip_kinds)):
            u, v, g = trip_kinds[i]
            if su + u <= L and sv + v <= L:
                pick(i, chosen + [trip_kinds[i]], su + u, sv + v)

    pick(0, [], 0, 0)
    return out


def type_c_weight(trip, j) -> Fraction:
    """7^7 W, eq. (18): W = 1 - a P_A - b P_D + c0 P_0 + E with normalised data."""
    s = Fraction(1, L)
    a = sum(u for u, _, _ in trip) * s
    b = sum(v for _, v, _ in trip) * s
    mu = j * s
    pa = pd = p0 = Fraction(1)
    rho = []
    for u, v, g in trip:
        pa *= 1 - u * s
        pd *= 1 - v * s
        r = 1 - (u + v - g) * s
        rho.append(r)
        p0 *= r
    e = Fraction(0)
    for i, (u, v, g) in enumerate(trip):
        term = (u - g) * s * (v - g) * s
        for h in range(len(trip)):
            if h != i:
                term *= rho[h]
        e += term
    c0 = a + b - 1 + mu + (1 - a - mu) * (1 - b - mu)
    return (1 - a * pa - b * pd + c0 * p0 + e) * L ** L


def build_type_c(trip, j):
    """A, D, then the seven lists; colours numbered in order of creation."""
    counter = itertools.count(100)
    a, d, blocks = [], [], []
    for u, v, g in trip:
        both = [next(counter) for _ in range(g)]
        only_a = [next(counter) for _ in range(u - g)]
        only_d = [next(counter) for _ in range(v - g)]
        a += both + only_a
        d += both + only_d
        blk = both + only_a + only_d
        blk += [next(counter) for _ in range(L - len(blk))]
        blocks.append(blk)
    common = [next(counter) for _ in range(j)]
    a += common + [next(counter) for _ in range(L - len(a) - j)]
    d += common + [next(counter) for _ in range(L - len(d) - j)]
    return [a, d] + blocks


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


# --------------------------------------------------------------- certificates
def check_certificate(cert, weights_out=None) -> str | None:
    lists = cert.get("lists")
    if not isinstance(lists, list) or len(lists) != SMALL or any(
            not isinstance(x, list) or len(x) != L or len(set(x)) != L for x in lists):
        return "certificate family is not 9 lists of 7 distinct colours"
    try:
        stated = canon_c([tuple(x) for x in cert["trip"]], cert["j"])
    except (KeyError, TypeError, ValueError):
        return "certificate has no readable configuration"
    if config_of_family(lists) != stated:
        return f"certificate family does not have configuration {cert.get('trip')} j={cert.get('j')}"
    universe, hs = min_hitting_sets(lists)
    if min(popcount(t) for t in hs) < L:
        return "certificate family has a minimal hitting set with fewer than 7 colours"
    h7 = sum(1 for t in hs if popcount(t) == L)
    if h7 != cert.get("h7"):
        return f"h7 is {h7}, certificate says {cert.get('h7')}"
    # colour classes: colours lying in the same set of lists
    patterns = [tuple(p) for p in cert.get("patterns", [])]
    where = {}
    for i, c in enumerate(universe):
        p = tuple(k for k, x in enumerate(lists) if c in x)
        if p not in patterns:
            return f"colour {c} lies in lists {p}, a class the certificate does not list"
        where[1 << i] = patterns.index(p)
    weights = {}
    for row in cert.get("weights", []):
        sig, w = row
        if not isinstance(w, int) or isinstance(w, bool) or w <= 0 or len(sig) != len(patterns):
            return f"weight row {row} is not a signature with a positive integer weight"
        if sum(sig) <= L:
            return f"weight row {row} has a signature of size <= 7"
        weights[tuple(sig)] = w
    cap = cert.get("capacity")
    if not isinstance(cap, int) or isinstance(cap, bool) or cap <= 0:
        return "capacity is not a positive integer"
    load: dict = {}
    total = 0
    for t in hs:
        k = popcount(t)
        if k == L:
            continue
        sig = [0] * len(patterns)
        rest = t
        while rest:
            low = rest & -rest
            rest -= low
            sig[where[low]] += 1
        w = weights.get(tuple(sig), 0)
        if w:
            total += w
            for s in subsets_of_size(t, L):
                load[s] = load.get(s, 0) + w
    worst = max(load.values(), default=0)
    if worst > cap:
        return f"a 7-set has load {worst} > capacity {cap}"
    bound = h7 + -(-total // cap)
    if bound < TARGET:
        return f"certified bound {bound} < {TARGET}"
    if cert.get("bound") != bound:
        # the extremal-family step reads this field, so it must be the bound just computed
        return f"certificate records bound {cert.get('bound')}, its weights and capacity give {bound}"
    if weights_out is not None:
        weights_out.append(scaled_weight(lists, L, hs))
    return None


# --------------------------------------------------------------- type T
# --------------------------------------------------------------- driver
def check_lower(certs, record) -> str | None:
    # type C sweep
    cfgs = type_c_configs()
    if len(cfgs) != record["type_c"]["configurations"]:
        return f"type C: {len(cfgs)} configurations, result.json says {record['type_c']['configurations']}"
    survivors = {canon_c(t, j) for t, j in cfgs if type_c_weight(t, j) <= TARGET}
    certified = {canon_c([tuple(x) for x in c["trip"]], c["j"]) for c in certs}
    if survivors != certified:
        return f"type C: survivors of the weight bound {sorted(survivors)} differ from the certified {sorted(certified)}"
    for t, j in (cfgs[i] for i in SPOT):
        if scaled_weight(build_type_c(t, j), L) != type_c_weight(t, j):
            return f"type C: eq. (18) disagrees with a direct count at {t} j={j}"
    for c in certs:
        direct: list = []
        err = check_certificate(c, direct)
        if err:
            return err
        if direct[0] != type_c_weight([tuple(x) for x in c["trip"]], c["j"]):
            return f"type C: eq. (18) disagrees with a direct count at the certified {c['trip']}"
    return None


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv:
        data = load_json(Path(argv[0]))
        kind = data.get("check")
        err = check_upper(data) if kind == "upper" else check_certificate(data) if kind == "certificate" \
            else f"unknown check {kind!r}"
    else:
        record = load_json(HERE.joinpath("result.json"))
        assignment = load_json(HERE.joinpath("assignment.json.gz"))
        certs = load_json(HERE.joinpath("certificates.json.gz"))["families"]
        err = None
        if assignment.get("small_side") != record.get("small_side") or assignment.get("n") != TARGET:
            err = "assignment.json.gz does not match result.json"
        err = err or check_upper(assignment) or check_lower(certs, record)
    if err:
        print("FAIL:", err)
        return 1
    print("OK" if argv else f"OK: K_(9,{TARGET}) is not 7-choosable, and every type C family needs >= {TARGET} large-side lists")
    checked = data if argv else assignment  # the lists check_upper has just passed
    if checked.get("check") == "upper":
        size = len(checked["small_side"][0])
        print(f"CLAIM: t_{len(checked['small_side']) - size}({size}) <= {len(checked['large_side'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
