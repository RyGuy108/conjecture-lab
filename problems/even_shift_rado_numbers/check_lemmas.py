"""Test the lemmas and the case tree of PROOF.md on small cases, from the definitions in STATEMENT.md. Not a proof.

    uv run python problems/even_shift_rado_numbers/check_lemmas.py               # about half a minute
    uv run python problems/even_shift_rado_numbers/check_lemmas.py --wide        # case tree to b <= 30, 3 minutes
    uv run python problems/even_shift_rado_numbers/check_lemmas.py --self-test   # wrong variants must be noticed

Every step of the proof's forcing chains is written out here as an explicit triple (x, y, z) and replayed against the
definitions only: a x + b y == z, all entries in [1, n], the entries other than the forced one already coloured and of
one colour, the forced one given the other colour (PROOF.md, section 1, basic rule). A branch holds when the replay
reaches an element forced both ways. The two closure rules of the proof that stand for "otherwise" in a case split,
(Ib) and (not D1), are used only at elements inside their stated domain. Nothing is read from the proof's formulas for
N, ranges or landing points: each is recomputed by the replay. Sections:

  1. the lower-bound colouring (PROOF.md, section 2), checked literally;
  2. cases A, B, C (sections 3-5) and case D (section 6), as a case tree for every odd c in [3, s-1];
  3. the Coverage Lemma (section 6), by residues;
  4. the stronger form of the theorem, by a complete search for each odd c (small pairs).
With --self-test each section is run on a wrong variant of its statement, which must fail.
"""

from __future__ import annotations

import sys
from math import gcd


class Wrong(Exception):
    """A statement fails on a small case."""


def need(ok: bool, where: str) -> None:
    if not ok:
        raise Wrong(where)


def pairs(smax: int, amax: int | None = None, amin: int = 2) -> list[tuple[int, int]]:
    return [
        (a, s - a)
        for s in range(4, smax + 1, 2)
        for a in range(amin, s // 2 + 1)
        if amax is None or a <= amax
    ]


def big_n(a: int, b: int) -> int:
    s = a + b
    return a * s * (s - 1) + b


# ---- 1. the lower-bound colouring --------------------------------------------------------------------------------


def valid_colouring(a: int, b: int, chi: list[int]) -> bool:
    """chi[1..n]: chi(1) = 0, even shift, no monochromatic solution of a x + b y = z"""
    n = len(chi) - 1
    if chi[1] != 0:
        return False
    run = 0
    for i in range(1, n + 1):
        if chi[i] == 0:
            run += 1
        elif run % 2:
            return False
        else:
            run = 0
    for x in range(1, n + 1):
        for y in range(1, (n - a * x) // b + 1):
            if chi[x] == chi[y] == chi[a * x + b * y]:
                return False
    return True


def lower_colouring(a: int, b: int, n: int) -> list[int]:
    s = a + b
    return [-1] + [0 if i <= s - 2 or i >= s * (s - 1) else 1 for i in range(1, n + 1)]


def section1(variant: str = "") -> None:
    for a, b in pairs(24):
        if variant == "swapped":
            a, b = b, a
            if a == b:
                continue
        n = big_n(a, b) - 1 + (1 if variant == "one_longer" else 0)
        need(
            valid_colouring(a, b, lower_colouring(a, b, n)),
            f"section 1: ({a},{b}) on [1,{n}]",
        )


# ---- 2. the case tree --------------------------------------------------------------------------------------------
# A step is ("T", e, (x, y, z)) or ("R", e, rule, src). A branch is (name, premises, rules, steps); rules maps a name
# to (colour, step, limit): src has that colour and src <= limit, e == src + step, so e gets that colour.


def replay(a: int, b: int, c: int, n: int, branch: tuple) -> str:
    name, premises, rules, steps = branch
    col = {i: 0 for i in range(1, c)}
    col[c] = 1
    for e, v in premises:
        need(1 <= e <= n, f"{name}: premise {e} outside [1,{n}]")
        if col.get(e, v) != v:
            return "vacuous"
        col[e] = v

    def put(e: int, v: int) -> bool:
        if e in col and col[e] != v:
            return True
        col[e] = v
        return False

    for st in steps:
        if st[0] == "T":
            _, e, (x, y, z) = st
            need(a * x + b * y == z, f"{name}: {x, y, z} is not a solution")
            need(
                all(1 <= w <= n for w in (x, y, z)), f"{name}: {x, y, z} leaves [1,{n}]"
            )
            others = [x, y, z]
            others.remove(e)
            if e in others:
                others.remove(e)
            need(
                all(w in col for w in others),
                f"{name}: {x, y, z} uses an unknown colour",
            )
            colours = {col[w] for w in others}
            need(len(colours) == 1, f"{name}: {x, y, z} has two known colours")
            if put(e, 1 - colours.pop()):
                return "clash"
        else:
            _, e, rule, src = st
            colour, step, limit = rules[rule]
            need(
                col.get(src) == colour and src <= limit and e == src + step and e <= n,
                f"{name}: rule {rule} at {src}",
            )
            if put(e, colour):
                return "clash"
    raise Wrong(f"{name}: no clash")


class Chain:
    """builds the forcing steps of sections 3-5"""

    def __init__(self, a: int, b: int, c: int) -> None:
        self.a, self.b, self.c, self.s = a, b, c, a + b
        g = gcd(a, b)
        self.A, self.B = a // g, b // g
        self.steps: list[tuple] = []

    def t(self, e: int, x: int, y: int) -> None:
        self.steps.append(("T", e, (x, y, self.a * x + self.b * y)))

    def gs(self, w: int) -> int:  # w in O -> w + a in O  (a in Z)
        a, b, s = self.a, self.b, self.s
        self.t(s, 1, 1)
        self.t(a * s + b * w, s, w)
        self.t(w + a, a, w + a)
        return w + a

    def l1(self, u: int) -> int:  # u in O -> u + b' in O
        a, b, c = self.a, self.b, self.c
        self.t(a * u + b * c, u, c)
        self.t(u + self.B, u + self.B, c - self.A)
        return u + self.B

    def l2(self, v: int) -> int:  # v in O -> v + a' in O
        a, b, c = self.a, self.b, self.c
        self.t(a * c + b * v, c, v)
        self.t(v + self.A, c - self.B, v + self.A)
        return v + self.A

    def l2p(
        self, u: int, v: int
    ) -> int:  # with u in O, u - b' in [1, c-1]: v in O -> v + a' in O
        a, b = self.a, self.b
        self.t(a * u + b * v, u, v)
        self.t(v + self.A, u - self.B, v + self.A)
        return v + self.A

    def walk(self, start: int, target: int, step_a, step_b) -> None:
        """from start to target by steps a' (step_a) and b' (step_b): target - start in <a', b'>"""
        d = target - start
        for j in range(d // self.B + 1):
            if (d - j * self.B) % self.A == 0:
                w = start
                for _ in range(j):
                    w = step_b(w)
                for _ in range((d - j * self.B) // self.A):
                    w = step_a(w)
                need(w == target, "walk")
                return
        raise Wrong(f"walk: {d} is not in <{self.A},{self.B}>")

    def to_o(self, t: int) -> None:
        """t = a X + b Y with X, Y >= 1 into O: from s by X-1 steps a (GS) and Y-1 steps b (L1, b' = b)"""
        for y in range(1, t // self.b + 1):
            if (t - self.b * y) % self.a == 0 and (t - self.b * y) // self.a >= 1:
                x = (t - self.b * y) // self.a
                w = self.s
                for _ in range(x - 1):
                    w = self.gs(w)
                for _ in range(y - 1):
                    w = self.l1(w)
                need(w == t, "to_o")
                return
        raise Wrong(f"to_o: {t}")

    def f_step(self, p: int) -> None:
        a, b, s = self.a, self.b, self.s
        self.t(s * p, p, p)
        self.t(a * s * p + b, s * p, 1)
        self.t(a * s * p + b, a * p, a * p + 1)


def case_abc(a: int, b: int, c: int, case: str) -> tuple:
    ch = Chain(a, b, c)
    if case == "A":
        ch.walk(c, a * c, ch.l2, ch.l1)
        ch.walk(c, a * c + 1, ch.l2, ch.l1)
        ch.f_step(c)
    elif case == "B":
        ps = [p for p in range(b + 1, b + a) if (p - c) % a == 0]
        if ps:
            p, w = ps[0], c
            while w < p:
                w = ch.gs(w)
            ch.to_o(a * p)
            ch.to_o(a * p + 1)
        else:
            p, w = b, c
            while w < b:
                w = ch.gs(w)
            need(w == b, "case B: c is not b mod a")
            for _ in range(a - 1):
                w = ch.l1(w)
            ch.to_o(a * b + 1)
        ch.f_step(p)
    else:  # C
        us = [u for u in range(ch.B + 1, ch.B + c) if (u - c) % a == 0 and u > c]
        need(bool(us), "case C: no u")
        u, w = us[0], c
        while w < u:
            w = ch.gs(w)
        p = ch.l1(c)
        ch.walk(c, a * p, lambda v: ch.l2p(u, v), ch.l1)
        ch.walk(c, a * p + 1, lambda v: ch.l2p(u, v), ch.l1)
        ch.f_step(p)
    return ("case " + case, [], {}, ch.steps)


def case_d(a: int, b: int, c: int, n: int, variant: str = "") -> list[tuple]:
    s = a + b
    out = []

    def T(e: int, x: int, y: int) -> tuple:
        return ("T", e, (x, y, a * x + b * y))

    # D0 (Guo-Sun, Claim 2.1): chi(a) != chi(b) is impossible
    e_d0 = a * b * s if variant == "d0_without_ab" else a * b + a * b * s
    for xa in (0, 1):
        st = [
            T(a * s, a, a),
            T(b * s, b, b),
            ("T", e_d0, (b, a * s, e_d0)),
            ("T", e_d0, (b * s, a, e_d0)),
        ]
        out.append((f"D0 chi(a)={xa}", [(a, xa), (b, 1 - xa)], {}, st))
    # Case I: a in Z.  (Ia) some t in O, t <= (a-1)s, t+b in Z
    lim = (a - 1) * s
    for t in range(1, (a * s if variant == "ia_long" else lim) + 1):
        if t + b > n:
            break
        st = []
        for k in range(1, s):
            z = a * (t + b) + b * k * a
            st += [T(z, t + b, k * a), ("T", (k + 1) * a, (t, (k + 1) * a, z))]
        st.append(T(a * s, a, a))
        out.append((f"Ia t={t}", [(a, 0), (t, 1), (t + b, 0)], {}, st))
    # (Ib) every t in O, t <= (a-1)s, has t+b in O
    st = [T(s, 1, 1)] + [("R", s + (k + 1) * b, "Ob", s + k * b) for k in range(c - 1)]
    v = s + (c - 1) * b
    for _ in range(c - 1):
        z = a * s + b * v
        st += [T(z, s, v), T(v + a, a, v + a)]
        v += a
    st.append(T(s * c, c, c))
    out.append(("Ib", [(a, 0)], {"Ob": (1, b, lim)}, st))
    # Case II: a, b in O.  (A1)
    pre = [T(s, 1, 1)]
    for k in range(1, c - 1):
        w, z = (k + 1) * a + b, s * (k + 1) * a
        pre += [
            T(w, k + 1, 1),
            T(z, w, k * a),
            T((k + 1) * a, (k + 1) * a, (k + 1) * a),
        ]
    # (A2): a+1 in O is impossible
    st = list(pre)
    for k in range(1, s):
        z = a * k * b + b * (a + 1)
        st += [T(z, k * b, a + 1), T((k + 1) * b, (k + 1) * b, 1)]
    st.append(T(b * s, b, b))
    out.append(("II a+1 in O", [(a, 1), (b, 1), (a + 1, 1)], {}, st))
    pre2 = pre + [T(s * (a + 1), a + 1, a + 1)]
    p_ii = [(a, 1), (b, 1), (a + 1, 0)]
    if (b * (b - 1)) % a == 0:  # II.1 (Guo-Sun, Section 2, delta = 1)
        e_prev = a * b + b * s
        st = [T(s, 1, 1), T(b * s, b, b), T(e_prev, b, s)]
        for i in range(2, a + 1):
            x = (i - 1) * b * (b - 1) // a + i * b
            e_i = i * b * (s - 1) + a * b + b
            st += [("T", x, (x, 1, e_prev)), ("T", e_i, (x, s, e_i))]
            e_prev = e_i
        st.append(("T", b * s, (b * s, 1, e_prev)))
        out.append(("II.1", [(a, 1), (b, 1)], {}, st))
        return out
    # II.2: ac in Z; u1 = k1 b with k1 b in O, (k1+1) b in Z
    downs = a if variant == "ii2_one_short" else a + 1
    for k1 in range(1, a + c):
        u1, w, u2 = k1 * b, s * (a + 1), (c - 1) * a
        st = list(pre2)
        for _ in range(downs):
            z = a * w + b * u2
            st += [T(z, w, u2), ("T", w - b, (w - b, a * c, z))]
            w -= b
        while w > a * c:
            z = a * u1 + b * w
            st += [T(z, u1, w), ("T", w - a, (u1 + b, w - a, z))]
            w -= a
        out.append((f"II.2 k1={k1}", p_ii + [(a * c, 0), (u1, 1), (u1 + b, 0)], {}, st))
    # II.3: ac in O.  (D1) some t in Z, t <= T2, t+a in O
    t2 = (n - a * s * c) // b
    for t in range(1, t2 + 1):
        st, u = [], a * c
        for _ in range(c):
            z = a * u + b * (t + a)
            st += [T(z, u, t + a), ("T", u + b, (u + b, t, z))]
            u += b
        st.append(T(s * c, c, c))
        out.append(
            (f"II.3 D1 t={t}", [(a, 1), (b, 1), (a * c, 1), (t, 0), (t + a, 1)], {}, st)
        )
    # (not D1): every t in Z, t <= T2, has t+a in Z
    rules = {"Za": (0, a, t2)}
    found = [(y, (b * y) % a) for y in range(1, c) if 1 <= (b * y) % a <= c - 1]
    if found:  # II.3c
        y, j = found[0]
        z = a + b * y
        st, e = [T(z, 1, y)], j
        while e < z:
            st.append(("R", e + a, "Za", e))
            e += a
        out.append((f"II.3c y={y}", [(a, 1), (b, 1), (a * c, 1)], rules, st))
    else:  # II.3b, with u2 = k2 a in O, (k2+1) a in Z
        for k2 in range(1, b + c):
            u2 = k2 * a
            z = a * s * (a + 1) + b * u2
            st = list(pre2) + [T(a * s, a, a), ("R", a * s + a, "Za", a * s)]
            st += [
                ("T", z, (s * (a + 1), u2, z)),
                ("T", a * s + a, (a * s + a, u2 + a, z)),
            ]
            out.append(
                (f"II.3b k2={k2}", p_ii + [(a * c, 1), (u2, 1), (u2 + a, 0)], rules, st)
            )
    return out


def tree(a: int, b: int, c: int, n: int, variant: str = "") -> list[tuple]:
    g = gcd(a, b)
    if c > b // g:
        return [case_abc(a, b, c, "A")]
    if c > a:
        return [case_abc(a, b, c, "B" if g == 1 else "C")]
    return case_d(a, b, c, n, variant)


def section2(variant: str = "", bmax: int = 20) -> int:
    """every branch of the tree closes, for every odd c in [3, s-1]; returns the number of branches"""
    count = 0
    todo = [(a, b) for a, b in pairs(2 * bmax) if b <= bmax]
    if (
        variant == "c_is_s"
    ):  # the classical colouring of [1, a s^2 + b - 1] has its first 1 at s
        for a, b in todo:
            for branch in tree(a, b, a + b, big_n(a, b)):
                need(
                    replay(a, b, a + b, big_n(a, b), branch) in ("clash", "vacuous"),
                    "replay",
                )
        return 0
    for a, b in todo:
        s = a + b
        cs = range(3, s, 2)
        if variant:
            cs = [s - 1] if variant == "n_minus_1" else [c for c in cs if c <= a]
        n = big_n(a, b) - (1 if variant == "n_minus_1" else 0)
        for c in cs:
            if variant and variant != "n_minus_1" and a > 12:
                continue
            for branch in tree(a, b, c, n, variant if variant != "n_minus_1" else ""):
                need(replay(a, b, c, n, branch) in ("clash", "vacuous"), "replay")
                count += 1
    return count


# ---- 3. the Coverage Lemma ---------------------------------------------------------------------------------------


def section3(variant: str = "") -> int:
    count = 0
    for a in range(3, 61):
        for b in range(a, 241):
            if (a + b) % 2 or (b * (b - 1)) % a == 0:
                continue
            s = a + b
            for c in range(3, a + 1):
                hit = any(1 <= (b * y) % a <= c - 1 for y in range(1, c))
                if hit and variant != "no_residue_hypothesis":
                    continue
                count += 1
                need(c <= a - 1, f"Coverage: c = a for ({a},{b})")
                need(
                    a * b * (b + c - 1) <= a * s * (b - 2) + b,
                    f"Coverage: inequality for ({a},{b},{c})",
                )
    return count


# ---- 4. the stronger form, by complete search ---------------------------------------------------------------------


def colouring_exists(a: int, b: int, n: int, c: int) -> bool:
    """a colouring of [1, n] with 0 on [1, c-1], 1 at c and no monochromatic solution of a x + b y = z"""
    through: list[list[tuple[int, int, int]]] = [[] for _ in range(n + 1)]
    for x in range(1, n + 1):
        for y in range(1, (n - a * x) // b + 1):
            for e in {x, y, a * x + b * y}:
                through[e].append((x, y, a * x + b * y))
    col = [-1] * (n + 1)

    def go(assigned: list[tuple[int, int]]) -> bool:
        stack, done = list(assigned), []
        while stack:
            e, v = stack.pop()
            if col[e] >= 0:
                if col[e] != v:
                    for d in done:
                        col[d] = -1
                    return False
                continue
            col[e] = v
            done.append(e)
            for tr in through[e]:
                vals = [col[w] for w in tr]
                for i in range(3):
                    j, k = [m for m in range(3) if m != i]
                    if vals[j] >= 0 and vals[j] == vals[k]:
                        stack.append((tr[i], 1 - vals[j]))
        free = next((i for i in range(1, n + 1) if col[i] < 0), None)
        if free is None or go([(free, 0)]) or go([(free, 1)]):
            return True
        for d in done:
            col[d] = -1
        return False

    sys.setrecursionlimit(max(sys.getrecursionlimit(), 4 * n + 1000))
    return go([(i, 0) for i in range(1, c)] + [(c, 1)])


def section4(variant: str = "") -> int:
    count = 0
    for a, b in pairs(14):
        s = a + b
        n = big_n(a, b)
        cs = [s] if variant == "even_first_one" else range(3, s, 2)
        for c in cs:
            need(
                not colouring_exists(a, b, n, c),
                f"stronger form: ({a},{b}) first 1 at {c}",
            )
            count += 1
    return count


# ---- main ---------------------------------------------------------------------------------------------------------

VARIANTS = [
    ("the lower colouring one longer, on [1, N]", lambda: section1("one_longer")),
    ("the lower colouring with a > b", lambda: section1("swapped")),
    ("the case tree at N - 1 (c = s - 1)", lambda: section2("n_minus_1")),
    ("the case tree at c = s", lambda: section2("c_is_s")),
    ("D0 with E = a b s", lambda: section2("d0_without_ab")),
    ("(Ia) for every t <= a s", lambda: section2("ia_long")),
    ("II.2 with a steps ZB-down", lambda: section2("ii2_one_short")),
    (
        "the Coverage Lemma without its residue hypothesis",
        lambda: section3("no_residue_hypothesis"),
    ),
    (
        "the stronger form with the first 1 at the even c = s",
        lambda: section4("even_first_one"),
    ),
]


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args == ["--self-test"]:
        missed = []
        for name, run in VARIANTS:
            try:
                run()
            except Wrong:
                print(f"noticed: {name}")
                continue
            missed.append(name)
        for name in missed:
            print(f"NOT NOTICED: {name}")
        print(
            f"{len(VARIANTS) - len(missed)} of {len(VARIANTS)} wrong variants noticed"
        )
        return 1 if missed else 0
    need(args in ([], ["--wide"]), "usage: check_lemmas.py [--self-test | --wide]")
    bmax = 30 if args else 20
    try:
        section1()
        print(
            "1. lower-bound colouring: ok for all 2 <= a <= b, a + b even, a + b <= 24"
        )
        k = section2(bmax=bmax)
        print(
            f"2. case tree: {k} branches closed, every odd c in [3, s-1], 2 <= a <= b <= {bmax}, a + b even"
        )
        k = section3()
        print(
            f"3. Coverage Lemma: {k} triples (a, b, c) with 3 <= c <= a <= 60, b <= 240"
        )
        k = section4()
        print(
            f"4. stronger form: {k} pairs (a, b, c) with a + b <= 14, no colouring of [1, N]"
        )
    except Wrong as e:
        print(f"FAILED: {e}")
        return 1
    print("ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
