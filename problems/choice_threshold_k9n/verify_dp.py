"""Second, independent check of the type C sweep for t_2(7) = 363671: 7^7 W by a block DP.

Run from the repo root:
    uv run python problems/choice_threshold_k9n/verify_dp.py          # everything recorded
    uv run python problems/choice_threshold_k9n/verify_dp.py PATH     # one control file

A control file is JSON {"trip": [[u, v, g], ... seven triples], "j": j,
"scaled_weight": [num, den]}; it passes iff (trip, j) is a type C configuration (in either
orientation of A and D) and 7^7 W of its family equals num/den, by the DP and by a direct
count of minimal hitting sets.

verify.py evaluates 7^7 W for type C by the closed form eq. (18) of arXiv:2612.00371. This
script does not use eq. (18). It shares no code with verify.py or anything else in problems/.

Type C family (as in verify.py's build_type_c): seven pairwise disjoint 7-lists B_1..B_7 and
two 7-lists A, D. In block i, A has u colours and D has v, g of them shared; outside the blocks
A and D share j colours, A has 7 - sum u - j more and D has 7 - sum v - j more. W is the sum over
inclusion-minimal hitting sets (MHS) T of the nine lists of 7^-|T|.

The DP. T is an MHS iff it meets all nine lists and every colour of T is the only colour of T
in some list. Colours of block i fall in four classes: AD (in A, D and B_i; g colours), A-only
(u - g), D-only (v - g) and block-only (7 - u - v + g). Let S = T ∩ B_i (non-empty, since T
meets B_i). If |S| = 1, its colour is private for B_i. If |S| >= 2, no colour of S is private
for B_i, so each must be private for A or D: impossible for a block-only colour; an A-only
colour c needs T ∩ A = {c}, i.e. |T ∩ A| = 1 (c is in T ∩ A); likewise D-only needs |T ∩ D| = 1;
an AD colour needs |T ∩ A| = 1 or |T ∩ D| = 1. Outside colours lie only in A and/or D: an
A-private one needs |T ∩ A| = 1, a D-private one |T ∩ D| = 1, a shared one either. The
condition for each colour depends only on its kind, so three flags (some colour needs
|T∩A| = 1; some needs |T∩D| = 1; some needs one of the two) and the counts |T∩A|, |T∩D| capped
at 2 decide minimality at the end: accept iff cA >= 1, cD >= 1 (T meets A and D), and each set
flag's condition holds. Two colours that both need to be alone in A force cA >= 2 and are
rejected, as they should be. The blocks and the outside are disjoint, so the DP runs over them
in any order; a state whose flag can no longer be met (needA with cA = 2, ...) is dropped.

Weights are kept as integers: a block choice of s colours, chosen in m ways, has weight
m * 7^(7 - s); an outside choice of x colours m * 7^(14 - x); so the total is 7^63 W and
7^7 W = total / 7^56 (an exact Fraction).

The checks:
  1. own enumeration of the type C configurations; the count must be 56720 (result.json);
  2. the DP against a direct MHS enumeration (MMCS-style search over colours, own code) on a
     fixed sample of 10 configurations, and against a direct enumeration over colour classes on
     those 10, 8 more, and the six certified families (two colours with the same lists never
     both lie in an MHS, so an MHS takes at most one colour per class);
  3. the configurations with 7^7 W < 363671, up to swapping A and D, are exactly those in
     certificates.json.gz;
  4. the minimum of 7^7 W over all configurations is 357421 exactly, at (1,1,0)^7, j = 0.
Exit 0 only if everything holds.
"""

from __future__ import annotations

import gzip
import json
import sys
from fractions import Fraction
from math import comb
from pathlib import Path

HERE = Path(__file__).parent
L = 7
BLOCKS = 7
TARGET = 363671
EXPECTED_CONFIGS = 56720
EXPECTED_MIN = Fraction(357421)
SCALE_DEN = L ** 56  # total = 7^63 W, so 7^7 W = total / 7^56

# Fixed sample for the colour-level brute force (each family has 0.4 to 1.3 million MHS):
# (trip, j), spread over the parameter space, with j >= 1 and g >= 1 cases.
SAMPLE_COLOUR = [
    (((1, 1, 0),) * 7, 0),
    (((1, 1, 1),) * 7, 0),
    (((0, 1, 0),) * 2 + ((1, 1, 0),) * 2 + ((1, 0, 0), (1, 1, 1), (2, 2, 2)), 0),
    (((0, 0, 0),) * 6 + ((7, 7, 7),), 0),
    (((3, 0, 0), (2, 1, 1), (1, 0, 0), (1, 0, 0)) + ((0, 2, 0),) * 3, 0),
    (((1, 2, 1),) * 3 + ((1, 0, 0),) * 3 + ((0, 0, 0),), 1),
    (((2, 1, 1), (2, 0, 0), (1, 1, 1), (1, 1, 1)) + ((0, 1, 0),) * 3, 1),
    (((2, 0, 0), (2, 0, 0), (1, 1, 1), (1, 1, 1), (0, 4, 0), (0, 0, 0), (0, 0, 0)), 1),
    (((2, 3, 2), (2, 1, 1), (1, 1, 1)) + ((0, 0, 0),) * 4, 2),
    (((0, 0, 0), (0, 1, 0), (1, 0, 0), (1, 1, 1), (1, 1, 0), (1, 2, 0), (2, 1, 1)), 0),
]
# Further configurations for the class-level count only (up to 40 million MHS each).
SAMPLE_CLASS = [
    (((0, 0, 0),) * 5 + ((2, 3, 1), (3, 3, 2)), 1),
    (((0, 0, 0),) * 6 + ((3, 4, 0),), 3),
    (((0, 0, 0),) * 4 + ((1, 2, 1), (2, 2, 1), (1, 2, 0)), 1),
    (((0, 0, 0),) * 7, 7),
    (((0, 0, 0),) * 7, 0),
    (((0, 0, 0), (0, 0, 0), (1, 1, 0), (1, 1, 1), (1, 1, 0), (1, 1, 0), (0, 1, 0)), 2),
    (((0, 0, 0),) * 3 + ((1, 1, 1), (1, 1, 1), (1, 1, 1), (2, 2, 0)), 0),
    (((5, 3, 3), (0, 2, 0)) + ((0, 0, 0),) * 5, 2),
]


def load_json(path: Path):
    if path.name.endswith(".gz"):
        with gzip.open(path, "rt") as f:
            return json.load(f)
    return json.loads(path.read_text())


# ------------------------------------------------------------------ configurations
def triple_kinds():
    """All (u, v, g) a 7-list can meet A and D in, largest first."""
    out = []
    for u in range(L, -1, -1):
        for v in range(L, -1, -1):
            for g in range(min(u, v), -1, -1):
                if u + v - g <= L:
                    out.append((u, v, g))
    return out


KINDS = triple_kinds()


def is_config(trip, j) -> bool:
    """(trip, j) describes a type C family, in either orientation of A and D."""
    if len(trip) != BLOCKS or not all(len(t) == 3 for t in trip):
        return False
    su = sum(t[0] for t in trip)
    sv = sum(t[1] for t in trip)
    ok_trips = all(0 <= t[2] <= min(t[0], t[1]) and t[0] + t[1] - t[2] <= L for t in trip)
    return ok_trips and su <= L and sv <= L and 0 <= j and j + max(su, sv) <= L


def canon(trip, j):
    """Normal form up to reordering the blocks and swapping A with D."""
    t1 = tuple(sorted(tuple(t) for t in trip))
    t2 = tuple(sorted((t[1], t[0], t[2]) for t in trip))
    return (min(t1, t2), j)


# ------------------------------------------------------------------ the DP
# state = (cA, cD, flags) with counts capped at 2; flags bit 1: needA, 2: needD, 4: needOr
NEED_A, NEED_D, NEED_OR = 1, 2, 4


def dead(ca: int, cd: int, fl: int) -> bool:
    return bool((fl & NEED_A and ca >= 2) or (fl & NEED_D and cd >= 2)
                or (fl & NEED_OR and ca >= 2 and cd >= 2))


def accepting(ca: int, cd: int, fl: int) -> bool:
    return ca >= 1 and cd >= 1 and not dead(ca, cd, fl)


STATES = [(a, d, f) for a in range(3) for d in range(3) for f in range(8) if not dead(a, d, f)]
INDEX = {s: i for i, s in enumerate(STATES)}
START = INDEX[(0, 0, 0)]


def combine(s, e):
    ca, cd = min(s[0] + e[0], 2), min(s[1] + e[1], 2)
    fl = s[2] | e[2]
    return None if dead(ca, cd, fl) else INDEX[(ca, cd, fl)]


COMBINE = [[combine(s, e) for e in STATES] for s in STATES]


def block_effects(u: int, v: int, g: int):
    """List of (effect index, integer weight) for one block: weight sum of m * 7^(7 - s)."""
    n_ad, n_a, n_d, n_n = g, u - g, v - g, L - u - v + g
    acc: dict = {}
    for x_ad in range(n_ad + 1):
        for x_a in range(n_a + 1):
            for x_d in range(n_d + 1):
                for x_n in range(n_n + 1):
                    s = x_ad + x_a + x_d + x_n
                    if s == 0:
                        continue  # T must meet B_i
                    if s == 1:
                        fl = 0
                    else:
                        if x_n:
                            continue  # a block-only colour can be private only for B_i
                        fl = (NEED_A if x_a else 0) | (NEED_D if x_d else 0) | (NEED_OR if x_ad else 0)
                    ca, cd = min(x_ad + x_a, 2), min(x_ad + x_d, 2)
                    if dead(ca, cd, fl):
                        continue
                    m = comb(n_ad, x_ad) * comb(n_a, x_a) * comb(n_d, x_d) * comb(n_n, x_n)
                    k = INDEX[(ca, cd, fl)]
                    acc[k] = acc.get(k, 0) + m * L ** (L - s)
    return sorted(acc.items())


BLOCK_EFFECTS = {k: block_effects(*k) for k in KINDS}


def outside_effects(n_ap: int, n_dp: int, n_c: int):
    """Effects of the colours outside the blocks: A-private, D-private, shared by A and D."""
    acc: dict = {}
    for x_ap in range(n_ap + 1):
        for x_dp in range(n_dp + 1):
            for x_c in range(n_c + 1):
                fl = (NEED_A if x_ap else 0) | (NEED_D if x_dp else 0) | (NEED_OR if x_c else 0)
                ca, cd = min(x_ap + x_c, 2), min(x_dp + x_c, 2)
                if dead(ca, cd, fl):
                    continue
                m = comb(n_ap, x_ap) * comb(n_dp, x_dp) * comb(n_c, x_c)
                k = INDEX[(ca, cd, fl)]
                acc[k] = acc.get(k, 0) + m * L ** (2 * L - x_ap - x_dp - x_c)
    return sorted(acc.items())


_FINISH: dict = {}


def finish_vector(n_ap: int, n_dp: int, n_c: int):
    """For each state, the weight of the outside choices that complete it to an MHS."""
    key = (n_ap, n_dp, n_c)
    if key not in _FINISH:
        eff = outside_effects(n_ap, n_dp, n_c)
        vec = []
        for i in range(len(STATES)):
            tot = 0
            for k, w in eff:
                r = COMBINE[i][k]
                if r is not None and accepting(*STATES[r]):
                    tot += w
            vec.append(tot)
        _FINISH[key] = vec
    return _FINISH[key]


def step(vec, kind):
    out = [0] * len(STATES)
    eff = BLOCK_EFFECTS[kind]
    for i, w in enumerate(vec):
        if w:
            row = COMBINE[i]
            for k, we in eff:
                r = row[k]
                if r is not None:
                    out[r] += w * we
    return out


def finish(vec, su: int, sv: int, j: int) -> Fraction:
    fin = finish_vector(L - su - j, L - sv - j, j)
    return Fraction(sum(a * b for a, b in zip(vec, fin)), SCALE_DEN)


def dp_weight(trip, j) -> Fraction:
    """7^7 W of the type C family (trip, j), by the DP."""
    vec = [0] * len(STATES)
    vec[START] = 1
    for t in trip:
        vec = step(vec, tuple(t))
    return finish(vec, sum(t[0] for t in trip), sum(t[1] for t in trip), j)


def sweep():
    """All configurations (multisets of 7 triples, sum u <= sum v, j) with 7^7 W, sharing DP
    prefixes along the enumeration tree."""
    out = []
    start = [0] * len(STATES)
    start[START] = 1

    def rec(lo: int, chosen: list, su: int, sv: int, vec):
        if len(chosen) == BLOCKS:
            if su <= sv:
                for j in range(L - sv + 1):
                    out.append((tuple(chosen), j, finish(vec, su, sv, j)))
            return
        for idx in range(lo, len(KINDS)):
            u, v, g = KINDS[idx]
            if su + u <= L and sv + v <= L:
                chosen.append(KINDS[idx])
                rec(idx, chosen, su + u, sv + v, step(vec, KINDS[idx]))
                chosen.pop()

    rec(0, [], 0, 0, start)
    return out


# ------------------------------------------------------------------ direct counts
def family(trip, j):
    """Lists A, D, B_1..B_7 as Python sets of colour numbers."""
    nxt = [0]

    def new(k):
        r = list(range(nxt[0], nxt[0] + k))
        nxt[0] += k
        return r

    a, d, blocks = [], [], []
    for u, v, g in trip:
        both, oa, od = new(g), new(u - g), new(v - g)
        a += both + oa
        d += both + od
        blocks.append(both + oa + od + new(L - u - v + g))
    common = new(j)
    a += common + new(L - len(a) - j)
    d += common + new(L - len(d) - j)
    lists = [a, d] + blocks
    assert all(len(set(x)) == L for x in lists)
    return [set(x) for x in lists]


def mhs_sizes(lists):
    """{size: number of MHS} by an MMCS-style search over single colours (bitmasks): branch on
    the unmet list with fewest candidates, drop a branch as soon as a chosen colour has no list
    in which it is the only chosen colour. Candidates already branched on at a node are
    excluded from the earlier siblings' subtrees, so each MHS is produced once; the number of
    distinct MHS is checked against the number produced."""
    universe = sorted(set().union(*lists))
    bit = {c: 1 << i for i, c in enumerate(universe)}
    lm = [sum(bit[c] for c in x) for x in lists]
    mem = {bit[c]: [m for m in lm if m & bit[c]] for c in universe}
    counts: dict = {}
    seen = set()

    def bits(x):
        while x:
            low = x & -x
            yield low
            x ^= low

    def rec(t, cand, size):
        best = None
        for m in lm:
            if not m & t:
                if best is None or bin(m & cand).count("1") < bin(best & cand).count("1"):
                    best = m
        if best is None:
            seen.add(t)
            counts[size] = counts.get(size, 0) + 1
            return
        branch = best & cand
        cand &= ~branch
        for c in bits(branch):
            t2 = t | c
            if all(any(m & t2 == e for m in mem[e]) for e in bits(t2)):
                rec(t2, cand, size + 1)
            cand |= c

    rec(0, (1 << len(universe)) - 1, 0)
    if len(seen) != sum(counts.values()):
        raise AssertionError("an MHS was produced twice")
    return counts


def class_mhs_sizes(lists):
    """{size: number of MHS}, by plain subset search over colour classes (colours lying in the
    same lists). An MHS meets each class at most once: two colours with the same lists cannot
    both be the only T-colour of a list. So MHS = choice of a set Q of classes that is an MHS of
    the class hypergraph, times the product of the class sizes."""
    universe = sorted(set().union(*lists))
    nl = len(lists)
    classes: dict = {}
    for c in universe:
        classes.setdefault(frozenset(i for i in range(nl) if c in lists[i]), []).append(c)
    cl = sorted(classes.items(), key=lambda kv: sorted(kv[0]))
    counts: dict = {}

    def rec(k, chosen):
        if k == len(cl):
            hit = [0] * nl
            for q in chosen:
                for i in cl[q][0]:
                    hit[i] += 1
            if min(hit) == 0:
                return
            for q in chosen:
                if not any(hit[i] == 1 for i in cl[q][0]):
                    return
            mult = 1
            for q in chosen:
                mult *= len(cl[q][1])
            counts[len(chosen)] = counts.get(len(chosen), 0) + mult
            return
        rec(k + 1, chosen)
        # prune: a new class must not make an already chosen class lose all private lists
        chosen.append(k)
        if len(chosen) <= len(lists) and _still_minimal(cl, chosen, nl):
            rec(k + 1, chosen)
        chosen.pop()

    rec(0, [])
    return counts


def _still_minimal(cl, chosen, nl):
    hit = [0] * nl
    for q in chosen:
        for i in cl[q][0]:
            hit[i] += 1
    return all(any(hit[i] == 1 for i in cl[q][0]) for q in chosen)


def weight_from_sizes(counts) -> Fraction:
    return sum((Fraction(n * L ** L, L ** s) for s, n in counts.items()), Fraction(0))


# ------------------------------------------------------------------ checks
def check_control(data) -> str | None:
    if not isinstance(data, dict):
        return "control is not a JSON object"
    trip, j, sw = data.get("trip"), data.get("j"), data.get("scaled_weight")

    def is_int(x):
        return isinstance(x, int) and not isinstance(x, bool)

    if not (isinstance(trip, list) and all(isinstance(t, list) and all(is_int(x) for x in t) for t in trip)):
        return "trip is not a list of integer triples"
    if not is_int(j):
        return "j is not an integer"
    if not (isinstance(sw, list) and len(sw) == 2 and all(is_int(x) for x in sw) and sw[1] > 0):
        return "scaled_weight is not [numerator, positive denominator] of integers"
    trip = [tuple(t) for t in trip]
    if not is_config(trip, j):
        return f"{trip} j={j} is not a type C configuration"
    claimed = Fraction(sw[0], sw[1])
    got = dp_weight(trip, j)
    direct = weight_from_sizes(class_mhs_sizes(family(trip, j)))
    if got != direct:
        return f"DP {got} and direct count {direct} disagree at {trip} j={j}"
    if got != claimed:
        return f"7^7 W is {got} ({got.numerator}/{got.denominator}), control claims {claimed}"
    return None


def check_all() -> str | None:
    record = load_json(HERE.joinpath("result.json"))
    certs = load_json(HERE.joinpath("certificates.json.gz"))["families"]

    rows = sweep()
    if len(rows) != EXPECTED_CONFIGS or len(rows) != record["type_c"]["configurations"]:
        return f"{len(rows)} type C configurations, expected {EXPECTED_CONFIGS}"
    if len({(t, j) for t, j, _ in rows}) != len(rows):
        return "the enumeration repeats a configuration"
    if not all(is_config(t, j) for t, j, _ in rows):
        return "the enumeration produced a non-configuration"
    value = {(t, j): w for t, j, w in rows}
    print(f"  {len(rows)} type C configurations enumerated and evaluated by the DP")

    # the sweep's prefix-shared DP agrees with the plain DP
    for t, j in SAMPLE_COLOUR + SAMPLE_CLASS:
        if not is_config(t, j):
            return f"sample entry {t} j={j} is not a configuration"
        key = (tuple(sorted(t, reverse=True)), j)
        if sum(x[0] for x in t) > sum(x[1] for x in t):
            key = (tuple(sorted(((x[1], x[0], x[2]) for x in t), reverse=True)), j)
        if key not in value:
            return f"sample entry {t} j={j} missing from the enumeration"
        if value[key] != dp_weight(t, j):
            return f"sweep and plain DP disagree at {t} j={j}"

    # DP against direct counts
    for t, j in SAMPLE_COLOUR:
        lists = family(t, j)
        d1 = weight_from_sizes(mhs_sizes(lists))
        d2 = weight_from_sizes(class_mhs_sizes(lists))
        w = dp_weight(t, j)
        if not d1 == d2 == w:
            return f"DP {w}, colour-level count {d1}, class-level count {d2} disagree at {t} j={j}"
    print(f"  DP = colour-level MHS count = class-level MHS count on {len(SAMPLE_COLOUR)} sample configurations")
    for t, j in SAMPLE_CLASS:
        d2 = weight_from_sizes(class_mhs_sizes(family(t, j)))
        if d2 != dp_weight(t, j):
            return f"DP {dp_weight(t, j)} and class-level count {d2} disagree at {t} j={j}"
    print(f"  DP = class-level MHS count on {len(SAMPLE_CLASS)} further configurations")
    for c in certs:
        t, j = [tuple(x) for x in c["trip"]], c["j"]
        lists = [set(x) for x in c["lists"]]
        # the stored family is the type C family (t, j): A, D, then 7 disjoint blocks
        blocks = lists[2:]
        if any(blocks[p] & blocks[q] for p in range(BLOCKS) for q in range(p)):
            return f"certified family {t} j={j} has overlapping blocks"
        got = canon([(len(lists[0] & b), len(lists[1] & b), len(lists[0] & lists[1] & b)) for b in blocks],
                    len((lists[0] & lists[1]) - set().union(*blocks)))
        if got != canon(t, j) or not is_config(t, j):
            return f"certified family does not have configuration {t} j={j}"
        d = weight_from_sizes(class_mhs_sizes(lists))
        if d != dp_weight(t, j):
            return f"DP {dp_weight(t, j)} and direct count {d} disagree at certified {t} j={j}"
    print(f"  DP = class-level MHS count on the {len(certs)} certified families")

    survivors_raw = [(t, j) for t, j, w in rows if w < TARGET]
    survivors = {canon(t, j) for t, j in survivors_raw}
    certified = {canon([tuple(x) for x in c["trip"]], c["j"]) for c in certs}
    if survivors != certified:
        return f"survivors {sorted(survivors)} differ from certified {sorted(certified)}"
    print(f"  {len(survivors_raw)} configurations ({len(survivors)} up to swapping A and D) have "
          f"7^7 W < {TARGET}; the same set is certified")
    for t, j in sorted(survivors):
        w = value.get((tuple(sorted(t, reverse=True)), j))
        if w is None:
            w = dp_weight(t, j)
        print(f"    {t} j={j}: 7^7 W = {w.numerator}/{w.denominator} ~ {w.numerator // w.denominator}")

    tie = sorted(canon(t, j) for t, j, w in rows if w == TARGET)
    if tie:
        return f"configurations with 7^7 W exactly {TARGET} (cov could tie there): {tie}"
    nxt = min(w for _, _, w in rows if w >= TARGET)
    print(f"  no configuration has 7^7 W = {TARGET} exactly; the next value up is "
          f"{nxt.numerator}/{nxt.denominator}, so every other type C family has cov > {TARGET}")

    best = min(w for _, _, w in rows)
    argmin = sorted(canon(t, j) for t, j, w in rows if w == best)
    if best != EXPECTED_MIN or argmin != [canon([(1, 1, 0)] * 7, 0)]:
        return f"minimum 7^7 W is {best} at {argmin}, expected {EXPECTED_MIN} at (1,1,0)^7 j=0 only"
    print(f"  minimum 7^7 W = {best} exactly, attained only at (1,1,0)^7, j = 0")
    return None


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv:
        try:
            err = check_control(load_json(Path(argv[0])))
        except (OSError, ValueError) as exc:
            err = f"cannot read {argv[0]}: {exc}"
    else:
        err = check_all()
    if err:
        print("FAIL:", err)
        return 1
    print("OK" if argv else f"OK: the block DP reproduces the type C sweep; survivors of 7^7 W < {TARGET} "
          "are exactly the certified families")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
