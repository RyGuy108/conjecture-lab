"""Check the finite input and the uniform gap for the antiferromagnetic Potts model, for every w in an interval.

Run from the repo root:
    uv run python problems/four_colour_torus_decay/verify_potts.py                 # records that are recomputed in full
    uv run python problems/four_colour_torus_decay/verify_potts.py PATH            # one record, e.g. a control
    uv run python problems/four_colour_torus_decay/verify_potts.py --full [PATH]   # every coefficient; hours for q = 4 from w = 0

A colouring has weight w^(number of edges whose ends have the same colour). Z(n,m;w) is the total
weight of the q-colourings of the torus C_n x C_m, where C_2 has a double edge. N_h(w) is the total
weight for C_2N x P_h, with N the seed size and P_h the path on h vertices. Both are polynomials in w with
nonnegative integer coefficients. A record holds q, w0, N, h, the polynomials and five constants. In
exact integers and fractions:

1. CELLS (PROOF_POTTS.md, Lemma 5). A polynomial with coefficients >= 0 does not decrease on [0,1].
   So on a cell [a,b] a product of such polynomials is at least its value at a and at most its value
   at b. [w0,1] is cut into dyadic cells, by halving, until on each cell the value at a of the side
   that must be large beats the value at b of the other side. This proves for all w in [w0,1]
       q_N = 1 - Z(2N,2N)/Z(N,2N)^2 <= q_seed   through Z(2N,2N) >= (N_h/N_(h-2))^N,
       p_N = 1 - Z(N,2N)/Z(N,N)^2 <= p_seed,
       Z(W,2N) (1 + g^N) >= Z(W,N)^2   for the widths 2 <= W < N, g the claimed gap.
2. RECURSION AND WIDTHS (Lemmas 3, 4 and 6 to 9): the bounds for N, 2N, 4N, ... and the gap for every
   range [M,2M] of widths, down to a tail that a closed form covers.
3. POLYNOMIALS. All coefficients are recomputed when the work, (orbits of states) x (states) x (vertices),
   is at most WORK. For a larger polynomial only its values at w = 0, 1 and 2 are recomputed, and a line
   that starts with NOTE says so: this tests the recorded coefficients and does not prove them.
   crosscheck_potts.c computed all of them outside CI (RESULT.md). With --full nothing is left out.

The step from the inequalities to all widths is the written proof in PROOF_POTTS.md. Decay on tori,
the limit and uniqueness are not checked here.
"""

from __future__ import annotations

import gzip
import itertools
import json
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).parent
RECORDED = [HERE.joinpath(f"potts_{name}.json.gz") for name in ("q4_upper", "q3_upper", "q5")]
WORK = 45_000_000  # polynomials up to this much work are run with all coefficients
DEPTH = 60  # cells are never halved below 2^-60
KEYS = {"q", "w0", "seed", "height", "ring", "path", "q_seed", "p_seed", "gap_even", "gap_all", "decay"}
Poly = list[int]


class Rejected(Exception):
    pass


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Rejected(message)


# ---------- the polynomials, from the definition ----------


def orbit_starts(q: int, m: int, cyclic: bool) -> list[tuple[int, int]]:
    """(state, size) for one state of each orbit of colour permutations and symmetries of the cycle or path.
    A state is the integer with base-q digits s_0 s_1 ... s_(m-1), s_0 the leading one."""
    places = [tuple(range(m)), tuple(range(m - 1, -1, -1))]
    if cyclic:
        places = sorted({p[r:] + p[:r] for p in places for r in range(m)})
    weights = [q ** (m - 1 - i) for i in range(m)]
    recolourings = list(itertools.permutations(range(q)))
    seen = bytearray(q**m)
    starts = []
    for number, s in enumerate(itertools.product(range(q), repeat=m)):
        if not seen[number]:
            orbit = {sum(c[s[i]] * x for i, x in zip(p, weights, strict=True)) for p in places for c in recolourings}
            for x in orbit:
                seen[x] = 1
            starts.append((number, len(orbit)))
    need(sum(size for _, size in starts) == q**m, "orbits do not partition the states")
    return starts


def closed_walks(q: int, m: int, cyclic: bool, lengths: tuple[int, ...], shift: int | None, batch: int) -> dict[int, int]:
    """tr A^n for the even n in lengths, at w = 2^shift, or at w = 0 if shift is None.

    A = D^(1/2) B D^(1/2) on the q^m states of a cycle or path with m sites, D = w^(equal neighbours in
    the state), B(s,t) = w^(#i with s_i = t_i). So tr A^n is the total weight of C_n x C_m or C_n x P_m. As A
    is symmetric, tr A^(2k) = sum over s of |A^k e_s|^2 = sum over s, t of D(s) D(t) y(t)^2 with
    y = B (D B)^(k-1) e_s, and the sum over s needs one s from each orbit (Lemma 1). Several start vectors are
    held side by side in one integer, in fields wide enough for every sum that occurs, so no carry passes
    between fields."""
    bonds = [(i, i + 1) for i in range(m - 1)] + ([(m - 1, 0)] if cyclic else [])
    equal = [sum(s[i] == s[j] for i, j in bonds) for s in itertools.product(range(q), repeat=m)]
    w = 0 if shift is None else 1 << shift
    steps = max(lengths) // 2
    # an entry after k rounds is at most (q - 1 + w)^(m k) w^(bonds (k-1)), the sum of q old values at most q + w times it
    width = ((q + w) ** (m * steps + 1) * max(w, 1) ** (len(bonds) * steps)).bit_length() // 8 + 1
    starts = orbit_starts(q, m, cyclic)
    part = q ** (m - 1)
    result = {n: 0 for n in lengths}
    for first in range(0, len(starts), batch):
        block = starts[first : first + batch]
        vector = [0] * q**m
        for j, (s, _) in enumerate(block):
            vector[s] = 1 << (8 * width * j)
        for k in range(1, steps + 1):
            for _ in range(m):
                # Take off the first site and write its new colour c as the last site: the new value is
                # the sum over the old colours, with weight w instead of 1 for the old colour c.
                old = [vector[c * part : (c + 1) * part] for c in range(q)]
                total = [sum(x) for x in zip(*old, strict=True)]
                for c in range(q):
                    if shift is None:
                        vector[c::q] = [t - x for t, x in zip(total, old[c], strict=True)]
                    else:
                        vector[c::q] = [t - x + (x << shift) for t, x in zip(total, old[c], strict=True)]
            if 2 * k in result:
                sums = [[0] * (len(bonds) + 1) for _ in block]  # by the number of equal neighbours in t
                for y, e in zip(vector, equal, strict=True):
                    if len(block) == 1:
                        sums[0][e] += y * y
                    elif y:
                        data = y.to_bytes(width * len(block), "little")
                        for j, row in enumerate(sums):
                            x = int.from_bytes(data[width * j : width * (j + 1)], "little")
                            row[e] += x * x
                for (s, size), row in zip(block, sums, strict=True):
                    result[2 * k] += size * w ** equal[s] * sum(x * w**e for e, x in enumerate(row))
            if k < steps:
                if shift is None:
                    vector = [0 if e else y for y, e in zip(vector, equal, strict=True)]
                else:
                    vector = [y << (shift * e) for y, e in zip(vector, equal, strict=True)]
    return result


def coefficients(q: int, m: int, cyclic: bool, lengths: tuple[int, ...]) -> dict[int, Poly]:
    """All coefficients: they are >= 0 and their sum is the value q^(m n) at w = 1, so they are the digits of
    the value at w = 2^K in base 2^K as soon as 2^K > q^(m n)."""
    shift = (q ** (m * max(lengths))).bit_length()
    shift += -shift % 8
    out = {}
    for n, value in closed_walks(q, m, cyclic, lengths, shift, 1).items():
        data = value.to_bytes(value.bit_length() // 8 + 1, "little")
        size = shift // 8
        poly = [int.from_bytes(data[i : i + size], "little") for i in range(0, len(data), size)]
        while poly and poly[-1] == 0:
            poly.pop()
        need(sum(poly) == q ** (m * n), "the value at w = 1 is not the number of colourings")
        out[n] = poly
    return out


def check_polynomials(q: int, m: int, cyclic: bool, recorded: dict[int, Poly], full: bool) -> None:
    lengths = tuple(sorted(recorded))
    name = f"{'C' if cyclic else 'P'}_{m}"
    work = len(orbit_starts(q, m, cyclic)) * q**m * m * max(lengths)
    if full or work <= WORK:
        need(coefficients(q, m, cyclic, lengths) == recorded, f"{name}: a coefficient is wrong")
        print(f"q = {q}, {name}: all coefficients recomputed", flush=True)
        return
    for shift in (None, 1):
        found = closed_walks(q, m, cyclic, lengths, shift, 256)
        for n, poly in recorded.items():
            value = poly[0] if shift is None else sum(c << i for i, c in enumerate(poly))
            need(value == found[n], f"{name}: wrong value at w = {0 if shift is None else 2}")
    print(f"NOTE: q = {q}, {name}: only the values at w = 0, 1, 2 were recomputed, not every coefficient", flush=True)


# ---------- inequalities for all w in an interval ----------


def value(poly: Poly, a: int, k: int) -> int:
    """poly(a/2^k) * 2^(k deg)."""
    v = 0
    scale = 0
    for c in reversed(poly):
        v = v * a + (c << scale)
        scale += k
    return v


def on_interval(
    large: list[tuple[Poly, int]], small: list[tuple[Poly, int]], factor: Fraction, w0: Fraction, name: str
) -> int:
    """prod large_i(w)^e_i >= factor * prod small_j(w)^f_j for all w in [w0,1]; returns the number of cells.
    All coefficients are >= 0 (checked when the record is read), so every factor is nondecreasing."""

    def product(side: list[tuple[Poly, int]], a: int, k: int) -> tuple[int, int]:
        v, scale = 1, 0
        for poly, e in side:
            v *= value(poly, a, k) ** e
            scale += k * (len(poly) - 1) * e
        return v, scale

    k0 = w0.denominator.bit_length() - 1
    need(w0.denominator == 1 << k0 and 0 <= w0 < 1, "w0 must be a dyadic number in [0,1)")
    todo = [(j, k0) for j in range((1 << k0) - 1, w0.numerator - 1, -1)]  # the cells [j/2^k, (j+1)/2^k]
    cells = 0
    reached = Fraction(w0)
    while todo:
        a, k = todo.pop()
        low, low_scale = product(large, a, k)
        high, high_scale = product(small, a + 1, k)
        if factor.denominator * low << high_scale >= factor.numerator * high << low_scale:
            need(reached == Fraction(a, 1 << k), "cells do not fit together")
            reached = Fraction(a + 1, 1 << k)
            cells += 1
        else:
            need(k < DEPTH, f"{name}: not shown near w = {a}/2^{k}")
            # if the inequality fails at the point a/2^k itself, no cell that starts there can work
            here, scale = product(small, a, k)
            need(factor.denominator * low << scale >= factor.numerator * here << low_scale, f"{name}: false at w = {a}/2^{k}")
            todo += [(2 * a + 1, k + 1), (2 * a, k + 1)]
    need(reached == 1, "cells do not reach 1")
    return cells


# ---------- all widths ----------


def f(u: Fraction) -> Fraction:
    return Fraction(u * u, 2 * (1 - u) ** 2)


def up(x: Fraction) -> Fraction:
    """x rounded up to a multiple of 10^-30."""
    return Fraction(-(-x.numerator * 10**30 // x.denominator), 10**30)


def ratio_ok(purity: Fraction, power: int, gap: Fraction) -> bool:
    """Lemma 3: purity 1 - u > 1/2 of the weights |lambda|^power gives |lambda/L|^power <= u/(1-u)."""
    u = 1 - purity
    return u < Fraction(1, 2) and Fraction(u, 1 - u) <= gap**power


def check_widths(seed: int, q: Fraction, p: Fraction, gap_even: Fraction, gap_all: Fraction, decay: Fraction) -> int:
    level = seed
    while True:
        need(2 * q < 1 and 2 * p < 1 and f(q) < 1, "the recursion does not start")
        q_next, p_next = up(f(1 - (1 - f(q)) * (1 - q) ** 2)), up(f(q))
        # even widths in [level, 2 level] (Lemma 6)
        need(ratio_ok((1 - q) * (1 - p) ** 2, level, gap_even), f"gap_even fails for even W in [{level}, {2 * level}]")
        # all widths in [level, 2 level] (Lemma 7b); at the seed the Rayleigh bound gives x = 1 - q
        x = 1 - q if level == seed else (1 - q) * (1 - p_next)
        s = (Fraction(1, x) - 1) * Fraction(1, 2)
        need(s < 1, "residual sum")
        need(ratio_ok(x * (1 - s) * (1 - p) ** 2, level, gap_all), f"gap_all fails for W in [{level}, {2 * level}]")
        if level > seed and q <= Fraction(1, 1000):
            break
        need(q_next < q, "the recursion does not decrease")
        level, q, p = 2 * level, q_next, p_next
    # the tail (Lemma 8), widths >= 2 level
    y = Fraction(21, 10) * q
    need(p <= y, "the tail lemma does not apply")
    need(y <= gap_even**level, "gap_even fails in the tail")
    need(y <= gap_all**level and 2 * y**2 <= gap_all ** (2 * level), "gap_all fails in the tail")
    # Lemma 9 with the rate `decay` = a: y <= exp(-4 a level) and gap_all <= exp(-2 a). As e < 11/4 it is
    # enough that y (11/4)^(4 a level) <= 1 and gap_all (11/4)^(2 a) <= 1.
    e = Fraction(11, 4)
    top, bottom = decay.numerator, decay.denominator
    need(y**bottom * e ** (4 * top * level) <= 1, "the decay rate of Lemma 9 fails (level)")
    need(gap_all**bottom * e ** (2 * top) <= 1, "the decay rate of Lemma 9 fails (gap)")
    return level


# ---------- the record ----------


def fraction(x: object, name: str) -> Fraction:
    need(isinstance(x, list) and len(x) == 2 and all(type(v) is int and v >= 0 for v in x), f"{name}: a pair of integers")
    need(0 <= x[0] < x[1], f"{name}: must be in [0,1)")  # type: ignore[index]
    return Fraction(x[0], x[1])  # type: ignore[index]


def polynomial(x: object, name: str) -> Poly:
    need(isinstance(x, list) and len(x) > 1, f"{name}: a list of coefficients is needed")
    need(all(type(c) is int and c >= 0 for c in x), f"{name}: coefficients must be integers >= 0")  # type: ignore[union-attr]
    need(x[-1] > 0, f"{name}: zero leading coefficient")  # type: ignore[index]
    return x  # type: ignore[return-value]


def show(x: Fraction) -> str:
    return f"{x.numerator}/{x.denominator}" if x.denominator > 1 else str(x.numerator)


def check(data: object, full: bool) -> list[str]:
    need(isinstance(data, dict) and set(data) == KEYS, "wrong keys")
    q, seed, height = data["q"], data["seed"], data["height"]  # type: ignore[index]
    need(all(type(x) is int for x in (q, seed, height)), "q, seed and height must be integers")
    need(3 <= q <= 5 and 4 <= seed <= 8 and seed % 2 == 0, "q or seed out of range")
    need(5 <= height <= 9 and height % 2 == 1, "the height must be odd")
    w0 = fraction(data["w0"], "w0")  # type: ignore[index]
    q_seed, p_seed, gap_even, gap_all, decay = (
        fraction(data[k], k) for k in ("q_seed", "p_seed", "gap_even", "gap_all", "decay")  # type: ignore[index]
    )
    need(q > 3 or w0 > 0, "q = 3 needs w0 > 0")
    need(decay > 0 and gap_even <= gap_all, "constants")
    ring, path = data["ring"], data["path"]  # type: ignore[index]
    need(isinstance(ring, dict) and list(ring) == [str(w) for w in range(2, seed + 1)], "ring widths must be 2..seed")
    need(isinstance(path, dict) and list(path) == [str(height - 2), str(height)], "path heights must be h-2, h")
    short, long = str(seed), str(2 * seed)
    z: dict[int, dict[int, Poly]] = {}
    for name, pair in ring.items():
        need(isinstance(pair, dict) and list(pair) == [short, long], f"ring {name}: wrong lengths")
        z[int(name)] = {int(n): polynomial(pair[n], f"Z({name},{n})") for n in pair}
    strip = {int(h): polynomial(path[h], f"N_{h}") for h in path}
    # the degree is the number of edges (all colours equal), the value at w = 1 the number of colourings
    for m, pair in z.items():
        need(all(len(poly) == 2 * m * n + 1 for n, poly in pair.items()), f"ring {m}: wrong degree")
        need(all(sum(poly) == q ** (m * n) for n, poly in pair.items()), f"ring {m}: wrong value at w = 1")
    for h, poly in strip.items():
        need(len(poly) == 2 * seed * (2 * h - 1) + 1, f"path {h}: wrong degree")
        need(sum(poly) == q ** (2 * seed * h), f"path {h}: wrong value at w = 1")

    a, b = z[seed][seed], z[seed][2 * seed]
    cells_q = on_interval([(strip[height], seed)], [(strip[height - 2], seed), (b, 2)], 1 - q_seed, w0, "q_seed")
    cells_p = on_interval([(b, 1)], [(a, 2)], 1 - p_seed, w0, "p_seed")
    print(f"q = {q}: {cells_q} and {cells_p} cells for the seed", flush=True)
    for m in range(2, seed):
        gap = gap_even if m % 2 == 0 else gap_all
        on_interval([(z[m][2 * seed], 1)], [(z[m][seed], 2)], Fraction(1, 1 + gap**seed), w0, f"gap at W = {m}")
    last = check_widths(seed, q_seed, p_seed, gap_even, gap_all, decay)
    print(f"q = {q}: widths up to {2 * last} by ranges, larger ones by the tail lemma", flush=True)

    for m in sorted(z):
        check_polynomials(q, m, True, z[m], full)
    for h in sorted(strip):
        check_polynomials(q, h, False, {2 * seed: strip[h]}, full)

    where = f"{show(w0)} <= w <= 1"
    ratio = f"|lambda_2(T_W)|/lambda_1(T_W) for the q = {q} Potts model"
    return [
        f"sup over {where} of 1 - Z({2 * seed},{2 * seed};w)/Z({seed},{2 * seed};w)^2 for q = {q} <= {show(q_seed)}",
        f"sup over {where} of 1 - Z({seed},{2 * seed};w)/Z({seed},{seed};w)^2 for q = {q} <= {show(p_seed)}",
        f"sup over {where} and W >= 2 of {ratio} <= {show(gap_all)}",
        f"sup over {where} and even W >= 2 of {ratio} <= {show(gap_even)}",
    ]


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    full = "--full" in args
    paths = [Path(x) for x in args if x != "--full"] or RECORDED
    for path in paths:
        try:
            raw = path.read_bytes()
            claims = check(json.loads(gzip.decompress(raw) if path.suffix == ".gz" else raw), full)
        except (Rejected, OSError, ValueError, EOFError) as error:
            print(f"REJECTED {path}: {error}", file=sys.stderr)
            return 1
        for claim in claims:
            print(f"CLAIM: {claim}")
        print(f"OK {path}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
