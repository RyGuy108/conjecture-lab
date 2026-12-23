"""Account D's independent check of problems/bh_ramsey_small (review of 2026-12-23).

Run from the repo root:
    uv run python docs/review-d/bh_ramsey_small_check.py              # parts A to E on the record
    uv run python docs/review-d/bh_ramsey_small_check.py PATH         # parts B, C on another record
    uv run python docs/review-d/bh_ramsey_small_check.py forbidden H N  # print the forbidden sets
    uv run python docs/review-d/bh_ramsey_small_check.py cnf H N K    # print this file's CNF

Written from the definition in STATEMENT.md; it imports nothing from problems/. Integer
arithmetic only. Exit 0 only if every part passes.

Definition. A set S of positive integers is B_h if its h-multisets (repetition allowed)
have pairwise distinct sums. BR_h(k) is the least n such that {1..n} is not a union of k
pairwise disjoint B_h sets (empty sets allowed).

Two facts used, both immediate from the definition:
 (i)  a subset of a B_h set is B_h;
 (ii) a set is B_h iff it contains no inclusion-minimal non-B_h set ("forbidden set"), and a
      forbidden set has at most 2h elements (it is the union of the supports of two distinct
      h-multisets with equal sum).

A. B_h test by counting: ways[j][s] = number of j-multisets with sum s (a dynamic programme
   over the elements), B_h iff no h-sum is hit twice. verify.py lists the sums instead. The
   test is compared with the literal definition on every subset of {1..11} for h = 2, 3, 4.
B. Every partition in the record: covers 1..m exactly once, at most k classes, every class
   B_h by test A and, separately, contains no forbidden set.
C. For every "exact" entry (h, k, v): an exhaustive search of all partitions of {1..v} into
   at most k B_h sets finds none. The search is not the one in verify.py or search.py: it
   keeps each class as a bit mask and lets y join a class iff no forbidden set with largest
   element y has its other elements in that class (numbers in order; a number goes into a
   used class or the first unused one, which loses nothing because classes are unlabelled).
D. The numbers in the claim of status.toml, transcribed below, against the record: every
   claimed exact value is an "exact" entry, every evidence value an "evidence" entry, every
   lower bound a "lower_bounds" entry.
E. CNFs of sat_runs.json. For each run (h, n, k): the output of gen_cnf.py (run as a
   program, not imported) has the pinned SHA-256; as a set of clauses it equals this file's
   CNF, built from the forbidden sets of fact (ii) found by brute force, so the hashed file
   says exactly "every number has a class, no class contains a forbidden set" plus the
   class-order clauses. Those are checked two ways: by the argument in the Review section of
   RESULT.md, and here by brute force on small cases: for every partition of {1..n} into at
   most k B_h sets, with classes numbered by their least elements, the assignment
   x(i, c) = [i in class c], m(i, c) = [class c has an element <= i] satisfies every clause
   of the repository's CNF (so the symmetry breaking removes no partition); and, when
   cadical is on PATH, CaDiCaL's answer on the repository's CNF equals the answer of search
   C for all small (h, n, k).
   The runs themselves must be the ones the claim names: unsatisfiable at n = BR_h(k) and
   satisfiable at n = BR_h(k) - 1 for exactly the five cells of CLAIM_SAT_CELLS, so a run
   recorded at a false bound fails here even with an honest hash. When cadical is on PATH
   each satisfiable run is solved again and its model is decoded into a partition of {1..n}
   into B_h sets (the converse direction of the encoding). The unsatisfiable runs are NOT
   solved here: their proofs are checked outside this file (cake_lpr, drat-trim).
"""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from itertools import combinations, combinations_with_replacement
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROB = ROOT / "problems" / "bh_ramsey_small"

# The claim in status.toml at commit be911f5, transcribed by hand.
CLAIM_EXACT = {
    (2, 1): 3, (2, 2): 8, (2, 3): 15, (2, 4): 25,
    (3, 1): 3, (3, 2): 7, (3, 3): 10, (3, 4): 17, (3, 5): 21,
    (4, 1): 3, (4, 2): 5, (4, 3): 10, (4, 4): 13, (4, 5): 18,
}
CLAIM_EVIDENCE = {(3, 6): 28, (4, 6): 25}
CLAIM_SAT_CELLS = {(2, 4), (3, 4), (4, 4), (3, 5), (4, 5)}  # cells with a recorded SAT refutation
CLAIM_AT_LEAST = {(3, 7): 35, (3, 8): 41, (3, 9): 46, (3, 10): 52, (4, 7): 29, (4, 8): 33, (4, 9): 37, (4, 10): 41}


# ---------------------------------------------------------------- A. B_h test
def is_bh(elements, h: int) -> bool:
    s = list(elements)
    if len(set(s)) != len(s) or any(type(a) is not int or a < 1 for a in s):
        return False
    ways: list[dict[int, int]] = [dict() for _ in range(h + 1)]
    ways[0][0] = 1
    for a in s:
        # j ascending: ways[j - 1] already counts multisets that use a, so a may repeat
        for j in range(1, h + 1):
            for total, w in list(ways[j - 1].items()):
                ways[j][total + a] = ways[j].get(total + a, 0) + w
    return all(w == 1 for w in ways[h].values())


def is_bh_literal(elements, h: int) -> bool:
    seen = set()
    for ms in combinations_with_replacement(sorted(elements), h):
        t = sum(ms)
        if t in seen:
            return False
        seen.add(t)
    return True


def part_a() -> list[str]:
    fails = []
    for h in (2, 3, 4):
        for r in range(0, 12):
            for sub in combinations(range(1, 12), r):
                if is_bh(sub, h) != is_bh_literal(sub, h):
                    fails.append(f"A: tests disagree on {sub} h={h}")
    # a B_h set is B_j for j <= h (pad with a fixed element); spot check of the padding argument
    for sub in combinations(range(1, 14), 4):
        if is_bh(sub, 4) and not (is_bh(sub, 3) and is_bh(sub, 2)):
            fails.append(f"A: {sub} is B_4 but not B_3 or B_2")
    return fails


# ------------------------------------------------------- forbidden sets, fact (ii)
_FORB: dict[tuple[int, int], list[tuple[int, ...]]] = {}


def forbidden_sets(h: int, n: int) -> list[tuple[int, ...]]:
    """Inclusion-minimal non-B_h subsets of {1..n}, by brute force from the definition."""
    if (h, n) in _FORB:
        return _FORB[(h, n)]
    out: list[tuple[int, ...]] = []

    def grow(t: list[int]) -> None:  # t is increasing and B_h
        for x in range(t[-1] + 1 if t else 1, n + 1):
            u = t + [x]
            if is_bh(u, h):
                if len(u) < 2 * h:
                    grow(u)
            elif all(is_bh(u[:i] + u[i + 1 :], h) for i in range(len(t))):
                out.append(tuple(u))  # u - {x} = t is B_h too, so u is minimal

    grow([])
    _FORB[(h, n)] = out
    return out


def contains_forbidden(cls, h: int, n: int) -> bool:
    s = set(cls)
    return any(s.issuperset(f) for f in forbidden_sets(h, n))


# ------------------------------------------------------------ C. exhaustive search
def find_split(h: int, n: int, k: int) -> tuple[list[list[int]] | None, int]:
    by_max: list[list[int]] = [[] for _ in range(n + 1)]
    for f in forbidden_sets(h, n):
        by_max[f[-1]].append(sum(1 << v for v in f[:-1]))
    cls = [0] * k
    nodes = 0

    def place(y: int, used: int) -> bool:
        nonlocal nodes
        nodes += 1
        if y > n:
            return True
        for c in range(min(used + 1, k)):
            m = cls[c]
            if any(f & m == f for f in by_max[y]):
                continue
            cls[c] = m | (1 << y)
            if place(y + 1, max(used, c + 1)):
                return True
            cls[c] = m
        return False

    if place(1, 0):
        return [[y for y in range(1, n + 1) if cls[c] >> y & 1] for c in range(k) if cls[c]], nodes
    return None, nodes


# ------------------------------------------------------------ B, C on a record
def check_partition(part, m: int, k: int, h: int) -> str | None:
    if not isinstance(part, list) or len(part) > k:
        return f"not a list of at most {k} classes"
    seen: list[int] = []
    for cls in part:
        if not isinstance(cls, list) or any(type(a) is not int for a in cls):
            return "a class is not a list of integers"
        seen.extend(cls)
    if sorted(seen) != list(range(1, m + 1)):
        return f"classes do not cover 1..{m} exactly once"
    for cls in part:
        if not is_bh(cls, h):
            return f"class {cls} is not B_{h} (counting test)"
        if contains_forbidden(cls, h, m):
            return f"class {cls} contains a forbidden set"
    return None


def check_record(record, quiet: bool = False) -> tuple[list[str], dict, dict, dict]:
    fails: list[str] = []
    exact: dict[tuple[int, int], int] = {}
    evidence: dict[tuple[int, int], int] = {}
    lower: dict[tuple[int, int], int] = {}
    if not isinstance(record, dict):
        return ["record is not an object"], exact, evidence, lower
    for key, bound_key in (("exact", "value"), ("evidence", "value"), ("lower_bounds", "greater_than")):
        entries = record.get(key, [])
        if not isinstance(entries, list):
            fails.append(f"{key} is not a list")
            continue
        for e in entries:
            if not isinstance(e, dict):
                fails.append(f"{key}: entry is not an object")
                continue
            h, k, b = e.get("h"), e.get("k"), e.get(bound_key)
            if any(type(v) is not int for v in (h, k, b)) or not (2 <= h <= 4 and k >= 1 and b >= 1):
                fails.append(f"{key}: bad h, k or {bound_key}")
                continue
            m = b - 1 if bound_key == "value" else b
            err = check_partition(e.get("partition"), m, k, h)
            if err:
                fails.append(f"B: {key} h={h} k={k}: {err}")
                continue
            if key == "exact":
                found, nodes = find_split(h, b, k)
                if found is not None:
                    fails.append(f"C: exact h={h} k={k}: [1, {b}] splits: {found}")
                    continue
                exact[(h, k)] = b
                if not quiet:
                    print(f"  exact BR_{h}({k}) = {b}: partition of [1, {m}] ok; no partition of [1, {b}] ({nodes} nodes)")
            elif key == "evidence":
                evidence[(h, k)] = b
                if not quiet:
                    print(f"  evidence h={h} k={k}: partition of [1, {m}] ok (BR >= {b}); upper bound NOT checked here")
            else:
                lower[(h, k)] = b + 1
                if not quiet:
                    print(f"  lower bound BR_{h}({k}) >= {b + 1}: partition of [1, {b}] ok")
    if not (exact or evidence or lower) and not fails:
        fails.append("record has no entry")
    return fails, exact, evidence, lower


# ---------------------------------------------------------------------- E. CNFs
def my_cnf(h: int, n: int, k: int) -> tuple[int, set[frozenset[int]]]:
    """x(i, c): number i is in class c (c = 0..k-1). m(i, c): class c has an element <= i.
    The numbering of the variables is the one stated in gen_cnf.py's docstring."""

    def x(i: int, c: int) -> int:
        return (i - 1) * k + c + 1

    def m(i: int, c: int) -> int:
        return n * k + x(i, c)

    cl: set[frozenset[int]] = set()
    for i in range(1, n + 1):
        cl.add(frozenset(x(i, c) for c in range(k)))  # i has a class
    for c in range(k):
        for i in range(1, n + 1):  # m(i, c) <-> x(1, c) or ... or x(i, c)
            cl.add(frozenset((-x(i, c), m(i, c))))
            if i == 1:
                cl.add(frozenset((-m(1, c), x(1, c))))
            else:
                cl.add(frozenset((-m(i - 1, c), m(i, c))))
                cl.add(frozenset((-m(i, c), m(i - 1, c), x(i, c))))
    for c in range(1, k):
        for i in range(1, n + 1):  # i in class c only if class c - 1 has an element < i
            cl.add(frozenset((-x(i, c),)) if i == 1 else frozenset((-x(i, c), m(i - 1, c - 1))))
    for f in forbidden_sets(h, n):
        for c in range(k):
            cl.add(frozenset(-x(i, c) for i in f))
    return 2 * n * k, cl


def parse_dimacs(text: str) -> tuple[int, int, list[tuple[int, ...]]]:
    lines = [ln for ln in text.splitlines() if ln and not ln.startswith("c")]
    head = lines[0].split()
    assert head[:2] == ["p", "cnf"], "no DIMACS header"
    clauses = []
    for ln in lines[1:]:
        lits = [int(t) for t in ln.split()]
        assert lits[-1] == 0 and 0 not in lits[:-1], "bad clause line"
        clauses.append(tuple(lits[:-1]))
    return int(head[2]), int(head[3]), clauses


def repo_cnf_text(h: int, n: int, k: int) -> str:
    out = subprocess.run(
        [sys.executable, str(PROB / "gen_cnf.py"), str(h), str(n), str(k)], capture_output=True, text=True, check=True
    )
    return out.stdout


def model_is_partition(cadical: str, text: str, h: int, n: int, k: int) -> str | None:
    """Solve the repository's CNF and read the model back as a partition of {1..n} into B_h sets."""
    with tempfile.NamedTemporaryFile("w", suffix=".cnf", delete=False) as fh:
        fh.write(text)
    out = subprocess.run([cadical, "-q", fh.name], capture_output=True, text=True)
    Path(fh.name).unlink()
    if out.returncode != 10:
        return f"CaDiCaL exit {out.returncode}, expected 10 (satisfiable)"
    true = {int(t) for ln in out.stdout.splitlines() if ln.startswith("v ") for t in ln.split()[1:] if int(t) > 0}
    classes: list[list[int]] = [[] for _ in range(k)]
    for i in range(1, n + 1):
        mine = [c for c in range(k) if (i - 1) * k + c + 1 in true]
        if not mine:
            return f"the model gives {i} no class"
        classes[mine[0]].append(i)
    bad = [cl for cl in classes if not is_bh_literal(cl, h)]
    return f"the model's class {bad[0]} is not B_{h}" if bad else None


def set_partitions(n: int, k: int):
    """All partitions of {1..n} into at most k classes, classes numbered by least element."""
    a = [0] * n

    def go(i: int, used: int):
        if i == n:
            yield list(a)
            return
        for c in range(min(used + 1, k)):
            a[i] = c
            yield from go(i + 1, max(used, c + 1))

    yield from go(0, 0)


def part_e() -> list[str]:
    fails = []
    cadical = shutil.which("cadical")
    runs = json.loads((PROB / "sat_runs.json").read_text())["runs"]
    seen_runs: dict[str, set[tuple[int, int]]] = {"UNSATISFIABLE": set(), "SATISFIABLE": set()}
    for r in runs:
        h, n, k = r["h"], r["n"], r["k"]
        if any(type(v) is not int for v in (h, n, k)) or (h, k) not in CLAIM_SAT_CELLS:
            fails.append(f"E: run h={h} n={n} k={k} is not one of the claimed cells")
            continue
        value = CLAIM_EXACT[(h, k)]
        want = {value: "UNSATISFIABLE", value - 1: "SATISFIABLE"}.get(n)
        if r["result"] != want or (h, k) in seen_runs.get(r["result"], set()):
            fails.append(
                f"E: run h={h} n={n} k={k} is recorded {r['result']}; the claim BR_{h}({k}) = {value} "
                f"needs exactly one unsatisfiable run at n = {value} and one satisfiable run at n = {value - 1}"
            )
            continue
        seen_runs[r["result"]].add((h, k))
        text = repo_cnf_text(h, n, k)
        sha = hashlib.sha256(text.encode()).hexdigest()
        nv, nc, clauses = parse_dimacs(text)
        mine_nv, mine = my_cnf(h, n, k)
        theirs = {frozenset(c) for c in clauses}
        ok = (
            sha == r["cnf_sha256"]
            and nv == mine_nv
            and nc == len(clauses) == len(theirs)
            and all(len(set(map(abs, c))) == len(c) for c in clauses)
            and theirs == mine
        )
        print(
            f"  CNF h={h} n={n} k={k} ({r['result']}): {nv} vars, {nc} clauses, "
            f"{len(forbidden_sets(h, n))} forbidden sets, sha {sha[:16]} "
            f"{'pinned, clause set equals mine' if ok else 'MISMATCH'}"
        )
        if not ok:
            fails.append(
                f"E: h={h} n={n} k={k}: sha match {sha == r['cnf_sha256']}, only theirs "
                f"{len(theirs - mine)}, only mine {len(mine - theirs)}"
            )
        if cadical and r["result"] == "SATISFIABLE":
            err = model_is_partition(cadical, text, h, n, k)
            print(f"    model of the satisfiable run h={h} n={n} k={k}: {err or 'a partition into B_h sets'}")
            if err:
                fails.append(f"E: h={h} n={n} k={k}: {err}")
    for result, cells in seen_runs.items():
        if cells != CLAIM_SAT_CELLS:
            fails.append(f"E: {result} runs cover {sorted(cells)}, not the five claimed cells")
    # symmetry breaking keeps every partition (brute force), and SAT answer = search answer
    checked = models = 0
    for h in (2, 3, 4):
        for k in (1, 2, 3, 4):
            for n in range(1, 11 if k < 4 else 9):
                text = repo_cnf_text(h, n, k)
                nv, _, clauses = parse_dimacs(text)
                good = 0
                for a in set_partitions(n, k):
                    classes = [[i + 1 for i in range(n) if a[i] == c] for c in range(k)]
                    if not all(is_bh(cl, h) for cl in classes):
                        continue
                    good += 1
                    val = [False] * (nv + 1)
                    for i in range(1, n + 1):
                        for c in range(k):
                            val[(i - 1) * k + c + 1] = a[i - 1] == c
                            val[n * k + (i - 1) * k + c + 1] = any(a[j] == c for j in range(i))
                    if not all(any(val[abs(t)] == (t > 0) for t in cl) for cl in clauses):
                        fails.append(f"E: partition {classes} falsifies a clause, h={h} n={n} k={k}")
                models += good
                mine, _ = find_split(h, n, k)
                if (good > 0) != (mine is not None):
                    fails.append(f"E: search C and plain enumeration disagree at h={h} n={n} k={k}")
                if cadical:
                    with tempfile.NamedTemporaryFile("w", suffix=".cnf", delete=False) as fh:
                        fh.write(text)
                    rc = subprocess.run([cadical, "-q", fh.name], capture_output=True, text=True).returncode
                    Path(fh.name).unlink()
                    if (rc == 10) != (good > 0) or rc not in (10, 20):
                        fails.append(f"E: CaDiCaL exit {rc} but {good} partitions at h={h} n={n} k={k}")
                checked += 1
    print(
        f"  symmetry breaking: {checked} small cases, {models} partitions into B_h sets, each satisfies the "
        f"repository CNF; CaDiCaL answer {'equals' if cadical else 'NOT compared with (no cadical on PATH)'} "
        "the enumeration in every case"
    )
    return fails


# -------------------------------------------------------------------------- main
def main(argv: list[str]) -> int:
    if argv[:1] == ["forbidden"]:
        for f in forbidden_sets(int(argv[1]), int(argv[2])):
            print(" ".join(map(str, f)))
        return 0
    if argv[:1] == ["cnf"]:
        nv, cl = my_cnf(*map(int, argv[1:4]))
        print(f"p cnf {nv} {len(cl)}")
        for c in sorted(cl, key=lambda c: sorted(c, key=abs)):
            print(" ".join(map(str, sorted(c, key=abs))) + " 0")
        return 0
    recorded = not argv
    path = Path(argv[0]) if argv else PROB / "result.json"
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"check: FAIL: cannot read {path}: {exc}")
        return 1
    fails = part_a()
    print(f"A. counting B_h test against the literal definition: {'ok' if not fails else 'FAIL'}")
    print(f"B, C. record {path}:")
    f2, exact, evidence, lower = check_record(record)
    fails += f2
    if recorded:
        if exact != CLAIM_EXACT:
            fails.append(f"D: exact entries {sorted(exact.items())} are not the claimed table")
        if evidence != CLAIM_EVIDENCE:
            fails.append(f"D: evidence entries {sorted(evidence.items())} are not the claimed ones")
        if lower != CLAIM_AT_LEAST:
            fails.append(f"D: lower bounds {sorted(lower.items())} are not the claimed ones")
        print(f"D. claim against record: {'ok' if not any(f.startswith('D:') for f in fails) else 'FAIL'}")
        print("E. CNFs of sat_runs.json:")
        fails += part_e()
    for f in fails:
        print(f"check: FAIL: {f}")
    if fails:
        return 1
    print("check: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
