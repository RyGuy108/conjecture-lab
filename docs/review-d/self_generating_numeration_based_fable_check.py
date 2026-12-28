"""Reviewer's check of problems/self_generating_numeration_based/PROOF.md (account D, review of 2026-12-28).

Nothing is imported from the repository. Whole numbers and words only. Every object is computed from its
definition: L_d from the condition on suffixes, S_F from the maps, N from the sorted list of elements,
"based" from N(w) = pi_b(w) with the only possible base b_i = N(1 0^i), "greedy" by listing all words.

Run:  python self_generating_numeration_based_fable_check.py [most letters of d, default 9]
Exit code 1 if a check fails or a wrong variant is not noticed.
"""

from __future__ import annotations

import sys
import time
from itertools import product

LETTERS = 12  # words of at most this many letters are listed
BITS = 16  # "based" is tested on all elements of S_F below 2^BITS
checks = 0
failures: list[str] = []


def check(condition: bool, what: str) -> None:
    global checks
    checks += 1
    if not condition and len(failures) < 40:
        failures.append(what)


def parry(d: str) -> bool:
    m = len(d)
    return all(d[s:] + "0" * s < d for s in range(1, m))


def d_star(d: str, n: int) -> str:
    period = d[:-1] + "0"
    return (period * (n // len(period) + 1))[:n]


def in_language(w: str, star: str) -> bool:
    """The definition of L_d: every suffix u of w is at most the prefix of d* of its length."""
    return all(w[i:] <= star[: len(w) - i] for i in range(len(w) + 1))


def all_words(n: int) -> list[str]:
    return ["".join(p) for p in product("01", repeat=n)]


WORDS = [all_words(n) for n in range(LETTERS + 1)]


def generated(maps: list[tuple[int, int]], limit: int) -> list[int]:
    """All elements of S_F below limit. Every map has f(x) >= 2x, so a small element comes from a smaller one."""
    found, todo = {0}, [0]
    while todo:
        x = todo.pop()
        for a, c in maps:
            y = a * x + c
            if y < limit and y not in found:
                found.add(y)
                todo.append(y)
    return sorted(found)


def value(w: str, base: list[int]) -> int:
    return sum(base[i] for i, letter in enumerate(reversed(w)) if letter == "1")


def value_of_number(x: int, base: list[int]) -> int:
    total, i = 0, 0
    while x:
        if x & 1:
            total += base[i]
        x >>= 1
        i += 1
    return total


def division_algorithm(n: int, base: list[int]) -> str:
    """The greedy representation of Section 1 of the source."""
    if n == 0:
        return ""
    k = max(i for i in range(len(base)) if base[i] <= n)
    out = []
    for i in range(k, -1, -1):
        q, n = divmod(n, base[i])
        out.append(str(q))
    return "".join(out)


def one_word(d: str, wrong: dict[str, int]) -> dict[str, bool]:
    m = len(d)
    t = [0] + [int(x) for x in d]  # t[1..m]
    star = d_star(d, LETTERS + m + 2)
    language = [[w for w in WORDS[n] if in_language(w, star)] for n in range(LETTERS + 1)]
    inside = set().union(*map(set, language))
    phi = [d[:k] + "1" for k in range(1, m - 1) if t[k + 1] == 0] + [d]
    minimal_phi = sorted(p for p in phi if not any(q != p and q in p for q in phi))

    # Lemma 1
    for n in range(LETTERS + 1):
        for w in WORDS[n]:
            check((w not in inside) == any(p in w for p in phi), f"{d}: Lemma 1 at {w}")
    proper = lambda w: {w[i:j] for i in range(len(w) + 1) for j in range(i, len(w) + 1)} - {w}
    least = sorted(w for n in range(LETTERS + 1) for w in WORDS[n] if w not in inside and proper(w) <= inside)
    check(least == minimal_phi, f"{d}: minimal forbidden words {least} against {minimal_phi}")
    for n in range(LETTERS):
        for w in language[n]:
            check(w + "0" in inside and "0" + w in inside, f"{d}: a zero added to {w}")
            check(proper(w) <= inside, f"{d}: a factor of {w}")

    # Lemma 2: the number of ways to write a word as blocks followed by a word of Pref
    blocks = [d[: j - 1] + "0" for j in range(1, m + 1) if t[j] == 1]
    pref = {d[:i] for i in range(m)}
    last_ones = {d[:r] for r in range(1, m) if t[r] == 1}
    ways: dict[str, int] = {}
    ends: dict[str, set[str]] = {}
    for n in range(LETTERS + 1):
        for w in WORDS[n]:
            count, tails = (1, {w}) if w in pref else (0, set())
            for c in blocks:
                if w.startswith(c):
                    count += ways[w[len(c):]]
                    tails |= ends[w[len(c):]]
            ways[w], ends[w] = count, tails
            check(count == (1 if w in inside else 0), f"{d}: Lemma 2, {w} has {count} factorizations")
            if w in inside and w.endswith("1"):
                check(tails <= last_ones, f"{d}: Lemma 2 (iii) at {w}")
            if w in inside and not w.endswith("1"):
                check(not (tails & last_ones), f"{d}: Lemma 2 (iii) at {w}")

    # Lemma 3, with U from its recurrence
    U = [1]
    for n in range(1, LETTERS + m + 2):
        U.append(sum(t[j] * U[n - j] for j in range(1, min(n, m) + 1)) + (1 if n <= m - 1 else 0))
    check(all(U[i] < U[i + 1] for i in range(len(U) - 1)), f"{d}: U increases")
    for n in range(LETTERS + 1):
        check(len(language[n]) == U[n], f"{d}: Lemma 3 at {n}")
    U_wrong = [1]
    for n in range(1, LETTERS + 1):
        U_wrong.append(sum(t[j] * U_wrong[n - j] for j in range(1, min(n, m) + 1)))
    wrong["U without the 1 added"] += any(len(language[n]) != U_wrong[n] for n in range(LETTERS + 1))

    # Lemma 4 (a), (b), (c)
    for n in range(LETTERS + 1):
        check([value(w, U) for w in language[n]] == list(range(U[n])), f"{d}: Lemma 4 (a) at {n}")
        check(language[n][-1] == star[:n] if language[n] else False, f"{d}: the largest word of length {n}")
    G = [""] + [w for n in range(1, LETTERS + 1) for w in language[n] if w[0] == "1"]
    check([value(w, U) for w in G] == list(range(U[LETTERS])), f"{d}: Lemma 4 (b)")
    greedy_words = [""] + [
        w for n in range(1, LETTERS + 1) for w in WORDS[n]
        if w[0] == "1" and all(value(w[i:], U) < U[len(w) - i] for i in range(len(w) + 1))
    ]
    check(greedy_words == G, f"{d}: Lemma 4 (c), the U-greedy words")
    largest: dict[int, str] = {}
    for n in range(1, LETTERS + 1):
        for w in WORDS[n]:
            if w[0] == "1":
                largest[value(w, U)] = w  # later words are larger in the radix order
    check(all(largest[n] == G[n] for n in range(1, U[LETTERS])), f"{d}: Lemma 4 (c), the largest representation")
    check(all(division_algorithm(n, U) == G[n] for n in range(U[LETTERS])), f"{d}: the division algorithm gives G")

    # Lemma 5, with S_F from the maps
    maps = [(2**j, sum(t[i] * 2 ** (i - 1) for i in range(1, j))) for j in range(1, m + 1) if t[j] == 1]
    S = generated(maps, 2**BITS)
    S_words = [format(x, "b") for x in S if 0 < x < 2**LETTERS]
    check(set(S_words) == {w[::-1] for n in range(1, LETTERS + 1) for w in language[n] if w[-1] == "1"}, f"{d}: Lemma 5")
    wrong["Lemma 5 without the reversal"] += set(S_words) != set(G[1:])

    # The theorem
    based_c = all(p == p[::-1] for p in minimal_phi)
    based_b = all(w[::-1] in inside for w in inside)
    check(based_b == based_c, f"{d}: (b) and (c) differ")
    index = {x: n for n, x in enumerate(S)}
    b = [index[2**i] for i in range(BITS)]  # the only possible base
    check(b[: LETTERS + 1] == U[: LETTERS + 1] and b == U[:BITS], f"{d}: N(1 0^i) is U_i")
    based_a = all(value_of_number(x, b) == n for n, x in enumerate(S))
    check(based_a == based_c, f"{d}: based on the elements below 2^{BITS} is {based_a}, palindromes {based_c}")
    wrong["all of Phi(d) in place of its minimal words"] += based_a != all(p == p[::-1] for p in phi)
    wrong["d a palindrome in place of the minimal words"] += based_a != (d == d[::-1])
    if based_c:
        check([""] + S_words == G, f"{d}: the words of S_F are those of G")
        check(all(largest[n] == format(S[n], "b") for n in range(1, U[LETTERS])), f"{d}: greedy")
    return {"based": based_a}


def main() -> int:
    most = int(sys.argv[1]) if len(sys.argv) > 1 else 9
    start = time.time()
    wrong = {
        "U without the 1 added": 0,
        "Lemma 5 without the reversal": 0,
        "all of Phi(d) in place of its minimal words": 0,
        "d a palindrome in place of the minimal words": 0,
    }
    words = [d for m in range(2, most + 1) for d in ("1" + "".join(p) + "1" for p in product("01", repeat=m - 2)) if parry(d)]
    based = [d for d in words if one_word(d, wrong)["based"]]
    print(f"{len(words)} words d with at most {most} letters satisfy the Parry condition; {len(based)} of them give a based system")
    print("based:", " ".join(based))

    # Corollary 1
    d = "11011"
    check(parry(d), "11011 is a Parry word")
    t = [0] + [int(x) for x in d]
    maps = sorted((2**j, sum(t[i] * 2 ** (i - 1) for i in range(1, j))) for j in range(1, 6) if t[j] == 1)
    check(maps == [(2, 0), (4, 1), (16, 3), (32, 11)], "the maps of the conjecture")
    S = generated(maps, 2**18)
    base = [1, 2, 4, 7, 13]
    while len(base) < 19:
        base.append(base[-1] + base[-2] + base[-4] + base[-5])
    check(all(value_of_number(x, base) == n for n, x in enumerate(S)), "Corollary 1: based below 2^18")
    check(all(division_algorithm(n, base) == format(x, "b") for n, x in enumerate(S) if n), "Corollary 1: greedy representations")
    check({x for x in S if x} == {x for x in range(1, 2**18) if "111" not in format(x, "b") and "11011" not in format(x, "b")},
          "Corollary 1: the words without 111 and 11011")
    check(d in based, "11011 is among the based words")

    # Corollary 2
    for k in range(2, 7):
        for n in range(1, 5):
            f = [(2, 0)]
            for _ in range(n):
                a, c = f[-1]
                f.append((2 ** (k - 1) * a, 2 ** (k - 1) * c + 1))
            d = ("1" + "0" * (k - 2)) * n + "1"
            t = [0] + [int(x) for x in d]
            maps = sorted((2**j, sum(t[i] * 2 ** (i - 1) for i in range(1, j))) for j in range(1, len(d) + 1) if t[j] == 1)
            check(maps == sorted(f), f"Corollary 2: the maps for k = {k}, n = {n}")
            check(parry(d), f"Corollary 2: {d} is a Parry word")
            phi = [d[:q] + "1" for q in range(1, len(d) - 1) if t[q + 1] == 0] + [d]
            least = sorted(p for p in phi if not any(q != p and q in p for q in phi))
            check(least == sorted(["1" + "0" * (s - 1) + "1" for s in range(1, k - 1)] + [d]), f"Corollary 2: minimal words for k = {k}, n = {n}")
            S = generated(maps, 2**BITS)
            U = [1]
            for i in range(1, BITS + 1):
                U.append(sum(t[j] * U[i - j] for j in range(1, min(i, len(d)) + 1)) + (1 if i <= len(d) - 1 else 0))
            check(all(value_of_number(x, U) == i for i, x in enumerate(S)), f"Corollary 2: based for k = {k}, n = {n}")
            check(all(division_algorithm(i, U) == format(x, "b") for i, x in enumerate(S) if i), f"Corollary 2: greedy for k = {k}, n = {n}")

    # The example 1101
    check(parry("1101") and "1101" in words and "1101" not in based, "the example 1101 is not based")

    for name, count in wrong.items():
        print(f"wrong variant '{name}': fails for {count} words d")
    for name in ("U without the 1 added", "Lemma 5 without the reversal", "d a palindrome in place of the minimal words"):
        check(wrong[name] > 0, f"the wrong variant '{name}' was not noticed")
    for line in failures:
        print("FAILED:", line)
    print(f"checks {checks}, failures {len(failures)}, {round(time.time() - start)} s")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
