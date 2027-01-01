"""Reviewer's own check of problems/de_bruijn_mean_eccentricity/PROOF.md (account D, 2027-01-01).

Imports nothing from problems/. Everything is computed from the definitions in STATEMENT.md and PROOF.md section 0:
words are tuples, arcs are the shifts (or the moves) applied to tuples, distances come from breadth-first search,
sets of words are listed word by word, probabilities are counts of words. Whole numbers and fractions only
(numpy is used for whole-number and boolean arrays, never for floats).

    python de_bruijn_mean_eccentricity_fable_own.py            # all checks, then the wrong variants
    python de_bruijn_mean_eccentricity_fable_own.py --quick    # smaller ranges

Prints a count of checks. Exit 1 if a check fails or if a deliberately wrong variant is not noticed.
"""

from __future__ import annotations

import random
import sys
import time
from fractions import Fraction
from itertools import combinations, permutations, product

import numpy as np

CHECKS = 0


class Fail(Exception):
    pass


def need(ok, what: str, weight: int = 1) -> None:
    global CHECKS
    CHECKS += weight
    if not ok:
        raise Fail(what)


def all_words(d: int, D: int) -> list[tuple[int, ...]]:
    return list(product(range(d), repeat=D))


def left_shifts(x, d):
    return {x[1:] + (b,) for b in range(d)}


def right_shifts(x, d):
    return {(b,) + x[:-1] for b in range(d)}


# ---------------------------------------------------------------------------------------------------------------------
# A. Theorem 1, Theorem 2 for UB(d, D), section 3: all distances by breadth-first search from every vertex
# ---------------------------------------------------------------------------------------------------------------------


def bfs_plain(x, d):
    dist = {x: 0}
    front = [x]
    while front:
        nxt = []
        for u in front:
            for v in left_shifts(u, d) | right_shifts(u, d):
                if v not in dist:
                    dist[v] = dist[u] + 1
                    nxt.append(v)
        front = nxt
    return dist


def ball_table(d: int, D: int):
    """balls[k, s] = number of words within distance k of word number s, k = 0..D+1. Neighbours from the tuple definition."""
    W = all_words(d, D)
    n = len(W)
    idx = {w: i for i, w in enumerate(W)}
    N = np.empty((n, 2 * d), dtype=np.int64)
    for i, w in enumerate(W):
        for b in range(d):
            N[i, b] = idx[w[1:] + (b,)]
            N[i, d + b] = idx[(b,) + w[:-1]]
    balls = np.zeros((D + 2, n), dtype=np.int64)
    chunk = max(1, min(n, (1 << 25) // n))
    for s0 in range(0, n, chunk):
        s1 = min(n, s0 + chunk)
        c = s1 - s0
        reached = np.zeros((n, c), dtype=bool)
        reached[np.arange(s0, s1), np.arange(c)] = True
        front = reached.copy()
        balls[0, s0:s1] = 1
        for k in range(1, D + 2):
            nxt = front[N[:, 0]]
            for j in range(1, 2 * d):
                nxt |= front[N[:, j]]
            nxt &= ~reached
            reached |= nxt
            front = nxt
            balls[k, s0:s1] = reached.sum(axis=0)
    return W, balls


# the record of the folder (result.json), copied as data: (d, D): (constant_balls, largest_total, second_total)
RECORD = {
    (2, 2): ([1, 3, 4], 4, 3),
    (2, 3): ([1, 3, 6, 8], 14, 12),
    (2, 4): ([1, 3, 7, 13, 16], 40, 33),
    (2, 5): ([1, 3, 7, 15, 27, 32], 107, 94),
    (2, 6): ([1, 3, 7, 16, 33, 55, 64], 269, 238),
    (2, 7): ([1, 3, 7, 16, 35, 67, 111, 128], 656, 593),
    (2, 8): ([1, 3, 7, 16, 36, 73, 139, 225, 256], 1548, 1412),
    (2, 9): ([1, 3, 7, 16, 36, 75, 151, 286, 451, 512], 3582, 3310),
    (2, 10): ([1, 3, 7, 16, 36, 76, 157, 315, 580, 907, 1024], 8142, 7587),
    (3, 2): ([1, 5, 9], 12, 11),
    (3, 3): ([1, 5, 15, 27], 60, 56),
    (3, 4): ([1, 5, 17, 49, 81], 252, 235),
    (3, 5): ([1, 5, 17, 55, 155, 243], 982, 931),
    (3, 6): ([1, 5, 17, 57, 181, 473, 729], 3640, 3471),
    (4, 2): ([1, 7, 16], 24, 23),
    (4, 3): ([1, 7, 28, 64], 156, 150),
    (4, 4): ([1, 7, 31, 121, 256], 864, 833),
    (5, 2): ([1, 9, 25], 40, 39),
    (5, 3): ([1, 9, 45, 125], 320, 312),
}

# Bermond, Liu, Syska, authors' copy of 1993, Table 1 (p. 16): D: (average e, maximum e, minimum e), d = 2, four decimals
SOURCE_TABLE_1 = {
    2: ("1.1667", "1.3333", "1.0000"), 3: ("1.6429", "2.0000", "1.4286"), 4: ("2.1417", "2.6667", "1.8667"),
    5: ("2.7540", "3.4516", "2.5484"), 6: ("3.4534", "4.2698", "3.2063"), 7: ("4.2148", "5.1654", "3.9685"),
    8: ("5.0280", "6.0706", "4.8078"), 9: ("5.8844", "7.0098", "5.6888"), 10: ("6.7737", "7.9589", "6.5689"),
    11: ("7.6886", "8.9253", "7.4934"), 12: ("8.6232", "9.8960", "8.4308"), 13: ("9.5733", "10.8764", "9.3770"),
    14: ("10.5351", "11.8594", "10.3377"), 15: ("11.5063", "12.8473", "11.3107"), 16: ("12.4844", "13.8372", "12.2936"),
    17: ("13.4678", "14.8297", "13.2790"), 18: ("14.4554", "15.8233", "14.2669"),
}  # fmt: skip
SOURCE_MIN_WORDS = {
    2: {"01", "10"}, 3: {"001", "011", "110", "100"}, 4: {"0011", "1100"}, 5: {"00011", "00111", "11100", "11000"},
    6: {"001011", "110100"}, 7: {"0001011", "0010111", "1110100", "1101000"}, 8: {"00010111", "11101000"},
}  # fmt: skip
# Table 2 (p. 18): widths of the levels 1, 2, ... around a...a in UB(2, D)
SOURCE_TABLE_2 = {
    18: [2, 4, 9, 20, 40, 84, 176, 352, 720, 1469, 2926, 5865, 11648, 22444, 41559, 68474, 79558, 26793],
    19: [2, 4, 9, 20, 40, 84, 176, 352, 720, 1471, 2936, 5911, 11846, 23268, 45081, 83382, 136638, 158954, 53393],
    20: [2, 4, 9, 20, 40, 84, 176, 352, 720, 1472, 2941, 5934, 11945, 23680, 46764, 90549, 166578, 273450, 317504, 106351],
}
# Table 4 (p. 26): limits e_h of the share of the words within distance D - h of a...a, d = 2, ten decimals
SOURCE_TABLE_4 = ["0.8997111342", "0.5988445366", "0.3381424180", "0.1784738644", "0.0915215694", "0.0463216922",
                  "0.0232996659", "0.0116843542", "0.0058507839", "0.0029275407", "0.0014643071", "0.0007322877",
                  "0.0003661774"]  # fmt: skip
# Proposition 3.6 (p. 27), "truncated values with 5 decimals"
SOURCE_PROP_3_6 = {2: "2.19970", 3: "1.09605", 4: "0.72359", 5: "0.53752", 6: "0.42652", 7: "0.35304"}


def network_checks(d: int, D: int, variant: str = "") -> dict:
    W, balls = ball_table(d, D)
    n = len(W)
    const = [i for i, w in enumerate(W) if len(set(w)) == 1]
    other = [i for i, w in enumerate(W) if len(set(w)) > 1]
    need(len(const) == d and len(other) == n - d, "count of constant words")
    need(bool((balls[D] == n).all()) and bool((balls[D + 1] == n).all()), f"UB({d},{D}) connected with diameter <= D", n)
    # equation (2): sum of distances = sum over k of (n - |B_k|); the direct sum is sum of k * (size of level k)
    levels = balls[1 : D + 1] - balls[0:D]
    direct = (np.arange(1, D + 1)[:, None] * levels).sum(axis=0)
    totals = (n - balls[0:D]).sum(axis=0)
    need(bool((direct == totals).all()), f"equation (2), UB({d},{D})", n)
    c0 = const[0]
    for c in const:
        need(bool((balls[:, c] == balls[:, c0]).all()), "all constant words have the same balls")
    # Theorem 2 for this network: no ball smaller than the one around a constant word
    need(bool((balls >= balls[:, [c0]]).all()), f"Theorem 2 in UB({d},{D})", n * (D + 1))
    # section 3: |B_1(a...a)| = 2d - 1 and |B_1(x)| >= 2d otherwise
    if D == 1:  # outside Theorem 1: the complete graph on d vertices, every word constant
        need(int(balls[1, c0]) == d and not other, f"UB({d},1) is complete")
    if D >= 2:
        need(int(balls[1, c0]) == 2 * d - 1, f"|B_1(a...a)| = 2d - 1, UB({d},{D})")
        bound = 2 * d + (1 if variant == "B1 at least 2d+1" else 0)
        need(bool((balls[1, other] >= bound).all()), f"|B_1(x)| >= {bound} for x not constant, UB({d},{D})", len(other))
    # Theorem 1: largest total exactly at the constant words
    best = int(totals.max())
    winners = set(np.nonzero(totals == best)[0].tolist())
    if variant == "another word ties":
        need(len(winners) > d, f"(wrong variant) some other word reaches the maximum in UB({d},{D})")
    elif D >= 2:
        need(winners == set(const), f"Theorem 1 in UB({d},{D}): maximum {best} at {len(winners)} words")
        second = int(totals[other].max())
        need(second < best, f"Theorem 1 strict, UB({d},{D})")
    else:
        second = None
    if (d, D) in RECORD:
        rb, rl, rs = RECORD[(d, D)]
        if variant == "record plus one" and (d, D) == (2, 10):
            rl += 1
        need(balls[: D + 1, c0].tolist() == rb and best == rl and second == rs, f"record of the folder for UB({d},{D}): {best}, {second}")
    if D == 2:  # my hand computation: 2d^2 - 2d for a constant word, 2d^2 - 2d - 1 for every other word
        need(best == 2 * d * d - 2 * d and bool((totals[other] == best - 1).all()), f"hand formula for D = 2, d = {d}", n)
    if d == 2 and D in SOURCE_TABLE_1:
        avg, mx, mn = (Fraction(s) for s in SOURCE_TABLE_1[D])
        tol = Fraction(1, 10**4)
        need(abs(Fraction(best, n - 1) - mx) <= tol, f"source Table 1, maximum, D = {D}")
        need(abs(Fraction(int(totals.min()), n - 1) - mn) <= tol, f"source Table 1, minimum, D = {D}")
        mine = Fraction(int(totals.sum()), n * (n - 1))
        if D == 14:  # the source prints 10.5351; the exact value is 10.53525..., see REVIEW.md (a column the proof does not use)
            need(abs(mine - avg) <= 2 * tol, "source Table 1, average, D = 14, within 2 units of the last digit")
            print(f"   note: source Table 1 prints the average {SOURCE_TABLE_1[D][0]} for D = 14; exact value {float(mine):.6f}")
        else:
            need(abs(mine - avg) <= tol, f"source Table 1, average, D = {D}")
        if D in SOURCE_MIN_WORDS:
            low = {"".join(map(str, W[i])) for i in np.nonzero(totals == totals.min())[0].tolist()}
            need(low == SOURCE_MIN_WORDS[D], f"source Table 1, words of least mean eccentricity, D = {D}: {sorted(low)}")
    return {"W": W, "balls": balls, "totals": totals, "best": best, "second": second}


def plain_cross_check(d: int, D: int, data: dict) -> None:
    """The numpy table against a plain breadth-first search on tuples, and the sets L(x), R(x) of section 3."""
    W, balls, totals = data["W"], data["balls"], data["totals"]
    n = len(W)
    for i, x in enumerate(W):
        dist = bfs_plain(x, d)
        need(len(dist) == n and sum(dist.values()) == int(totals[i]), f"plain search, sum of distances, x = {x}")
        for k in range(D + 1):
            need(sum(1 for v in dist.values() if v <= k) == int(balls[k, i]), f"plain search, ball {k}, x = {x}")
        L, R = left_shifts(x, d), right_shifts(x, d)
        need(len(L) == d and len(R) == d, "d left shifts and d right shifts")
        if D == 1:
            need(L == R == set(W), "D = 1: every word is a neighbour")
        elif len(set(x)) == 1:
            need(L & R == {x} and len({x} | L | R) == 2 * d - 1, f"section 3, constant word {x}")
        else:
            need(len(L & R) <= 1 and x not in L | R and len({x} | L | R) >= 2 * d, f"section 3, word {x}")
            if D >= 2 and L & R:
                need(L & R == {(x[1],) + x[: D - 1]} and (x[1],) + x[: D - 1] == x[1:] + (x[D - 2],), f"the common word of L and R, x = {x}")


def part_a(quick: bool) -> None:
    sizes = {2: 14, 3: 9, 4: 7, 5: 6, 6: 5, 7: 5, 8: 4, 9: 4, 10: 4, 11: 3, 12: 3, 13: 3, 14: 3, 15: 3, 16: 3}
    if quick:
        sizes = {2: 11, 3: 7, 4: 5, 5: 4, 6: 4, 7: 3, 8: 3, 9: 3, 10: 3}
    cases = [(d, D) for d, top in sizes.items() for D in range(1, top + 1)] + [(d, D) for d in range(17, 41) for D in (1, 2)]
    t0 = time.time()
    done = []
    for d, D in sorted(cases, key=lambda c: c[0] ** c[1]):
        data = network_checks(d, D)
        if d**D <= 300:
            plain_cross_check(d, D, data)
        else:  # the table against a second search (words as numbers, one start at a time) for 40 starts
            rng = random.Random(d * 100 + D)
            for start in [0, d**D - 1] + [rng.randrange(d**D) for _ in range(38)]:
                dist = from_zero(d, D, start)
                word = tuple((start // d ** (D - 1 - p)) % d for p in range(D))
                need(data["W"][start] == word and int(dist.sum()) == int(data["totals"][start]), f"second search, UB({d},{D}), start {start}")
                need([int((dist <= k).sum()) for k in range(D + 1)] == data["balls"][: D + 1, start].tolist(), f"second search, balls, UB({d},{D}), start {start}")
        done.append((d, D))
    by_d = {}
    for d, D in done:
        by_d[d] = max(by_d.get(d, 0), D)
    print(f"A. Theorem 1 (maximum and uniqueness), Theorem 2 and section 3 by all-pairs search: {len(done)} networks, "
          f"largest D per d: {by_d}; {time.time() - t0:.1f} s", flush=True)  # fmt: skip


# ---------------------------------------------------------------------------------------------------------------------
# B. Lemma 1
# ---------------------------------------------------------------------------------------------------------------------


def cyl_mask(c, W) -> int:
    m = 0
    for j, y in enumerate(W):
        if all(cp is None or y[p] == cp for p, cp in enumerate(c)):
            m |= 1 << j
    return m


def set_weight(mask: int, wts: list[int]) -> int:
    total, j = 0, 0
    while mask:
        if mask & 1:
            total += wts[j]
        mask >>= 1
        j += 1
    return total


def word_weights(W, mu) -> list[int]:
    out = []
    for y in W:
        t = 1
        for p, letter in enumerate(y):
            t *= mu[p][letter]
        out.append(t)
    return out


def lemma1(variant: str = "", quick: bool = False) -> None:
    rng = random.Random(20270101)
    # exhaustive: d = 2, D = 2, every family of cylinders, every letter a, every weight system with values 0, 1, 2
    d, D = 2, 2
    W = all_words(d, D)
    cyls = list(product([None, *range(d)], repeat=D))
    masks = {c: cyl_mask(c, W) for c in cyls}
    for a in range(d):
        target = {c: masks[tuple(None if cp is None else a for cp in c)] for c in cyls}
        systems = []
        for vals in product(range(3), repeat=d * D):
            mu = [list(vals[p * d : (p + 1) * d]) for p in range(D)]
            if variant == "any letter" or all(mu[p][a] == min(mu[p]) for p in range(D)):
                systems.append(word_weights(W, mu))
        for pick in range(1, 1 << len(cyls)):
            u = v = 0
            for j, c in enumerate(cyls):
                if pick >> j & 1:
                    u |= masks[c]
                    v |= target[c]
            for wts in systems:
                need(set_weight(u, wts) >= set_weight(v, wts), f"Lemma 1, d = 2, D = 2, family {pick}, a = {a}")
    if variant == "any letter":
        return
    # exhaustive with the counting measure: d = 3, D = 2 (all 65535 families), d = 2, D = 3 (families of at most 4 sets)
    for d, D, most in ((3, 2, None), (2, 3, 4)):
        W = all_words(d, D)
        cyls = list(product([None, *range(d)], repeat=D))
        masks = [cyl_mask(c, W) for c in cyls]
        for a in range(d):
            target = [cyl_mask(tuple(None if cp is None else a for cp in c), W) for c in cyls]
            if most is None:
                u = [0] * (1 << len(cyls))
                v = [0] * (1 << len(cyls))
                for pick in range(1, 1 << len(cyls)):
                    low = (pick & -pick).bit_length() - 1
                    u[pick] = u[pick & (pick - 1)] | masks[low]
                    v[pick] = v[pick & (pick - 1)] | target[low]
                    need(u[pick].bit_count() >= v[pick].bit_count(), f"Lemma 1, d = {d}, D = {D}, family {pick}, a = {a}")
            else:
                for size in range(1, most + 1):
                    for fam in combinations(range(len(cyls)), size):
                        u = v = 0
                        for j in fam:
                            u |= masks[j]
                            v |= target[j]
                        need(u.bit_count() >= v.bit_count(), f"Lemma 1, d = {d}, D = {D}, family {fam}, a = {a}")
    # random families with weights, and the step of the proof: one place at a time never makes the union heavier
    for d, D in ((2, 3), (2, 4), (3, 3), (4, 2), (2, 5), (3, 4), (5, 2)):
        W = all_words(d, D)
        for _ in range(300 if quick else 1200):
            a = rng.randrange(d)
            mu = []
            for _p in range(D):
                row = [rng.randrange(0, 5) for _ in range(d)]
                row[a] = min(row)
                mu.append(row)
            wts = word_weights(W, mu)
            fam = [tuple(rng.choice([None, None, *range(d)]) for _ in range(D)) for _ in range(rng.randrange(1, 8))]
            start = set_weight(_union(fam, W), wts)
            cur, w_cur = fam, start
            for q in rng.sample(range(D), D):
                if variant == "one set only":
                    hit = next((i for i, c in enumerate(cur) if c[q] is not None), None)
                    nxt = [c[:q] + (a,) + c[q + 1 :] if i == hit else c for i, c in enumerate(cur)]
                else:
                    nxt = [c if c[q] is None else c[:q] + (a,) + c[q + 1 :] for c in cur]
                w_nxt = set_weight(_union(nxt, W), wts)
                need(w_nxt <= w_cur, f"Lemma 1, step at place {q}: d = {d}, D = {D}, a = {a}, mu = {mu}, family {cur}")
                cur, w_cur = nxt, w_nxt
            if variant != "one set only":
                need(all(cp in (None, a) for c in cur for cp in c), "after all places every prescribed letter is a")
                need(start >= w_cur, "Lemma 1, whole statement")


def _union(fam, W) -> int:
    m = 0
    for c in fam:
        m |= cyl_mask(c, W)
    return m


# ---------------------------------------------------------------------------------------------------------------------
# C. Lemma 2 and Theorem 2 for word networks
# ---------------------------------------------------------------------------------------------------------------------


def all_moves(D: int, injective: bool = True):
    out = []
    for size in range(D + 1):
        for S in combinations(range(D), size):
            images = permutations(range(D), size) if injective else product(range(D), repeat=size)
            for img in images:
                out.append((S, dict(zip(S, img))))
    return out


def made_masks(move, W) -> list[int]:
    """For each word x, the set (as bits) of all words y with y_p = x_(f(p)) for p in S: the definition of a move."""
    S, f = move
    out = []
    for x in W:
        m = 0
        for j, y in enumerate(W):
            if all(y[p] == x[f[p]] for p in S):
                m |= 1 << j
        out.append(m)
    return out


def expand(mask: int, table: list[int]) -> int:
    out, j = 0, 0
    while mask:
        if mask & 1:
            out |= table[j]
        mask >>= 1
        j += 1
    return out


def lemma2_one(seq, moves, tables, W, D, variant: str = "") -> None:
    U, h = set(range(D)), {p: p for p in range(D)}
    for mi in seq:
        T, g = moves[mi]
        if variant == "other order":  # h' = g o h in place of h o g
            U2 = {p for p in T if g[p] in U}
            h = {p: g.get(h[g[p]], h[g[p]]) for p in U2}
            U = U2
        else:
            U2 = {p for p in T if g[p] in U}
            h = {p: h[g[p]] for p in U2}
            U = U2
    if variant != "not injective":
        need(len(set(h.values())) == len(h), "Lemma 2: h_s is injective")
    for i, x in enumerate(W):
        reached = 1 << i
        for mi in seq:
            reached = expand(reached, tables[mi])
        want = 0
        for j, y in enumerate(W):
            if all(y[p] == x[h[p]] for p in U):
                want |= 1 << j
        need(reached == want, f"Lemma 2: D = {D}, d = {W[-1][0] + 1}, moves {[moves[m] for m in seq]}, x = {x}")


def lemma2(variant: str = "", quick: bool = False) -> None:
    rng = random.Random(2)
    inj = variant != "not injective"
    for d, D, full, sampled in ((2, 2, 4, 0), (3, 2, 4, 0), (2, 3, 2, 2500), (3, 3, 1, 600), (2, 4, 1, 800), (4, 2, 3, 0)):
        if quick:
            full, sampled = min(full, 2), sampled // 5
        W = all_words(d, D)
        moves = all_moves(D, inj)
        if D == 4:
            moves = rng.sample(moves, 60)
        tables = [made_masks(m, W) for m in moves]
        for length in range(full + 1):
            for seq in product(range(len(moves)), repeat=length):
                lemma2_one(seq, moves, tables, W, D, variant)
        for _ in range(sampled):
            seq = [rng.randrange(len(moves)) for _ in range(rng.randrange(full + 1, 7))]
            lemma2_one(seq, moves, tables, W, D, variant)


def network_balls(tables_of_moves: list[list[int]], n: int) -> list[list[int]]:
    """balls[x] = list of the sets B_0(x), B_1(x), ... until nothing changes (at most n of them)."""
    near = [0] * n
    for t in tables_of_moves:
        for i in range(n):
            near[i] |= t[i]
    out = []
    for i in range(n):
        sets = [1 << i]
        while True:
            nxt = sets[-1] | expand(sets[-1], near)
            if nxt == sets[-1]:
                break
            sets.append(nxt)
        out.append(sets)
    return out


def theorem2_one(tables_of_moves, W, d, D, rng, variant: str = "", label: str = "") -> None:
    n = len(W)
    balls = network_balls(tables_of_moves, n)
    longest = max(len(b) for b in balls)
    law = [rng.randrange(1, 6) for _ in range(d)]
    wts = word_weights(W, [law] * D)
    const = {a: W.index((a,) * D) for a in range(d)}
    least = [a for a in range(d) if law[a] == min(law)]
    if variant == "most probable letter":
        least = [a for a in range(d) if law[a] == max(law)]
    for k in range(longest):
        at = [b[min(k, len(b) - 1)] for b in balls]
        sizes = [m.bit_count() for m in at]
        small = min(sizes)
        for a in range(d):
            need(sizes[const[a]] == small, f"Theorem 2: {label} d = {d}, D = {D}, k = {k}: ball of {a}...{a} has {sizes[const[a]]}, least is {small}", n)
        weights = [set_weight(m, wts) for m in at]
        for a in least:
            need(weights[const[a]] == min(weights), f"Theorem 2 with a law: {label} d = {d}, D = {D}, k = {k}, law {law}, a = {a}", n)


def theorem2(variant: str = "", quick: bool = False) -> None:
    rng = random.Random(3)
    # every network on two places (all 128 sets of the 7 moves), d = 2, 3, 4
    for d in (2, 3, 4):
        W = all_words(d, 2)
        moves = all_moves(2)
        need(len(moves) == 7, "7 moves on two places")
        tables = [made_masks(m, W) for m in moves]
        for pick in range(1 << 7):
            theorem2_one([tables[j] for j in range(7) if pick >> j & 1], W, d, 2, rng, variant, f"moves {pick:07b},")
    # random networks on 3 and 4 places
    for d, D, count in ((2, 3, 2500), (3, 3, 300), (2, 4, 400), (2, 5, 60)):
        W = all_words(d, D)
        moves = all_moves(D)
        if D == 3:
            need(len(moves) == 34, "34 moves on three places")
        if D >= 4:
            moves = rng.sample(moves, 40)
        tables = [made_masks(m, W) for m in moves]
        for _ in range(count // 5 if quick else count):
            pick = rng.sample(range(len(moves)), rng.randrange(1, 6))
            theorem2_one([tables[j] for j in pick], W, d, D, rng, variant, f"moves {[moves[j] for j in pick]},")
    # the named examples
    for d, D in ((2, 2), (2, 3), (2, 4), (2, 5), (2, 6), (2, 7), (3, 2), (3, 3), (3, 4), (4, 2), (4, 3), (5, 2)):
        if quick and d**D > 40:
            continue
        W = all_words(d, D)
        P = range(D)
        left = (tuple(p for p in P if p != D - 1), {p: p + 1 for p in P if p != D - 1})
        right = (tuple(p for p in P if p != 0), {p: p - 1 for p in P if p != 0})
        rot = (tuple(P), {p: (p + 1) % D for p in P})
        rot_back = (tuple(P), {p: (p - 1) % D for p in P})
        rewrite = [(tuple(p for p in P if p != q), {p: p for p in P if p != q}) for q in P]
        T = {name: made_masks(m, W) for name, m in (("left", left), ("right", right), ("rot", rot), ("rot_back", rot_back))}
        RW = [made_masks(m, W) for m in rewrite]
        # the two shift moves are the arcs of the de Bruijn networks
        for i, x in enumerate(W):
            need(T["left"][i] == sum(1 << W.index(y) for y in left_shifts(x, d)), "left shift as a move")
            need(T["right"][i] == sum(1 << W.index(y) for y in right_shifts(x, d)), "right shift as a move")
        theorem2_one([T["left"]], W, d, D, rng, variant, "directed de Bruijn,")
        theorem2_one([T["left"], T["right"]], W, d, D, rng, variant, "undirected de Bruijn,")
        theorem2_one([T["rot"], T["rot_back"], RW[D - 1]], W, d, D, rng, variant, "shuffle-exchange,")
        theorem2_one(RW, W, d, D, rng, variant, "Hamming,")


# ---------------------------------------------------------------------------------------------------------------------
# D. Lemmas 3 and 4: search from a...a = 0...0, words as whole numbers with the digits x_0 ... x_(D-1) in base d
# ---------------------------------------------------------------------------------------------------------------------


def encoding_agrees(d: int, D: int) -> None:
    high = d ** (D - 1)
    for x in all_words(d, D):
        v = 0
        for letter in x:
            v = v * d + letter
        L = {(v % high) * d + b for b in range(d)}
        R = {v // d + b * high for b in range(d)}
        num = lambda y: sum(letter * d ** (D - 1 - p) for p, letter in enumerate(y))  # noqa: E731
        need(L == {num(y) for y in left_shifts(x, d)} and R == {num(y) for y in right_shifts(x, d)}, f"shifts on numbers, x = {x}")


def from_zero(d: int, D: int, start: int = 0) -> np.ndarray:
    n, high = d**D, d ** (D - 1)
    dist = np.full(n, -1, dtype=np.int64)
    dist[start] = 0
    front = np.array([start], dtype=np.int64)
    k = 0
    while front.size:
        k += 1
        cand = [(front % high) * d + b for b in range(d)] + [front // d + b * high for b in range(d)]
        c = np.unique(np.concatenate(cand))
        c = c[dist[c] < 0]
        dist[c] = k
        front = c
    return dist


def zero_prefix_counts(d: int, D: int) -> np.ndarray:
    """cnt[p, y] = number of letters other than 0 among the places 0..p-1 of the word y."""
    n = d**D
    y = np.arange(n, dtype=np.int64)
    cnt = np.zeros((D + 1, n), dtype=np.int16)
    for p in range(D):
        digit = (y // d ** (D - 1 - p)) % d
        cnt[p + 1] = cnt[p] + (digit != 0)
    return cnt


def lemmas3and4(d: int, D: int, dist: np.ndarray, variant: str = "") -> None:
    n = d**D
    need(int(dist.min()) >= 0 and int(dist.max()) <= D, f"all distances from a...a are at most D, d = {d}, D = {D}", n)
    cnt = zero_prefix_counts(d, D)

    def all_a(lo: int, hi: int) -> np.ndarray:  # letter a at all places lo..hi (true if the range is empty)
        return cnt[hi + 1] == cnt[lo] if hi >= lo else np.ones(n, dtype=bool)

    # Lemma 3, for every k < D
    for k in range(D):
        found = np.zeros(n, dtype=bool)
        for alpha in range(k + 1):
            for gamma in range(k + 1 - alpha):
                cost = alpha + gamma + (0 if variant == "no way back" else min(alpha, gamma))
                if cost <= k:
                    found |= all_a(alpha, D - 1 - gamma)
        need(bool(((dist <= k) == found).all()), f"Lemma 3, d = {d}, D = {D}, k = {k}", n)
    # Lemma 4, for every r with 1 <= r <= D
    for r in range(1, D + 1):
        found = np.zeros(n, dtype=bool)
        i = 0
        while r + 2 * i <= D:
            last = r + (i if variant == "length r+i" else 2 * i) - 1
            found |= all_a(i, last)
            if variant != "one side":
                found |= all_a(D - 1 - last, D - 1 - i)  # the same for the word read from right to left
            i += 1
        need(bool(((dist <= D - r) == found).all()), f"Lemma 4, d = {d}, D = {D}, r = {r}", n)


def walks(variant: str = "", quick: bool = False) -> None:
    """Proof of Lemma 3: what a walk of shifts keeps, by Lemma 2's rule applied move by move, against M, m and t."""
    top = 10 if quick else 13
    for D in range(1, 8):
        P = range(D)
        shortest: dict[tuple[int, int], int] = {}
        for length in range(top + 1):
            for steps in product((1, -1), repeat=length):
                U, h = set(P), {p: p for p in P}
                t = M = m = 0
                for s in steps:
                    if s == 1:  # left shift: S = P \ {D-1}, f(p) = p + 1
                        T, g = [p for p in P if p != D - 1], (lambda p: p + 1)
                    else:  # right shift: S = P \ {0}, f(p) = p - 1
                        T, g = [p for p in P if p != 0], (lambda p: p - 1)
                    U2 = {p for p in T if g(p) in U}
                    h = {p: h[g(p)] for p in U2}
                    U = U2
                    t += s
                    M, m = max(M, t), max(m, -t)
                alpha, gamma = M - t, t + m
                kept = {p for p in P if alpha <= p <= D - 1 - gamma}
                need(U == kept and all(h[p] == p + t for p in U), f"kept places of the walk {steps}, D = {D}")
                need(M + m == alpha + gamma and alpha >= 0 and gamma >= 0, "M + m = alpha + gamma")
                need(length >= alpha + gamma + min(alpha, gamma), f"length of the walk {steps} against alpha, gamma")
                shortest[(alpha, gamma)] = min(shortest.get((alpha, gamma), length), length)
        for (alpha, gamma), length in shortest.items():
            want = alpha + gamma + min(alpha, gamma) + (1 if variant == "walk too short" else 0)
            if want <= top - 1:
                need(length == want, f"shortest walk for alpha = {alpha}, gamma = {gamma}, D = {D}: {length}")


# ---------------------------------------------------------------------------------------------------------------------
# E. Lemma 5, the recursion (1), the numbers c_d, Theorem 3 at finite D
# ---------------------------------------------------------------------------------------------------------------------


def q_truncated(d: int, r: int, most: int) -> list[Fraction]:
    """out[I] = probability that none of E_0, ..., E_I happens, E_i = 'letter a at all places i..r+2i-1'. Exact count of words.

    Scan the word; ways[l] = number of beginnings without an event so far whose last letters are exactly l letters a.
    E_i is decided at place r + 2i - 1 and happens exactly if the run of a's ending there has at least r + i letters.
    """
    ways = {0: 1}
    out = []
    for p in range(r + 2 * most):
        new: dict[int, int] = {}
        for run, w in ways.items():
            new[run + 1] = new.get(run + 1, 0) + w
            new[0] = new.get(0, 0) + w * (d - 1)
        t = p - r + 1
        if t >= 0 and t % 2 == 0:
            i = t // 2
            new = {run: w for run, w in new.items() if run < r + i}
            out.append(Fraction(sum(new.values()), d ** (p + 1)))
        ways = new
    return out


def q_truncated_by_listing(d: int, r: int, most: int) -> Fraction:
    length = r + 2 * most
    good = 0
    for y in product(range(d), repeat=length):
        if not any(all(y[p] == 0 for p in range(i, r + 2 * i)) for i in range(most + 1)):
            good += 1
    return Fraction(good, d**length)


class Limits:
    """Enclosures low[r] <= q_r <= high[r] from the definition: high = q with I events, low = high - d^(-(r+I))/(d-1)."""

    def __init__(self, d: int, top: int, events: int) -> None:
        self.d, self.top, self.events = d, top, events
        self.trunc = {r: q_truncated(d, r, events) for r in range(1, top + 1)}
        self.high = {r: self.trunc[r][events] for r in range(1, top + 1)}
        self.low = {r: self.high[r] - Fraction(1, d ** (r + events) * (d - 1)) for r in range(1, top + 1)}

    def c(self) -> tuple[Fraction, Fraction]:
        """c_d = sum over r >= 1 of (1 - q_r^2); for r > top, 0 <= 1 - q_r^2 <= 2 (1 - q_r) <= 2 d^(1-r)/(d-1)."""
        tail = Fraction(2 * self.d, self.d**self.top * (self.d - 1) ** 2)
        lo = sum(1 - self.high[r] ** 2 for r in range(1, self.top + 1))
        hi = sum(1 - self.low[r] ** 2 for r in range(1, self.top + 1)) + tail
        return lo, hi


CLAIMED_C = {2: "2.199706", 3: "1.096052", 4: "0.723600", 5: "0.537525", 10: "0.232043"}  # PROOF.md, digits cut off
RECORD_LIMITS = {2: (1099853, 500000), 3: (274013, 250000), 4: (1809, 2500), 5: (21501, 40000), 10: (232043, 1000000)}


def limits_checks(variant: str = "", quick: bool = False) -> dict[int, Limits]:
    out = {}
    for d, r, most in ((2, 1, 5), (2, 2, 4), (2, 3, 4), (2, 5, 3), (3, 1, 3), (3, 2, 3), (3, 4, 2), (4, 1, 2), (4, 3, 2), (5, 2, 2)):
        need(q_truncated(d, r, most)[most] == q_truncated_by_listing(d, r, most), f"count of words without an event, d = {d}, r = {r}, I = {most}")
    for d in (2, 3, 4, 5, 6, 7, 10):
        lim = Limits(d, 44, 40) if not quick else Limits(d, 30, 26)
        out[d] = lim
        eps = Fraction(1, 10**7) if quick else Fraction(1, 10**11)
        for r in range(1, lim.top + 1):
            need(0 <= lim.low[r] <= lim.high[r] <= 1 and lim.high[r] - lim.low[r] < eps, "narrow enclosure of q_r")
            # Lemma 5, last line: 1 - q_r <= d^(1-r)/(d-1)
            need(1 - lim.low[r] <= Fraction(d, d**r * (d - 1)) + eps, f"1 - q_r <= d^(1-r)/(d-1), d = {d}, r = {r}")
            # in the proof of Lemma 5: q_r <= q <= q_r + h for every I (with q decreasing in I)
            for i in range(lim.events):
                h = Fraction(1, d ** (r + i) * (d - 1))
                need(lim.trunc[r][i] >= lim.trunc[r][i + 1] and lim.trunc[r][i] - lim.low[r] <= h + eps, f"q_r <= q <= q_r + h, d = {d}, r = {r}, I = {i}")
        # the recursion (1)
        step = 0 if variant == "index r+j" else 1
        for r in range(1, lim.top // 2):
            lo = sum(Fraction(d - 1, d ** (j + 1)) * lim.low[r + j + step] for j in range(r))
            hi = sum(Fraction(d - 1, d ** (j + 1)) * lim.high[r + j + step] for j in range(r))
            need(sum(Fraction(d - 1, d ** (j + 1)) for j in range(r)) == 1 - Fraction(1, d**r), "the coefficients of (1) add up to 1 - d^(-r)")
            need(lo <= lim.high[r] and lim.low[r] <= hi and hi - lo < eps, f"recursion (1), d = {d}, r = {r}")
        lo, hi = lim.c()
        need(hi - lo < 10 * eps, f"narrow enclosure of c_{d}")
        if d in CLAIMED_C and not quick:
            digits = Fraction(CLAIMED_C[d]) + (Fraction(1, 10**6) if variant == "c one step up" else 0)
            need(digits <= lo and hi < digits + Fraction(1, 10**6), f"c_{d} = {CLAIMED_C[d]}..., digits cut off")
            need(Fraction(*RECORD_LIMITS[d]) == Fraction(CLAIMED_C[d]), f"result.json, limit for d = {d}")
        if d in SOURCE_PROP_3_6 and not quick:
            src = Fraction(SOURCE_PROP_3_6[d])
            cut = Fraction(int(lo * 10**5), 10**5)
            need(int(lo * 10**5) == int(hi * 10**5), "five decimals of c_d are determined")
            need(abs(cut - src) <= Fraction(1, 10**5), f"source Proposition 3.6, d = {d}")
            note = "as printed there" if cut == src else f"the source prints {SOURCE_PROP_3_6[d]}"
            print(f"   c_{d} = {float(lo):.12f} (enclosure width {float(hi - lo):.1e}); cut to 5 decimals {float(cut):.5f}, {note}")
        elif not quick:
            print(f"   c_{d} = {float(lo):.12f} (enclosure width {float(hi - lo):.1e})")
    if not quick:  # source Table 4: e_h = 1 - q_h^2 for d = 2, and that their sum to h = 13 is 2.199340332
        lim = out[2]
        for h, text in enumerate(SOURCE_TABLE_4, start=1):
            value = 1 - lim.high[h] ** 2
            need(abs(value - Fraction(text)) <= Fraction(1, 10**10), f"source Table 4, e_{h}")
        need(abs(sum(1 - lim.high[h] ** 2 for h in range(1, 14)) - Fraction("2.199340332")) <= Fraction(2, 10**9), "source Table 4, sum to h = 13")
    return out


def lemma5(d: int, D: int, dist: np.ndarray, lim: Limits, variant: str = "") -> Fraction:
    """Lemma 5 for UB(d, D), with the distances from a...a found by search. Returns D - (mean distance to all n words)."""
    n = d**D
    far = {r: int((dist > D - r).sum()) for r in range(1, D + 1)}
    need(int(dist.sum()) == D * n - sum(n - far[r] for r in range(1, D + 1)), f"mean distance by the far words, d = {d}, D = {D}")
    gap_bound = Fraction(0)
    for r in range(1, D + 1):
        p = Fraction(far[r], n)
        need(1 - p <= Fraction(2 * d, d**r * (d - 1)), f"1 - p <= 2 d^(1-r)/(d-1), d = {d}, D = {D}, r = {r}")
        best_h = None
        if r <= lim.top:
            I = 0
            while 2 * r + 4 * I <= D and I <= lim.events:
                h = Fraction(1, d ** (r + I) * (d - 1))
                q = lim.trunc[r][I]
                if variant == "no square":
                    need(lim.low[r] - 2 * h <= p <= lim.high[r] + 2 * h, f"(wrong) Lemma 5 with q_r, d = {d}, D = {D}, r = {r}, I = {I}")
                elif variant == "p at least q^2":
                    need(p >= q * q, f"(wrong) p >= q^2, d = {d}, D = {D}, r = {r}, I = {I}")
                else:
                    need(q * q - 2 * h <= p <= q * q, f"proof of Lemma 5: q^2 - 2h <= p <= q^2, d = {d}, D = {D}, r = {r}, I = {I}")
                    need(lim.low[r] ** 2 - 2 * h <= p <= lim.high[r] ** 2 + 2 * h, f"Lemma 5, d = {d}, D = {D}, r = {r}, I = {I}")
                best_h = h
                I += 1
        term = Fraction(2 * d, d**r * (d - 1))
        gap_bound += min(term, 2 * best_h) if best_h is not None else term
    # Theorem 3 at finite D: |sum_r (1 - p_(D,r)) - c_d| <= sum of the bounds above + the tail of c_d beyond r = D
    lo, hi = lim.c()
    value = Fraction(D * n - int(dist.sum()), n)
    gap_bound += Fraction(2 * d, d**D * (d - 1) ** 2)
    need(lo - gap_bound <= value <= hi + gap_bound, f"Theorem 3 at finite D: d = {d}, D = {D}")
    return value


def part_de(quick: bool, lims: dict[int, Limits]) -> None:
    t0 = time.time()
    for d, D in ((2, 1), (2, 2), (2, 3), (2, 5), (3, 2), (3, 3), (4, 2), (5, 3)):
        encoding_agrees(d, D)
    sizes = {2: 20, 3: 12, 4: 9, 5: 8, 6: 7, 7: 6, 10: 5}
    if quick:
        sizes = {2: 14, 3: 8, 4: 6, 5: 5, 6: 4, 7: 4, 10: 3}
    shown = {}
    for d, top in sizes.items():
        for D in range(1, top + 1):
            dist = from_zero(d, D)
            n = d**D
            if D <= 6 and n <= 5000:  # the search on numbers against the plain search on tuples
                plain = bfs_plain((0,) * D, d)
                for y, v in plain.items():
                    need(int(dist[sum(letter * d ** (D - 1 - p) for p, letter in enumerate(y))]) == v, "search on numbers against search on tuples")
            if n <= 300000:
                lemmas3and4(d, D, dist)
            value = lemma5(d, D, dist, lims[d])
            shown.setdefault(d, []).append((D, value))
            if d == 2 and D in SOURCE_TABLE_1:
                need(abs(Fraction(int(dist.sum()), n - 1) - Fraction(SOURCE_TABLE_1[D][1])) <= Fraction(1, 10**4), f"source Table 1, maximum column, D = {D}")
            if d == 2 and D in SOURCE_TABLE_2 and not quick:
                widths = [int((dist == k).sum()) for k in range(1, D + 1)]
                need(widths == SOURCE_TABLE_2[D], f"source Table 2, D = {D}: {widths}")
    for d, rows in shown.items():
        lo, _hi = lims[d].c()
        tail = ", ".join(f"D={D}: {float(v):.6f}" for D, v in rows[-3:])
        print(f"   d = {d}: D - (mean distance from a...a to all words) -> c_{d} = {float(lo):.6f};  {tail}")
    print(f"D/E. Lemmas 3, 4, 5 and Theorem 3 at finite D by search from a...a: largest D per d {sizes}; {time.time() - t0:.1f} s", flush=True)


# ---------------------------------------------------------------------------------------------------------------------


def expect_failure(name: str, run) -> bool:
    global CHECKS
    before = CHECKS
    try:
        run()
    except Fail as error:
        CHECKS = before
        print(f"   noticed: {name}: {str(error)[:140]}")
        return True
    CHECKS = before
    print(f"   NOT NOTICED: {name}")
    return False


def main() -> int:
    quick = "--quick" in sys.argv[1:]
    t_start = time.time()
    try:
        part_a(quick)
        t0 = time.time()
        lemma1(quick=quick)
        print(f"B. Lemma 1 (all small families, weighted families, one place at a time): {time.time() - t0:.1f} s", flush=True)
        t0 = time.time()
        lemma2(quick=quick)
        print(f"C1. Lemma 2 (every short sequence of moves, both directions of the set equality): {time.time() - t0:.1f} s", flush=True)
        t0 = time.time()
        theorem2(quick=quick)
        print(f"C2. Theorem 2 for word networks (all on two places, random ones, named ones): {time.time() - t0:.1f} s", flush=True)
        t0 = time.time()
        walks(quick=quick)
        print(f"D0. walks of shifts in the proof of Lemma 3: {time.time() - t0:.1f} s", flush=True)
        t0 = time.time()
        lims = limits_checks(quick=quick)
        print(f"E0. q_r from counts of words, recursion (1), c_d, source Table 4 and Proposition 3.6: {time.time() - t0:.1f} s", flush=True)
        part_de(quick, lims)
    except Fail as error:
        print(f"FAIL: {error}")
        return 1
    print(f"checks passed: {CHECKS}  ({time.time() - t_start:.1f} s)")

    print("Wrong variants, each must be noticed:")
    small = from_zero(2, 12), from_zero(3, 6)
    lim2 = lims[2]
    wrong = [
        ("Lemma 1 with a letter that is not of least weight", lambda: lemma1("any letter", True)),
        ("Lemma 1, letter replaced in one set only", lambda: lemma1("one set only", True)),
        ("Lemma 2 with maps that are not injective", lambda: lemma2("not injective", True)),
        ("Lemma 2 with h' = g o h", lambda: lemma2("other order", True)),
        ("Theorem 2 with a most probable letter", lambda: theorem2("most probable letter", True)),
        ("section 3 with |B_1(x)| >= 2d + 1", lambda: [network_checks(d, D, "B1 at least 2d+1") for d, D in ((2, 2), (2, 3), (3, 2))]),
        ("Theorem 1 with another word at the maximum", lambda: [network_checks(d, D, "another word ties") for d, D in ((2, 2), (2, 5), (3, 3))]),
        ("record with S(2,10) one larger", lambda: network_checks(2, 10, "record plus one")),
        ("Lemma 3 without min(alpha, gamma)", lambda: lemmas3and4(2, 12, small[0], "no way back")),
        ("Lemma 4 with places i..r+i-1", lambda: lemmas3and4(3, 6, small[1], "length r+i")),
        ("Lemma 4 read from one side only", lambda: lemmas3and4(2, 12, small[0], "one side")),
        ("shortest walk one step longer", lambda: walks("walk too short", True)),
        ("recursion (1) with q_(r+j)", lambda: limits_checks("index r+j", True)),
        ("c_d one step of 10^-6 up", lambda: limits_checks("c one step up", False)),
        ("Lemma 5 with q_r in place of q_r^2", lambda: lemma5(2, 12, small[0], lim2, "no square")),
        ("Lemma 5 proof with p >= q^2", lambda: lemma5(2, 12, small[0], lim2, "p at least q^2")),
    ]
    import contextlib
    import io

    ok = True
    for name, run in wrong:
        with contextlib.redirect_stdout(io.StringIO()) as buffer:
            result = expect_failure(name, run)
        print([line for line in buffer.getvalue().splitlines() if "oticed" in line or "NOT" in line][-1])
        ok = ok and result
    if not ok:
        print("FAIL: a wrong variant was not noticed")
        return 1
    print(f"all {len(wrong)} wrong variants noticed  (total {time.time() - t_start:.1f} s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
