"""Reviewer's own check of problems/p_compatible_finite_basis/PROOF.md (account D).

Run from the repo root:
    uv run python docs/review-d/p_compatible_finite_basis_fable_own.py

Nothing is imported from the problem folder. Everything is computed from the definitions.

1. Section 3: Lemma 1 for products of up to three code words; Lemma 3 for n <= 6 (the class of
   p t^n s under the five rules, by search); Lemma 4 for n <= 4 (every way to write
   p t^n s = alpha w beta and q t^n s = alpha w' beta).
2. Section 4: the algebra A with 330 elements; the identities Sigma on random values and on all
   values of a set with one element of every kind; Lemma 6 for one variable (the 328 normal
   forms are different maps on A); the identities J for one and two variables, which hold
   exactly for the solutions; Lemma 7: phi is monotone and avoids 1100 (M <= 4), and no
   factorisation exists for N = 1, M = 3 and N = 2, M = 5 (search on the empty set, the single
   coordinates and the pairs {a_i, b_j}, which is enough to exclude one).
3. Lemma 8 for terms of depth at most 2 in a type with two unary symbols and a constant.
4. Wrong variants, which must be noticed.
"""

from __future__ import annotations

import random
import sys
from itertools import product

failures = 0
checks = 0


def report(name: str, good: bool) -> None:
    global failures, checks
    checks += 1
    if not good:
        failures += 1
    print(("ok   " if good else "FAIL ") + name)


# ---------------------------------------------------------------- section 3
def code(i: int) -> str:
    return "ff" + "g" * i + "f" + "g" * (9 - i)


p, q, a, b, t, s, c = (code(i) for i in range(1, 8))
CODE = [p, q, a, b, t, s, c]
RULES = [(p, "g" + c + a), (q, "g" + c + b), (a + t, t + a), (b + t, t + b), (a + s, b + s)]


def word_class(word: str, rules=RULES, limit: int = 5000) -> set:
    both = rules + [(v, u) for u, v in rules]
    found, waiting = {word}, [word]
    while waiting:
        w = waiting.pop()
        for old, new in both:
            at = w.find(old)
            while at >= 0:
                other = w[:at] + new + w[at + len(old) :]
                if other not in found:
                    found.add(other)
                    waiting.append(other)
                    if len(found) > limit:
                        raise RuntimeError("class too large")
                at = w.find(old, at + 1)
    return found


good = all(len(w) == 12 for w in CODE) and len(set(CODE)) == 7
for count in (1, 2, 3):
    for factors in product(range(7), repeat=count):
        for lead in ("", "g"):
            for tail in ("",) + tuple(CODE[k][:cut] for k in (0, 6) for cut in (1, 2, 5, 11)):
                word = lead + "".join(CODE[k] for k in factors) + tail
                starts = {len(lead) + 12 * k for k in range(count)}
                for w in CODE:
                    at = word.find(w)
                    while at >= 0:
                        good = good and at in starts and word[at : at + 12] == CODE[factors[(at - len(lead)) // 12]]
                        at = word.find(w, at + 1)
report("Lemma 1: in products of up to three code words, with or without g in front and a proper beginning behind, code words occur only as factors", good)

good = True
for n in range(0, 7):
    listed = {p + t * n + s, q + t * n + s} | {"g" + c + t * i + y + t * (n - i) + s for i in range(n + 1) for y in (a, b)}
    good = good and word_class(p + t * n + s) == listed and len(listed) == 2 * n + 4
report("Lemma 3 for n = 0, ..., 6: the class of p t^n s is the printed list of 2n + 4 words", good)

good = True
cases = 0
for n in range(0, 5):
    left, right = p + t * n + s, q + t * n + s
    for i in range(len(left) + 1):
        for j in range(len(left) - i + 1):  # alpha = first i letters, beta = last j letters
            if i + j == 0 or left[:i] != right[:i] or left[len(left) - j :] != right[len(right) - j :]:
                continue
            cases += 1
            if right[i : len(right) - j] in word_class(left[i : len(left) - j]):
                good = False
report(f"Lemma 4 for n = 0, ..., 4: w and w' are never equivalent ({cases} pairs alpha, beta)", good and cases > 50)

without_last = RULES[:4]
report("wrong variant noticed: without the rule a s <-> b s the words p t s and q t s are not equivalent", q + t + s not in word_class(p + t + s, without_last))
report("wrong variant noticed: Lemma 4 fails for rules whose sides overlap (p t s with p t <-> q t added)", q in word_class(p, RULES + [(p + t, q + t)]) or (q + t) in word_class(p + t, RULES + [(p + t, q + t)]))

# ---------------------------------------------------------------- section 4
L = (0, 1, 2)  # the chain 0 < m < 1, written 0 < 1 < 2
M_, ONE = 1, 2
ELEMENTS = [("L", x) for x in L] + [("L'", x) for x in L] + [("five", v) for v in product(L, repeat=5)] + [("symbol", v) for v in product(L, repeat=4)]


def pi(u):
    return u[1] if u[0] in ("L", "L'") else u[1][0]


def join(u, v):
    return ("L", max(pi(u), pi(v)))


def meet(u, v):
    return ("L", min(pi(u), pi(v)))


def g_op(*us):
    return ("five", tuple(pi(u) for u in us))


def f_op(*us):
    x, y, z, w, e = (pi(u) for u in us)
    if e == 0:
        return ("five", (x, y, z, w, min(x, y)))
    if e == ONE:
        return ("five", (x, y, z, w, min(x, y, max(z, w))))
    return ("symbol", (x, y, z, w))


ZERO, UNIT = ("L", 0), ("L", ONE)


def bar(u):
    return join(u, u)


report("A has 330 elements", len(ELEMENTS) == 330 and len(set(ELEMENTS)) == 330)


def sigma_holds(x, y, z, w, v) -> bool:
    ok = join(x, y) == join(y, x) and meet(x, y) == meet(y, x)
    ok = ok and join(x, join(y, z)) == join(join(x, y), z) and meet(x, meet(y, z)) == meet(meet(x, y), z)
    ok = ok and meet(x, join(y, z)) == join(meet(x, y), meet(x, z)) and join(x, meet(y, z)) == meet(join(x, y), join(x, z))
    ok = ok and join(x, meet(x, y)) == bar(x) and meet(x, join(x, y)) == bar(x) and join(x, ZERO) == bar(x) and meet(x, UNIT) == bar(x)
    ok = ok and join(bar(x), y) == join(x, y) and meet(bar(x), y) == meet(x, y) and bar(ZERO) == ZERO and bar(UNIT) == UNIT
    args = (x, y, z, w, v)
    for i in range(5):
        changed = args[:i] + (bar(args[i]),) + args[i + 1 :]
        ok = ok and f_op(*changed) == f_op(*args) and g_op(*changed) == g_op(*args)
    ok = ok and bar(f_op(*args)) == bar(x) and bar(g_op(*args)) == bar(x)
    ok = ok and f_op(x, y, z, w, ZERO) == g_op(x, y, z, w, meet(x, y)) and f_op(x, y, z, w, UNIT) == g_op(x, y, z, w, meet(meet(x, y), join(z, w)))
    return ok


rng = random.Random(20261228)
kinds = [("L", 0), ("L", 1), ("L", 2), ("L'", 0), ("L'", 1), ("L'", 2), ("five", (1, 0, 2, 1, 0)), ("five", (2, 2, 0, 1, 1)), ("five", (0, 1, 1, 2, 2)), ("symbol", (0, 2, 1, 1)), ("symbol", (1, 1, 0, 2)), ("symbol", (2, 0, 2, 0))]
good = all(sigma_holds(*values) for values in product(kinds, repeat=5))
good = good and all(sigma_holds(*(rng.choice(ELEMENTS) for _ in range(5))) for _ in range(60000))
report("Sigma holds in A: all 12^5 values from a set with every kind and every first entry, and 60000 random values", good)
report("wrong variant noticed: f(x, y, z, w, 0) = f(x, y, z, w, 1) is not an identity of A", f_op(UNIT, UNIT, ZERO, ZERO, ZERO) != f_op(UNIT, UNIT, ZERO, ZERO, UNIT))
report("no operation has a value in L', so T = x fails for x in L'", all(op(*(rng.choice(ELEMENTS) for _ in range(k)))[0] != "L'" for op, k in ((join, 2), (meet, 2), (f_op, 5), (g_op, 5)) for _ in range(3000)))

# Lemma 6 for one variable: D(1) = {0, x, 1}; an element of D(1) is given by its value at x in L.
D1 = {"0": lambda v: 0, "x": lambda v: v, "1": lambda v: ONE}
tables = {}
tables[("variable",)] = tuple(ELEMENTS)
for name, fn in D1.items():
    tables[("lattice", name)] = tuple(("L", fn(pi(u))) for u in ELEMENTS)
for names in product(D1, repeat=5):
    tables[("g",) + names] = tuple(g_op(*(("L", D1[k](pi(u))) for k in names)) for u in ELEMENTS)
for names in product(D1, repeat=4):
    tables[("f",) + names + ("x",)] = tuple(f_op(*(("L", D1[k](pi(u))) for k in names + ("x",))) for u in ELEMENTS)
report(f"Lemma 6 for one variable: the {len(tables)} normal forms are {len(set(tables.values()))} different maps on A", len(tables) == 1 + 3 + 243 + 81 == len(set(tables.values())))

# The identities J for n = 1, 2: elements of D(n) are monotone maps {0,1}^n -> {0,1}.
def monotone_maps(n):
    points = list(product((0, 1), repeat=n))
    for values in product((0, 1), repeat=len(points)):
        fn = dict(zip(points, values))
        if all(fn[u] <= fn[v] for u in points for v in points if all(x <= y for x, y in zip(u, v))):
            yield fn


def evaluate(fn, n, values):
    """The value in L of the element fn of D(n) at values in L: its lattice polynomial, written as a join of meets."""
    best = 0
    for point, bit in fn.items():
        if bit:
            best = max(best, min([values[i] for i in range(n) if point[i]] + [ONE]))
    return best


good = True
solutions = others = 0
for n in (1, 2):
    maps = list(monotone_maps(n))
    for quad in product(maps, repeat=4):
        is_solution = all(min(quad[0][pt], quad[1][pt]) <= max(quad[2][pt], quad[3][pt]) for pt in quad[0])
        holds = True
        for values in product(L, repeat=n):
            args = [("L", evaluate(fn, n, values)) for fn in quad]
            holds = holds and f_op(*args, ZERO) == f_op(*args, UNIT)
        good = good and holds == is_solution
        solutions += is_solution
        others += not is_solution
report(f"J holds in A exactly for the solutions: {solutions} solutions and {others} other quadruples in D(1)^4 and D(2)^4 (D(2) has 6 elements)", good and others > 0)

# Lemma 7.
def phi(S, M):
    As = [x for x in S if x[0] == "a"]
    Bs = [x for x in S if x[0] == "b"]
    if not S:
        return (0, 0, 0, 0)
    if not Bs:
        return (1, 0, 0, 0)
    if not As:
        return (0, 1, 0, 0)
    if len(S) == 2:
        return (1, 1, 1, 0) if As[0][1] == Bs[0][1] else (1, 1, 0, 1)
    return (1, 1, 1, 1)


def leq(u, v):
    return all(x <= y for x, y in zip(u, v))


good = True
for M in (1, 2, 3, 4):
    coords = [("a", i) for i in range(M)] + [("b", i) for i in range(M)]
    subsets = [frozenset(c for c, bit in zip(coords, bits) if bit) for bits in product((0, 1), repeat=2 * M)]
    value = {S: phi(S, M) for S in subsets}
    good = good and all(v != (1, 1, 0, 0) for v in value.values())
    good = good and all(leq(value[S], value[T]) for S in subsets for T in subsets if S <= T)
report("Lemma 7: phi is monotone and never 1100, for M = 1, ..., 4", good)


def factorisation_exists(N: int, M: int) -> bool:
    """Search on the empty set, the single coordinates and the pairs {a_i, b_j} only."""
    cube = list(product((0, 1), repeat=N))
    targets = [v for v in product((0, 1), repeat=4) if v != (1, 1, 0, 0)]

    def phis(index, chosen):
        if index == len(cube):
            yield dict(chosen)
            return
        for v in targets:
            if all(leq(w, v) for u, w in chosen if leq(u, cube[index])) and all(leq(v, w) for u, w in chosen if leq(cube[index], u)):
                yield from phis(index + 1, chosen + [(cube[index], v)])

    for outer in phis(0, []):
        pa = [u for u in cube if outer[u] == (1, 0, 0, 0)]
        pb = [u for u in cube if outer[u] == (0, 1, 0, 0)]
        same = [u for u in cube if outer[u] == (1, 1, 1, 0)]
        other = [u for u in cube if outer[u] == (1, 1, 0, 1)]
        if not (pa and pb and same and (other or M == 1)) or not any(outer[u] == (0, 0, 0, 0) and all(leq(u, v) for v in pa + pb) for u in cube):
            continue
        for xs in product(pa, repeat=M):
            for ys in product(pb, repeat=M):
                if all(any(leq(xs[i], z) and leq(ys[j], z) for z in (same if i == j else other)) for i in range(M) for j in range(M)):
                    return True
    return False


report("Lemma 7: no factorisation for N = 1, M = 3 and for N = 2, M = 5", not factorisation_exists(1, 3) and not factorisation_exists(2, 5))
report("the search can succeed: for N = 2, M = 1 it finds a factorisation, and for N = 1, M = 1 none", factorisation_exists(2, 1) and not factorisation_exists(1, 1))
report("for N = 2 and M = 2 there is none either: five values are needed on four points, so M > 2^N is not the least M", not factorisation_exists(2, 2))

# ---------------------------------------------------------------- Lemma 8
# Type: unary f, g and a constant e; P = {{f, e}, {g}}. B_P has the two blocks and one more element k.
blocks = {"f": "block1", "e": "block1", "g": "block2"}
universe = ["block1", "block2", "k"]


def terms(depth):
    out = [("var", "x"), ("var", "y"), ("e",)]
    for _ in range(depth):
        out = out + [(h, term) for h in ("f", "g") for term in out if (h, term) not in out]
    return out


def val(term, env):
    if term[0] == "var":
        return env[term[1]]
    return blocks[term[0]]


def compatible(u, v):
    if u[0] == "var" or v[0] == "var":
        return u == v
    return blocks[u[0]] == blocks[v[0]]


all_terms = terms(2)
good = all((all(val(u, {"x": x, "y": y}) == val(v, {"x": x, "y": y}) for x in universe for y in universe)) == compatible(u, v) for u in all_terms for v in all_terms)
report(f"Lemma 8: B_P satisfies exactly the P-compatible identities, for {len(all_terms)} terms", good)

print(f"checks: {checks}, failures: {failures}")
sys.exit(1 if failures else 0)
