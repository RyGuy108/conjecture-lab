"""Review check for the two short proofs in problems/kneser_damage_number/RESULT.md, "Notes on PROOF.md".

Run from the repo root:
    uv run python docs/review-d/kneser_damage_notes_fable_check.py
    uv run python docs/review-d/kneser_damage_notes_fable_check.py --self-test

Written for the review by account D (model claude-fable-5-2). It imports nothing from problems/ and computes everything
from the definitions, in integers and fractions:

A. The eigenvalues. For u = (x_1 - x_2)...(x_{2i-1} - x_{2i}) the sum of u(F) over the k-sets F disjoint from a k-set R is
   (-1)^i C(n-k-i, k-i) u(R), for every R (formula (5.2) of PROOF.md with Q = R); u is not zero on the k-sets.
B. These are all eigenvalues, with the multiplicities C(n, i) - C(n, i-1): the product of the A - e_i I is the zero matrix,
   and the traces of A^j, j = 0, ..., k, are the sums of the multiplicities times e_i^j.
C. The edge bound: |x|^2 = |D|(V - |D|)/V, x'(rI - A)x = the number of edges that leave D, and this is at least
   (r - lambda)|D|(V - |D|)/V, where lambda is the largest eigenvalue other than r. For the Petersen graph over all sets D.
D. Section 8 for n = 2k + 1: the second largest eigenvalue is k - 1, and the bound gives |D| >= V/2 for every set D that at
   most |D| edges leave.
"""

from __future__ import annotations

import argparse
import itertools
import random
from fractions import Fraction
from math import comb

import numpy as np


class Wrong(Exception):
    pass


def need(condition: bool, what: str) -> None:
    if not condition:
        raise Wrong(what)


def kneser(n: int, k: int) -> tuple[list[frozenset[int]], np.ndarray]:
    sets = [frozenset(c) for c in itertools.combinations(range(1, n + 1), k)]
    a = np.zeros((len(sets), len(sets)), dtype=object)
    for i, f in enumerate(sets):
        for j, g in enumerate(sets):
            if not f & g:
                a[i, j] = 1
    return sets, a


def test_function(i: int, f: frozenset[int]) -> int:
    """u(F) for u = (x_1 - x_2)(x_3 - x_4)...(x_{2i-1} - x_{2i}) at the indicator vector of F."""
    value = 1
    for pair in range(i):
        value *= (2 * pair + 1 in f) - (2 * pair + 2 in f)
    return value


def eigenvalue(n: int, k: int, i: int, shift: int = 0) -> int:
    return (-1) ** i * comb(n - k - i, k - i) + shift


def part_a(n: int, k: int, shift: int = 0) -> None:
    sets, a = kneser(n, k)
    for i in range(k + 1):
        u = np.array([test_function(i, f) for f in sets], dtype=object)
        need(any(u), f"n = {n}, k = {k}, i = {i}: u is zero on the k-sets")
        need(
            list(a.dot(u)) == list(eigenvalue(n, k, i, shift) * u),
            f"n = {n}, k = {k}, i = {i}: u is not an eigenvector with the stated eigenvalue",
        )


def part_b(n: int, k: int, shift: int = 0) -> None:
    sets, a = kneser(n, k)
    size = len(sets)
    identity = np.eye(size, dtype=object)
    values = [eigenvalue(n, k, i, shift) for i in range(k + 1)]
    need(len(set(values)) == k + 1, f"n = {n}, k = {k}: two of the numbers are equal")
    product = identity
    for value in values:
        product = product.dot(a - value * identity)
    need(not product.any(), f"n = {n}, k = {k}: the product of the A - e_i I is not zero")
    multiplicity = [comb(n, i) - (comb(n, i - 1) if i else 0) for i in range(k + 1)]
    need(sum(multiplicity) == size, "the multiplicities do not add up")
    power = identity
    for j in range(k + 1):
        need(
            sum(power[v, v] for v in range(size))
            == sum(m * e**j for m, e in zip(multiplicity, values, strict=True)),
            f"n = {n}, k = {k}: the trace of A^{j} does not fit the multiplicities",
        )
        power = power.dot(a)


def leaving(a: np.ndarray, inside: list[bool]) -> int:
    size = len(inside)
    return sum(
        1 for v in range(size) if inside[v] for w in range(size) if not inside[w] and a[v, w]
    )


def part_c(n: int, k: int, sample: int, rng: random.Random, second: int | None = None) -> None:
    """The edge bound for KG(n, k), with lambda the largest eigenvalue other than the degree (or the number given)."""
    sets, a = kneser(n, k)
    size = len(sets)
    degree = comb(n - k, k)
    lam = max(eigenvalue(n, k, i) for i in range(1, k + 1)) if second is None else second
    if size <= 10:
        subsets = [list(bits) for bits in itertools.product([False, True], repeat=size)]
    else:
        subsets = [[rng.random() < p for _ in range(size)] for p in (0.1, 0.3, 0.5, 0.8) for _ in range(sample)]
        subsets += [[v == w for v in range(size)] for w in range(3)]
        subsets += [[1 in f for f in sets], [not (f & {1, 2}) for f in sets]]
    for inside in subsets:
        d = sum(inside)
        x = [Fraction(int(b)) - Fraction(d, size) for b in inside]
        need(sum(x) == 0, "x is not orthogonal to the constant vector")
        norm = sum(c * c for c in x)
        need(norm == Fraction(d * (size - d), size), "the length of x is not as stated")
        form = degree * norm - sum(
            x[v] * x[w] for v in range(size) for w in range(size) if a[v, w]
        )
        out = leaving(a, inside)
        need(form == out, "x'(rI - A)x is not the number of edges that leave D")
        need(out >= (degree - lam) * norm, f"n = {n}, k = {k}: the edge bound fails for a set of {d} vertices")


def part_d(k: int, sample: int, rng: random.Random) -> None:
    """Section 8: degree k + 1, second largest eigenvalue k - 1, and at most |D| leaving edges force |D| >= V/2."""
    n = 2 * k + 1
    values = [eigenvalue(n, k, i) for i in range(k + 1)]
    need(values == [(-1) ** i * (k + 1 - i) for i in range(k + 1)], "the eigenvalues for n = 2k + 1 are not as stated")
    need(sorted(values)[-2:] == [k - 1, k + 1], "the second largest eigenvalue is not k - 1")
    sets, a = kneser(n, k)
    size = len(sets)
    tried = 0
    for _ in range(sample):
        # a set that few edges leave: the k-sets that meet a random set of points in a given way, and random changes
        points = set(rng.sample(range(1, n + 1), rng.randint(1, n - 1)))
        bound = rng.randint(0, k)
        inside = [len(f & points) <= bound for f in sets]
        for _ in range(rng.randint(0, 3)):
            inside[rng.randrange(size)] ^= True
        d = sum(inside)
        if d and leaving(a, inside) <= d:
            tried += 1
            need(2 * d >= size, f"k = {k}: a set with at most |D| leaving edges has fewer than V/2 vertices")
    need(tried > 0, f"k = {k}: no set with at most |D| leaving edges was tried")


def run(more: bool) -> None:
    rng = random.Random(20261226)
    cases = [(n, k) for k in (2, 3) for n in range(2 * k + 1, 2 * k + 4)] + [(9, 4)]
    if more:
        cases += [(10, 4), (11, 4), (11, 5)]
    for n, k in cases:
        part_a(n, k)
        if comb(n, k) <= 130:
            part_b(n, k)
    print(f"A, B: eigenvectors and multiplicities for (n, k) in {cases} (B up to 130 vertices)")
    for n, k in [(5, 2), (6, 2), (7, 2), (7, 3), (8, 3)]:
        part_c(n, k, 6, rng)
    print("C: the edge bound, all 1024 sets of the Petersen graph, sampled sets of KG(6,2), KG(7,2), KG(7,3), KG(8,3)")
    for k in (2, 3):
        part_d(k, 400, rng)
    print("D: n = 2k + 1, k = 2, 3: second eigenvalue k - 1; every tried set with at most |D| leaving edges has |D| >= V/2")


def self_test() -> None:
    """Each wrong statement must be noticed."""
    rng = random.Random(1)
    wrong = [
        ("eigenvalue changed by 1", lambda: part_a(7, 3, shift=1)),
        ("multiplicities with eigenvalues changed by 1", lambda: part_b(7, 3, shift=1)),
        ("edge bound with the third largest eigenvalue in place of the second", lambda: part_c(5, 2, 1, rng, second=-2)),
        ("edge bound with lambda = 0 for KG(7, 3)", lambda: part_c(7, 3, 6, rng, second=0)),
    ]
    for name, call in wrong:
        try:
            call()
        except Wrong as error:
            print(f"noticed: {name} ({error})")
        else:
            raise SystemExit(f"NOT noticed: {name}")
    print(f"self-test: {len(wrong)} wrong statements noticed")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--more", action="store_true")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return 0
    try:
        run(args.more)
    except Wrong as error:
        print(f"WRONG: {error}")
        return 1
    print("all parts hold")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
