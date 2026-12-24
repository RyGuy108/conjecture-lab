"""Independently re-check t_2(6) = 21038: K_{8,n} is 6-choosable exactly when n < 21038.

Run from the repo root:
    uv run python problems/choice_threshold_k8n/verify.py          # everything recorded
    uv run python problems/choice_threshold_k8n/verify.py PATH     # one control file

A control file has "check": "upper" (same fields as result.json, checks the assignment only)
or "check": "certificate" (one entry of certificates.json.gz, checks that certificate only).

Upper bound (from the data alone, no covering theory): result.json gives 8 small-side lists
and 21038 large-side lists, all 6-sets. For each of the 6^8 colourings f of the small side
from its lists, some large-side list lies inside the colours f uses; that large-side vertex,
adjacent to all 8 small-side vertices, then has no colour left. So K_{8,21038} is not
6-choosable.

Lower bound. It uses, as published and cited, arXiv:2612.00371 (Allagan, Bobga, Pereyra,
Ngwane, Gao): Lemma 2.1 (t_2(6) = min cov over admissible 8-list families), Theorem 2.2
(cov >= 6^6 W), Theorems 7.3 and 7.6 (an extremal family has one non-trivial component, of
type C, T or S, and in type S cov = 6^6 W of the component). This script, with its own code:
  * type C: enumerates the configurations of two lists A, D over six pairwise disjoint lists,
    evaluates 6^6 W by the paper's eq. (18) written from scratch, checks the formula against a
    direct minimal-hitting-set count on a fixed sample, and checks that exactly the six
    configurations with 6^6 W < 21038 are the ones in certificates.json.gz;
  * checks each certificate: the stored family has the stated configuration, its minimal
    hitting sets are recomputed, the weights sit on minimal hitting sets of size > 6, no
    6-set carries more than the stated capacity, and h_6 + ceil(total / capacity) >= 21038
    (every completion holds the h_6 forced sets plus at least total/capacity others);
  * type T: enumerates the configurations, computes the triangle weights w and v by direct
    minimal-hitting-set counts, applies identity (25), checks (25) against direct counts on a
    sample, and checks min 6^6 W >= 21038;
  * type S: enumerates the 5-list support vectors with supports of size <= 3 and no two
    positive supports covering all 5 lists, and checks min 6^6 W >= 21038.
Extremal families: the certificates leave exactly three type C configurations with certified
bound 21038 (all others are above it, as are types T and S). result.json and extremal.json.gz
give a 21038-list assignment with no proper colouring for each of the three, checked as for
the upper bound, so these are exactly the families attaining t_2(6), up to isomorphism.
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
L, SMALL, TARGET = 6, 8, 21038


def fail(msg: str) -> str:
    return msg


# --------------------------------------------------------------- minimal hitting sets
def min_hitting_sets(lists):
    """All inclusion-minimal hitting sets, by recursion over the first unmet list."""
    universe = sorted({c for x in lists for c in x})
    bit = {c: 1 << i for i, c in enumerate(universe)}
    ms = [sum(bit[c] for c in x) for x in lists]
    found = set()

    def go(t):
        for m in ms:
            if not m & t:
                rest = m
                while rest:
                    low = rest & -rest
                    rest -= low
                    go(t | low)
                return
        # t meets every list; keep it if each colour is alone in some list
        for c in universe:
            b = bit[c]
            if t & b and not any(m & t == b for m in ms):
                return
        found.add(t)

    go(0)
    return [frozenset(c for c in universe if t & bit[c]) for t in found]


def scaled_weight(lists, power):
    """6^power * sum over minimal hitting sets T of 6^-|T|, as a Fraction."""
    if any(not x for x in lists):
        return Fraction(0)
    return sum((Fraction(L ** power, L ** len(t)) for t in min_hitting_sets(lists)), Fraction(0))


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
    colours = sorted({c for x in small for c in x})
    bit = {c: 1 << i for i, c in enumerate(colours)}
    largeset = set()
    for x in large:
        if all(c in bit for c in x):
            largeset.add(sum(bit[c] for c in x))
    images = {0}
    for x in small:
        images = {m | bit[c] for m in images for c in x}
    for m in images:
        bits = [b for b in (bit[c] for c in colours) if m & b]
        if len(bits) < L or not any(m - sum(drop) in largeset for drop in itertools.combinations(bits, len(bits) - L)):
            return f"a colouring of the small side uses colours {sorted(c for c in colours if m & bit[c])} and contains no large-side list"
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
    """6^6 W, eq. (18): W = 1 - a P_A - b P_D + c0 P_0 + E with normalised data."""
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
    """A, D, then the six lists; colours numbered in order of creation."""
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
    """Read (trip, j) back from a family whose lists 2..7 are pairwise disjoint."""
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
def check_certificate(cert) -> str | None:
    lists = cert.get("lists")
    if not isinstance(lists, list) or len(lists) != SMALL or any(len(set(x)) != L or len(x) != L for x in lists):
        return "certificate family is not 8 lists of 6 distinct colours"
    cfg = config_of_family(lists)
    if cfg is None or cfg != canon_c([tuple(x) for x in cert["trip"]], cert["j"]):
        return f"certificate family does not have configuration {cert.get('trip')} j={cert.get('j')}"
    hs = min_hitting_sets(lists)
    if min(len(t) for t in hs) < L:
        return "certificate family has a minimal hitting set with fewer than 6 colours"
    h6 = sum(1 for t in hs if len(t) == L)
    if h6 != cert["h6"]:
        return f"h6 is {h6}, certificate says {cert['h6']}"
    big = {t for t in hs if len(t) > L}
    load: dict = {}
    total = 0
    for row in cert["weights"]:
        t, w = frozenset(row[:-1]), row[-1]
        if not isinstance(w, int) or w <= 0 or t not in big:
            return f"weight {row} is not a positive integer on a minimal hitting set of size > 6"
        total += w
        for sub in itertools.combinations(sorted(t), L):
            load[sub] = load.get(sub, 0) + w
    cap = cert["capacity"]
    worst = max(load.values())
    if worst > cap:
        return f"a 6-set has load {worst} > capacity {cap}"
    bound = h6 + -(-total // cap)
    if bound < TARGET:
        return f"certified bound {bound} < {TARGET}"
    if cert.get("bound") != bound:
        # the extremal-family step reads this field, so it must be the bound just computed
        return f"certificate records bound {cert.get('bound')}, its weights and capacity give {bound}"
    return None


# --------------------------------------------------------------- type T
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
                for d in itertools.combinations_with_replacement(range(rest + 1), 4):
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
    rows = []
    mult = {}
    degree = [0] * 5

    def allowed(s):
        if len(s) == 3:
            return all(not (mult.get(t, 0) and len(set(t) & set(s)) == 1) for t in triples)
        comp = tuple(sorted(set(range(5)) - set(s)))
        return not mult.get(comp, 0)

    order = triples + pairs

    def place(k):
        if k == len(order):
            rows.append([L - degree[i] for i in range(5)] + [mult.get(p, 0) for p in pairs]
                        + [mult.get(t, 0) for t in triples])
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
    # Exact integer evaluation. A cover contributes only when every support in it has a
    # positive multiplicity, so group the vectors by which supports are positive and
    # evaluate only the covers inside that set.
    scale = [L ** (L - len(combo)) for combo in covers]
    masks = [sum(1 << i for i in combo) for combo in covers]
    by_mask: dict[int, list[int]] = {}
    best = None
    for row in rows:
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
        best = val if best is None else min(best, val)
    return len(rows), best, len(covers)


# --------------------------------------------------------------- extremal families
def check_extremal(certs, record) -> str | None:
    """Every family attaining 21038 is type C with certified bound exactly 21038 (types T and
    S stay above 21038, other type C configurations are certified above it). Check that each
    such configuration has a recorded 21038-list assignment with no proper colouring."""
    tied = {canon_c([tuple(x) for x in c["trip"]], c["j"]) for c in certs if c["bound"] == TARGET}
    with gzip.open(HERE.joinpath("extremal.json.gz"), "rt") as f:
        fams = json.load(f)["families"]
    small = record["small_side"]
    seen = [config_of_family(small[6:] + small[:6])]  # result.json lists the two centres last
    for fam in fams:
        err = check_upper({"small_side": fam["small_side"], "large_side": fam["large_side"],
                           "n": len(fam["large_side"])})
        if err:
            return f"extremal family {fam['trip']}: {err}"
        if len(fam["large_side"]) != TARGET:
            return f"extremal family {fam['trip']} has {len(fam['large_side'])} large-side lists"
        seen.append(config_of_family(fam["small_side"]))
    if len(set(seen)) != len(seen) or set(seen) != tied:
        return f"extremal configurations {sorted(map(str, seen))} differ from the tied ones {sorted(map(str, tied))}"
    return None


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
    sample = cfgs[::997] + [(tuple(tuple(x) for x in c["trip"]), c["j"]) for c in certs]
    for t, j in sample:
        if scaled_weight(build_type_c(t, j), L) != type_c_weight(t, j):
            return f"type C: eq. (18) disagrees with a direct count at {t} j={j}"
    for c in certs:
        err = check_certificate(c)
        if err:
            return err
    # type T sweep
    cache: dict = {}
    best = None
    count = 0
    for idx, (sizes, split, j, d) in enumerate(type_t_configs()):
        key = (sizes, split, j)
        (tri, centre), lists = type_t_lists(sizes, split, j, d)
        if key not in cache:
            cache[key] = (scaled_weight(tri, L), scaled_weight(tri + [centre], L))
        w, v = cache[key]
        p = Fraction(1)
        for di in d:
            p *= Fraction(L - di, L)
        val = w + (v - w) * p
        if idx % 487 == 0 and scaled_weight(lists, L) != val:
            return f"type T: identity (25) disagrees with a direct count at {sizes} {split} {j} {d}"
        count += 1
        best = val if best is None else min(best, val)
    if count != record["type_t"]["configurations"]:
        return f"type T: {count} configurations, result.json says {record['type_t']['configurations']}"
    if best <= TARGET:  # a tie would be a possible extremal family
        return f"type T: minimum 6^6 W = {best} <= {TARGET}"
    # type S sweep
    n, best_s, _ = type_s_min()
    if n != record["type_s"]["vectors"]:
        return f"type S: {n} vectors, result.json says {record['type_s']['vectors']}"
    if best_s <= TARGET:  # a tie would be a possible extremal family
        return f"type S: minimum 6^6 W = {best_s} <= {TARGET}"
    return None


def main(argv: list[str]) -> int:
    data = json.loads(Path(argv[0]).read_text()) if argv else None
    full = data is None or ("check" not in data and "type_c" in data)  # result.json or a copy of it
    if not full:
        kind = data.get("check")
        err = check_upper(data) if kind == "upper" else check_certificate(data) if kind == "certificate" \
            else f"unknown check {kind!r}"
    else:
        record = json.loads(HERE.joinpath("result.json").read_text()) if data is None else data
        with gzip.open(HERE.joinpath("certificates.json.gz"), "rt") as f:
            certs = json.load(f)["families"]
        err = check_upper(record) or check_lower(certs, record) or check_extremal(certs, record)
    if err:
        print("FAIL:", err)
        return 1
    print("OK" if not full else f"OK: t_2(6) = {TARGET}; K_(8,{TARGET}) is not 6-choosable and every K_(8,n) with n < {TARGET} is; "
          "exactly three families attain it")
    if full:
        small = record["small_side"]
        size, n = len(small[0]), len(record["large_side"])
        name = f"t_{len(small) - size}({size})"
        for relation in ("<=", ">=", "="):
            print(f"CLAIM: {name} {relation} {n}")
        with gzip.open(HERE.joinpath("extremal.json.gz"), "rt") as f:
            families = 1 + len(json.load(f)["families"])  # F_0 and the two that check_extremal passed
        print(f"CLAIM: up to isomorphism, exactly {families} families of {len(small)} {size}-lists have covering number {name} = {n}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
