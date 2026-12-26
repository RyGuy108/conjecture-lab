"""Least period and distinctness of the seventeen orbits of three_body_orbit_proofs: a reviewer's check (account D).

Written by the reviewer (`claude-fable-5-2`) on 2026-12-25. It loads nothing from `problems/`; it reads result.json and
second_proof/SUMMARY.txt as data, and uses the integrator of the reviewer's earlier program in this folder.

Two parts, of different strength.

1. `J` (exact rational interval arithmetic, no floating point). For each orbit of result.json it encloses
   J = T |E|^(3/2), E = -(1/r12 + 1/r13 + 1/r23) the energy of the three unit masses at rest at (x, y), (-1/2, 0),
   (1/2, 0), for every x, y within 2^-90 of the recorded values and every T within 2^-88 of the recorded T (the
   boxes of verify.py: T/2 or T/4 within 2^-90). It then tests that the seventeen intervals are pairwise disjoint and
   that the value printed in SUMMARY.txt lies within 10^-11 of each interval. J does not change under rotation,
   reflection, relabelling, time shift, time reversal and scaling, PROVIDED T is the least period. So this part
   proves: if the recorded periods are the least ones, no two of the orbits agree up to those symmetries.

2. `K` (EVIDENCE ONLY: a Taylor integration in fixed-point integers without error bounds). Lemma P of
   second_proof/NOTES.md gives the least period from two facts: the kinetic energy K is positive strictly between
   time 0 and the time Theta of the symmetry test (T/2 for the brake test, T/4 for the reflection tests), and the
   configuration at T/2 differs from the one at 0. This part integrates from the recorded seed, samples K at 600
   equally spaced times up to Theta, refines every local minimum of the samples by a ternary search, and prints the
   least value found; and it prints how far the bodies at T/2 are from where they were at time 0.
   It asks for a least K above 10^-8 and a distance above 10^-8 (a time of rest strictly inside would give a K
   of the size of the rounding, far below that).

Run:  python3 docs/review-d/three_body_orbit_proofs_fable_period.py            both parts
      python3 docs/review-d/three_body_orbit_proofs_fable_period.py --self-test  wrong inputs that must be noticed
"""

import importlib.util
import json
import sys
from fractions import Fraction
from math import isqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
FOLDER = HERE.parents[1] / "problems" / "three_body_orbit_proofs"
BITS = 400  # resolution of the rounded square roots


def load_integrator():
    spec = importlib.util.spec_from_file_location("orbits_check", HERE / "three_body_orbit_proofs_check.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# ---- intervals of rationals --------------------------------------------------------------------------------


class Iv:
    """A closed interval [lo, hi] of rationals; every operation returns an interval that contains the true set."""

    def __init__(self, lo, hi=None):
        self.lo = Fraction(lo)
        self.hi = Fraction(lo if hi is None else hi)
        assert self.lo <= self.hi

    def __add__(self, other):
        other = other if isinstance(other, Iv) else Iv(other)
        return Iv(self.lo + other.lo, self.hi + other.hi)

    def __mul__(self, other):
        other = other if isinstance(other, Iv) else Iv(other)
        products = [a * b for a in (self.lo, self.hi) for b in (other.lo, other.hi)]
        return Iv(min(products), max(products))

    def square(self):
        if self.lo >= 0:
            return Iv(self.lo**2, self.hi**2)
        if self.hi <= 0:
            return Iv(self.hi**2, self.lo**2)
        return Iv(0, max(self.lo**2, self.hi**2))

    def sqrt(self):
        assert self.lo > 0
        return Iv(root_down(self.lo), root_up(self.hi))

    def inverse(self):
        assert self.lo > 0
        return Iv(1 / self.hi, 1 / self.lo)


def root_down(q: Fraction) -> Fraction:
    """A rational at most sqrt(q)."""
    n = isqrt((q.numerator << (2 * BITS)) // q.denominator)  # floor of 2^BITS sqrt(q), since isqrt and // round down
    return Fraction(n, 1 << BITS)


def root_up(q: Fraction) -> Fraction:
    """A rational at least sqrt(q)."""
    n = isqrt(-((-q.numerator << (2 * BITS)) // q.denominator))  # the argument is the ceiling of 2^(2 BITS) q
    return Fraction(n + 1, 1 << BITS)


def invariant(x: Fraction, y: Fraction, period: Fraction, slack_xy: Fraction, slack_t: Fraction) -> Iv:
    """Enclosure of T |E|^(3/2) over the box about (x, y, T)."""
    bx, by = Iv(x - slack_xy, x + slack_xy), Iv(y - slack_xy, y + slack_xy)
    half = Fraction(1, 2)
    r12 = ((bx + half).square() + by.square()).sqrt()  # body 1 to body 2 at (-1/2, 0)
    r13 = ((bx + (-half)).square() + by.square()).sqrt()  # body 1 to body 3 at (1/2, 0)
    energy = r12.inverse() + r13.inverse() + 1  # |E|; bodies 2 and 3 are at distance 1
    return Iv(period - slack_t, period + slack_t) * energy * energy.sqrt()


def summary_values(path: Path) -> dict:
    """The column J of SUMMARY.txt, read as exact decimals."""
    lines = path.read_text().splitlines()
    column = lines[0].split().index("J=T|E|^1.5")
    out = {}
    for line in lines[1:]:
        parts = line.split()
        if len(parts) > column and parts[1] in ("brake", "syzygy", "isosceles"):
            out[parts[0]] = Fraction(parts[column])
    return out


def part_j(orbits: list, printed: dict, show: bool = True) -> bool:
    ok = True
    boxes = []
    for orb in orbits:
        rho = Fraction(1, 1 << int(orb["radius_exp"]))
        rho_t = 4 * Fraction(1, 1 << int(orb["radius_T_exp"]))
        box = invariant(Fraction(orb["x"]), Fraction(orb["y"]), Fraction(orb["T"]), rho, rho_t)
        boxes.append((box.lo, box.hi, orb["name"]))
        told = printed.get(orb["name"])
        near = told is not None and box.lo - Fraction(1, 10**11) <= told <= box.hi + Fraction(1, 10**11)
        ok &= near
        if show:
            width = box.hi - box.lo
            print(
                f"J  {orb['name']:12s} J = {int(box.lo * 10**20)} / 10^20, width below 10^{len(str(int(1 / width))) * -1 + 1}"
                f"   SUMMARY.txt: {'agrees' if near else 'DIFFERS OR MISSING'}"
            )
    boxes.sort()
    gaps = [(b[0] - a[1], a[2], b[2]) for a, b in zip(boxes, boxes[1:])]
    least = min(gaps)
    disjoint = least[0] > 0
    ok &= disjoint and len(boxes) == len(printed)
    if show:
        print(
            f"J  {len(boxes)} intervals, pairwise disjoint: {disjoint}; least gap {int(least[0] * 10**12)} / 10^12 "
            f"between {least[1]} and {least[2]}"
        )
    return ok


# ---- kinetic energy along the orbit (evidence) -------------------------------------------------------------

SAMPLES = 600


def part_k(orbits: list, lib, show: bool = True, shift: int = 0) -> bool:
    one, frac = lib.ONE, lib.P
    floor = one // 10**8
    ok = True

    def kinetic(state):
        return sum(v * v for v in state[6:]) >> (frac + 1)

    for orb in orbits:
        div = 2 if orb.get("test", "brake") == "brake" else 4
        x, y = lib.fx(Fraction(orb["x"])) + shift, lib.fx(Fraction(orb["y"]))
        theta = lib.fx(Fraction(orb["T"]) / div)
        piece = theta // SAMPLES
        track = [one, 0]
        states = [lib.start(x, y)]
        for _ in range(SAMPLES):
            states.append(lib.advance(states[-1], piece, track))
        energy = [kinetic(s) for s in states]
        last = SAMPLES if div == 4 else SAMPLES - 1  # at Theta the brake orbits are at rest
        least, where = min((energy[i], i) for i in range(1, last + 1))
        for i in range(2, last):
            if energy[i] <= energy[i - 1] and energy[i] <= energy[i + 1]:
                lo, hi = 0, 2 * piece  # ternary search for the least K between the neighbouring samples
                for _ in range(60):
                    a, b = lo + (hi - lo) // 3, hi - (hi - lo) // 3
                    if kinetic(lib.advance(states[i - 1], a, track)) <= kinetic(lib.advance(states[i - 1], b, track)):
                        hi = b
                    else:
                        lo = a
                value = kinetic(lib.advance(states[i - 1], (lo + hi) // 2, track))
                if value < least:
                    least, where = value, i
        half = states[SAMPLES] if div == 2 else lib.advance(states[SAMPLES], theta, track)
        moved = max(abs(a - b) for a, b in zip(half[:6], states[0][:6]))
        rest = max(abs(v) for v in half[6:])
        good = least > floor and moved > floor and rest < one // 10**20
        ok &= good
        if show:
            print(
                f"K  {orb['name']:12s} T/{div}: least K on the open interval {lib.sci(least)} near sample {where} of "
                f"{SAMPLES}; first sample {lib.sci(energy[1])}; at T/2 speed {lib.sci(rest)}, "
                f"a body is {lib.sci(moved)} from its place at time 0   {'OK' if good else 'FAIL'}",
                flush=True,
            )
    return ok


def self_test(orbits: list, printed: dict, lib) -> int:
    """Wrong inputs that each part must notice."""
    cases = []
    twin = [dict(o) for o in orbits]
    twin[1] = dict(twin[0], name=twin[1]["name"])  # two records of one orbit: the intervals of J meet
    cases.append(("two records of the same orbit", not part_j(twin, printed, show=False)))
    moved = dict(printed)
    moved[orbits[0]["name"]] += Fraction(1, 10**9)
    cases.append(("a printed J changed by 10^-9", not part_j(orbits, moved, show=False)))
    fewer = dict(printed)
    fewer.pop(orbits[3]["name"])
    cases.append(("a line of SUMMARY.txt missing", not part_j(orbits, fewer, show=False)))
    cases.append(("the true record", part_j(orbits, printed, show=False)))
    control = next(o for o in orbits if o["name"] == "selfdual_1")
    doubled = dict(control, T=str(2 * Fraction(control["T"])))  # twice the period: the orbit is at rest at T/2 = old T,
    cases.append(("twice the period of selfdual_1", not part_k([doubled], lib, show=False)))  # in its old place
    cases.append(("selfdual_1 as recorded", part_k([control], lib, show=False)))
    for name, noticed in cases:
        print(f"{'ok  ' if noticed else 'MISSED'} {name}")
    good = all(noticed for _, noticed in cases)
    print("self-test passed" if good else "SELF-TEST FAILED")
    return 0 if good else 1


def main(argv: list) -> int:
    orbits = json.loads((FOLDER / "result.json").read_text())["orbits"]
    printed = summary_values(FOLDER / "second_proof" / "SUMMARY.txt")
    lib = load_integrator()
    if argv == ["--self-test"]:
        return self_test(orbits, printed, lib)
    good = part_j(orbits, printed)
    good &= part_k(orbits, lib)
    print(
        "J: proved by exact intervals. K: evidence only (no error bounds). "
        + ("All tests passed." if good else "SOME TEST FAILED.")
    )
    return 0 if good else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
