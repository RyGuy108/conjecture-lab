"""Run the finite checks of PROOF.md that are too large for Python: compile growth_check.cpp and finite.cpp and compare their output with programs.json.

    uv run python problems/merging_peg_solitaire_edges/verify_programs.py [PATH]           # about 20 seconds, needs g++
    uv run python problems/merging_peg_solitaire_edges/verify_programs.py --long [PATH]    # also the entries with "long": true, about an hour

growth  n, mode, dmin: all connected graphs on n vertices without a good start (mode 2), or all bad pairs (G, y) with a start y of degree >= dmin, for
        G not bipartite (mode 0) or bipartite with y not excluded by the count modulo 3 (mode 1). `counts` has the number of them with `first`,
        `first` + 1, ... edges; after the last there are none (PROOF.md, Lemma 1).
finite  the graphs of Lemma 4 ("lemma4", a, b, edges, least degree of y), the bipartite graphs of section 6 ("solve", a, b, edges) and the graphs of
        case (a) of section 6 ("onecut", degree of y). `graphs` is their number. No exception may turn up.

Without --long the long entries are only checked for their form, and nothing is claimed about them. Integers only.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
MODES = {0: "not bipartite", 1: "bipartite", 2: "no good start"}


class Refused(Exception):
    """The record does not hold what it says."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Refused(message)


def no_repeats(pairs: list[tuple[str, object]]) -> dict[str, object]:
    out = dict(pairs)
    need(len(out) == len(pairs), "a key is given twice")
    return out


def whole(x: object, low: int, high: int) -> bool:
    return type(x) is int and low <= x <= high


def f(n: int) -> int:
    return (n - 6) * (n - 7) // 2 + 7


def check_form(record: object) -> None:
    need(type(record) is dict and set(record) == {"growth", "finite"}, "the record must have the keys growth and finite")
    need(all(type(part) is list for part in record.values()) and any(record.values()), "both parts must be lists, and not both empty")
    for entry in record["growth"]:
        need(type(entry) is dict and set(entry) == {"n", "mode", "dmin", "first", "counts", "long"}, f"{entry}: wrong keys")
        need(whole(entry["n"], 4, 16) and whole(entry["mode"], 0, 2) and whole(entry["dmin"], 0, 15), f"{entry}: n, mode or dmin out of range")
        need(entry["first"] == entry["n"] - (entry["mode"] != 0) and type(entry["first"]) is int, f"{entry}: wrong first number of edges")
        need(type(entry["counts"]) is list and all(whole(c, 1, 10**9) for c in entry["counts"]), f"{entry}: counts must be positive integers")
        need(type(entry["long"]) is bool, f"{entry}: long must be true or false")
    for entry in record["finite"]:
        need(type(entry) is dict and set(entry) == {"run", "graphs"} and type(entry["run"]) is list, f"{entry}: wrong keys")
        kind, *numbers = entry["run"]
        need(kind in ("solve", "lemma4", "onecut") and len(numbers) == {"solve": 3, "lemma4": 4, "onecut": 1}[kind], f"{entry}: no such run")
        need(all(whole(x, 1, 100) for x in numbers) and whole(entry["graphs"], 1, 10**9), f"{entry}: numbers out of range")
        if kind == "onecut":
            need(5 <= numbers[0] <= 10, f"{entry}: degree out of range")
        else:
            need(numbers[0] + numbers[1] <= 20 and numbers[0] + numbers[1] - 1 <= numbers[2] <= numbers[0] * numbers[1], f"{entry}: no such graphs")
    names = [(e["n"], e["mode"], e["dmin"]) for e in record["growth"]] + [tuple(e["run"]) for e in record["finite"]]
    need(len(set(names)) == len(names), "a run is listed twice")


def run(program: Path, *numbers: object) -> str:
    out = subprocess.run([program, *map(str, numbers)], capture_output=True, text=True, check=False)
    need(out.returncode == 0, f"{program.name} {numbers}: exit {out.returncode}, {out.stdout.strip()[-200:]!r}")
    return out.stdout


def check_growth(program: Path, entry: dict) -> None:
    lines = run(program, entry["n"], entry["dmin"], entry["mode"]).splitlines()
    need(lines[-1] == "done", f"{entry}: the program did not finish")
    want = [f"edges {e}: {count}" for e, count in enumerate(entry["counts"], entry["first"])]
    need(lines[1:-1] == want, f"n = {entry['n']}, {MODES[entry['mode']]}: found {lines[1:-1]}")


def check_finite(program: Path, entry: dict) -> None:
    out = run(program, *entry["run"])  # the exit code is 1 if there is an exception
    found = re.search(r": (\d+) graphs", out)
    need(found is not None and out.rstrip().endswith(": 0") and int(found[1]) == entry["graphs"], f"{entry['run']}: found {out.strip()!r}")


def check(record: object, long: bool) -> None:
    check_form(record)
    growth = [e for e in record["growth"] if long or not e["long"]]
    with tempfile.TemporaryDirectory() as folder:
        jobs = []
        for name, entries, job in (("growth_check", growth, check_growth), ("finite", record["finite"], check_finite)):
            if entries:
                program = Path(folder).joinpath(name)
                subprocess.run(["g++", "-O2", "-std=c++20", "-o", program, HERE.joinpath(f"{name}.cpp")], check=True)
                jobs += [(job, program, entry) for entry in entries]
        with ThreadPoolExecutor(os.cpu_count()) as pool:
            list(pool.map(lambda j: j[0](j[1], j[2]), jobs))


def classes(n: int) -> list[tuple[int, int]]:
    return [(a, n - a) for a in range(1, n // 2 + 1) if a * (n - a) >= f(n)]


def lemma4_runs(drop: int, low: int) -> set[tuple[object, ...]]:
    """Every (a, b) with a + b = m >= low for which Lemma 4 has something to say: y is in the class of a vertices, has at least m - drop neighbours in
    the other class and is excluded by the count modulo 3, and there is room for f(m) edges. There is none with m > 20, because m^2 < 4 f(m)."""
    out = set()
    for m in range(low, 41):
        for a in range(1, m):
            b = m - a
            if (a - 1 - b) % 3 == 0 and b >= m - drop and a * b >= f(m):
                out.add(("lemma4", a, b, f(m), m - drop))
    return out


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    long = args[:1] == ["--long"]
    args = args[long:]
    path = Path(args[0]) if args else HERE.joinpath("programs.json")
    try:
        record = json.loads(path.read_text(), object_pairs_hook=no_repeats)
        check(record, long)
    except (Refused, ValueError, TypeError, OSError, subprocess.CalledProcessError) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    done = {(e["n"], e["mode"], e["dmin"]): e["first"] + len(e["counts"]) - 1 for e in record["growth"] if long or not e["long"]}
    alone = {(e["n"], e["mode"], e["dmin"]) for e in record["growth"] if e["counts"][-1:] == [1]}
    graphs = {tuple(e["run"]): e["graphs"] for e in record["finite"]}
    print(f"ok: {len(done)} lists by growth_check.cpp, {len(graphs)} runs of finite.cpp")
    if all(done.get((n, 2, 0)) == f(n) - 1 and (n, 2, 0) in alone for n in (12, 13)):
        print(
            "CLAIM: for n = 12 and 13 every connected graph with n vertices and C(n-6,2) + 7 edges is solvable, "
            "and exactly one with C(n-6,2) + 6 edges is not"
        )
    bipartite = {("solve", a, b, f(n)) for n in range(16, 41) for a, b in classes(n)}
    one = {("onecut", r) for r in (7, 8, 9)}
    if set(graphs) == lemma4_runs(8, 14) | lemma4_runs(9, 17) | bipartite | one:
        print(
            f"CLAIM: the finite checks that PROOF.md uses for n >= 16 have no exception: Lemma 4 for {len(set(graphs) - bipartite - one)} triples of class "
            f"sizes and least degree, all {sum(graphs[r] for r in bipartite)} connected bipartite graphs with n >= 16 vertices and C(n-6,2) + 7 edges, "
            f"and the {sum(graphs[r] for r in one)} graphs of case (a)"
        )
    for n in (14, 15):
        if all(done.get((n, mode, n - 8), f(n)) < f(n) for mode in (0, 1)):
            print(f"R({n}) holds: every start of degree >= {n - 8} that is not excluded is good in every connected graph with {n} vertices and >= {f(n)} edges")
        if done.get((n, 2, 0)) == f(n) - 1:
            print(f"every connected graph with {n} vertices and {f(n)} edges is solvable")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
