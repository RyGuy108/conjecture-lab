"""Numbers in this paper that were added or changed after the version of 21 December 2026.

    python3 papers/four_ramsey_type/numbers.py      (from the repository root; about a minute)

Reads the recorded witnesses and prints each number with a label. A comment in the .tex files
names the label a number comes from. Python standard library only, integers only.
"""

import gzip
import json
import subprocess
import sys
from itertools import combinations
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROBLEMS = ROOT / "problems"
QR = {a * a % 17 for a in range(1, 17)}


def ceil(a, b):
    return -(-a // b)


def controls():
    total = {"good": 0, "bad": 0}
    for slug in ("ramsey_c4c4k4k4", "choice_threshold_k7n", "turan_four_uniform_small",
                 "ordered_ramsey_five_vertex"):
        count = {kind: len(list((PROBLEMS / slug / "controls").glob(f"*/{kind}/*.json")))
                 for kind in total}
        for kind in total:
            total[kind] += count[kind]
        print(f"controls {slug}: {count['good']} good, {count['bad']} bad")
    print(f"controls, all four folders: {total['good']} good, {total['bad']} bad")


def k4_free(colour, c, n):
    adj = [sum(1 << v for v in range(n) if v != u and colour[u][v] == c) for u in range(n)]
    for u, v in combinations(range(n), 2):
        if adj[u] >> v & 1:
            common = rest = adj[u] & adj[v]
            while rest:
                w = (rest & -rest).bit_length() - 1
                rest &= rest - 1
                if adj[w] & common:
                    return False
    return True


def matrix(name):
    rows = json.loads((PROBLEMS / "ramsey_c4c4k4k4" / name).read_text())["rows"]
    return len(rows), [[None if x == "-" else int(x) for x in row] for row in rows]


def colouring_k96():
    """The split-block structure of the recorded colouring, read off the matrix, with the conditions (A)
    and (B) of problems/ramsey_c4c4k4k4/LEMMA.md. Vertices of a block are consecutive; a block has a
    sixth vertex when it and the first one form a pair of colour 2 or 3."""
    n, col = matrix("result.json")
    print(f"K{n}: edges per colour", [sum(row.count(c) for row in col) // 2 for c in range(4)])
    blocks, start = [], 0
    while start < n:
        six = start + 5 < n and col[start][start + 5] > 1 and all(col[v][start + 5] < 2 for v in range(start + 1, start + 5))
        blocks.append(list(range(start, start + 5 + six)))
        start += 5 + six
    beta = {v: t for t, block in enumerate(blocks) for v in block}
    assert len(blocks) == 17 and len(beta) == n
    split = {t: col[b[0]][b[5]] for t, b in enumerate(blocks) if len(b) == 6}

    def product(s, t):
        return 2 if (s - t) % 17 in QR else 3

    inside = [(u, v) for u, v in combinations(range(n), 2) if beta[u] == beta[v]]
    assert [(u, v) for u, v in inside if col[u][v] > 1] == [(blocks[t][0], blocks[t][5]) for t in split]
    cross = [(u, v) for u, v in combinations(range(n), 2) if beta[u] != beta[v]]
    changed = [(u, v) for u, v in cross if col[u][v] != product(beta[u], beta[v])]
    assert all(col[u][v] < 2 for u, v in changed)
    full = {}
    for t, c in split.items():
        u, w = blocks[t][0], blocks[t][5]
        near = [y for y in range(17) if y != t and product(t, y) == c]
        thin = [y for y in near if all(col[p][u] < 2 or col[p][w] < 2 for p in blocks[y])]
        full[t] = [y for y in near if y not in thin]
        assert all(product(y, z) != c for y, z in combinations(full[t], 2))                    # (A)
    for x, y in combinations(split, 2):
        assert not (split[x] == split[y] == product(x, y) and y in full[x] and x in full[y])   # (B)
    print(f"K{n}: split blocks and their colours {split}")
    print(f"K{n}: full blocks {full}")
    print(f"K{n}: pairs inside blocks {len(inside)}, between blocks {len(cross)}, of these recoloured to 0 or 1: {len(changed)}")


def exact_choice():
    data = json.loads(gzip.decompress((PROBLEMS / "choice_threshold_k7n/classes.json.gz").read_bytes()))
    print(f"t_{data['k']}({data['l']}) >= {data['lower_bound']}: {len(data['classes'])} classes")


def colouring_k89():
    n, col = matrix("controls/verify/good/n89.json")
    beta = [v // 5 for v in range(85)] + [0, 13, 3, 14]

    def product(s, t):
        return 2 if (s - t) % 17 in QR else 3

    # (F2): on each six-vertex block, the vertex y with the other five a 5-cycle in both colours
    for t in (0, 3, 13, 14):
        block = [v for v in range(n) if beta[v] == t]
        for c in (0, 1):
            apex = []
            for y in block:
                cycle = [v for v in block if v != y]
                nbrs = [v for v in cycle if col[y][v] == c]
                if (all(sum(col[u][v] == c for v in cycle if v != u) == 2 for u in cycle)
                        and len(nbrs) == 2 and col[nbrs[0]][nbrs[1]] == c):
                    apex.append(y)
            print(f"F2 block {t}, colour {c}: y = {apex}")
    # (F4): agreement with the product colouring on the 80 vertices of 0..84 outside B_t
    for v in range(85, 89):
        agree = [sum(col[v][u] == product(t, u // 5) for u in range(85) if u // 5 != t)
                 for t in range(17)]
        own = agree[beta[v]]
        agree[beta[v]] = -1
        print(f"F4 vertex {v}: own block {own} of 80, best other block {max(agree)} of 80")
    # which of the 312 pairs in colours 0, 1 between original blocks are needed
    low = [(u, v) for u, v in combinations(range(85), 2) if beta[u] != beta[v] and col[u][v] < 2]
    needed = []
    for u, v in low:
        c = product(beta[u], beta[v])
        common = [w for w in range(n) if w not in (u, v) and col[u][w] == c == col[v][w]]
        if any(col[a][b] == c for a, b in combinations(common, 2)):
            needed.append((u, v))
    print(f"pairs in colours 0, 1 between original blocks: {len(low)}, needed one by one: {len(needed)}")
    for u, v in set(low) - set(needed):
        col[u][v] = col[v][u] = product(beta[u], beta[v])
    assert k4_free(col, 2, n) and k4_free(col, 3, n)     # colours 0 and 1 only lost edges
    left = sum(1 for u, v in combinations(range(n), 2)
               if (col[u][v] > 1 if beta[u] == beta[v] else col[u][v] != product(beta[u], beta[v])))
    print(f"returned to the product colour at once: {len(low) - len(needed)}, still good; "
          f"pairs that then differ from the product: {left}")


def choice():
    k, l = 3, 4                    # l^l / (2^k (1 - k/(l(l+k))))
    top, bottom = l**l * l * (l + k), 2**k * (l * (l + k) - k)
    print(f"t_3(4) lower bound: {top}/{bottom} = {top * 100 // bottom}/100, ceiling {ceil(top, bottom)}")


def ordered():
    print(f"clauses for G_5 at n = 19: {2 * comb(19, 5)} of length 5 and 1 of length 1, "
          f"{2 * comb(19, 5) + 1} in all; variables {comb(19, 2)}")
    record = json.loads((PROBLEMS / "ordered_ramsey_five_vertex/unsat.json").read_text())["unsat"][0]
    print(f"proof by CaDiCaL 1.9.5: {record['lrat_bytes']} bytes; checks: {record['lrat_checks']}")
    stored = [p for p in json.loads((ROOT / "proofs/manifest.json").read_text())["proofs"]
              if p["problem"] == "ordered_ramsey_five_vertex"]
    for p in stored:
        assert p["cnf_sha256"] == record["cnf_sha256"]
        print(f"stored proof: {p['lrat_bytes']} bytes, {p['solver']}, release {p['release']}, "
              f"cake_lpr: {p['cake_lpr']}, lrat-check: {p['lrat_check']}")


def turan():
    done = subprocess.run(
        [sys.executable, str(ROOT / "docs/review-d/turan_four_uniform_small_prior_constructions.py")],
        capture_output=True, text=True, check=True)
    for line in done.stdout.splitlines():
        if line.startswith("k=7"):
            print("restriction of Sidorenko's Example 4.3,", line)


if __name__ == "__main__":
    controls()
    colouring_k96()
    colouring_k89()
    choice()
    exact_choice()
    ordered()
    turan()
