"""Test the facts and the explicit arithmetic of PROOF.md from the definitions, in exact arithmetic. Not a proof.

    uv run python problems/modular_hyperbola_sum_difference/check_lemmas.py               # some seconds
    uv run python problems/modular_hyperbola_sum_difference/check_lemmas.py --self-test   # wrong variants must be noticed

#S(n) and #D(n) are computed from the definition (all x in [1, n - 1] prime to n, y its inverse). The constants of the
construction in PROOF.md, section 3 (delta, the bound 0.074, the final 0.012) are bounded by rational numbers obtained
from series with explicit signs: pi from Machin's formula, ln(3/2) from the series of ln((1 + x)/(1 - x)) at x = 1/5.
The limit theorems used in sections 2 and 4 (Erdos-Wintner, the continuity criterion, Polya's uniform convergence) are
cited results and are not checked here; PROOF.md, section 5, lists them.
"""

from __future__ import annotations

import sys
from fractions import Fraction
from math import gcd


class Wrong(Exception):
    """A statement fails on a small case."""


def need(ok: bool, where: str) -> None:
    if not ok:
        raise Wrong(where)


def sizes(n: int) -> tuple[int, int]:
    sums, differences = set(), set()
    for x in range(1, n):
        if gcd(x, n) == 1:
            y = inverse(x, n)
            sums.add((x + y) % n)
            differences.add((x - y) % n)
    return len(sums), len(differences)


def inverse(x: int, n: int) -> int:
    r0, r1, s0, s1 = n, x, 0, 1
    while r1:
        q = r0 // r1
        r0, r1, s0, s1 = r1, r0 - q * r1, s1, s0 - q * s1
    return s0 % n


def decimal(r: Fraction, digits: int = 6) -> str:
    whole_part = r.numerator * 10**digits // r.denominator
    if digits == 0:
        return str(whole_part)
    return f"{whole_part // 10**digits}.{whole_part % 10**digits:0{digits}d}"


def c(n: int) -> Fraction:
    s, d = sizes(n)
    return Fraction(s, d)


def primes(top: int) -> list[int]:
    out = []
    for p in range(2, top + 1):
        if all(p % q for q in out if q * q <= p):
            out.append(p)
    return out


# ---- F1 to F5 -------------------------------------------------------------------------------------------------------


def facts(change: str = "") -> None:
    top = 1200
    table = {n: sizes(n) for n in range(2, top + 1)}
    table[1] = (1, 1)
    for m in range(2, top + 1):
        for k in range(2, top // m + 1):
            if gcd(m, k) == 1 or change == "any factors":
                need(table[m * k] == (table[m][0] * table[k][0], table[m][1] * table[k][1]), f"F1 at {m} * {k}")
    for p in primes(top):
        q = p
        while q <= top:
            if p % 4 == 1:
                need(table[q][0] == table[q][1], f"F2 at {q}")
            q *= p
        if p % 4 == 3:
            expected = ((p + 1) // 2, (p - 1) // 2) if change != "D(p) = (p+1)/2" else ((p + 1) // 2, (p + 1) // 2)
            need(table[p] == expected, f"F3 at {p}")
    for p in (1009, 1013, 1019, 1021, 1031, 1033):  # beyond the table: two of each class mod 4 and more
        s, d = sizes(p)
        need((s == d) if p % 4 == 1 else ((s, d) == ((p + 1) // 2, (p - 1) // 2)), f"F2 or F3 at {p}")
    nine = Fraction(2, 3) if change != "c(9) = 3/2" else Fraction(3, 2)
    need(Fraction(*table[9]) == nine and table[9] == (2, 3), "F4")
    need(table[2][0] == table[2][1] and table[4][0] == table[4][1], "F5")
    # g(p) = ln c(p) satisfies 0 < g(p) <= 2/(p - 1) <= 3/p for p = 3 mod 4: c(p) = 1 + 2/(p - 1) and 1 + x <= e^x.
    for p in primes(top):
        if p % 4 == 3:
            need(Fraction(*table[p]) == 1 + Fraction(2, p - 1) and Fraction(2, p - 1) <= Fraction(3, p), f"g({p}) bound")


# ---- the constants of section 3 --------------------------------------------------------------------------------------


def arctan_bounds(x: Fraction, terms: int) -> tuple[Fraction, Fraction]:
    """Alternating series with decreasing terms: consecutive partial sums bracket arctan(x) for 0 < x < 1."""
    partial, sums = Fraction(0), []
    for k in range(terms):
        partial += (-1) ** k * x ** (2 * k + 1) * Fraction(1, 2 * k + 1)
        sums.append(partial)
    return min(sums[-2:]), max(sums[-2:])


def pi_upper() -> Fraction:
    lo5, hi5 = arctan_bounds(Fraction(1, 5), 12)
    lo239, hi239 = arctan_bounds(Fraction(1, 239), 6)
    return 16 * hi5 - 4 * lo239


def ln_three_halves_lower(terms: int = 3) -> Fraction:
    """ln((1 + x)/(1 - x)) = 2 (x + x^3/3 + x^5/5 + ...), all terms positive; x = 1/5 gives ln(3/2)."""
    x = Fraction(1, 5)
    return 2 * sum(x ** (2 * k + 1) * Fraction(1, 2 * k + 1) for k in range(terms))


Y = 100
E = [2, 3] + [p for p in primes(Y) if p % 4 == 3 and p >= 7]


def delta_lower(change: str = "") -> Fraction:
    """(6/pi^2) prod_{p in E} p/(p + 1), the density of the squarefree m with no prime factor in E, from below."""
    pi = pi_upper()
    need(Fraction(314159, 100000) < pi < Fraction(3141593, 1000000), "the bound on pi is not tight enough to be useful")
    product = Fraction(1)
    for p in E:
        product *= Fraction(p, p + 1) if change != "p/(p-1)" else Fraction(p, p - 1)
    return Fraction(6, 1) * Fraction(1, pi * pi) * product  # 6/pi^2 > 6/pi_upper^2


def construction(change: str = "") -> None:
    delta = delta_lower()
    y = Y if change != "y = 50" else 50
    need(delta > Fraction(19, 100), f"delta > 0.19 (delta >= {decimal(delta)})")
    log15 = ln_three_halves_lower(3 if change != "ln 1.5 as 2/5" else 1)
    markov = Fraction(3, y) * Fraction(1, log15)  # the proportion bound 3/(y ln 1.5)
    need(markov <= Fraction(74, 1000), f"3/(y ln 1.5) <= 0.074 (it is at most {decimal(markov)})")
    need((delta - Fraction(74, 1000)) * Fraction(1, 9) > Fraction(12, 1000), "lower density > 0.012")
    # sum over primes p > y of 1/p^2 <= sum_{k > y} 1/k^2 <= 1/y: the partial sums stay below 1/y - 1/K
    total = Fraction(0)
    for k in range(Y + 1, 3000):
        total += Fraction(1, k * k)
        need(total <= Fraction(1, Y) - Fraction(1, k), f"tail of sum 1/k^2 at K = {k}")


def density_of_m(change: str = "") -> None:
    """The set M and the Markov step, for m up to X, with c(9m) from F1 to F4 and the rational upper bound h~ of h."""
    x_top = 60000
    log15 = ln_three_halves_lower()
    small = set(E)
    spf = list(range(x_top + 1))
    for p in range(2, x_top + 1):
        if spf[p] == p:
            for m in range(p * p, x_top + 1, p):
                if spf[m] == m:
                    spf[m] = p
    in_m, good, h_sum = 0, 0, Fraction(0)
    for m in range(1, x_top + 1):
        factors, rest, square_free = [], m, True
        while rest > 1:
            p = spf[rest]
            rest //= p
            if rest % p == 0:
                square_free = False
                break
            factors.append(p)
        if not square_free or any(p in small for p in factors):
            continue
        in_m += 1
        h_tilde = sum(Fraction(3, p) for p in factors if p % 4 == 3)
        h_sum += h_tilde
        ratio = Fraction(2, 3)
        for p in factors:
            if p % 4 == 3:
                ratio *= Fraction(p + 1, p - 1) if change != "inverse ratio" else Fraction(p - 1, p + 1)
        if h_tilde < log15:
            need(ratio < 1, f"h~(m) < ln 1.5 but c(9m) >= 1 at m = {m}")
        if ratio < 1:
            good += 1
        if 9 * m <= 3600:  # c(9m) from the definition
            need(c(9 * m) == ratio, f"c(9m) by F1 to F4 at m = {m}")
    need(h_sum <= 3 * Fraction(x_top, Y), "sum of h~ over M up to X is at most 3X/y")
    delta = delta_lower(change)
    # finite-X sanity checks, not part of the proof: M has about delta X members, and the good m are at least (delta - 0.074) X
    need(abs(in_m - delta * x_top) < Fraction(x_top, 100), f"#M up to X = {in_m}, delta X = {decimal(delta * x_top, 0)}")
    need(good >= (delta - Fraction(74, 1000)) * x_top, f"#{{m in M : c(9m) < 1}} = {good}")


SECTIONS = {
    "F1 to F5": (facts, ["any factors", "D(p) = (p+1)/2", "c(9) = 3/2"]),
    "delta and 0.074": (construction, ["ln 1.5 as 2/5", "y = 50"]),
    "the set M": (density_of_m, ["inverse ratio", "p/(p-1)"]),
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
