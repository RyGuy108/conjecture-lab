"""Cube-and-conquer driver for row 6 (search-side code; an UNSAT cube here is evidence only).

    python3 conquer_g6.py cnf N I J OUT.cnf
        Write search.build(N, 6)'s clauses with the colour-swap unit clause moved from the
        pair {1,2} to the pair {I,J} (1-based). Sound for the same reason: swapping the two
        colours maps good colourings to good colourings, and exactly one of a colouring and
        its swap has {I,J} red.
    python3 conquer_g6.py tree CUBES
        Check that the decision literals of the cube file (cube_la.c output, one leaf per
        line, "a"/"r" then literals in decision order) form a complete binary tree, so the
        leaves cover every assignment.
    python3 conquer_g6.py run CNF CUBES SECONDS OUT.jsonl [sample=COUNT:SEED | range=A:B]
            [--mode=unsat|sat|default] [--lrat=CHECKER] [--proofdir=DIR]
        Run `cadical` (1.7.3 was used) on CNF plus each selected cube's literals as unit
        clauses, under nice -n 10 and a wall-clock limit, two cubes at a time. With --lrat,
        CaDiCaL writes a text LRAT proof (--lrat=true --binary=false) to DIR, an UNSAT
        answer's proof is checked by CHECKER (this folder's lrat_check.c, built), and the
        proof is deleted after the check. Each line of OUT.jsonl: cube index, kind, depth,
        result (SAT, UNSAT, UNKNOWN), seconds, lrat ("VERIFIED", "FAILED" or null).
    python3 conquer_g6.py adapt CNF CUBES INDEX SECONDS K CPU_LIMIT OUT.jsonl CUBER
            [--lrat=CHECKER] [--proofdir=DIR]
        Adaptive cube-and-conquer under one cube (number INDEX of CUBES): run CaDiCaL
        (--unsat, limit SECONDS) on a cube; if it is undecided, split it with CUBER
        (cube_la.c built; run on CNF plus the cube's units with MAXDEPTH K) and queue the
        children; stop when the queue is empty or CPU_LIMIT solver-seconds are spent. An UNSAT
        cube is re-run with --lrat and its proof checked by CHECKER. The children of a split
        form a complete binary tree under the cube (checked with check_tree), so if every
        leaf is UNSAT the root cube is refuted. Each line of OUT.jsonl is one solver run:
        cube literals, result, seconds, lrat, split (number of children or null); the last
        line sums the decided measure (sum of 2^-(depth - root depth) over UNSAT leaves).
    python3 conquer_g6.py summary OUT.jsonl
        Rebuild the tree of an adapt log: a node is refuted if its run was UNSAT (with its
        LRAT proof VERIFIED when proofs were checked) or if it was split into k children and
        all k direct children are refuted. Prints, for each depth below the root, how many
        nodes were run and how many are refuted, the measure of the refuted part and the number
        of maximal refuted nodes.
    python3 conquer_g6.py compact OUT.jsonl RECORD.jsonl
        Copy an adapt log with times in whole tenths of a second (integers), dropping the
        summary line, for the committed record.
"""

from __future__ import annotations

import itertools
import json
import os
import random
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

G6 = [(1, 2), (1, 3), (2, 3), (2, 5), (3, 4), (4, 5)]


def write_cnf(n: int, i: int, j: int, out: str) -> None:
    var = {e: k + 1 for k, e in enumerate(itertools.combinations(range(n), 2))}
    with open(out, "w") as f:
        f.write(f"p cnf {len(var)} {2 * len(list(itertools.combinations(range(n), 5))) + 1}\n")
        for t in itertools.combinations(range(n), 5):
            lits = [var[t[a - 1], t[b - 1]] for a, b in G6]
            f.write(" ".join(map(str, lits)) + " 0\n")
            f.write(" ".join(str(-v) for v in lits) + " 0\n")
        f.write(f"{var[i - 1, j - 1]} 0\n")


def read_cubes(path: str) -> list[tuple[str, list[int]]]:
    cubes = []
    for line in open(path):
        parts = line.split()
        if not parts or parts[0] not in ("a", "r"):
            continue
        assert parts[-1] == "0", line
        cubes.append((parts[0], [int(x) for x in parts[1:-1]]))
    return cubes


def check_tree(cubes: list[tuple[str, list[int]]]) -> bool:
    """Leaves (in depth-first order) form a complete binary decision tree: at every internal
    node all leaves below it share the path so far, the next literal is v for a first block
    of them and -v for the rest, both blocks nonempty, and each block is again such a tree."""
    paths = [lits for _, lits in cubes]

    def ok(lo: int, hi: int, d: int) -> bool:
        if hi - lo == 1 and len(paths[lo]) == d:
            return True
        if any(len(paths[k]) <= d for k in range(lo, hi)):
            return False
        lit = paths[lo][d]
        mid = lo
        while mid < hi and paths[mid][d] == lit:
            mid += 1
        if mid == hi or any(paths[k][d] != -lit for k in range(mid, hi)):
            return False
        return ok(lo, mid, d + 1) and ok(mid, hi, d + 1)

    return bool(paths) and ok(0, len(paths), 0)


def solve(cnf_head: tuple[str, str], body: str, lits: list[int], sec: int, pdir: str,
          tag: str, checker: str | None) -> tuple[str, float, str | None, str]:
    nv, nc = cnf_head
    cpath = os.path.join(pdir, tag + ".cnf")
    with open(cpath, "w") as f:
        f.write(f"p cnf {nv} {int(nc) + len(lits)}\n" + body + "".join(f"{u} 0\n" for u in lits))
    base = ["nice", "-n", "10", "timeout", str(sec + 10), "cadical", "-q", "-t", str(sec),
            "--unsat"]
    t0 = time.time()
    p = subprocess.run(base + [cpath], capture_output=True, text=True)
    secs = round(time.time() - t0, 1)
    res = {10: "SAT", 20: "UNSAT"}.get(p.returncode, "UNKNOWN")
    lrat = None
    if res == "SAT":
        open(os.path.join(pdir, tag + ".model"), "w").write(p.stdout)
    if res == "UNSAT" and checker:
        ppath = os.path.join(pdir, tag + ".lrat")
        base[4] = str(4 * sec + 10)
        base[8] = str(4 * sec)
        q = subprocess.run(base + ["--lrat=true", "--binary=false", cpath, ppath],
                           capture_output=True, text=True)
        if q.returncode == 20:
            c = subprocess.run(["nice", "-n", "10", "timeout", "1200", checker, cpath, ppath],
                               capture_output=True, text=True)
            lrat = "VERIFIED" if c.returncode == 0 and "s VERIFIED" in c.stdout else "FAILED"
        else:
            lrat = "NOPROOF"
        if os.path.exists(ppath):
            os.remove(ppath)
    return res, secs, lrat, cpath


def adapt(argv: list[str], opts: dict) -> int:
    cnf, cfile, index, sec, k, limit, out, cuber = argv[1:9]
    index, sec, k, limit = int(index), int(sec), int(k), float(limit)
    checker = opts.get("--lrat")
    pdir = opts.get("--proofdir", os.path.dirname(os.path.abspath(out)))
    head, body = open(cnf).read().split("\n", 1)
    _, _, nv, nc = head.split()
    root = read_cubes(cfile)[index][1]
    d0 = len(root)
    queue = [root]
    spent, decided, counter = 0.0, 0.0, [0]
    found_sat = False
    stats = {"UNSAT": 0, "UNKNOWN": 0, "SAT": 0, "split": 0}

    def work(lits: list[int]) -> dict:
        t_start = time.time()
        counter[0] += 1
        tag = f"{os.path.basename(out)}.{counter[0]}"
        res, secs, lrat, cpath = solve((nv, nc), body, lits, sec, pdir, tag, checker)
        split = None
        children: list[list[int]] = []  # complete subtree under lits
        if res == "UNKNOWN":
            q = subprocess.run(["nice", "-n", "10", "timeout", "600", cuber, cpath, str(k), "0"],
                               capture_output=True, text=True)
            sub = read_cubes_text(q.stdout)
            assert check_tree(sub), "split is not a complete tree"
            for kind, extra in sub:
                children.append(lits + extra)
            split = len(children)
        os.remove(cpath)
        return {"lits": lits, "result": res, "seconds": secs, "lrat": lrat, "split": split,
                "children": children, "wall": round(time.time() - t_start, 1)}

    with ThreadPoolExecutor(2) as ex, open(out, "a") as f:
        running = set()
        while (queue or running) and not found_sat:
            while queue and len(running) < 2 and spent < limit:
                running.add(ex.submit(work, queue.pop()))
            if not running:
                break
            done = next(iter(r for r in running if r.done()), None)
            if done is None:
                time.sleep(0.2)
                continue
            running.remove(done)
            r = done.result()
            spent += r["wall"]
            stats[r["result"]] += 1
            if r["result"] == "UNSAT":
                decided += 2.0 ** -(len(r["lits"]) - d0)
            if r["result"] == "SAT":
                found_sat = True
            if r["children"]:
                stats["split"] += 1
                queue.extend(r["children"])
            rec = {k2: r[k2] for k2 in ("lits", "result", "seconds", "lrat", "split", "wall")}
            f.write(json.dumps(rec) + "\n")
            f.flush()
            print(len(r["lits"]), r["result"], r["seconds"], r["lrat"], r["split"],
                  f"decided {decided:.6f} spent {spent:.0f}", flush=True)
        summary = {"root": root, "decided_measure": decided, "solver_seconds": round(spent, 1),
                   "open_cubes_left": len(queue), "sat_found": found_sat, **stats}
        f.write(json.dumps(summary) + "\n")
        print(json.dumps(summary))
    return 0


def read_cubes_text(text: str) -> list[tuple[str, list[int]]]:
    cubes = []
    for line in text.splitlines():
        parts = line.split()
        if parts and parts[0] in ("a", "r"):
            cubes.append((parts[0], [int(x) for x in parts[1:-1]]))
    return cubes


def summary(path: str) -> dict:
    recs = [json.loads(line) for line in open(path)]
    runs = [r for r in recs if "lits" in r]
    by = {tuple(r["lits"]): r for r in runs}
    keys = sorted(by, key=len)
    root = keys[0]
    children: dict[tuple, list[tuple]] = {k: [] for k in keys}
    for k in keys[1:]:
        # parent: the longest proper prefix that was run
        for m in range(len(k) - 1, len(root) - 1, -1):
            if k[:m] in by:
                children[k[:m]].append(k)
                break
    memo: dict[tuple, bool] = {}

    def refuted(k: tuple) -> bool:
        if k in memo:
            return memo[k]
        r = by[k]
        if r["result"] == "UNSAT":
            ok = r["lrat"] in (None, "VERIFIED")
        elif r["split"]:
            ok = len(children[k]) == r["split"] and all(refuted(c) for c in children[k])
        else:
            ok = False
        memo[k] = ok
        return ok

    depth_stats: dict[int, list[int]] = {}
    for k in keys:
        d = len(k) - len(root)
        st = depth_stats.setdefault(d, [0, 0])
        st[0] += 1
        st[1] += refuted(k)
    top = []
    for k in keys:
        if refuted(k) and not any(refuted(k[:m]) for m in range(len(root), len(k))
                                  if k[:m] in by):
            top.append(list(k))
    measure = sum(2.0 ** -(len(k) - len(root)) for k in map(tuple, top))
    return {"root": list(root), "root_refuted": refuted(root), "depths": depth_stats,
            "maximal_refuted": top, "refuted_measure": measure,
            "lrat_failed": sum(r["lrat"] == "FAILED" for r in runs),
            "sat": sum(r["result"] == "SAT" for r in runs), "runs": len(runs)}


def compact(src: str, dst: str) -> None:
    with open(dst, "w") as f:
        for line in open(src):
            r = json.loads(line)
            if "lits" not in r:
                continue
            f.write(json.dumps({"lits": r["lits"], "result": r["result"],
                                "tenths": round(10 * r["seconds"]), "lrat": r["lrat"],
                                "split": r["split"]}) + "\n")


def main(argv: list[str]) -> int:
    if argv[0] == "compact":
        compact(argv[1], argv[2])
        return 0
    if argv[0] == "summary":
        out = summary(argv[1])
        print(json.dumps({k: v for k, v in out.items() if k != "maximal_refuted"}))
        print("maximal refuted nodes:", len(out["maximal_refuted"]))
        return 0
    if argv[0] == "adapt":
        return adapt(argv, {a.split("=")[0]: a.split("=", 1)[1] for a in argv[9:] if "=" in a})
    if argv[0] == "cnf":
        write_cnf(int(argv[1]), int(argv[2]), int(argv[3]), argv[4])
        return 0
    if argv[0] == "tree":
        cubes = read_cubes(argv[1])
        good = check_tree(cubes)
        depths = [len(c) for _, c in cubes]
        print("cubes", len(cubes), "refuted", sum(k == "r" for k, _ in cubes),
              "depth min/max", min(depths), max(depths), "complete tree:", good)
        return 0 if good else 1
    cnf, cfile, sec, out = argv[1], argv[2], int(argv[3]), argv[4]
    opts = {a.split("=")[0]: a.split("=", 1)[1] for a in argv[5:] if "=" in a}
    cubes = read_cubes(cfile)
    idx = list(range(len(cubes)))
    if "sample" in opts:
        cnt, sd = map(int, opts["sample"].split(":"))
        idx = sorted(random.Random(sd).sample(idx, min(cnt, len(idx))))
    if "range" in opts:
        a, b = map(int, opts["range"].split(":"))
        idx = [k for k in idx if a <= k <= b]
    mode = opts.get("--mode", "default")
    checker = opts.get("--lrat")
    pdir = opts.get("--proofdir", os.path.dirname(os.path.abspath(out)))
    head, body = open(cnf).read().split("\n", 1)
    _, _, nv, nc = head.split()

    def run(k: int) -> dict:
        kind, lits = cubes[k]
        tag = f"{os.path.basename(out)}.{k}"
        cpath = os.path.join(pdir, tag + ".cnf")
        with open(cpath, "w") as f:
            f.write(f"p cnf {nv} {int(nc) + len(lits)}\n" + body
                    + "".join(f"{u} 0\n" for u in lits))
        cmd = ["nice", "-n", "10", "timeout", str(sec + 10), "cadical", "-q", "-t", str(sec)]
        if mode != "default":
            cmd.append("--" + mode)
        ppath = None
        if checker:
            ppath = os.path.join(pdir, tag + ".lrat")
            cmd += ["--lrat=true", "--binary=false", cpath, ppath]
        else:
            cmd.append(cpath)
        t0 = time.time()
        p = subprocess.run(cmd, capture_output=True, text=True)
        secs = round(time.time() - t0, 1)
        res = {10: "SAT", 20: "UNSAT"}.get(p.returncode, "UNKNOWN")
        lrat = None
        if res == "SAT":
            open(os.path.join(pdir, tag + ".model"), "w").write(p.stdout)
        if res == "UNSAT" and checker:
            q = subprocess.run(["nice", "-n", "10", "timeout", "1200", checker, cpath, ppath],
                               capture_output=True, text=True)
            lrat = "VERIFIED" if q.returncode == 0 and "s VERIFIED" in q.stdout else "FAILED"
        for pth in (ppath, cpath):
            if pth and os.path.exists(pth):
                os.remove(pth)
        return {"cube": k, "kind": kind, "depth": len(lits), "result": res, "seconds": secs,
                "lrat": lrat}

    with ThreadPoolExecutor(2) as ex, open(out, "a") as f:
        for r in ex.map(run, idx):
            f.write(json.dumps(r) + "\n")
            f.flush()
            print(r["cube"], r["kind"], r["depth"], r["result"], r["seconds"], r["lrat"],
                  flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
