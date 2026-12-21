"""Build P_k^n-covers for the open entries of the WIR table and write result.json.

Run from the repo root:
    uv run python problems/k_subset_superstrings/search.py                 # rebuild result.json from blocks.json
    uv run python problems/k_subset_superstrings/search.py --out PATH
    uv run python problems/k_subset_superstrings/search.py --dfs N K CYCLE_LEN [SEED]
        # compile ucycle_dfs.c and look for a new g-invariant block (g = one CYCLE_LEN-cycle
        # on 0..CYCLE_LEN-1, other points fixed); prints the block

Ucycle entries are stored in blocks.json as (n, k, g, block): the universal cycle is
B g(B) g^2(B) ... g^{t-1}(B), t = ord(g), found by the randomized DFS in ucycle_dfs.c.
Entries with no ucycle are stored either as plain covers ("cover", from cover_anneal.c) or as
g-invariant cyclic covering sequences with a few wasted windows ("block" plus "waste": the
cycle B g(B) ... from ucycle_dfs.c with WASTE set); the latter are cut open at the rotation that
gives the shortest linear cover after trimming redundant end symbols.

Helper programs in this folder (search side only; verify.py trusts none of them):
ucycle_dfs.c (g-invariant cycles, optional WASTE), ucycle_dfs2.c (the same without WASTE, k-subsets
indexed by colex rank so n <= 31; used for the 2026-12-21 entries), cover_anneal.c (annealing on linear covers),
cover_dfs.c (complete or randomized DFS with a waste budget), exhaust_dfs.py (separate
exhaustive search), palin_dfs.c (reversal-symmetric covers, a dead end so far) and sat_cover.py
(plain SAT encoding, too weak so far). RESULT.md gives the exact commands.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import tempfile
from itertools import combinations
from math import comb
from pathlib import Path

HERE = Path(__file__).parent
BLOCKS = HERE / "blocks.json"
RESULT = HERE / "result.json"
DIGITS = "0123456789abcdefghijklmnopqrstuvwxyz"

WIR_INCUMBENT = {
    (8, 5): 65, (8, 6): 38, (9, 4): 136, (9, 5): 144, (9, 6): 102, (10, 4): 229, (10, 5): 294,
    (10, 6): 256, (11, 4): 359, (11, 5): 535, (12, 4): 549, (12, 5): 930, (13, 3): 296,
    (13, 4): 790, (13, 5): 1498,
}


# Table 7 of Weissenfels, TU Wien master's thesis (Aug 2026): best beam-search lengths for the
# entries added here beyond the WIR table (for comparison only; verify.py does not use these).
THESIS_TABLE7 = {
    (10, 7): 133, (11, 6): 485, (11, 7): 357, (11, 8): 185, (12, 6): 972, (12, 7): 842,
    (13, 6): 1780, (13, 7): 1819, (13, 8): 1381, (13, 9): 794, (14, 11): 427, (16, 13): 702,
}


def enc(seq: list[int]) -> str:
    return "".join(DIGITS[x] for x in seq)


def dec(text: str) -> list[int]:
    return [DIGITS.index(c) for c in text]


def expand(g: list[int], block: list[int]) -> list[int]:
    """B g(B) g^2(B) ... until g^t(B) == B."""
    out, cur = [], list(block)
    while True:
        out += cur
        cur = [g[x] for x in cur]
        if cur == block:
            return out


def is_ucycle(c: list[int], n: int, k: int) -> bool:
    if len(c) != comb(n, k):
        return False
    ext = c + c[: k - 1]
    seen = set()
    for p in range(len(c)):
        w = frozenset(ext[p : p + k])
        if len(w) != k or w in seen:
            return False
        seen.add(w)
    return True


def is_cover(s: list[int], n: int, k: int) -> bool:
    have = {frozenset(s[p : p + k]) for p in range(len(s) - k + 1)}
    return all(frozenset(a) in have for a in combinations(range(n), k))


def best_linear(c: list[int], n: int, k: int) -> list[int]:
    """Shortest linear cover obtained by cutting the cyclic covering sequence c and trimming."""
    best: list[int] | None = None
    for r in range(len(c)):
        rot = c[r:] + c[:r]
        lin = rot + rot[: k - 1]
        while len(lin) > k and is_cover(lin[:-1], n, k):
            lin = lin[:-1]
        while len(lin) > k and is_cover(lin[1:], n, k):
            lin = lin[1:]
        if best is None or len(lin) < len(best):
            best = lin
    assert best is not None
    return best


def beta(n: int, k: int) -> int:
    c = comb(n, k)
    return k + (n - k) * (-(-c // n)) + sum(-(-(c * k - i * n) // (n * k)) for i in range(1, k + 1))


def build(out: Path) -> int:
    data = json.loads(BLOCKS.read_text())
    entries = []
    for rec in data["records"]:
        n, k = rec["n"], rec["k"]
        if "block" in rec and rec.get("waste"):
            cover = best_linear(expand(rec["g"], dec(rec["block"])), n, k)
            assert is_cover(cover, n, k), (n, k)
            e = {"n": n, "k": k, "length": len(cover)}
            e["relation"] = "equals_beta" if len(cover) == beta(n, k) else "improves_table"
            e["cover"] = enc(cover)
        elif "block" in rec:
            cyc = expand(rec["g"], dec(rec["block"]))
            assert is_ucycle(cyc, n, k), (n, k)
            cover = cyc + cyc[: k - 1]
            e = {"n": n, "k": k, "length": len(cover)}
            e["relation"] = "equals_trivial_bound"
            e["cycle"] = enc(cyc)
            e["cover"] = enc(cover)
        else:
            cover = dec(rec["cover"])
            e = {"n": n, "k": k, "length": len(cover)}
            e["relation"] = "equals_beta" if len(cover) == beta(n, k) else "improves_table"
            e["cover"] = rec["cover"]
        e["table_incumbent"] = WIR_INCUMBENT.get((n, k))
        if (n, k) in THESIS_TABLE7:
            e["thesis_table7"] = THESIS_TABLE7[(n, k)]
        e["beta"] = beta(n, k)
        entries.append(e)
    entries.sort(key=lambda e: (e["n"], e["k"]))
    out.write_text(json.dumps({"entries": entries}, indent=1) + "\n")
    for e in entries:
        print(f"({e['n']},{e['k']}): length {e['length']}, beta {e['beta']}, table {e['table_incumbent']}")
    return 0


def dfs(n: int, k: int, clen: int, seed: int) -> int:
    g = list(range(n))
    for i in range(clen):
        g[i] = (i + 1) % clen
    with tempfile.TemporaryDirectory() as td:
        exe = Path(td) / "ucycle_dfs"
        subprocess.run(["gcc", "-O2", "-o", str(exe), str(HERE / "ucycle_dfs.c")], check=True)
        r = subprocess.run([str(exe), str(n), str(k), str(seed), "5000000", "1000", *map(str, g)],
                           capture_output=True, text=True)
    print(r.stderr.strip())
    if r.returncode == 0:
        block = r.stdout.strip()
        print(json.dumps({"n": n, "k": k, "g": g, "block": block}))
        assert is_ucycle(expand(g, dec(block)), n, k)
    return r.returncode


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=RESULT)
    ap.add_argument("--dfs", nargs="+", type=int)
    a = ap.parse_args(argv)
    if a.dfs:
        n, k, clen = a.dfs[:3]
        seed = a.dfs[3] if len(a.dfs) > 3 else 1
        return dfs(n, k, clen, seed)
    return build(a.out)


if __name__ == "__main__":
    raise SystemExit(main())
