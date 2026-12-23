"""OA(80; 5^1 2^12; 3) by doubling the published OA(40; 5^1 2^6; 3).

The 40-run array is construction X1 as printed (transposed) in the appendix of Brouwer, Cohen,
Nguyen, "Orthogonal arrays of strength 3 and small run sizes", J. Statist. Plann. Inference 136
(2006) 3268-3280 (preprint oa3.pdf, read 2026-12-22). Doubling [G X X; G X 1-X], G the 5-level
column and X the six 2-level columns, gives 80 runs with one 5-level and twelve 2-level columns.
Strength 3 is checked by counting every level triple of every three columns.
"""
from collections import Counter
from itertools import combinations

X1 = """0000000011111111222222223333333344444444
0110011001100110011001100110011001100110
0101010101011010000011110011001111000011
0101101000001111001100111100001101010101
0000111100110011110000110101010101011010
0011001111000011010101010101101000001111
1100001101010101010110100000111100110011""".split()


def strength3(rows, levels):
    n = len(rows)
    for cols in combinations(range(len(levels)), 3):
        cells = levels[cols[0]] * levels[cols[1]] * levels[cols[2]]
        count = Counter(tuple(r[c] for c in cols) for r in rows)
        if n % cells or len(count) != cells or set(count.values()) != {n // cells}:
            return False
    return True


base = [[int(col[i]) for col in X1] for i in range(40)]
assert all(0 <= r[0] < 5 and set(r[1:]) <= {0, 1} for r in base)
assert strength3(base, [5] + [2] * 6)
doubled = [r + r[1:] for r in base] + [r + [1 - x for x in r[1:]] for r in base]
assert len(doubled) == 80 and all(len(r) == 13 for r in doubled)
assert strength3(doubled, [5] + [2] * 12)
print("X1 is an OA(40; 5 2^6; 3); its doubling is an OA(80; 5 2^12; 3)")
