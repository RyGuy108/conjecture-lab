"""Find the certificates and example graphs that verify.py checks, and write result.json.

    uv run python problems/isolation_packing_two_trees/search.py            # find everything again (about 30 minutes)
    uv run python problems/isolation_packing_two_trees/search.py --tables   # print the case tables of PROOF.md, section 8

The certificates come from certificate.cpp (needs g++). Its random simplification runs for a fixed time, so
another run gives other lists, of about the same length; any list that verify.py accepts will do.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).parent
RESULT = HERE / "result.json"
RUNS = {"a": (2, 15, 1), "b": (2, 30, 1), "c": (2, 1500, 1)}  # cap, seconds, seed for certificate.cpp
INF = 1000

# One of the two 3-trees on 11 vertices with iota > rho that census.py found (graph6).
THREE_TREE = "JCO_GvXlz^_"
# A connected outerplanar graph with gamma = 4 and rho = 2, written as a part with roots a, b: "e" is the edge
# ab, "(XY)" is a new vertex c with X on a, c and Y on c, b, and "[XY]" is the same with the edge ab added.
OUTERPLANAR = "([e(e[ee])](e[[ee](ee)]))"

# A MOP on 345 vertices with gamma = 101 > iota + rho = 35 + 65, in the notation of verify.mop_values. It came out
# of the closure for gamma - iota - rho; nothing says that it is the smallest.
LARGE_MOP = (
    "((((((((e((ee)e))(((((ee)(ee))e)e)e))((((ee)e)((((ee)(ee))e)e))(e((((ee)(ee))e)e))))((e((((ee)e)(((("
    "ee)(ee))e)e))e))(((e(e((ee)(ee))))((e(ee))e))((e(e((ee)(ee))))e))))(((e((((ee)e)((((ee)(ee))e)e))e))"
    "(((e(e((ee)(ee))))((e(ee))e))((e(e((ee)(ee))))((e(ee))e))))e))e)((((((e((ee)e))(((((ee)(ee))e)e)e))("
    "(((ee)e)((((ee)(ee))e)e))(e((((ee)(ee))e)e))))((e((((ee)e)((((ee)(ee))e)e))e))(((e(e((ee)(ee))))((e("
    "ee))e))((e(e((ee)(ee))))e))))(((e((((ee)e)((((ee)(ee))e)e))e))(((e(e((ee)(ee))))((e(ee))e))((e(e((ee"
    ")(ee))))((e(ee))e))))e))e))((((((e((ee)e))(((((ee)(ee))e)e)e))((((ee)e)((((ee)(ee))e)e))e))(((((ee)e"
    ")((((ee)(ee))e)e))e)((((ee)e)((((ee)(ee))e)e))e)))((((((ee)e)((((ee)(ee))e)e))e)((((ee)e)((((ee)(ee)"
    ")e)e))e))(((((ee)e)((((ee)(ee))e)e))e)((((ee)e)((((ee)(ee))e)e))e))))(((((e((ee)e))(((((ee)(ee))e)e)"
    "e))((((ee)e)((((ee)(ee))e)e))(e((((ee)(ee))e)e))))((e((((ee)e)((((ee)(ee))e)e))e))(((e(e((ee)(ee))))"
    "((e(ee))e))((e(e((ee)(ee))))e))))(((e((((ee)e)((((ee)(ee))e)e))e))(((e(e((ee)(ee))))((e(ee))e))((e(e"
    "((ee)(ee))))((e(ee))e))))e))))"
)


def read_list(text: str, m: int, flagged: bool) -> list[dict]:
    """The output of certificate.cpp as profiles; null stands for an entry that claims nothing."""
    profiles = []
    for line in text.splitlines():
        linked, *x = map(int, line.split())
        cost, pack = x[: m * m], x[m * m :]
        p: dict = {
            "cost": [[None if v >= INF else v for v in cost[m * i : m * i + m]] for i in range(m)],
            "pack": [[None if v <= -INF else v for v in pack[3 * i : 3 * i + 3]] for i in range(3)],
        }
        if flagged:
            p["linked"] = bool(linked)
        profiles.append(p)
    return profiles


def certificates(runs: dict = RUNS) -> dict[str, list[dict]]:
    with tempfile.TemporaryDirectory() as tmp:
        exe = Path(tmp) / "certificate"
        subprocess.run(["g++", "-O2", "-o", exe, HERE / "certificate.cpp"], check=True)
        out = {}
        for mode, numbers in runs.items():
            run = subprocess.run([exe, mode, *map(str, numbers)], capture_output=True, text=True, check=True)
            out[mode] = read_list(run.stdout, 3 if mode == "b" else 4, mode == "c")
        return out


def from_graph6(code: str) -> dict:
    n = ord(code[0]) - 63
    bits = "".join(f"{ord(c) - 63:06b}" for c in code[1:])
    pairs = [[i, j] for j in range(1, n) for i in range(j)]
    return {"n": n, "edges": sorted(p for p, bit in zip(pairs, bits) if bit == "1")}


def from_expression(text: str) -> dict:
    """The graph of an expression like OUTERPLANAR, with its vertices in the order of the outer polygon."""
    edges: list[list[int]] = []
    where, count = 0, 2

    def part(a: int, b: int) -> list[int]:
        nonlocal where, count
        symbol = text[where]
        where += 1
        if symbol == "e":
            edges.append(sorted([a, b]))
            return [a]
        c = count
        count += 1
        order = part(a, c) + part(c, b)
        if text[where] == "]":
            edges.append(sorted([a, b]))
        where += 1
        return order

    order = [*part(0, 1), 1]
    return {"n": count, "edges": sorted(edges), "order": order}


def write_result(lists: dict[str, list[dict]]) -> None:
    from verify import STATEMENTS  # the wording of the claims only

    counts = {mode: len(profiles) for mode, profiles in lists.items()}
    record = {
        "statements": {name: text.format(**counts) for name, text in STATEMENTS.items()},
        **{f"certificate_{mode}": profiles for mode, profiles in lists.items()},
        "three_tree": from_graph6(THREE_TREE),
        "outerplanar_double": from_expression(OUTERPLANAR),
        "large_mop": LARGE_MOP,
    }
    text = json.dumps(record).replace('{"cost"', '\n{"cost"').replace('"certificate', '\n"certificate').replace('"three', '\n"three').replace('"large', '\n"large')
    RESULT.write_text(text.replace('"outerplanar_double": {', '\n"outerplanar_double": {') + "\n", encoding="utf-8")


def tables() -> None:
    """For Theorem A: which profile covers each combination of two profiles, as Markdown."""
    import verify as v

    record = json.loads(RESULT.read_text(encoding="utf-8"))
    profiles = [p for p, _ in v.read_profiles(record["certificate_a"], "iota", False)]
    closed = [v.union(p, v.EDGE["iota"], "iota") for p in profiles]
    print("| No. | f (cost) | r (packing) |\n| --- | --- | --- |")
    for i, (f, r) in enumerate(profiles, 1):
        cost = ", ".join(f"{'IDPU'[x]}{'IDPU'[y]} {f[x][y]}" for x in range(4) for y in range(4) if f[x][y] < v.INF)
        pack = ", ".join(f"{'MAZ'[x]}{'MAZ'[y]} {r[x][y]}" for x in range(3) for y in range(3) if r[x][y] > -v.INF)
        print(f"| {i} | {cost} | {pack} |")
    kinds = {
        "Series": lambda i, j: v.series(closed[i], closed[j], "iota"),
        "Union": lambda i, j: v.union(profiles[i], profiles[j], "iota"),
        "Hang at a": lambda i, j: v.hang(profiles[i], closed[j], "iota"),
        "Hang at b": lambda i, j: v.mirror(v.hang(v.mirror(profiles[i]), closed[j], "iota")),
    }
    size = range(len(profiles))
    for name, combine in kinds.items():
        print(f"\n{name} (row p, column q)\n\n| | " + " | ".join(str(j + 1) for j in size) + " |\n|" + " --- |" * (len(size) + 1))
        for i in size:
            row = [next(k + 1 for k in size if v.covered_by(combine(i, j), profiles[k], 1)) for j in size]
            print(f"| **{i + 1}** | " + " | ".join(map(str, row)) + " |")


def main() -> int:
    if "--tables" in sys.argv[1:]:
        tables()
    else:
        write_result(certificates())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
