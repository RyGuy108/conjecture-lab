"""Test the numbered statements of PROOF.md on small cases computed from the definitions. Not a proof.

    uv run python problems/self_generating_numeration_based/check_lemmas.py               # some seconds
    uv run python problems/self_generating_numeration_based/check_lemmas.py --self-test   # wrong variants must be noticed

For every binary word d = t_1...t_m with t_1 = t_m = 1, 2 <= m <= M, that satisfies the Parry condition, and for all
words of at most LENGTH letters, each section computes both sides of a statement of PROOF.md from the definitions in
STATEMENT.md: L_d from the suffix condition, U from its recurrence, S_{F_d} from the maps, and greedy representations by
listing all binary words. Nothing is taken from a formula of the proof.
"""

from __future__ import annotations

import sys
from functools import cache
from itertools import product

M, LENGTH = 8, 11


class Wrong(Exception):
    """A statement fails on a small case."""


def need(ok: bool, where: str) -> None:
    if not ok:
        raise Wrong(where)


def parry(d: str) -> bool:
    return d[0] == d[-1] == "1" and all(d[s:] + "0" * s < d for s in range(1, len(d)))


PARRY = [d for m in range(2, M + 1) for d in ("1" + "".join(t) + "1" for t in product("01", repeat=m - 2)) if parry(d)]
ALL = {n: ["".join(t) for t in product("01", repeat=n)] for n in range(LENGTH + 1)}


def star(d: str, n: int) -> str:
    """The first n letters of d* = (t_1 ... t_(m-1) 0)^infinity."""
    period = d[:-1] + "0"
    return (period * (n // len(d) + 1))[:n]


@cache
def in_l(d: str, w: str) -> bool:
    return all(w[s:] <= star(d, len(w) - s) for s in range(len(w)))


def u_seq(d: str, n: int, plus_one: bool = True) -> list[int]:
    t = [int(c) for c in d]
    m = len(d)
    u = [1]
    for k in range(1, n + 1):
        u.append(sum(t[j - 1] * u[k - j] for j in range(1, min(k, m) + 1)) + (1 if k <= m - 1 and plus_one else 0))
    return u


def phi(d: str, with_d: bool = True) -> list[str]:
    m = len(d)
    out = [d[:k] + "1" for k in range(1, m - 1) if d[k] == "0"]
    return out + ([d] if with_d else [])


def minimal(words: list[str]) -> set[str]:
    return {w for w in words if not any(v != w and v in w for v in words)}


def maps(d: str) -> list[tuple[int, int]]:
    """F_d: x -> 2^j x + c_j for t_j = 1, c_j = sum_(i < j) t_i 2^(i-1)."""
    return [(1 << j, sum(int(d[i - 1]) << (i - 1) for i in range(1, j))) for j in range(1, len(d) + 1) if d[j - 1] == "1"]


def s_f(fs: list[tuple[int, int]], bits: int) -> list[int]:
    limit, found, todo = 1 << bits, {0}, [0]
    while todo:
        x = todo.pop()
        for a, c in fs:
            y = a * x + c
            if y < limit and y not in found:
                found.add(y)
                todo.append(y)
    return sorted(found)


def pi(w: str, b: list[int]) -> int:
    """Value of w (most significant letter first) in base b: the last letter has weight b_0."""
    return sum(b[i] for i, c in enumerate(reversed(w)) if c == "1")


def radix_max(b: list[int], n_digits: int) -> dict[int, str]:
    """For every n < b[n_digits]: the radix-largest binary word v with pi(v, b) = n (empty word for 0)."""
    best: dict[int, int] = {}
    for v in range(1 << n_digits):
        word = format(v, "b") if v else ""
        n = pi(word, b)
        if n < b[n_digits] and v > best.get(n, -1):
            best[n] = v
    return {n: (format(v, "b") if v else "") for n, v in best.items()}


def lemma1(change: str = "") -> None:
    """w not in L_d iff w has a factor in Phi(d); the minimal forbidden words are the minimal elements of Phi(d);
    L_d is factorial and closed under adding a 0 at either end."""
    for d in PARRY:
        p = phi(d, with_d=change != "Phi without d")
        for n in range(LENGTH + 1):
            for w in ALL[n]:
                need(in_l(d, w) == (not any(x in w for x in p)), f"Lemma 1, d = {d}, w = {w}")
                if in_l(d, w):
                    need(in_l(d, "0" + w) and in_l(d, w + "0") and in_l(d, w[1:]) and in_l(d, w[:-1]), f"closure, {d}, {w}")
        forbidden_min = {w for n in range(1, len(d) + 1) for w in ALL[n] if not in_l(d, w) and in_l(d, w[1:]) and in_l(d, w[:-1])}
        need(forbidden_min == minimal(p), f"minimal forbidden words, d = {d}")


def factorizations(d: str, w: str, change: str = "") -> int:
    """Number of ways to write w as c_1 ... c_r p with c_i in C, p in Pref."""
    m = len(d)
    blocks = [d[: j - 1] + "0" for j in range(1, m + 1) if d[j - 1] == "1"]
    prefs = {d[:i] for i in range(m if change != "Pref up to m" else m + 1)}

    @cache
    def count(k: int) -> int:
        return (w[k:] in prefs) + sum(count(k + len(b)) for b in blocks if w.startswith(b, k))

    return count(0)


def lemma2(change: str = "") -> None:
    """L_d = C* Pref, with a unique factorization; words of L_d ending in 1 are in C* P."""
    for d in PARRY:
        m = len(d)
        ends_one = {d[:r] for r in range(1, m) if d[r - 1] == "1"}
        for n in range(LENGTH + 1):
            for w in ALL[n]:
                k = factorizations(d, w, change)
                need(k == (1 if in_l(d, w) else 0), f"Lemma 2, d = {d}, w = {w}: {k} factorizations")
                if in_l(d, w) and w.endswith("1"):
                    # the last factor of the unique factorization is in P: strip blocks greedily from the left
                    blocks = [d[: j - 1] + "0" for j in range(1, m + 1) if d[j - 1] == "1"]
                    rest = w
                    while rest not in {d[:i] for i in range(m)}:
                        rest = rest[len(next(b for b in blocks if rest.startswith(b))):]
                    need(rest in ends_one, f"Lemma 2, last factor, d = {d}, w = {w}")


def lemma3(change: str = "") -> None:
    """|L_d of length i| = U_i."""
    for d in PARRY:
        u = u_seq(d, LENGTH, plus_one=change != "no +1")
        for n in range(LENGTH + 1):
            need(sum(in_l(d, w) for w in ALL[n]) == u[n], f"Lemma 3, d = {d}, i = {n}")


def lemma4(change: str = "") -> None:
    """On L_d of length i, pi_U is strictly increasing in lexicographic order with largest value U_i - 1; the greedy
    representations (radix-largest) of 0..U_i - 1 are the words of L_d stripped of leading zeros; and the words whose
    suffixes of every length k have value < U_k are exactly these."""
    for d in PARRY:
        u = u_seq(d, LENGTH)
        for n in range(LENGTH + 1):
            words = [w for w in ALL[n] if in_l(d, w)]  # already in lexicographic order
            values = [pi(w, u) for w in words]
            need(all(x < y for x, y in zip(values, values[1:])), f"Lemma 4, order, d = {d}, i = {n}")
            need(values[-1] == u[n] - (1 if change != "max U_i" else 0), f"Lemma 4, max, d = {d}, i = {n}")
            need(words[-1] == star(d, n), f"Lemma 4, largest word, d = {d}, i = {n}")
        g = {w.lstrip("0") for n in range(LENGTH + 1) for w in ALL[n] if in_l(d, w)}
        need(set(radix_max(u, LENGTH).values()) == g, f"Lemma 4, greedy, d = {d}")
        cond = {w.lstrip("0") for n in range(LENGTH + 1) for w in ALL[n] if all(pi(w[n - k:], u) < u[k] for k in range(n + 1))}
        need(cond == g, f"Lemma 4, greedy condition, d = {d}")


def lemma5(change: str = "") -> None:
    """S_{F_d} without 0 = rev(L_d) intersected with words starting with 1."""
    for d in PARRY:
        s = {format(x, "b") for x in s_f(maps(d), LENGTH) if x}
        want = {w for n in range(1, LENGTH + 1) for w in ALL[n] if w[0] == "1" and in_l(d, w if change == "no reversal" else w[::-1])}
        need(s == want, f"Lemma 5, d = {d}")


def theorem(change: str = "") -> None:
    """S_{F_d} based <=> L_d = rev(L_d) <=> every minimal forbidden word is a palindrome; then base U and greedy.
    'Based' is tested on all elements below 2^LENGTH with b_i = N(10^i), the only possible base."""
    seen = {True: 0, False: 0}
    for d in PARRY:
        elements = s_f(maps(d), LENGTH)
        index = {x: n for n, x in enumerate(elements)}
        b = [index[1 << i] for i in range(LENGTH)]
        based = all(pi(format(x, "b") if x else "", b) == n for n, x in enumerate(elements))
        mirror = all(in_l(d, w) == in_l(d, w[::-1]) for n in range(LENGTH + 1) for w in ALL[n])
        pal = all(w == w[::-1] for w in minimal(phi(d)))
        if change == "d palindrome":
            pal = d == d[::-1]
        need(based == mirror == pal, f"Theorem, d = {d}: based {based}, L = rev L {mirror}, palindromes {pal}")
        seen[based] += 1
        if based:
            u = u_seq(d, LENGTH)
            need(b == u[:LENGTH], f"Theorem, base, d = {d}")
            greedy = radix_max(u, LENGTH - 1)
            need(all(greedy[n] == (format(elements[n], "b") if elements[n] else "") for n in range(u[LENGTH - 1])), f"Theorem, greedy, d = {d}")
    need(seen[True] > 5 and seen[False] > 5, f"Theorem: too few cases of each kind {seen}")


def corollaries(change: str = "") -> None:
    """d = 11011 gives the maps and base of the conjecture; the family of GPT Theorem 2 is F_d for d = (1 0^(k-2))^n 1."""
    d = "11011"
    want = [(2, 0), (4, 1), (16, 3), (32, 11 if change != "32x+13" else 13)]
    need(parry(d) and maps(d) == want, "Corollary 1, maps")
    need(u_seq(d, 6) == [1, 2, 4, 7, 13, 23, 42], "Corollary 1, base")
    u = u_seq(d, 30)
    need(all(u[n] == u[n - 1] + u[n - 2] + u[n - 4] + u[n - 5] for n in range(5, 31)), "Corollary 1, recurrence")
    need(minimal(phi(d)) == {"111", "11011"}, "Corollary 1, forbidden words")
    for k in range(2, 6):
        for n in range(1, 4):
            dd = ("1" + "0" * (k - 2)) * n + "1"
            need(parry(dd), f"Corollary 2, Parry, k = {k}, n = {n}")
            fs = [(2, 0)]
            for _ in range(n):
                a, c = fs[-1]
                fs.append(((1 << (k - 1)) * a, (1 << (k - 1)) * c + 1))  # f_i = 2^(k-1) f_(i-1) + 1
            need(sorted(fs) == sorted(maps(dd)), f"Corollary 2, maps, k = {k}, n = {n}")
            need(all(w == w[::-1] for w in minimal(phi(dd))), f"Corollary 2, palindromes, k = {k}, n = {n}")
    need(parry("1101") and minimal(phi("1101")) == {"111", "1101"} and maps("1101") == [(2, 0), (4, 1), (16, 3)], "Corollary 3")


SECTIONS = {
    "Lemma 1": (lemma1, ["Phi without d"]),
    "Lemma 2": (lemma2, ["Pref up to m"]),
    "Lemma 3": (lemma3, ["no +1"]),
    "Lemma 4": (lemma4, ["max U_i"]),
    "Lemma 5": (lemma5, ["no reversal"]),
    "Theorem": (theorem, ["d palindrome"]),
    "Corollaries": (corollaries, ["32x+13"]),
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
