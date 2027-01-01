"""Second checker for problems/hypergraph_ramsey_k4e_k5/upper15_certificate.json (account D, model claude-fable-5-2).

Run from the repo root:
    uv run python docs/review-d/hypergraph_ramsey_k4e_k5_fable_second_checker.py [CERTIFICATE] [--n N] [--skip-identity]

It shares no code with verify_upper.py and imports nothing from problems/; the certificate (and, for part 4, the 13-point
colouring of result.json) is read as data. All numbers that decide anything are whole numbers: numpy int64 is used only for
bit masks, indices and counts, and every product with an entry of Y is made with Python integers.

A colouring of the triples of k points is GOOD if every 4 points hold at most 2 red triples and every 5 points at least one.

 1. All good colourings of k = 3, ..., 7 points up to isomorphism. From each class on k points, all 2^C(k,2) ways to colour
    the triples at a new point are tried, and each result is tested from the definition. The name of a class is the least
    bit mask over ALL (k+1)! renamings, so two colourings get one name exactly if they are isomorphic. Controls: for
    k <= 6 the number of good colourings with named points, counted over all 2^C(k,3) colourings, equals the sum of
    k!/|Aut| over the classes; for k = 7 the sum of 7!/|Aut| equals the sum over the classes C on 6 points of
    (6!/|Aut C|) times the number of good extensions of C.
 2. For each block: the flags (every renaming of the last x points) and the matrix Y = R'R + sum of m K(a, q).
 3. For every class H on 7 points: F(H) times the common multiple, from the definition, with no use of symmetry: every
    ORDERED s-tuple theta of the 7 points that carries sigma, every pair (A, B) of x-sets away from theta, the entry
    Y[f(A), f(B)] with the weight 1/C(n - t, 7 - t), t the number of points of theta, A and B. A flag that occurs and is
    not listed is an error. The certificate is accepted if every value is negative.
 4. (unless --skip-identity) The identity of step 3 of the argument, on a real colouring: for the good colouring of 13
    points in result.json and n = 13, the sum over theta of v'Yv, computed from the vectors v, equals the sum of F over
    the 1,716 sets of 7 points; and v'K v = 2 T^2 (a.v - q)(a.v - q - 1) for every cut. Blocks 0, 1, 2 and 3.
"""

from __future__ import annotations

import json
import sys
from itertools import combinations, permutations
from math import comb, factorial, lcm
from pathlib import Path

import numpy as np

HERE = Path("problems/hypergraph_ramsey_k4e_k5")


def fail(message: str) -> None:
    print("REJECTED:", message)
    sys.exit(1)


# ---------------------------------------------------------------------------------------------- 1. colourings up to isomorphism

def tables(k: int):
    tri = list(combinations(range(k), 3))
    where = {t: i for i, t in enumerate(tri)}
    fours = np.array([[where[t] for t in combinations(q, 3)] for q in combinations(range(k), 4)], dtype=np.int64).reshape(-1, 4)
    fives = np.array([[where[t] for t in combinations(q, 3)] for q in combinations(range(k), 5)], dtype=np.int64).reshape(-1, 10)
    return tri, where, fours, fives


def good_rows(bits: np.ndarray, fours: np.ndarray, fives: np.ndarray) -> np.ndarray:
    """bits: N x C(k,3) array of 0/1. Which rows are good colourings, from the definition."""
    ok = np.ones(len(bits), dtype=bool)
    for q in fours:
        ok &= bits[:, q].sum(axis=1) <= 2
    for q in fives:
        ok &= bits[:, q].sum(axis=1) >= 1
    return ok


def least_names(masks: np.ndarray, k: int) -> tuple[np.ndarray, np.ndarray]:
    """For each bit mask the least mask over all k! renamings, and the number of renamings that fix the colouring."""
    tri, where, _, _ = tables(k)
    m = len(tri)
    chunks = [(lo, min(lo + 7, m)) for lo in range(0, m, 7)]
    best = masks.copy()
    fixed = np.zeros(len(masks), dtype=np.int64)
    parts = [(masks >> lo) & ((1 << (hi - lo)) - 1) for lo, hi in chunks]
    for p in permutations(range(k)):
        image = [where[tuple(sorted((p[a], p[b], p[c])))] for a, b, c in tri]
        new = np.zeros(len(masks), dtype=np.int64)
        for (lo, hi), part in zip(chunks, parts):
            table = np.zeros(1 << (hi - lo), dtype=np.int64)
            for j in range(lo, hi):
                table[(np.arange(1 << (hi - lo)) >> (j - lo)) & 1 == 1] += 1 << image[j]
            new += table[part]
        fixed += new == masks
        np.minimum(best, new, out=best)
    return best, fixed


def classes_up_to(top: int) -> dict[int, list[tuple[int, int]]]:
    """k -> list of (least mask, |Aut|)."""
    out: dict[int, list[tuple[int, int]]] = {}
    tri3 = 1
    masks = np.array([0, 1], dtype=np.int64)  # k = 3: blue or red (no 4 or 5 points, so both are good)
    names, fixed = least_names(masks, 3)
    out[3] = sorted({(int(a), int(b)) for a, b in zip(names, fixed)})
    for k in range(3, top):
        tri, where, _, _ = tables(k)
        tri2, where2, fours2, fives2 = tables(k + 1)
        pairs = list(combinations(range(k), 2))
        old_pos = np.array([where2[t] for t in tri], dtype=np.int64)
        new_pos = np.array([where2[(a, b, k)] for a, b in pairs], dtype=np.int64)
        choices = np.arange(1 << len(pairs), dtype=np.int64)
        new_bits = (choices[:, None] >> np.arange(len(pairs))) & 1
        found: dict[int, int] = {}
        mass = 0  # number of good colourings of k + 1 named points, from the extensions
        for mask, aut in out[k]:
            bits = np.zeros((len(choices), len(tri2)), dtype=np.int64)
            bits[:, old_pos] = (mask >> np.arange(len(tri))) & 1
            bits[:, new_pos] = new_bits
            good = good_rows(bits, fours2, fives2)
            mass += factorial(k) // aut * int(good.sum())
            full = (bits[good] << np.arange(len(tri2))).sum(axis=1)
            full = np.unique(full)
            names, fixed = least_names(full, k + 1)
            for a, b in zip(names, fixed):
                if int(a) in found and found[int(a)] != int(b):
                    fail("two sizes of one automorphism group")
                found[int(a)] = int(b)
        out[k + 1] = sorted(found.items())
        by_classes = sum(factorial(k + 1) // aut for _, aut in out[k + 1])
        if by_classes != mass:
            fail(f"k = {k + 1}: {by_classes} named colourings from the classes, {mass} from the extensions")
        if k + 1 <= 6:
            tri2n = len(tri2)
            everything = np.arange(1 << tri2n, dtype=np.int64)
            direct = int(good_rows((everything[:, None] >> np.arange(tri2n)) & 1, fours2, fives2).sum())
            if direct != mass:
                fail(f"k = {k + 1}: {direct} good colourings with named points, {mass} from the classes")
    return out


# ---------------------------------------------------------------------------------------------- 2. blocks

class Block:
    def __init__(self, data: dict, n: int, number: int) -> None:
        if not (isinstance(data, dict) and set(data) == {"s", "m", "sigma", "flags", "R", "cuts"}):
            fail(f"block {number}: keys")
        s, m = data["s"], data["m"]
        if not (type(s) is int and type(m) is int and 1 <= s < m and 2 * m - s <= 7):
            fail(f"block {number}: sizes")
        self.s, self.m, self.x = s, m, m - s
        tri = list(combinations(range(m), 3))
        where = {t: i for i, t in enumerate(tri)}
        _, _, fours, fives = tables(m)

        def mask_of(rows, points: int) -> int:
            if not isinstance(rows, list):
                fail(f"block {number}: a colouring must be a list")
            seen = set()
            for t in rows:
                if not (isinstance(t, list) and len(t) == 3 and all(type(v) is int for v in t) and 0 <= t[0] < t[1] < t[2] < points):
                    fail(f"block {number}: a triple")
                seen.add(tuple(t))
            if len(seen) != len(rows):
                fail(f"block {number}: a triple twice")
            return sum(1 << where[t] for t in seen)

        inner = [i for i, t in enumerate(tri) if t[2] < s]
        self.inner_mask = sum(1 << i for i in inner)
        self.sigma = mask_of(data["sigma"], s)  # triples inside the first s points have the same positions for s <= m
        if self.sigma & ~self.inner_mask:
            fail(f"block {number}: sigma")
        flags = data["flags"]
        d = len(flags)
        self.d = d
        lookup = np.full(1 << len(tri), -1, dtype=np.int64)
        for index, rows in enumerate(flags):
            mask = mask_of(rows, m)
            bits = np.array([[(mask >> i) & 1 for i in range(len(tri))]], dtype=np.int64)
            if not good_rows(bits, fours, fives)[0]:
                fail(f"block {number}: flag {index} is not a good colouring")
            if mask & self.inner_mask != self.sigma:
                fail(f"block {number}: flag {index} does not carry sigma")
            for p in permutations(range(s, m)):
                place = list(range(s)) + list(p)
                image = sum(1 << where[tuple(sorted((place[a], place[b], place[c])))] for i, (a, b, c) in enumerate(tri) if (mask >> i) & 1)
                if lookup[image] not in (-1, index):
                    fail(f"block {number}: flags {lookup[image]} and {index} are the same")
                lookup[image] = index
        self.lookup = lookup
        T = comb(n - s, self.x)
        R, cuts = data["R"], data["cuts"]
        if not (isinstance(R, list) and isinstance(cuts, list)):
            fail(f"block {number}: R and cuts must be lists")
        for row in R:
            if not (isinstance(row, list) and len(row) == d and all(type(v) is int for v in row)):
                fail(f"block {number}: a row of R")
        Robj = np.array(R, dtype=object).reshape(len(R), d)
        Y = Robj.T.dot(Robj) if len(R) else np.zeros((d, d), dtype=object)
        ones = np.ones(d, dtype=object)
        self.cuts = []
        for cut in cuts:
            if not (isinstance(cut, list) and len(cut) == 3):
                fail(f"block {number}: a cut")
            mult, q, a = cut
            if not (type(mult) is int and mult >= 0 and type(q) is int and isinstance(a, list) and len(a) == d and all(type(v) is int for v in a)):
                fail(f"block {number}: the numbers of a cut")
            av = np.array(a, dtype=object)
            K = 2 * T * T * np.outer(av, av) - (2 * q + 1) * T * (np.outer(av, ones) + np.outer(ones, av)) + 2 * q * (q + 1) * np.outer(ones, ones)
            Y = Y + mult * K
            self.cuts.append((mult, q, a))
        self.R = R
        self.Y = [[int(v) for v in row] for row in Y.tolist()]
        self.T = T


class Shape:
    """Everything about (s, x) on `points` points that does not depend on the colouring: the ordered s-tuples theta, the x-sets A
    of other points, and for each (theta, A) the positions of the triples of theta + A among the triples of the points."""

    def __init__(self, s: int, x: int, points: int) -> None:
        m = s + x
        _, where, _, _ = tables(points)
        tri_m = list(combinations(range(m), 3))
        thetas = list(permutations(range(points), s))
        rest_sets = list(combinations(range(points - s), x))
        index = np.zeros((len(thetas), len(rest_sets), len(tri_m)), dtype=np.int64)
        for i, theta in enumerate(thetas):
            rest = [v for v in range(points) if v not in theta]
            for j, pos in enumerate(rest_sets):
                pts = list(theta) + [rest[v] for v in pos]
                index[i, j] = [where[tuple(sorted((pts[a], pts[b], pts[c])))] for a, b, c in tri_m]
        self.index = index
        self.power = np.int64(1) << np.arange(len(tri_m), dtype=np.int64)
        self.union = np.array([[s + len(set(a) | set(b)) for b in rest_sets] for a in rest_sets], dtype=np.int64)
        self.thetas = thetas
        self.sets = len(rest_sets)

    def codes(self, bits: np.ndarray) -> np.ndarray:
        return (bits[self.index] * self.power).sum(axis=2)


def block_value(block: Block, codes: np.ndarray, union: np.ndarray, weight: list[int], what: str) -> int:
    """Sum over theta carrying sigma and over (A, B) of weight[t] * Y[f(A), f(B)]."""
    rows = codes[(codes[:, 0] & block.inner_mask) == block.sigma]
    if not len(rows):
        return 0
    flags = block.lookup[rows]
    if (flags < 0).any():
        fail(f"a flag that occurs is not listed ({what})")
    d = block.d
    total = 0
    sets = flags.shape[1]
    for a in range(sets):
        for b in range(sets):
            keys, counts = np.unique(flags[:, a] * d + flags[:, b], return_counts=True)
            w = weight[int(union[a, b])]
            Y = block.Y
            total += w * sum(int(c) * Y[int(key) // d][int(key) % d] for key, c in zip(keys, counts))
    return total


# ---------------------------------------------------------------------------------------------- 4. the identity on 13 points

def identity(blocks: list[Block], cert: dict) -> None:
    record = json.loads((HERE / "result.json").read_text())
    entry = record["colourings"][0]
    n = entry["n"]
    tri, where, fours, fives = tables(n)
    bits = np.zeros(len(tri), dtype=np.int64)
    for t in entry["red"]:
        bits[where[tuple(t)]] = 1
    if not good_rows(bits[None, :], fours, fives)[0]:
        fail("the colouring of result.json is not good")
    multiple = lcm(*(comb(n - t, 7 - t) for t in range(1, 8)))
    weight = [0] + [multiple // comb(n - t, 7 - t) for t in range(1, 8)]
    tri7, where7, _, _ = tables(7)
    for number in (0, 1, 2, 3):
        block = Block(cert["blocks"][number], n, number)  # Y with T for n = 13
        s, x, d = block.s, block.x, block.d
        # left side: the vectors v from the definition
        big = Shape(s, x, n)
        codes = big.codes(bits)
        rows = codes[(codes[:, 0] & block.inner_mask) == block.sigma]
        flags = block.lookup[rows]
        if (flags < 0).any():
            fail("a flag of the 13-point colouring is not listed")
        left = 0
        for row in flags:
            v = [0] * d
            for f in row:
                v[int(f)] += 1
            if sum(v) != block.T:
                fail("the sum of v is not T")
            form = sum(sum(r[i] * v[i] for i in range(d)) ** 2 for r in block.R)
            for mult, q, a in block.cuts:
                av = sum(a[i] * v[i] for i in range(d))
                form += mult * 2 * block.T**2 * (av - q) * (av - q - 1)
            direct = sum(v[i] * block.Y[i][j] * v[j] for i in range(d) if v[i] for j in range(d) if v[j])
            if direct != form or form < 0:
                fail("v'Yv is not the sum of squares and cuts, or is negative")
            left += form
        # right side: F over the 7-sets
        small = Shape(s, x, 7)
        right = 0
        for S in combinations(range(n), 7):
            sub = np.array([bits[where[(S[a], S[b], S[c])]] for a, b, c in tri7], dtype=np.int64)
            right += block_value(block, small.codes(sub), small.union, weight, "identity")
        if left * multiple != right:
            fail(f"block {number}: the two sides of step 3 differ on the 13-point colouring")
        print(f"   block {number} (s = {s}, m = {block.m}, {len(rows)} tuples theta): sum of v'Yv = {left}; times the multiple it equals the sum of F over 1716 sets.")


# ---------------------------------------------------------------------------------------------- main

def main(argv: list[str]) -> int:
    skip = {argv.index("--n") + 1} if "--n" in argv else set()
    args = [a for i, a in enumerate(argv) if not a.startswith("--") and i not in skip]
    path = Path(args[0]) if args else HERE / "upper15_certificate.json"

    def no_float(text):
        fail(f"a number is not a whole number: {text}")

    try:
        cert = json.loads(path.read_text(), parse_float=no_float, parse_constant=no_float)
    except json.JSONDecodeError as error:
        fail(f"not JSON: {error}")
    if not (isinstance(cert, dict) and set(cert) == {"n", "blocks"} and type(cert["n"]) is int and isinstance(cert["blocks"], list) and cert["blocks"]):
        fail("keys, n or blocks")
    n = cert["n"]
    if "--n" in argv:
        n = int(argv[argv.index("--n") + 1])
    if n < 7:
        fail("n must be at least 7")
    classes = classes_up_to(7)
    print("1. good colourings up to isomorphism: " + ", ".join(f"{len(classes[k])} on {k} points" for k in range(3, 8))
          + f"; named colourings of 7 points: {sum(5040 // aut for _, aut in classes[7])}.")
    blocks = [Block(b, n, i) for i, b in enumerate(cert["blocks"])]
    print(f"2. {len(blocks)} blocks, flags: " + ", ".join(str(b.d) for b in blocks) + f"; cuts: {sum(len(b.cuts) for b in blocks)}.")
    multiple = lcm(*(comb(n - t, 7 - t) for t in range(1, 8)))
    weight = [0] + [multiple // comb(n - t, 7 - t) for t in range(1, 8)]
    shapes = {key: Shape(*key, 7) for key in {(b.s, b.x) for b in blocks}}
    tri7 = 35
    greatest, not_negative = None, 0
    for mask, _ in classes[7]:
        bits = (np.int64(mask) >> np.arange(tri7, dtype=np.int64)) & 1
        codes = {key: shape.codes(bits) for key, shape in shapes.items()}
        value = sum(block_value(b, codes[(b.s, b.x)], shapes[(b.s, b.x)].union, weight, f"colouring {mask}") for b in blocks)
        not_negative += value >= 0
        greatest = value if greatest is None else max(greatest, value)
    print(f"3. n = {n}: F times {multiple} at {len(classes[7])} colourings of 7 points; greatest value {greatest}; values >= 0: {not_negative}.")
    if not_negative:
        fail(f"F >= 0 at {not_negative} colourings")
    if "--skip-identity" not in argv:
        print("4. the identity of step 3 on the 13-point colouring of result.json, with n = 13:")
        identity(blocks, cert)
    print(f"OK: no good colouring of the triples of {n} points")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
