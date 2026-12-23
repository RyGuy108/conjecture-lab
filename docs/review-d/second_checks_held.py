"""Second checks of recorded constructions in problems without a claim file (account D, claude-opus-5-6).

    python3 docs/review-d/second_checks_held.py [PROBLEM ...]

Like second_checks.py: each construction is read from its record and checked again from the definition in
STATEMENT.md, with other code and another method than the problem's verify.py. The values are typed here from
status.toml (23 December 2026). Only these lower bounds, covers and colourings are checked: no upper bound that
rests on a search or a SAT proof, no literature. Record formats were read in the docstrings of verify.py, not its
code. Each check must also refuse a damaged copy. Integers only.
"""

import copy
import json
import sys
from collections import defaultdict
from itertools import combinations
from math import gcd, isqrt
from pathlib import Path

PROBLEMS = Path(__file__).parents[2] / "problems"
CHECKS = []


def check(slug, what, record="result.json", damage=None):
    def add(function):
        CHECKS.append((slug, what, record, function, damage))
        return function

    return add


def masks(word, first=1):
    """{colour: the set of integers first, first + 1, ... with that colour, as bits}"""
    out = defaultdict(int)
    for x, colour in enumerate(word, first):
        out[colour] |= 1 << x
    return out


# Hypergraph Ramsey numbers --------------------------------------------------------------------------------------
def no_clique(points, k, size, good):
    """No `size` points have all their k-subsets in `good`: grow sets, keeping the points that still fit."""

    def grow(chosen, left):
        if len(chosen) == size:
            return False
        for i, p in enumerate(left):
            rest = [q for q in left[i + 1 :] if all((*c, p, q) in good for c in combinations(chosen, k - 2))]
            if len(chosen) + 1 + len(rest) >= size and not grow([*chosen, p], rest):
                return False
        return True

    start = combinations(range(points), k - 1)
    for first in start:
        left = [q for q in range(first[-1] + 1, points) if (*first, q) in good]
        if len(first) + len(left) >= size and not grow(list(first), left):
            return False
    return True


def flip_triples(r):
    r["colourings"][0]["colour0_triples"] = r["colourings"][0]["colour0_triples"][:-900]


@check("hypergraph_ramsey_lower", "R(4,5;3) >= 38", damage=flip_triples)
def triples(record):
    c = next(c for c in record["colourings"] if (c["k"], c["s"], c["t"]) == (3, 4, 5))
    red = {tuple(t) for t in c["colour0_triples"]}
    blue = set(combinations(range(c["points"]), 3)) - red
    return c["points"] == 37 and len(red) == len(c["colour0_triples"]) and no_clique(37, 3, 4, red) and no_clique(37, 3, 5, blue)


def drop_ratio(r):
    c = next(c for c in r["colourings"] if c.get("q") == 47)
    c["colour0_cross_ratios"] = c["colour0_cross_ratios"][1:]


@check("hypergraph_ramsey_lower", "R(5,5;4) >= 49", damage=drop_ratio)
def projective(record):
    c = next(c for c in record["colourings"] if (c["k"], c["s"], c["t"]) == (4, 5, 5))
    q, zero = c["q"], set(c["colour0_cross_ratios"])
    line = [(x, 1) for x in range(q)] + [(1, 0)]
    det = lambda a, b: a[0] * b[1] - a[1] * b[0]
    inverse = [0] + [pow(x, -1, q) for x in range(1, q)]

    def colour(a, b, c_, d):  # the same for every order of the four points, or the colouring means nothing
        return det(a, c_) * det(b, d) * inverse[det(a, d) * det(b, c_) % q] % q in zero

    red, blue = set(), set()
    for four in combinations(range(q + 1), 4):
        w, x, y, z = (line[i] for i in four)
        side = {colour(w, x, y, z), colour(x, w, y, z), colour(x, y, z, w)}  # transposition and 4-cycle generate S_4
        if len(side) != 1:
            return False
        (red if side.pop() else blue).add(four)
    return q == 47 and no_clique(48, 4, 5, red) and no_clique(48, 4, 5, blue)


# Covering codes: a linear code covers with radius R when every syndrome is a sum of at most R multiples of
# columns of a parity check matrix.
def spoil_code(r):
    r["codes"][0]["code"][5][0] = (r["codes"][0]["code"][5][0] + 1) % 7
    r["codes"][1]["R"] = 4


def covers(entry, size, radius):
    q, n = entry["q"], entry["n"]
    code = {tuple(w) for w in entry["code"]}
    if entry["R"] != radius or len(code) != size or q != 7:
        return False
    basis, span = [], {(0,) * n}
    for word in sorted(code):
        if word not in span:
            basis.append(word)
            span = {tuple((x + c * y) % q for x, y in zip(v, word)) for v in span for c in range(q)}
    if span != code:
        return False
    rows, pivots = [list(b) for b in basis], []
    for i in range(len(rows)):
        p = next(j for j in range(n) if rows[i][j])
        scale = pow(rows[i][p], -1, q)
        rows[i] = [x * scale % q for x in rows[i]]
        for k in range(len(rows)):
            if k != i and rows[k][p]:
                rows[k] = [(x - rows[k][p] * y) % q for x, y in zip(rows[k], rows[i])]
        pivots.append(p)
    free = [j for j in range(n) if j not in pivots]
    # syndrome of e_j: -(row entries) for a pivot column, a unit vector for a free one, packed in base q
    place = {j: q**i for i, j in enumerate(free)}
    column = {j: [place[j] if f == j else 0 for f in free] for j in free}
    for row, p in zip(rows, pivots):
        column[p] = [-row[f] % q * place[f] for f in free]
    digits = [q**i for i in range(len(free))]

    def add(s, parts):
        return sum((s // d % q + x // d) % q * d for d, x in zip(digits, parts))

    steps = [[c * (x // d) % q * d for d, x in zip(digits, column[j])] for j in range(n) for c in range(1, q)]
    reached = frontier = {0}
    for _ in range(radius):
        frontier = {add(s, step) for s in frontier for step in steps} - reached
        reached = reached | frontier
    return len(reached) == q ** len(free)


@check("qary_covering_codes", "K_7(7,3) <= 343", damage=spoil_code)
def code_7_3(record):
    return covers(next(c for c in record["codes"] if c["n"] == 7), 343, 3)


@check("qary_covering_codes", "K_7(8,5) <= 49", damage=lambda r: r["codes"][1]["code"].pop())
def code_8_5(record):
    return covers(next(c for c in record["codes"] if c["n"] == 8), 49, 5)


# Quadratic van der Waerden numbers: shift each colour class by each difference. The lower bounds only.
QUADRATIC = {(1, 2): 82, (1, 3): 81, (1, 4): 75, (1, 5): 89, (1, 6): 73, (1, 8): 53, (2, 3): 41, (3, 2): 63, (4, 1): 118,
             (5, 1): 93, (2, 5): 45, (3, 4): 75, (4, 3): 81, (5, 2): 146, (3, 5): 79, (5, 3): 145, (7, 1): 131, (4, 5): 113,
             (7, 3): 203, (9, 1): 229, (1, 10): 53, (3, 8): 35, (4, 7): 97, (1, 11): 45, (5, 7): 175, (7, 5): 297, (1, 12): 55,
             (2, 11): 23, (3, 10): 81, (4, 9): 76, (1, 13): 65, (5, 9): 73}


def recolour(r):
    for e in r["entries"]:
        e["colouring"] = "0" * len(e["colouring"])


@check("quadratic_vdw_four_colour", "W(ex^2 + fx; 4) >= the 32 values claimed", damage=recolour)
def quadratic(record):
    found = {(x["e"], x["f"]): x for x in record["entries"]}
    for (e, f), w in QUADRATIC.items():
        word = found[e, f]["colouring"]
        if found[e, f]["W"] != w or len(word) != w - 1 or set(word) - set("0123"):
            return False
        steps = {abs(e * d * d + f * d) for d in range(-w, w + 1)} - {0}
        if any(m & m >> s for m in masks(word).values() for s in steps if s < w):
            return False
    return True


# Rado numbers: a(x + y) = bz with gcd(a, b) = 1 means z = at, x + y = bt. Reflect the class of at and shift it.
def rado_colouring(a, b, digits):
    word = []
    for i in range(1, a**3 * b):
        if i % a:
            word.append(int(2 * (i % (a * b)) >= a * b))
        else:
            word.append(int(digits[i // (a * a) - 1]) if i % (a * a) == 0 else 2)
    return word


def rado_error(a, b, word):
    """A monochromatic solution (t) of ax + ay = bz on 1..n, or None."""
    n, classes = len(word), masks(word)
    mirror = {c: masks(word[::-1], 0)[c] for c in classes}  # bit n - x for each x of colour c
    for t in range(1, n // a + 1):
        c, shift = word[a * t - 1], n - b * t  # y = bt - x sits at bit n - y = x + (n - bt)
        moved = classes[c] << shift if shift >= 0 else classes[c] >> -shift
        if moved & mirror[c]:
            return t
    return None


def flip_digit(r):
    for run in r["runs"]:
        run["d"] = "01"[run["d"][0] == "0"] + run["d"][1:]


@check("rado_three_colour_ax_ay_bz", "R3(15, b) >= 15^3 b for b = 26, 28, 29", "lower_bounds.json", flip_digit)
def rado_15(record):
    runs = {(r["a"], r["b"]): r for r in record["runs"]}
    for b in (26, 28, 29):
        run = runs[15, b]
        if gcd(15, b) != 1 or run["n"] != 15**3 * b - 1 or len(run["d"]) != 15 * b - 1:
            return False
        if rado_error(15, b, rado_colouring(15, b, run["d"])) is not None:
            return False
    return True


# ax + 11y = 11z with gcd(a, 11) = 1 means x = 11t, z = y + at.
def one_change(r):
    for c in r["colourings"]:
        c["colouring"] = c["colouring"][:-1] + "012"[(int(c["colouring"][-1]) + 1) % 3]


@check("rado_three_colour_b11", "R3(a) >= a^3 + a^2 + 23a + 1 for a = 17, 18, 19", "lower_bounds.json", one_change)
def rado_11(record):
    found = {c["a"]: c["colouring"] for c in record["colourings"]}
    for a in (17, 18, 19):
        word = found[a]
        if len(word) != a**3 + a * a + 23 * a or set(word) - set("012"):
            return False
        classes = masks(word)
        if any(m & m >> a * t for t in range(1, len(word) // 11 + 1) for m in [classes[word[11 * t - 1]]]):
            return False
    return True


# Cyclic Ramsey numbers. Nested chords: best[i][len] over the arcs of the circle, outside in. Cliques: bit sets.
def nested(red, n):
    """The most pairwise nested red chords, over all ways to cut the circle."""
    best = [[0] * (n + 1) for _ in range(n)]
    for size in range(2, n + 1):
        for i in range(n):
            j = (i + size - 1) % n
            best[i][size] = max(best[(i + 1) % n][size - 1], best[i][size - 1], best[(i + 1) % n][size - 2] + red[i][j])
    return max(best[i][n] for i in range(n))


def clique_number_below(near, size):
    def grow(left, need):
        if need == 0:
            return True
        # colour greedily: a clique takes one vertex from each class
        order, rest, colours = [], left, 0
        while rest:
            colours, free = colours + 1, rest
            while free:
                v = free.bit_length() - 1
                order.append((colours, v))
                rest ^= 1 << v
                free &= ~(1 << v) & ~near[v]
        for bound, v in reversed(order):
            if bound < need:
                return False
            if grow(left & near[v], need - 1):
                return True
            left ^= 1 << v
        return False

    return not grow((1 << len(near)) - 1, size)


def longest_cyclic_path(blue, n):
    longest = 1
    for start in range(n):
        length = [1] * n
        for y in range(n):
            for x in range(y):
                if blue[(start + x) % n][(start + y) % n]:
                    length[y] = max(length[y], length[x] + 1)
        longest = max(longest, *length)
    return longest


def fewer_red(r):
    r["constructions"][0]["red_residues"] = [0]
    for c in r["colourings"]:
        c["colouring"] = [row.replace("B", "R") for row in c["colouring"]]


@check("cyclic_ramsey_nested_matching", "R_cyc(NM_2k, K_l) >= kl for 1 <= k <= 10, 2 <= l <= 10", damage=fewer_red)
def cyclic(record):
    (rule,) = record["constructions"]
    for k in range(1, 11):
        for l in range(2, 11):
            n = k * l - 1
            reds = {x % l for x in rule["red_residues"]}
            red = [[int(u != v and (v - u) % n % l in reds) for v in range(n)] for u in range(n)]
            if any(red[u][v] != red[v][u] for u in range(n) for v in range(u)) or n > 1 and nested(red, n) >= k:
                return False
            near = [sum(1 << v for v in range(n) if u != v and not red[u][v]) for u in range(n)]
            if not clique_number_below(near, l):
                return False
    return True


@check("cyclic_ramsey_nested_matching", "each recorded colouring of K_n^cyc avoids both graphs", damage=fewer_red)
def cyclic_recorded(record):
    for c in record["colourings"]:
        n, rows = c["n"], c["colouring"]
        if len(rows) != n or any(rows[u][v] != rows[v][u] or rows[u][v] not in "RB" for u in range(n) for v in range(u)):
            return False
        red = [[int(x == "R") for x in row] for row in rows]
        blue = [[int(x == "B") for x in row] for row in rows]
        if nested(red, n) >= c["k"]:
            return False
        if c["kind"] == "K" and not clique_number_below([sum(b << v for v, b in enumerate(row)) for row in blue], c["l"]):
            return False
        if c["kind"] == "MP" and longest_cyclic_path(blue, n) >= c["l"]:
            return False
    return bool(record["colourings"])


# Alternating paths visit 1, b, 2, b - 1, ...: the ends of a shrinking interval, by turns.
def swap_colours(r):
    for c in r["lower_bounds"]:
        red = {tuple(e) for e in c["red_edges"]}
        c["red_edges"] = [list(e) for e in combinations(range(1, c["n"] + 1), 2) if e not in red]


@check("ordered_ramsey_alt_paths", "R_ord(K_3, P_9^alt) >= 20 and R_ord(K_4, P_7^alt) >= 23", damage=swap_colours)
def alternating(record):
    found = {(c["a"], c["b"]): c for c in record["lower_bounds"]}
    for (a, b), n in {(3, 9): 19, (4, 7): 22}.items():
        red = {tuple(e) for e in found[a, b]["red_edges"]}
        if found[a, b]["n"] != n or any(not 1 <= u < v <= n for u, v in red):
            return False
        near = [sum(1 << v for v in range(n) if (min(u, v) + 1, max(u, v) + 1) in red) for u in range(n)]
        if not clique_number_below(near, a):
            return False
        # at_right[l, r]: most vertices on a blue path that has just come to r from l and stays between them
        at_right, at_left = {}, {}
        for size in range(1, n):
            for l in range(1, n - size + 1):
                r = l + size
                blue = (l, r) not in red
                at_right[l, r] = 1 + max([at_left[x, r] for x in range(l + 1, r) if (x, r) not in red], default=0)
                at_left[l, r] = 1 + max([at_right[l, x] for x in range(l + 1, r) if (l, x) not in red], default=0)
                if blue and 1 + at_right[l, r] >= b:
                    return False
    return True


# Discrepancy: rule out every sign vector with all |row sums| <= 4 by choosing signs one at a time.
def smaller_entry(r):
    r["matrix"][0][0] = 0


@check("spencer_discrepancy_lower", "C_10c >= 5/sqrt(8)", damage=smaller_entry)
def discrepancy(record):
    a, n, unit = record["matrix"], record["n"], record["denominator"]
    if n != 8 or len(a) != n or any(len(row) != n or max(map(abs, row)) > unit for row in a):
        return False

    def balanced(column, sums):
        reach = [sum(abs(x) for x in row[column:]) for row in a]
        if any(abs(s) - left > 4 * unit for s, left in zip(sums, reach)):
            return False
        return column == n or any(balanced(column + 1, [s + e * row[column] for s, row in zip(sums, a)]) for e in (1, -1))

    return not balanced(0, [0] * n)


# Unit distances in Q(sqrt 3, sqrt 5, sqrt 11): basis element m is the root of the product of the primes in the bits
# of m (3 for bit 0, 5 for bit 1, 11 for bit 2), the order of the record.
def times(a, b):
    out = [0] * 8
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                both = i & j
                out[i ^ j] += x * y * (3 if both & 1 else 1) * (5 if both & 2 else 1) * (11 if both & 4 else 1)
    return out


def negative(a):
    """Whether sum a_m root_m < 0; an element that is not zero is told from zero by its coefficients."""
    if not any(a):
        return False
    scale = 10**40
    low = high = 0
    for m, x in enumerate(a):
        square = (3 if m & 1 else 1) * (5 if m & 2 else 1) * (11 if m & 4 else 1)
        root = isqrt(square * scale * scale)
        low += min(x * root, x * (root + 1))
        high += max(x * root, x * (root + 1))
    if low <= 0 <= high:
        raise ValueError("not decided at this precision")
    return high < 0


def merge_colours(r):
    r["five_colouring"] = [min(c, 3) for c in r["five_colouring"]]


@check("udg_five_chromatic_disks", "1,649 points, 8,645 unit edges, 5-coloured, inside the disk of radius 3/2", damage=merge_colours)
def unit_distances(record):
    points, unit, colours = record["points"], record["denominator"], record["five_colouring"]
    if record["field_basis"] != ["1", "sqrt3", "sqrt5", "sqrt15", "sqrt11", "sqrt33", "sqrt55", "sqrt165"]:
        return False
    if record["disk"] != {"centre": [[1, 1], [0, 1]], "radius": [3, 2]} or len(colours) != 1649 or set(colours) - set(range(5)):
        return False
    if len({tuple(p) for p in points}) != 1649 or len({tuple(sorted(e)) for e in record["edges"]}) != 8645:
        return False

    def square(p):
        return [x + y for x, y in zip(times(p[:8], p[:8]), times(p[8:], p[8:]))]

    one = [unit * unit] + [0] * 7
    for u, v in record["edges"]:
        if colours[u] == colours[v] or square([x - y for x, y in zip(points[u], points[v])]) != one:
            return False
    for p in points:  # 4 |p - (1, 0)|^2 < 9, all times unit^2
        s = [4 * x for x in square([p[0] - unit, *p[1:]])]
        if not negative([s[0] - 9 * unit * unit, *s[1:]]):
            return False
    return True


# Sorting pairs in bins: a move sends the smallest card of the left pile right and the largest of the right pile left.
# That commutes with calling the cards above k large and the others small, so it is enough to follow, for every k,
# how many large cards each pile holds. Winkler's lower bound ceil(n(2n - 1)/3) is cited, not checked.
def drop_move(r):
    for s in r["solutions"]:
        s["moves"] = s["moves"][:-2] + s["moves"][-1:] * 2


@check("a013927_sorting_pairs", "a(29) = 551 and a(35) = 805, given Winkler's lower bound", damage=drop_move)
def sorting_pairs(record):
    found = {s["n"]: s["moves"] for s in record["solutions"]}
    for n, value in {29: 551, 35: 805}.items():
        moves = found[n]
        if len(moves) != value or value != -(-n * (2 * n - 1) // 3) or not all(1 <= b < n for b in moves):
            return False
        for k in range(1, n):
            large = [0] * k + [2] * (n - k)
            for b in moves:
                if large[b - 1] < 2 and large[b] > 0:
                    large[b - 1] += 1
                    large[b] -= 1
            if large != [2] * (n - k) + [0] * k:
                return False
    return True


def main(names):
    unknown, failed = set(names) - {c[0] for c in CHECKS}, False
    if unknown:
        raise SystemExit(f"no check for {', '.join(sorted(unknown))}")
    for slug, what, name, function, damage in CHECKS:
        if names and slug not in names:
            continue
        record = json.loads((PROBLEMS / slug / name).read_text())
        wrong = copy.deepcopy(record)
        damage(wrong)
        holds, refused = function(record), not function(wrong)
        failed |= not (holds and refused)
        print(f"{'ok  ' if holds and refused else 'FAIL'} {slug}: {what}"
              + ("" if holds else ": does not hold") + ("" if refused else ": damaged copy accepted"), flush=True)
    return failed


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
