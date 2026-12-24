"""Numbers in this paper that were added or changed after the version of 21 December 2026.

    python3 papers/four_ramsey_type/numbers.py      (from the repository root; about a minute)

Reads the recorded witnesses and prints each number with a label. A comment in the .tex files
names the label a number comes from. Python standard library only, integers only.
"""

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


def colouring_k89():
    rows = json.loads((PROBLEMS / "ramsey_c4c4k4k4/result.json").read_text())["rows"]
    n = len(rows)
    col = [[None if x == "-" else int(x) for x in row] for row in rows]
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
    colouring_k89()
    choice()
    ordered()
    turan()
