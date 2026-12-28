"""Test the steps of PROOF.md on small cases, from the definitions.

Run from the repo root: uv run python problems/p_compatible_finite_basis/check_lemmas.py [--self-test]

--self-test puts a wrong statement into each section and expects it to be noticed.

Terms are nested tuples ("symbol", argument, ...); a variable is a string.
"""

from __future__ import annotations

import random
import sys
from collections.abc import Iterator
from functools import cache
from itertools import combinations, product

Term = str | tuple
Identity = tuple[Term, Term]


class Wrong(Exception):
    """A statement of PROOF.md fails on an example."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Wrong(message)


# --- terms and derivations ---


@cache
def size(t: Term) -> int:
    return 1 if isinstance(t, str) else 1 + sum(size(a) for a in t[1:])


def terms(arity: dict[str, int], variables: str, largest: int) -> list[Term]:
    """All terms with at most the given number of symbols and variables."""
    by_size: dict[int, list[Term]] = {1: [*variables, *((h,) for h, n in arity.items() if n == 0)]}
    for k in range(2, largest + 1):
        by_size[k] = []
        for h, n in arity.items():
            for sizes in product(range(1, k), repeat=n):
                if n and sum(sizes) == k - 1:
                    by_size[k] += [(h, *args) for args in product(*(by_size[s] for s in sizes))]
    return [t for k in sorted(by_size) for t in by_size[k]]


def match(pattern: Term, t: Term, found: dict[str, Term]) -> bool:
    if isinstance(pattern, str):
        return found.setdefault(pattern, t) == t
    return not isinstance(t, str) and t[0] == pattern[0] and all(match(p, a, found) for p, a in zip(pattern[1:], t[1:], strict=True))


def put(t: Term, values: dict[str, Term]) -> Term:
    return values.get(t, t) if isinstance(t, str) else (t[0], *(put(a, values) for a in t[1:]))


@cache
def variables_of(t: Term) -> frozenset[str]:
    return frozenset({t}) if isinstance(t, str) else frozenset().union(*(variables_of(a) for a in t[1:]))


def at_top(t: Term, identities: list[Identity], pool: list[Term], largest: int) -> Iterator[Term]:
    """The terms with at most `largest` symbols that arise if t is an instance of a left side and is replaced by the same instance of the right side."""
    for left, right in identities:
        found: dict[str, Term] = {}
        if match(left, t, found):
            free = sorted(variables_of(right) - set(found))
            for values in product(pool, repeat=len(free)):
                new = put(right, found | dict(zip(free, values, strict=True)))
                if size(new) <= largest:
                    yield new


def anywhere(t: Term, identities: list[Identity], pool: list[Term], largest: int) -> Iterator[Term]:
    yield from at_top(t, identities, pool, largest)
    if not isinstance(t, str):
        for i in range(1, len(t)):
            for new in anywhere(t[i], identities, pool, largest - size(t) + size(t[i])):
                yield (*t[:i], new, *t[i + 1 :])


class Classes:
    """Union and find."""

    def __init__(self, items: list[Term]) -> None:
        self.up = {x: x for x in items}

    def root(self, x: Term) -> Term:
        while self.up[x] != x:
            self.up[x] = self.up[self.up[x]]
            x = self.up[x]
        return x

    def join(self, x: Term, y: Term) -> None:
        self.up[self.root(x)] = self.root(y)

    def same(self, x: Term, y: Term) -> bool:
        return self.root(x) == self.root(y)


def value(t: Term, table: dict[str, dict[tuple[int, ...], int]], assignment: dict[str, int]) -> int:
    return assignment[t] if isinstance(t, str) else table[t[0]][tuple(value(a, table, assignment) for a in t[1:])]


# --- Theorem 1 (a) ---


def star(basis: list[Identity], arity: dict[str, int], block: set[str], equal_constants: list[tuple[str, str]], drop: str) -> list[Identity]:
    """The identities (2) to (6) of section 2; (1) is applied by `anywhere` below the outermost symbol."""

    def in_block(t: Term) -> bool:
        return not isinstance(t, str) and t[0] in block

    def renamed(t: Term, mark: str) -> Term:
        return put(t, {v: v + mark for v in variables_of(t)})

    out = [] if drop == "(2)" else [(l, r) for l, r in basis if in_block(l) and in_block(r)]
    for l, r in basis:
        if isinstance(l, str) and in_block(r) and drop != "(3)":
            for h in block:
                whole = (h, *(f"new{i}" for i in range(arity[h])))
                out.append((whole, put(r, {l: whole})))
    outside = [h for h in arity if arity[h] == 0 and h not in block]
    lists: dict[str, list[Term]] = {c: [r for l, r in basis if l == (c,) and in_block(r)] for c in outside}
    for c in outside:
        lists[c] += [put(r, {l: (c,)}) for l, r in basis if isinstance(l, str) and in_block(r)]
    if drop != "(4)":
        for c, d in equal_constants:
            out += [(renamed(u, "'"), renamed(v, '"')) for u in lists[c] for v in lists[d]]
    single = [put(renamed(r, "'"), {l + "'": "y"}) for l, r in basis if isinstance(l, str) and in_block(r)]
    out += [(u, put(v, {w: w + "'" for w in variables_of(v) if w != "y"})) for u in single for v in single]
    return out + [(v, u) for u, v in out]


def section_theorem_a(change: str = "") -> None:
    """Every derivation among terms with at most 5 symbols between two terms of the block can be done with the finite set of section 2."""
    arity = {"b": 2, "f": 1, "c": 0, "d": 0}
    rng = random.Random(5)
    small, patterns = terms(arity, "xy", 5), terms(arity, "xyz", 4)
    pool = [t for t in small if size(t) <= 3]
    used = 0
    for round_ in range(24):
        block = {"b", "f"} | ({"d"} if round_ % 3 == 0 else set())
        table = {h: {args: rng.randrange(2) for args in product(range(2), repeat=n)} for h, n in arity.items()}
        if round_ % 2:
            table["f"] = {(0,): 0, (1,): 1}
        if round_ % 4 == 1:
            table["b"] = {(i, j): i for i in range(2) for j in range(2)}
        rng.shuffle(patterns)
        basis: list[Identity] = []
        for wanted in (str, tuple, tuple):  # identities that hold in a two-element algebra, so the variety is not trivial
            for l, r in combinations(patterns, 2):
                l, r = (l, r) if isinstance(l, str) or size(l) == 1 else (r, l)
                if type(l) is not wanted or size(l) >= size(r) or len(basis) >= 4 or (l, r) in basis:
                    continue
                if all(value(l, table, dict(zip("xyz", v, strict=True))) == value(r, table, dict(zip("xyz", v, strict=True))) for v in product(range(2), repeat=3)):
                    basis.append((l, r))
                    break
        basis += [(r, l) for l, r in basis]
        full = Classes(small)
        for t in small:
            for new in anywhere(t, basis, pool, 5):
                full.join(t, new)
        constants = [(h, k) for h in arity for k in arity if arity[h] == arity[k] == 0 and full.same((h,), (k,)) and not {h, k} & block]
        finite = star(basis, arity, block, constants, change)
        restricted = Classes(small)
        for u, v in finite:
            need(all(value(u, table, s) == value(v, table, s) for vs in [sorted(variables_of(u) | variables_of(v))] if len(vs) < 9 for x in product(range(2), repeat=len(vs)) for s in [dict(zip(vs, x, strict=True))]), "section 2, the finite set holds in the algebra that the basis comes from")
        inside = [t for t in small if not isinstance(t, str) and t[0] in block]
        for t in inside:
            for new in at_top(t, finite, pool, 5):
                restricted.join(t, new)
            if change != "(1)":
                for i in range(1, len(t)):
                    for new in anywhere(t[i], basis, pool, 5 - size(t) + size(t[i])):
                        restricted.join(t, (*t[:i], new, *t[i + 1 :]))
        first: dict[Term, Term] = {}
        for t in inside:
            other = first.setdefault(full.root(t), t)
            need(restricted.same(t, other), "section 2, a derivation without counterpart")
            used += other != t
    need(used > 1000, "too few identities were tested")


# --- Theorem 1 (b) ---

CODE = ["ff" + "g" * i + "f" + "g" * (9 - i) for i in range(1, 8)]


def reachable(word: str, rules: list[tuple[str, str]]) -> set[str]:
    seen, layer = {word}, {word}
    while layer:
        layer = {w[:i] + new + w[i + len(old) :] for w in layer for old, new in rules for i in range(len(w)) if w.startswith(old, i)} - seen
        seen |= layer
    return seen


def section_theorem_b(change: str = "") -> None:
    """Lemma 1, Lemma 2 (the spine decides, on a small example with a binary symbol), Lemma 3 and Lemma 4."""
    code = CODE if change != "code words that overlap" else [w[2:] for w in CODE]
    p, q, a, b, t, s, c = code
    for word in product(code, repeat=3):
        for lead in ("", "g"):
            whole = lead + "".join(word)
            for k in code:
                places = {i for i in range(len(whole)) if whole.startswith(k, i)}
                need(places == {len(lead) + len(k) * j for j in range(3) if word[j] == k}, "Lemma 1, places of the code words")
    rules = [(p, "g" + c + a), (q, "g" + c + b), (a + t, t + a), (b + t, t + b), (a + s, b + s)]
    rules += [(v, u) for u, v in rules]
    for n in range(8):
        left, right = p + t * n + s, q + t * n + s
        members = {left, right} | {"g" + c + t * i + y + t * (n - i) + s for i in range(n + 1) for y in (a, b)}
        need(reachable(left, rules) == members, "Lemma 3, the class")
        if n < 5:
            for start in range(4):
                for end in range(12 * (n + 2)):
                    if (start or end) and left[:start] == right[:start] and left[len(left) - end :] == right[len(right) - end :]:
                        need(right[start : len(right) - end] not in reachable(left[start : len(left) - end], rules), "Lemma 4")
    # Lemma 2 with a binary symbol F, unary g and h, a constant e, and the word identity F g = g F in place of the five
    arity = {"F": 2, "g": 1, "h": 1, "e": 0}
    small = terms(arity, "xy", 5)
    identities = [(("F", "u", "v"), ("F", "u", "w")), (("F", ("g", "u"), "z"), ("g", ("F", "u", "z")))]
    identities += [(r, l) for l, r in identities]
    classes = Classes(small)
    for x in small:
        for new in anywhere(x, identities, small, 5):
            classes.join(x, new)

    def spine(x: Term) -> tuple[str, Term]:
        word = ""
        while not isinstance(x, str) and len(x) > 1:
            word, x = word + x[0], x[1]
        return word, x

    toy = [("Fg", "gF"), ("gF", "Fg")] if change != "spines must agree" else []
    sorts: dict[Term, set[tuple[str, Term]]] = {}
    for x in small:
        word, leaf = spine(x)
        sorts.setdefault(classes.root(x), set()).add((min(reachable(word, toy)), leaf))
    need(all(len(v) == 1 for v in sorts.values()), "Lemma 2, equal terms have equivalent spines and the same leaf")
    need(len({next(iter(v)) for v in sorts.values()}) == len(sorts), "Lemma 2, equivalent spines give equal terms")


# --- Theorem 2: the finite algebra; 0 < m < 1 is written 0 < 1 < 2 ---

CHAIN = (0, 1, 2)
ZERO, ONE = ("low", 0), ("low", 2)
ELEMENTS = [("low", x) for x in CHAIN] + [("copy", x) for x in CHAIN] + [("five", *x) for x in product(CHAIN, repeat=5)] + [("four", *x) for x in product(CHAIN, repeat=4)]


def low(u: tuple) -> int:
    return u[1]


def join(u: tuple, v: tuple) -> tuple:
    return ("low", max(low(u), low(v)))


def meet(u: tuple, v: tuple) -> tuple:
    return ("low", min(low(u), low(v)))


def big_g(*u: tuple) -> tuple:
    return ("five", *map(low, u))


def big_f(*u: tuple) -> tuple:
    x, y, z, w, e = map(low, u)
    if e == 1:
        return ("four", x, y, z, w)
    return ("five", x, y, z, w, min(x, y) if e == 0 else min(x, y, max(z, w)))


def bar(u: tuple) -> tuple:
    return join(u, u)


def monotone_maps(n: int, top: int = 2) -> list[tuple[int, ...]]:
    """The free bounded distributive lattice on n generators as the monotone maps from {0,1}^n to {0,1}, listed by their values."""
    points = list(product((0, 1), repeat=n))
    below = [(i, j) for i, p in enumerate(points) for j, r in enumerate(points) if all(x <= y for x, y in zip(p, r, strict=True))]
    return [v for v in product(range(top), repeat=len(points)) if all(v[i] <= v[j] for i, j in below)]


def on_chain(d: tuple[int, ...], assignment: tuple[int, ...]) -> int:
    """The value of a lattice term at an assignment in the chain, from its disjunctive form."""
    points = list(product((0, 1), repeat=len(assignment)))
    return max([min([a for a, bit in zip(assignment, p, strict=True) if bit], default=2) for p, v in zip(points, d, strict=True) if v], default=0)


def section_theorem_c(change: str = "") -> None:
    """The identities (S1) to (S6), the normal forms for at most two variables, and the solutions."""
    need(len(ELEMENTS) == len(set(ELEMENTS)) == 330, "number of elements")
    laws = [
        (2, lambda x, y: (join(x, y), join(y, x))),
        (2, lambda x, y: (meet(x, y), meet(y, x))),
        (3, lambda x, y, z: (join(x, join(y, z)), join(join(x, y), z))),
        (3, lambda x, y, z: (meet(x, meet(y, z)), meet(meet(x, y), z))),
        (3, lambda x, y, z: (meet(x, join(y, z)), join(meet(x, y), meet(x, z)))),
        (3, lambda x, y, z: (join(x, meet(y, z)), meet(join(x, y), join(x, z)))),
        (2, lambda x, y: (join(x, meet(x, y)), bar(x))),
        (2, lambda x, y: (meet(x, join(x, y)), bar(x))),
        (2, lambda x, y: (join(bar(x), y), join(x, y))),
        (2, lambda x, y: (meet(bar(x), y), meet(x, y))),
        (1, lambda x: (join(x, ZERO), bar(x))),
        (1, lambda x: (meet(x, ONE), bar(x))),
        (0, lambda: (bar(ZERO), ZERO)),
        (0, lambda: (bar(ONE), ONE)),
        (5, lambda *x: (bar(big_f(*x)), bar(x[0]))),
        (5, lambda *x: (bar(big_g(*x)), bar(x[0]))),
        (4, lambda x, y, z, w: (big_f(x, y, z, w, ZERO), big_g(x, y, z, w, meet(x, y)))),
        (4, lambda x, y, z, w: (big_f(x, y, z, w, ONE), big_g(x, y, z, w, meet(meet(x, y), join(z, w))))),
    ]
    for h in (big_f, big_g):
        for i in range(5):
            laws.append((5, lambda *x, h=h, i=i: (h(*x), h(*(bar(u) if j == i else u for j, u in enumerate(x))))))
    if change == "f does not depend on e":
        laws.append((5, lambda *x: (big_f(*x), big_f(*x[:4], ZERO))))
    # every operation sees only low(u), so for three and more variables one element of each value is enough
    few = [("copy", x) for x in CHAIN]
    for number, law in laws:
        for x in product(ELEMENTS if number <= 2 else few, repeat=number):
            one, other = law(*x)
            need(one == other, "identities (S1) to (S6)")

    for n in (1, 2):
        lattice = monotone_maps(n)
        bottom, top = (0,) * 2**n, (1,) * 2**n
        places = list(product(CHAIN, repeat=n))
        values = {d: [("low", on_chain(d, place)) for place in places] for d in lattice}
        forms = [tuple(("copy", place[i]) for place in places) for i in range(n)] + [tuple(values[d]) for d in lattice]
        forms += [tuple(big_g(*x) for x in zip(*(values[d] for d in ds), strict=True)) for ds in product(lattice, repeat=5)]
        inner = [d for d in lattice if d not in (bottom, top)] if change != "e = 0 is a normal form" else lattice
        forms += [tuple(big_f(*x) for x in zip(*(values[d] for d in (*ds, e)), strict=True)) for ds in product(lattice, repeat=4) for e in inner]
        need(len(set(forms)) == len(forms), "Lemma 6, different normal forms are different in A")
        for ds in product(lattice, repeat=4):
            one, other = ([big_f(*x, end) for x in zip(*(values[d] for d in ds), strict=True)] for end in (ZERO, ONE))
            solution = all(not (x and y) or z or w for x, y, z, w in zip(*ds, strict=True))
            need((one == other) == solution, "the identities J")


def section_solutions(change: str = "") -> None:
    """Lemma 7: the map with M points a_i and M points b_i, and why it does not factor through {0,1}^N for M > 2^N."""

    def phi(m: int, chosen: frozenset[int]) -> tuple[int, ...]:
        some_a, some_b = {i for i in chosen if i < m}, {i - m for i in chosen if i >= m}
        if not some_a or not some_b:
            return (int(bool(some_a)), int(bool(some_b)), 0, 0)
        if len(some_a) == len(some_b) == 1:
            return (1, 1, 1, 0) if some_a == some_b else (1, 1, 0, 1)
        return (1, 1, 1, 1)

    for m in range(1, 6):
        for k in range(2 * m + 1):
            for chosen in map(frozenset, combinations(range(2 * m), k)):
                here = phi(m, chosen)
                need(here != (1, 1, 0, 0), "Lemma 7, the map avoids 1100")
                need(all(x <= y for i in range(2 * m) for x, y in zip(here, phi(m, chosen | {i}), strict=True)), "Lemma 7, the map is monotone")

    def possible(m: int, n: int) -> bool:
        """Is there a solution r in D(n)^4 and are there points for the 2m one-element sets that respect order and the values of phi?"""
        points = list(product((0, 1), repeat=n))
        for r in product(monotone_maps(n), repeat=4):
            at = dict(zip(points, zip(*r, strict=True), strict=True))
            if (1, 1, 0, 0) in at.values() and change != "1100 allowed":
                continue
            for_a = [p for p in points if at[p] == (1, 0, 0, 0)]
            for_b = [p for p in points if at[p] == (0, 1, 0, 0)]

            def fits(p: tuple[int, ...], o: tuple[int, ...], equal: bool, at: dict = at) -> bool:
                both = at[tuple(map(max, p, o))]
                return all(x <= y for x, y in zip(both, (1, 1, 1, 0) if equal else (1, 1, 0, 1), strict=True))

            for a in product(for_a, repeat=m):
                if all(any(all(fits(a[i], o, i == j) for i in range(m)) for o in for_b) for j in range(m)):
                    return True
        return False

    need(possible(1, 2), "one point a and one point b need no more than two generators")
    need(not possible(3, 1) and not possible(5, 2), "Lemma 7, no factorisation for M = 2^N + 1")


# --- the algebra B_P and Proposition 3 ---


def section_small(change: str = "") -> None:
    """Lemma 8 on all pairs of terms with at most 4 symbols, and Proposition 3 on all pairs of unary operations on three points."""
    arity = {"b": 2, "f": 1, "c": 0, "d": 0}
    small = terms(arity, "xy", 4)
    for blocks in ({"b": 0, "f": 1, "c": 2, "d": 2}, {"b": 0, "f": 0, "c": 0, "d": 0}, {"b": 0, "f": 1, "c": 2, "d": 3}, {"b": 0, "f": 1, "c": 1, "d": 0}):
        elements = ["k", *sorted(set(blocks.values()))] if change != "no extra element" else sorted(set(blocks.values()))
        rows: dict[tuple, list[Term]] = {}
        for t in small:
            row = tuple({"x": x, "y": y}[t] if isinstance(t, str) else blocks[t[0]] for x, y in product(elements, repeat=2))
            rows.setdefault(row, []).append(t)
        for t in small:
            for u in small:
                compatible = t == u or (not isinstance(t, str) and not isinstance(u, str) and blocks[t[0]] == blocks[u[0]])
                row_t, row_u = (tuple({"x": x, "y": y}[w] if isinstance(w, str) else blocks[w[0]] for x, y in product(elements, repeat=2)) for w in (t, u))
                need((row_t == row_u) == compatible, "Lemma 8, B_P satisfies exactly the P-compatible identities")
    words = ["".join(w) for k in range(7) for w in product("fg", repeat=k)]
    maps = list(product(range(3), repeat=3))
    for f, g in list(product(maps, repeat=2))[::7]:
        table = {"f": f, "g": g}

        def kind(w: str, table: dict = table) -> tuple:
            now = (0, 1, 2)
            for h in reversed(w):
                now = tuple(table[h][x] for x in now)
            return now, w[:1] if change != "blocks ignored" else ""

        chosen: dict[tuple, str] = {}
        layer = [""]
        chosen[kind("")] = ""
        while layer:
            layer = [w + h for w in layer for h in "fg"]
            fresh = []
            for w in layer:
                if kind(w) not in chosen:
                    chosen[kind(w)] = w
                    fresh.append(w)
            layer = fresh
        for w in words:
            now = ""
            for h in w:
                now = chosen[kind(now + h)]
            need(kind(now) == kind(w) and now[:1] == w[:1], "Proposition 3, reduction to the chosen words")


SECTIONS = {
    "Theorem 1 (a)": (section_theorem_a, ["(1)", "(2)", "(3)", "(4)"]),
    "Theorem 1 (b)": (section_theorem_b, ["code words that overlap", "spines must agree"]),
    "Theorem 2, algebra and normal forms": (section_theorem_c, ["f does not depend on e", "e = 0 is a normal form"]),
    "Theorem 2, solutions": (section_solutions, ["1100 allowed"]),
    "Lemma 8 and Proposition 3": (section_small, ["no extra element", "blocks ignored"]),
}


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    for name, (section, changes) in SECTIONS.items():
        if args == ["--self-test"]:
            for change in changes:
                try:
                    section(change)
                except Wrong as error:
                    print(f"noticed: {name}, {change}: {error}")
                else:
                    print(f"FAIL: the wrong variant {change!r} of {name} was not noticed")
                    return 1
        else:
            try:
                section()
            except Wrong as error:
                print(f"FAIL {error}")
                return 1
            print(f"ok: {name}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
