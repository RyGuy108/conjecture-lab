"""Review checker (account D) for ordered_ramsey_five_vertex. Shares no code with the repo.

    python3 docs/review-d/ordered_ramsey_five_vertex_check.py colourings RESULT_JSON
    python3 docs/review-d/ordered_ramsey_five_vertex_check.py cnf ROW N OUT.cnf
    python3 docs/review-d/ordered_ramsey_five_vertex_check.py compare A.cnf B.cnf
    python3 docs/review-d/ordered_ramsey_five_vertex_check.py extra RESULT_JSON   (needs cadical)

Definition used: the ordered graph G has a monochromatic copy in a red/blue colouring of
ordered K_n if some increasing f: [5] -> [n] sends all edges of G to one colour.
The LRAT proof is checked by ordered_ramsey_five_vertex_lrat.c, next to this file.
Integers only.
"""

import json
import subprocess
import sys
import tempfile
from itertools import combinations


def edges(text):
    return [(int(t[0]), int(t[1])) for t in text.split()]


# Typed from the definition: base graph on 1..5, then v -> p[v-1].
def relabel(base, p):
    return sorted(tuple(sorted((p[u - 1], p[v - 1]))) for u, v in base)


PENTAGON = edges("12 23 34 45 15")
HOUSE = PENTAGON + [(2, 5)]
G = {5: relabel(PENTAGON, (1, 3, 5, 4, 2)), 6: relabel(HOUSE, (1, 2, 5, 4, 3))}
assert G[5] == edges("12 13 24 35 45")
assert G[6] == edges("12 13 23 25 34 45")


def find_copy(n, adj, pattern):
    """Backtracking search for an increasing embedding of pattern into the graph adj."""
    back = [[a for a, b in pattern if b == v] for v in range(1, 6)]

    def extend(img):
        k = len(img)
        if k == 5:
            return img
        start = img[-1] + 1 if img else 1
        for w in range(start, n + 1):
            if all(w in adj[img[a - 1]] for a in back[k]):
                found = extend(img + [w])
                if found:
                    return found
        return None

    return extend([])


def mono_copies(n, red, pattern):
    out = 0
    for s in combinations(range(1, n + 1), 5):
        k = sum((s[a - 1], s[b - 1]) in red for a, b in pattern)
        out += k == 0 or k == len(pattern)
    return out


def adjacency(n, red):
    r = {v: set() for v in range(1, n + 1)}
    b = {v: set() for v in range(1, n + 1)}
    for i, j in combinations(range(1, n + 1), 2):
        side = r if (i, j) in red else b
        side[i].add(j)
        side[j].add(i)
    return r, b


def good(n, red, pattern):
    r, b = adjacency(n, red)
    a = find_copy(n, r, pattern) is None and find_copy(n, b, pattern) is None
    assert a == (mono_copies(n, red, pattern) == 0), "the two methods disagree"
    return a


def colourings(path):
    seen = set()
    with open(path) as fh:
        entries = json.load(fh)["lower_bounds"]
    for e in entries:
        row, n = e["row"], e["n"]
        pairs = [tuple(p) for p in e["red_edges"]]
        red = set(pairs)
        every = set(combinations(range(1, n + 1), 2))
        assert len(red) == len(pairs) and red <= every
        assert good(n, red, G[row]), f"row {row}: monochromatic copy"
        assert e["claim"] == f"R_ord(G{row}) >= {n + 1}"
        seen.add((row, n))
        flips = sum(good(n, red ^ {p}, G[row]) for p in sorted(every))
        r, b = adjacency(n, red)
        twins = []
        for u, v in combinations(range(1, n + 1), 2):
            if all(((min(u, w), max(u, w)) in red) == ((min(v, w), max(v, w)) in red)
                   for w in range(1, n + 1) if w not in (u, v)):
                twins.append((u, v, "red" if (u, v) in red else "blue"))
        rev = {(n + 1 - j, n + 1 - i) for i, j in red}
        print(f"row {row} n {n}: OK, {len(list(combinations(range(n), 5)))} subsets, "
              f"red {len(red)} blue {len(every) - len(red)}, "
              f"single flips still good {flips}/{len(every)}, "
              f"flip of 12 gives {mono_copies(n, red ^ {(1, 2)}, G[row])} mono copies, "
              f"reversal-invariant {rev == red}, with swap {rev == every - red}, twins {twins}")
        for i in range(1, n):
            print(f"  {i:2} " + "".join("1" if (i, j) in red else "0" for j in range(i + 1, n + 1)))
    assert seen == {(5, 18), (6, 25)}, seen
    for row in (5, 6):
        image = sorted(tuple(sorted((6 - a, 6 - b))) for a, b in G[row])
        print(f"reversal of G{row}: {image}, equal {image == G[row]}")


def cnf(row, n, out):
    var = {p: k for k, p in enumerate(combinations(range(1, n + 1), 2), 1)}
    clauses = []
    for s in combinations(range(1, n + 1), 5):
        lits = [var[s[a - 1], s[b - 1]] for a, b in G[row]]
        clauses += [lits, [-x for x in lits]]
    clauses.append([var[1, 2]])
    with open(out, "w") as fh:
        fh.write(f"p cnf {len(var)} {len(clauses)}\n")
        fh.writelines(" ".join(map(str, c)) + " 0\n" for c in clauses)
    print(f"row {row} n {n}: {len(var)} variables, {len(clauses)} clauses")


def sat(nvars, clauses):
    text = f"p cnf {nvars} {len(clauses)}\n" + "".join(" ".join(map(str, c)) + " 0\n" for c in clauses)
    with tempfile.NamedTemporaryFile("w", suffix=".cnf") as fh:
        fh.write(text)
        fh.flush()
        rc = subprocess.run(["cadical", "-q", "-n", fh.name], capture_output=True).returncode
    assert rc in (10, 20), rc
    return rc == 10


def clauses_for(row, n, lit):
    """Both clauses of every 5-subset, with lit(i, j) giving a literal or a bool (fixed pair)."""
    out = []
    for s in combinations(range(1, n + 1), 5):
        ls = [lit(s[a - 1], s[b - 1]) for a, b in G[row]]
        for sign in (1, -1):
            clause = set()
            for x in ls:
                if isinstance(x, bool):
                    if x == (sign == 1):
                        break
                else:
                    clause.add(sign * x)
            else:
                if not any(-x in clause for x in clause):
                    out.append(sorted(clause))
    return out


def extra(path):
    """G6 side statements of the claim. UNSAT answers here carry no certificate."""
    with open(path) as fh:
        e = json.load(fh)["lower_bounds"][1]
    assert e["row"] == 6 and e["n"] == 25
    red = {tuple(p) for p in e["red_edges"]}
    sat_positions = []
    for pos in range(1, 27):
        def lit(i, j):
            if pos in (i, j):
                v = j if i == pos else i
                return v if v < pos else v - 1
            return (i - (i > pos), j - (j > pos)) in red
        if sat(25, clauses_for(6, 26, lit)):
            sat_positions.append(pos)
    print("one-vertex extensions of the K_25 colouring, satisfiable positions:", sat_positions)

    used = {(s[a - 1], s[b - 1]) for s in combinations(range(1, 27), 5) for a, b in G[6]}
    print("n = 26 pairs in no clause:", sorted(set(combinations(range(1, 27), 2)) - used))

    def invariant(n, key):
        var = {}
        return sat_with(n, lambda i, j: var.setdefault(key(n, i, j), len(var) + 1), var)

    def sat_with(n, lit, var):
        cl = clauses_for(6, n, lit)
        return sat(len(var), cl)

    def rev(n, i, j):
        return min((i, j), (n + 1 - j, n + 1 - i))

    for n in (20, 21, 22):
        print(f"reversal-invariant n {n}: {'SAT' if invariant(n, rev) else 'UNSAT'}")
    for period, top in ((2, 15), (3, 16), (4, 18), (5, 18), (6, 19), (8, 19), (10, 21)):
        def shift(n, i, j, p=period):
            back = (i - 1) // p * p
            return (i - back, j - back)
        print(f"shift period {period}: n {top} {'SAT' if invariant(top, shift) else 'UNSAT'}, "
              f"n {top + 1} {'SAT' if invariant(top + 1, shift) else 'UNSAT'}")


def read(path):
    with open(path) as fh:
        lines = [l.split() for l in fh if l.strip() and l[0] not in "pc"]
    assert all(l[-1] == "0" for l in lines)
    return sorted(tuple(sorted(map(int, l[:-1]))) for l in lines)


if __name__ == "__main__":
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == "colourings":
        colourings(args[0])
    elif cmd == "extra":
        extra(args[0])
    elif cmd == "cnf":
        cnf(int(args[0]), int(args[1]), args[2])
    elif cmd == "compare":
        a, b = read(args[0]), read(args[1])
        print(f"{len(a)} and {len(b)} clauses, equal as multisets: {a == b}")
        sys.exit(a != b)
    else:
        sys.exit("unknown command")
