"""Second half of the separate check of t_3(4) >= 91 (account D, claude-fable-5-2, 2026-12-24).

    cc -O2 -o k7n_fable docs/review-d/choice_threshold_k7n_fable_exact.c
    ./k7n_fable gen 7 4 91 > gen.txt          # my classes, about 1 minute
    ./k7n_fable count 7 4 > count.txt         # every labelled family, about 5 minutes
    python3 -c "import gzip,json;print('\\n'.join(c or '-' for c in json.loads(gzip.open('problems/choice_threshold_k7n/classes.json.gz').read())['classes']))" > rows.txt
    ./k7n_fable canon 7 4 91 < rows.txt > canon.txt   # the recorded classes in my canonical form, about 1 minute
    python3 docs/review-d/choice_threshold_k7n_fable_bounds.py 7 4 91 gen.txt count.txt [canon.txt]

Checks, with integers and exact fractions only:
1. the orbits of the classes in gen.txt add up to the labelled count in count.txt, in total and in each cell
   of the table by numbers of colours that lie in two, three and four lists;
2. every class needs at least BOUND large-side lists: bound A is above BOUND, or the larger of bound A and
   bound B, rounded up, is at least BOUND;
3. if canon.txt is given: the recorded classes are exactly the classes of gen.txt.
Prints the classes that bounds A and B do not put above BOUND. Exit 0 only if 1 to 3 hold.
"""

import sys
from collections import Counter
from fractions import Fraction
from math import factorial


def main(args):
    m, l, bound = map(int, args[:3])
    scale = l ** (m - l)
    cells, labelled, low, above, lines = Counter(), 0, [], 0, set()
    for line in open(args[3]):
        f = line.split()
        lines.add(line)
        masks = [] if f[0] == "-" else [int(f[0][i:i + 2], 16) for i in range(0, len(f[0]), 2)]
        sizes = Counter(min(bin(s).count("1"), 4) for s in masks)
        orbit = factorial(m) // int(f[1])
        assert factorial(m) % int(f[1]) == 0
        labelled += orbit
        cells[sizes[2], sizes[3], sizes[4]] += orbit
        a = int(f[2])
        if len(f) == 3:
            assert a > bound * scale, line
            above += 1
            continue
        forced, larger = int(f[3]), int(f[4])
        parts = [tuple(map(int, x.split(":"))) for x in f[5:]]
        assert sum(count for _, count in parts) == larger
        weight = sum((Fraction(count, degree) for degree, count in parts), Fraction(0))
        b = forced + -(-weight.numerator // weight.denominator)
        if max(-(-a // scale), b) < bound:
            print(f"FAIL: class {f[0]} has bounds A = {Fraction(a, scale)}, B = {b}")
            return 1
        if b <= bound:
            low.append((f[0], Fraction(a, scale), forced, larger, parts, b))
    counted, table = None, Counter()
    for line in open(args[4]):
        f = line.split()
        if f[0] == "labelled":
            counted = int(f[1])
        elif f[0] == "hist":
            table[int(f[1]), int(f[2]), int(f[3])] = int(f[4])
    print(f"{len(lines)} classes standing for {labelled} labelled families; counted directly: {counted}; "
          f"the {len(table)} cells of the table agree: {cells == table}")
    if labelled != counted or cells != table:
        return 1
    print(f"bound A is above {bound} for {above} classes; of the other {len(lines) - above}, bound B leaves {len(low)}:")
    for row, a, forced, larger, parts, b in low:
        print(f"  {row}: A = {a}, {forced} forced sets, {larger} larger ones with max deg:count {parts}, B = {b}")
    if len(args) > 5:
        recorded = set(open(args[5]))
        print(f"recorded classes: {len(recorded)} different forms; equal to mine: {recorded == lines}")
        if recorded != lines:
            return 1
    print(f"OK: every admissible family of {m} lists of size {l} needs at least {bound} lists on the large side")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
