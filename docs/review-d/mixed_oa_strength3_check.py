"""Review-D checker for mixed_oa_strength3. Integers only; imports nothing from problems/.

    python3 docs/review-d/mixed_oa_strength3_check.py      (from the repo root)

It reads result.json and blocks.json and checks, from the definition in STATEMENT.md:
  1. every recorded array is a strength-3 OA (row bitmasks, one per column level), its
     rows are distinct, it is not of strength 4 among the two-level columns, and it covers
     the seven (N, big levels, a) triples named in the claim;
  2. the 80-run arrays are the expansion of the signed regular blocks in blocks.json;
  3. the 96-run arrays are the doubling [G X X; G X 1-X] of the 48-run array followed by
     the column merges RESULT.md describes (same multiset of rows);
  4. the upper ends of the "open" ranges (Rao bound on one block of the largest factor);
  5. that doubling the published OA(40; 5 . 2^6; 3) already gives OA(80; 5 . 2^12; 3);
  6. the counting argument that no five regular 16-run blocks give a >= 13.
It does not check the SAT/LRAT cross-check.
"""

import itertools
import json
from collections import Counter
from math import comb
from pathlib import Path

PROBLEM = Path(__file__).resolve().parents[2] / "problems" / "mixed_oa_strength3"


def columns_as_masks(rows, levels):
    masks = [[0] * s for s in levels]
    for r, row in enumerate(rows):
        assert len(row) == len(levels)
        for c, v in enumerate(row):
            assert type(v) is int and 0 <= v < levels[c]
            masks[c][v] |= 1 << r
    return masks


def strength(rows, levels, cols, masks):
    """True if every level combination of cols occurs N / prod times."""
    prod = 1
    for c in cols:
        prod *= levels[c]
    if len(rows) % prod:
        return False
    for combo in itertools.product(*(range(levels[c]) for c in cols)):
        m = (1 << len(rows)) - 1
        for c, v in zip(cols, combo):
            m &= masks[c][v]
        if bin(m).count("1") != len(rows) // prod:
            return False
    return True


def check_arrays(arrays):
    seen = []
    for i, e in enumerate(arrays):
        rows, levels = e["array"], e["levels"]
        assert len(rows) == e["N"]
        masks = columns_as_masks(rows, levels)
        for cols in itertools.combinations(range(len(levels)), 3):
            assert strength(rows, levels, cols, masks), (i, cols)
        binary = [c for c, s in enumerate(levels) if s == 2]
        bad4 = sum(not strength(rows, levels, q, masks) for q in itertools.combinations(binary, 4))
        big = tuple(sorted((s for s in levels if s != 2), reverse=True))
        distinct = len({tuple(r) for r in rows})
        cols_distinct = len({tuple(r[c] for r in rows) for c in range(len(levels))})
        assert cols_distinct == len(levels)
        seen.append((e["N"], big, len(binary)))
        print(f"entry {i}: OA({e['N']}; {big} 2^{len(binary)}; 3) ok; distinct rows {distinct}; "
              f"unbalanced binary 4-sets {bad4}/{comb(len(binary), 4)}")
    assert sorted(seen) == sorted(
        [(80, (5,), 10), (80, (5,), 11), (80, (5,), 12), (96, (3,), 18),
         (96, (4, 3), 11), (96, (6, 4), 10), (96, (4, 4, 3), 8)])


def check_blocks(arrays, blocks):
    """Entries 0..2: row (b, u) = (b, <u, v_bc> + e_bc mod 2)."""
    found = []

    def walk(x):  # accept any nesting; a block list is five lists of [vector, sign] data
        if isinstance(x, dict):
            for y in x.values():
                walk(y)
        elif isinstance(x, list):
            if len(x) == 5 and all(isinstance(b, list) and b for b in x):
                found.append(x)
            else:
                for y in x:
                    walk(y)

    walk(blocks)
    expansions = []
    for bl in found:
        for sign_is_bit in (True, False):
            try:
                rows = []
                for b, block in enumerate(bl):
                    for u in range(16):
                        row = [b]
                        for v, s in block:
                            e = s if sign_is_bit else (1 if s == -1 else 0)
                            row.append((bin(u & v).count("1") + e) % 2)
                        rows.append(row)
                expansions.append(sorted(map(tuple, rows)))
            except (TypeError, ValueError):
                pass
    for i in range(3):
        ok = sorted(map(tuple, arrays[i]["array"])) in expansions
        print(f"entry {i} equals a block expansion of blocks.json: {ok}")
        assert ok


def check_doubling(arrays, base):
    assert len(base) == 48
    levels = [3] + [2] * 9
    masks = columns_as_masks(base, levels)
    assert all(strength(base, levels, c, masks) for c in itertools.combinations(range(10), 3))
    d = [[r[0]] + r[1:] + r[1:] for r in base] + [[r[0]] + r[1:] + [1 - x for x in r[1:]] for r in base]
    recipes = {
        3: lambda g, b: [g] + b,
        4: lambda g, b: [2 * b[0] + b[1], g] + [b[c] for c in (4, 6, 8, 9, 11, 12, 13, 14, 15, 16, 17)],
        5: lambda g, b: [2 * g + b[1], 2 * b[0] + b[4]] + [b[c] for c in (6, 8, 10, 11, 12, 13, 14, 15, 16, 17)],
        6: lambda g, b: [2 * b[0] + b[1], 2 * b[9] + b[13], g] + [b[c] for c in (6, 8, 11, 12, 14, 15, 16, 17)],
    }
    for i, f in recipes.items():
        ok = Counter(tuple(f(r[0], r[1:])) for r in d) == Counter(map(tuple, arrays[i]["array"]))
        print(f"entry {i} equals doubling + merge of the 48-run array: {ok}")
        assert ok


def check_published_doubling():
    """Brouwer-Cohen-Nguyen 2006, construction X1: OA(40; 5 . 2^6; 3). Doubling it gives 5 . 2^12."""
    m = [[int(c) for c in w] for w in "000001 111001 100010 011010 001100 110100 101111 010111".split()]
    base = []
    for i in range(5):
        for row in m:
            tail = row[1:]
            base.append([i, row[0]] + tail[i:] + tail[:i])
    for rows, levels in ((base, [5] + [2] * 6),
                         ([r + r[1:] for r in base] + [r + [1 - x for x in r[1:]] for r in base],
                          [5] + [2] * 12)):
        masks = columns_as_masks(rows, levels)
        assert all(strength(rows, levels, c, masks) for c in itertools.combinations(range(len(levels)), 3))
        print(f"published X1 {'doubled' if len(rows) == 80 else 'array'}: OA({len(rows)}; 5 2^{len(levels) - 1}; 3) ok")


def check_rao():
    # strength 3 implies each block of the g-level factor is strength 2: 1 + sum(s-1) <= N/g
    for name, run, others, want in (
        ("5.2^a @80", 16, 0, 15), ("3.2^a @96", 32, 0, 31), ("4.3.2^a @96", 24, 2, 21),
        ("6.4.2^a @96", 16, 3, 12), ("4.4.3.2^a @96", 24, 5, 18)):
        a_max = run - 1 - others
        print(f"upper bound {name}: {a_max}")
        assert a_max == want


def check_regular_bound():
    # A block with distinct columns v in F_2^4 \ {0}. Three binary columns have triple-product
    # sum 16 * sign in a block when v_i + v_j + v_k = 0, else 0; five blocks must cancel, so
    # an even number of blocks contain each line {i,j,k}; summed over k, an even number
    # (so at most 4 of 5) of blocks have v_i + v_j among their columns. Hence
    # C(a,2) <= sum over blocks of #{pairs whose sum is not a column}.
    points = range(1, 16)
    for a, want_max, want_min in ((13, 12, 12), (14, 7, 7), (15, 0, 0)):
        vals = [sum(x ^ y not in A for x, y in itertools.combinations(A, 2))
                for A in map(set, itertools.combinations(points, a))]
        assert (max(vals), min(vals)) == (want_max, want_min)
        assert 5 * max(vals) < comb(a, 2)
        print(f"a={a}: {len(vals)} point sets, max P={max(vals)}, 5*max P={5 * max(vals)} < {comb(a, 2)}")
    # the sum-of-three identity itself, checked on every vector triple and sign
    for i, j, k in itertools.product(range(1, 16), repeat=3):
        total = sum((-1) ** bin(u & (i ^ j ^ k)).count("1") for u in range(16))
        assert total == (16 if i ^ j ^ k == 0 else 0)


def main():
    arrays = json.loads((PROBLEM / "result.json").read_text())["arrays"]
    blocks = json.loads((PROBLEM / "blocks.json").read_text())
    check_arrays(arrays)
    check_blocks(arrays, blocks)
    check_doubling(arrays, [[int(ch) for ch in row] for row in blocks["bases"]["oa48_3_2x9"]])
    check_published_doubling()
    check_rao()
    check_regular_bound()
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
