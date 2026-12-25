"""Check the finite input and the uniform gap bounds for the row transfer matrices of 4-colourings.

Run from the repo root:
    uv run python problems/four_colour_torus_decay/verify.py            # the recorded result
    uv run python problems/four_colour_torus_decay/verify.py PATH       # another input, e.g. a control

T_W is the 0/1 matrix on proper 4-colourings of the cycle C_W (C_2 is one edge), T_W(s,t) = 1 iff
s_i != t_i for all i. Z(n,W) = tr T_W^n counts the proper 4-colourings of the torus Z_n x Z_W, and
N_h counts those of C_16 x P_h (P_h the path on h vertices). What is done, in exact integers:

1. COUNTS. Z(W,8), Z(W,16) for W = 2..8 and N_5, N_7 are computed here from nothing and compared
   with the record. For a symmetric 0/1 matrix A on words, tr A^(2k) is the sum over starting words
   s of |A^k e_s|^2; words in one orbit of the symmetry group (colour permutations; reversal; for
   cycles, rotations) give equal terms (PROOF.md, Lemma 1), so one word per orbit is enough. One
   Python integer holds the entries for all starting words side by side, in fields wide enough that
   no carry can occur. N_h is the trace of the 16th power of the matrix for columns of length h.
   No floating point, no reduction modulo primes.
2. RECURSION (PROOF.md, Lemmas 2 to 4). With f(u) = u^2/(2(1-u)^2), the recorded q_N, p_N for
   N = 8, 16, 32, 64, 128 are upper bounds for q_N = 1 - Z(2N,2N)/Z(N,2N)^2 and
   p_N = 1 - Z(2N,N)/Z(N,N)^2: the first pair follows from the counts, each later one from
   p_2N <= f(q_N) and q_2N <= f(1 - (1 - f(q_N))(1 - q_N)^2).
3. GAP (PROOF.md, Lemmas 5 to 7). |lambda| <= gap * lambda_1 for every other eigenvalue lambda of
   T_W: widths 2 to 8 from the counts, 9 to 32 and the doubling ranges up to 256 from the bounds of
   step 2, and all larger widths from the closed-form tail, whose hypotheses are checked here.

The step from these inequalities to all W is the written proof in PROOF.md. The decay, limit and
uniqueness theorems (B, C, D there) are not checked by this script.
"""

from __future__ import annotations

import itertools
import json
import sys
from fractions import Fraction
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
COLOURS = 4
SCALES = [8, 16, 32, 64, 128]


class Rejected(Exception):
    pass


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Rejected(message)


# ---------- counting ----------


def words(length: int, cyclic: bool) -> list[tuple[int, ...]]:
    pairs = [(i, i + 1) for i in range(length - 1)] + ([(length - 1, 0)] if cyclic else [])
    return [s for s in itertools.product(range(COLOURS), repeat=length) if all(s[i] != s[j] for i, j in pairs)]


def orbits(states: list[tuple[int, ...]], cyclic: bool) -> list[tuple[tuple[int, ...], int]]:
    """One word from each orbit, with the size of the orbit."""
    length = len(states[0])
    places = [tuple(range(length)), tuple(range(length - 1, -1, -1))]
    if cyclic:
        places = [p[r:] + p[:r] for p in places for r in range(length)]
    recolourings = list(itertools.permutations(range(COLOURS)))
    seen: set[tuple[int, ...]] = set()
    out = []
    for s in states:
        if s not in seen:
            orbit = {tuple(c[s[i]] for i in p) for p in places for c in recolourings}
            seen |= orbit
            out.append((s, len(orbit)))
    need(seen == set(states) and sum(size for _, size in out) == len(states), "orbits do not partition the words")
    return out


def code(s: tuple[int, ...]) -> int:
    value = 0
    for x in s:
        value = COLOURS * value + x
    return value


def traces(length: int, cyclic: bool, powers: tuple[int, ...]) -> dict[int, int]:
    """tr A^m for the even m in powers, A(s,t) = 1 iff s_i != t_i for all i, on proper words."""
    states = words(length, cyclic)
    proper = bytearray(COLOURS**length)
    for s in states:
        proper[code(s)] = 1
    starts = orbits(states, cyclic)
    steps = max(powers) // 2
    # An entry of A^k e_s is at most 3^(k*length); the sums below are at most 4 times that.
    width = (4 * 3 ** (steps * length)).bit_length() + 1
    field = (1 << width) - 1
    vector = [0] * COLOURS**length
    for j, (s, _) in enumerate(starts):
        vector[code(s)] = 1 << (width * j)
    quarter = COLOURS ** (length - 1)
    result = {}
    for k in range(1, steps + 1):
        for _ in range(length):
            # Replace the first site by a new one, written as the last site; after `length` rounds
            # the sites are back in order. New value for colour c: the sum over the old colours != c.
            new: list[int] = []
            extend = new.extend
            for a, b, c, d in zip(
                vector[:quarter],
                vector[quarter : 2 * quarter],
                vector[2 * quarter : 3 * quarter],
                vector[3 * quarter :],
                strict=True,
            ):
                total = a + b + c + d
                extend((total - a, total - b, total - c, total - d))
            vector = new
        vector = [v if ok else 0 for v, ok in zip(vector, proper, strict=True)]
        if 2 * k in powers:
            squares = [0] * len(starts)
            for v in vector:
                j = 0
                while v:
                    x = v & field
                    squares[j] += x * x
                    v >>= width
                    j += 1
            result[2 * k] = sum(size * x for (_, size), x in zip(starts, squares, strict=True))
    return result


# ---------- the record ----------


def integer(x: object, name: str) -> int:
    need(type(x) is int and x > 0, f"{name}: a positive integer is needed")
    return x  # type: ignore[return-value]


def fraction(x: object, name: str) -> Fraction:
    need(isinstance(x, list) and len(x) == 2, f"{name}: a pair [numerator, denominator] is needed")
    value = Fraction(integer(x[0], name), integer(x[1], name))  # type: ignore[index]
    need(value < 1, f"{name}: must be below 1")
    return value


def f(u: Fraction) -> Fraction:
    return Fraction(u * u, 2 * (1 - u) ** 2)


def ratio_ok(u: Fraction, power: int, gap: Fraction) -> bool:
    """Purity >= 1 - u of the weights |lambda|^power gives |lambda/lambda_1|^power <= u/(1-u)."""
    return 0 <= u < Fraction(1, 2) and Fraction(u, 1 - u) <= gap**power


def check(data: object) -> list[str]:
    need(isinstance(data, dict), "the record must be an object")
    need(set(data) == {"counts", "small", "chain", "gap_even", "gap_all"}, "wrong keys")
    counts, small, chain = data["counts"], data["small"], data["chain"]
    need(isinstance(counts, dict) and set(counts) == {"Z_8_8", "Z_8_16", "N_5", "N_7"}, "wrong count keys")
    z88, z816, n5, n7 = (integer(counts[k], k) for k in ("Z_8_8", "Z_8_16", "N_5", "N_7"))
    need(isinstance(small, list) and all(isinstance(r, dict) and set(r) == {"W", "Z8", "Z16"} for r in small), "small")
    need([integer(r["W"], "W") for r in small] == list(range(2, 9)), "small widths must be 2..8 in order")
    need(isinstance(chain, list) and all(isinstance(r, dict) and set(r) == {"N", "q", "p"} for r in chain), "chain")
    need([integer(r["N"], "N") for r in chain] == SCALES, f"the chain must have N = {SCALES}")
    gap_all, gap_even = fraction(data["gap_all"], "gap_all"), fraction(data["gap_even"], "gap_even")

    # 1. The counts.
    for r in small:
        w = r["W"]
        found = traces(w, True, (8, 16))
        need(integer(r["Z8"], "Z8") == found[8], f"Z({w},8) is {found[8]}")
        need(integer(r["Z16"], "Z16") == found[16], f"Z({w},16) is {found[16]}")
        if w == 8:
            need(z88 == found[8], f"Z(8,8) is {found[8]}")
            need(z816 == found[16], f"Z(8,16) is {found[16]}")
    for h, recorded in ((5, n5), (7, n7)):
        found_h = traces(h, False, (16,))[16]
        need(recorded == found_h, f"N_{h} is {found_h}")

    # 2. The recursion. lambda_1(T_16)^2 >= N_7/N_5 (Rayleigh quotient), Z(16,16) >= lambda_1^16.
    growth = Fraction(n7, n5)
    q = [fraction(r["q"], f"q_{r['N']}") for r in chain]
    p = [fraction(r["p"], f"p_{r['N']}") for r in chain]
    need(q[0] >= 1 - Fraction(growth**8, z816**2), "q_8 is below what the counts give")
    need(p[0] >= 1 - Fraction(z816, z88**2), "p_8 is below what the counts give")
    for k in range(len(SCALES) - 1):
        need(p[k + 1] >= f(q[k]), f"p_{SCALES[k + 1]} is below f(q_{SCALES[k]})")
        need(q[k + 1] >= f(1 - (1 - f(q[k])) * (1 - q[k]) ** 2), f"q_{SCALES[k + 1]} is below the recursion")

    # 3a. Widths 2..8: purity of the weights |lambda|^8 of T_W.
    for r in small:
        u = 1 - Fraction(r["Z16"], r["Z8"] ** 2)
        need(ratio_ok(u, 8, gap_all), f"gap_all fails at W = {r['W']}")
        if r["W"] % 2 == 0:
            need(ratio_ok(u, 8, gap_even), f"gap_even fails at W = {r['W']}")
    # 3b. Even widths N..2N, N = 8..128 (Lemma 5).
    for n, qn, pn in zip(SCALES, q, p, strict=True):
        need(ratio_ok(1 - (1 - qn) * (1 - pn) ** 2, n, gap_even), f"gap_even fails for W in [{n}, {2 * n}]")
    # 3c. All widths 8..16 and 16..32, weights |lambda|^8 (Lemma 6, exact input at N = 8).
    s, t = Fraction(z816, growth**4) - 1, Fraction(p[0], 1 - p[0])
    need(0 <= s < 1 and t < 1, "residual sums at N = 8 are not below 1")
    for k in (1, 2):
        purity = (1 - q[0]) ** k * Fraction(1 - s**k, (1 + t**k) ** 2)
        need(ratio_ok(1 - purity, 8, gap_all), f"gap_all fails for W in [{8 * k}, {16 * k}]")
    # 3d. All widths N..2N, N = 32, 64, 128 (Lemma 6).
    for n, qn, pn in zip(SCALES[2:], q[2:], p[2:], strict=True):
        purity = (1 - qn) * (1 - 2 * qn) * (1 - pn) ** 4
        need(ratio_ok(1 - purity, n, gap_all), f"gap_all fails for W in [{n}, {2 * n}]")
    # 3e. All widths >= 256: the closed-form tail (Lemma 7) with y = (21/10) q_128.
    y = Fraction(21, 10) * q[-1]
    need(q[-1] <= Fraction(1, 1000) and p[-1] <= y, "the tail lemma does not apply at N = 128")
    need(y <= gap_even**128, "gap_even fails in the tail")
    need(y <= gap_all**128 and 2 * y**2 <= gap_all**256, "gap_all fails in the tail")
    # Used in PROOF.md, Lemma 8: y <= exp(-128 * 6/100). As e < 11/4, y^25 (11/4)^192 <= 1 is enough.
    need(y**25 * Fraction(11, 4) ** 192 <= 1, "the decay rate used in Lemma 8 fails")

    lam = "sup over W >= 2 of |lambda_2(T_W)|/lambda_1(T_W)"
    lam_even = "sup over even W >= 2 of |lambda_2(T_W)|/lambda_1(T_W)"
    return [
        f"Z(8,8) = {z88}",
        f"Z(8,16) = {z816}",
        f"N(16,5) = {n5}",
        f"N(16,7) = {n7}",
        f"{lam} <= {gap_all}",
        f"{lam_even} <= {gap_even}",
    ]


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        claims = check(json.loads(path.read_text()))
    except (Rejected, OSError, ValueError) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    for claim in claims:
        print(f"CLAIM: {claim}")
    print(f"OK {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
