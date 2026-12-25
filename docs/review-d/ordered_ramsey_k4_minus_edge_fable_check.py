#!/usr/bin/env python3
"""Reviewer's own check of problems/ordered_ramsey_k4_minus_edge (account D, 2026-12-24).

Written from the definitions in STATEMENT.md only, before reading the author's search.py,
verify.py, verify_unsat.py or the earlier reviewer script ordered_ramsey_k4_minus_edge_check.py.
The one exception is the function dimacs_author_format, added afterwards and marked below: it
serialises THIS file's clause sets in the byte layout the record hashes, so that the recorded
SHA-256 values can be compared with CNFs built here.

It imports nothing from problems/ and uses integers only.

Definitions (STATEMENT.md). D<ab>, 1 <= a < b <= 4: the ordered graph on 1 < 2 < 3 < 4 with all
six pairs except {a, b}. A copy of H in a colouring of the ordered K_N is a 4-subset
s1 < s2 < s3 < s4 of [N] such that {s_p, s_q} has the given colour for every edge {p, q} of H.
R_ord(H1, H2) is the least N such that every red/blue colouring of K_N has a red copy of H1 or
a blue copy of H2.

Subcommands (each exits 0 only if everything it checks holds):

  table                 the claimed table, its closure under mirror and colour swap, the nine
                        classes, and the transcription of Overman et al.'s Table 1 in STATEMENT.md
  selftest              all colourings of K_5 and K_6, all 36 ordered pairs: my CNF has exactly
                        the avoiding colourings as models; the mirror and the colour swap are
                        bijections between the right sets
  lower [result.json]   the 21 recorded colourings, brute force over all 4-subsets
  sat [--jobs J]        my CNF at N = R - 1 for all 21 unordered pairs: CaDiCaL must say SAT and
                        the model must pass the brute-force check
  swap-unit [--jobs J]  my CNF at N = R - 1 with edge {1, 2} fixed red, then blue: both SAT when
                        H1 = H2; for H1 != H2 it reports where such a unit would be unsound
  unsat-single [--jobs J] [--solver NAME]
                        my CNF, no symmetry breaking, at N = R for the five single diagonal
                        cases, the four single off-diagonal cases and their four mirror pairs
  unsat-cubes KEY [--jobs J] [--recorded-split] [--cubes LO-HI]
                        my CNF, no symmetry breaking, split on MY six edges (all 64 sign
                        patterns), for KEY in D14-D14, D12-D24, D12-D34, D13-D14, D13-D24, D14-D23
                        or any other pair "Dab-Dcd". With --recorded-split the six edges are
                        the record's; for H1 != H2 each cube CNF is then the recorded one, and
                        its SHA-256 is compared with unsat.json. --cubes runs a part of the
                        64 cubes (to share a pair between two runs)
  unsat-subcubes KEY K [--jobs J] [--recorded-split]
                        cube K alone, split again on the remaining pairs inside {1, ..., 5}
                        (for a cube that is too slow as one run)
  hashes [unsat.json]   rebuild every recorded CNF from my clause sets and compare SHA-256;
                        check each split entry lists exactly the 64 sign patterns of six
                        distinct edges; check the colour-swap unit is present exactly for H1 = H2
  lrat-small [--jobs J] CaDiCaL text LRAT proofs of my own CNFs for the small cases, checked by
                        the LRAT checker in this file (reverse unit propagation hints only)

Solver: the CaDiCaL binary named by $CADICAL (default /opt/homebrew/bin/cadical). A solver
answer without a checked proof is evidence, not a certificate; this script says which is which.
"""

import hashlib
import itertools
import json
import os
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor

CADICAL = os.environ.get("CADICAL", "/opt/homebrew/bin/cadical")
SCRATCH = os.environ.get("K4E_SCRATCH", os.path.join(tempfile.gettempdir(), "k4e_fable_check"))
HERE = os.path.dirname(os.path.abspath(__file__))
PROBLEM = os.path.join(HERE, "..", "..", "problems", "ordered_ramsey_k4_minus_edge")
TIMEOUT_S = int(os.environ.get("K4E_TIMEOUT", "1800"))  # seconds per solver run

PAIRS4 = [(1, 2), (1, 3), (1, 4), (2, 3), (2, 4), (3, 4)]
NAMES = ["D12", "D13", "D14", "D23", "D24", "D34"]


def diamond(name):
    """Edge list of D<ab> on 1 < 2 < 3 < 4."""
    if name not in NAMES:
        raise ValueError(f"not an ordering of K4 minus an edge: {name!r}")
    missing = (int(name[1]), int(name[2]))
    return [e for e in PAIRS4 if e != missing]


def mirror(name):
    """Reversing the order of [4] (i -> 5 - i) maps D<ab> to D<5-b, 5-a>."""
    a, b = int(name[1]), int(name[2])
    return f"D{5 - b}{5 - a}"


# ---------------------------------------------------------------------------------------------
# The claim (status.toml, 2026-12-24): six diagonal values and nine off-diagonal classes.
# ---------------------------------------------------------------------------------------------
CLAIM_DIAGONAL = {"D12": 12, "D34": 12, "D23": 13, "D13": 14, "D24": 14, "D14": 15}
CLAIM_NINE = {
    ("D12", "D13"): 14, ("D12", "D14"): 14, ("D12", "D24"): 14, ("D13", "D23"): 14,
    ("D14", "D23"): 14, ("D12", "D23"): 13, ("D12", "D34"): 13, ("D13", "D14"): 15,
    ("D13", "D24"): 15,
}
# Overman, Alm, Coffey, Langhoff, Table 1, AS TRANSCRIBED in STATEMENT.md lines 41-44 (the
# paper itself was not opened in this review): upper-triangular, rows and columns in the order
# 1-2, 1-3, 1-4, 2-3, 2-4, 3-4, row i listing the columns from i on.
OVERMAN_ROWS = [
    [12, 14, 14, 13, 14, 13],
    [14, 15, 14, 15, 14],
    [15, 14, 15, 14],
    [13, 14, 13],
    [14, 14],
    [12],
]


def full_table():
    """All 36 ordered pairs, from the claim closed under mirror and colour swap.

    Returns (table, problems). A pair that the closure does not reach, or reaches with two
    different values, is reported in problems.
    """
    table = {}
    problems = []

    def put(h1, h2, v):
        for key in ((h1, h2), (h2, h1), (mirror(h1), mirror(h2)), (mirror(h2), mirror(h1))):
            if table.setdefault(key, v) != v:
                problems.append(f"closure gives two values for {key}")

    for h, v in CLAIM_DIAGONAL.items():
        put(h, h, v)
    for (h1, h2), v in CLAIM_NINE.items():
        put(h1, h2, v)
    for h1 in NAMES:
        for h2 in NAMES:
            if (h1, h2) not in table:
                problems.append(f"closure does not reach ({h1}, {h2})")
    return table, problems


def cmd_table():
    ok = True
    # mirror is an involution on the six orderings and maps diamonds to diamonds
    for h in NAMES:
        m = mirror(h)
        image = sorted(tuple(sorted((5 - p, 5 - q))) for p, q in diamond(h))
        if m not in NAMES or mirror(m) != h or image != sorted(diamond(m)):
            print(f"FAIL mirror of {h}")
            ok = False
    print("mirror:", ", ".join(f"{h}->{mirror(h)}" for h in NAMES))
    table, problems = full_table()
    for p in problems:
        print("FAIL", p)
        ok = False
    # orbits of the 15 unordered pairs of different orderings under the mirror
    unordered = [(NAMES[i], NAMES[j]) for i in range(6) for j in range(i + 1, 6)]
    orbits = {}
    for h1, h2 in unordered:
        m = tuple(sorted((mirror(h1), mirror(h2))))
        orbits.setdefault(min((h1, h2), m), set()).update({(h1, h2), m})
    print(f"off-diagonal unordered pairs: {len(unordered)}; mirror classes: {len(orbits)}")
    for rep in sorted(orbits):
        members = sorted(orbits[rep])
        vals = {table.get(m) for m in members}
        print(f"  class {members}: value {sorted(vals)}")
        if len(vals) != 1:
            ok = False
    if len(orbits) != 9:
        print("FAIL: expected nine classes")
        ok = False
    claimed_reps = {min(k, tuple(sorted((mirror(k[0]), mirror(k[1]))))) for k in CLAIM_NINE}
    if claimed_reps != set(orbits):
        print("FAIL: the nine pairs in the claim are not one per mirror class")
        ok = False
    else:
        print("the nine pairs named in the claim: exactly one per mirror class")
    # the transcription of Overman's table
    bad = 0
    for i, row in enumerate(OVERMAN_ROWS):
        for k, v in enumerate(row):
            h1, h2 = NAMES[i], NAMES[i + k]
            if table.get((h1, h2)) != v:
                print(f"FAIL Overman transcription ({h1}, {h2}) = {v}, claim {table.get((h1, h2))}")
                bad += 1
    print(f"Overman Table 1 as transcribed in STATEMENT.md: {21 - bad} of 21 entries equal the claim")
    return ok and bad == 0


# ---------------------------------------------------------------------------------------------
# Brute force over all 4-subsets
# ---------------------------------------------------------------------------------------------
def find_copy(n, red, h1, h2):
    """First (colour, 4-subset) that is a red copy of h1 or a blue copy of h2, else None.

    red: set of pairs (i, j), i < j; every other pair of [n] is blue.
    """
    e1, e2 = diamond(h1), diamond(h2)
    for s in itertools.combinations(range(1, n + 1), 4):
        if all((s[p - 1], s[q - 1]) in red for p, q in e1):
            return ("red", s)
        if all((s[p - 1], s[q - 1]) not in red for p, q in e2):
            return ("blue", s)
    return None


def is_int(x):
    return isinstance(x, int) and not isinstance(x, bool)


def check_lower_record(rec):
    """Return None if the record is a valid lower bound, else a reason."""
    if not isinstance(rec, dict):
        return "record is not an object"
    h1, h2, n = rec.get("red_avoids"), rec.get("blue_avoids"), rec.get("n")
    if h1 not in NAMES or h2 not in NAMES:
        return "unknown ordering"
    if not is_int(n) or n < 4:
        return "n is not an integer >= 4"
    edges = rec.get("red_edges")
    if not isinstance(edges, list):
        return "red_edges is not a list"
    red = set()
    for e in edges:
        if not (isinstance(e, list) and len(e) == 2 and is_int(e[0]) and is_int(e[1])):
            return f"bad edge {e!r}"
        if not 1 <= e[0] < e[1] <= n:
            return f"edge out of range or not increasing: {e!r}"
        if (e[0], e[1]) in red:
            return f"duplicate edge {e!r}"
        red.add((e[0], e[1]))
    if rec.get("claim") != f"R_ord({h1}, {h2}) >= {n + 1}":
        return f"claim text {rec.get('claim')!r} does not match n = {n}"
    hit = find_copy(n, red, h1, h2)
    if hit is not None:
        return f"{hit[0]} copy on {hit[1]}"
    return None


def cmd_lower(path):
    with open(path) as f:
        data = json.load(f)
    recs = data.get("lower_bounds") if isinstance(data, dict) else None
    if not isinstance(recs, list) or not recs:
        print("FAIL: no lower_bounds list")
        return False
    table, _ = full_table()
    ok = True
    seen = set()
    for rec in recs:
        why = check_lower_record(rec)
        if why is not None:
            print(f"FAIL {rec.get('claim') if isinstance(rec, dict) else rec!r}: {why}")
            ok = False
            continue
        h1, h2, n = rec["red_avoids"], rec["blue_avoids"], rec["n"]
        key = tuple(sorted((h1, h2)))
        note = ""
        if table[(h1, h2)] != n + 1:
            note = f"  (claimed value is {table[(h1, h2)]}: this bound is not tight)"
            ok = False
        if key in seen:
            note += "  (duplicate pair)"
        seen.add(key)
        reds = len(rec["red_edges"])
        print(f"ok  {rec['claim']}: K_{n}, {reds} red of {n * (n - 1) // 2}, "
              f"{n * (n - 1) * (n - 2) * (n - 3) // 24} 4-subsets{note}")
    want = {(NAMES[i], NAMES[j]) for i in range(6) for j in range(i, 6)}
    if path == os.path.join(PROBLEM, "result.json") or os.path.basename(path) == "result.json":
        if seen != want:
            print(f"FAIL: pairs covered {len(seen)} of 21; missing {sorted(want - seen)}")
            ok = False
        else:
            print("all 21 unordered pairs (6 diagonal, 15 off-diagonal) have a tight colouring")
    return ok


# ---------------------------------------------------------------------------------------------
# My CNF: variable v(i, j) true = edge {i, j} red.
# ---------------------------------------------------------------------------------------------
def my_var(n):
    var = {}
    for i in range(1, n + 1):
        for j in range(i + 1, n + 1):
            var[(i, j)] = len(var) + 1
    return var


def my_clauses(n, h1, h2, units=()):
    """Clauses: for every 4-subset, not all h1-edges red, and not all h2-edges blue.

    units: iterable of ((i, j), colour) with colour 1 = red, 0 = blue.
    """
    var = my_var(n)
    e1, e2 = diamond(h1), diamond(h2)
    clauses = []
    for s in itertools.combinations(range(1, n + 1), 4):
        clauses.append([-var[(s[p - 1], s[q - 1])] for p, q in e1])
        clauses.append([var[(s[p - 1], s[q - 1])] for p, q in e2])
    for (i, j), colour in units:
        clauses.append([var[(i, j)] if colour else -var[(i, j)]])
    return var, clauses


def cmd_selftest():
    """Encoder against the definition, and both symmetries, on ALL colourings of K_5 and K_6.

    For each of the 36 ordered pairs (H1, H2) and every colouring: my_clauses is satisfied
    exactly when find_copy finds nothing. Then the sets of avoiding colourings are compared:
    reversing the vertex order maps the (H1, H2)-avoiding colourings onto the
    (mirror H1, mirror H2)-avoiding ones, and exchanging the colours maps them onto the
    (H2, H1)-avoiding ones.
    """
    ok = True
    for n in (5, 6):
        var = my_var(n)
        nv = len(var)
        edges = sorted(var, key=var.get)
        # bit (v - 1) of a mask = colour of variable v (1 = red)
        rev_perm = [var[(n + 1 - j, n + 1 - i)] - 1 for (i, j) in edges]

        def reverse_mask(mask):
            out = 0
            for b in range(nv):
                if (mask >> b) & 1:
                    out |= 1 << rev_perm[b]
            return out

        full = (1 << nv) - 1
        avoiding = {}
        for h1 in NAMES:
            for h2 in NAMES:
                _, clauses = my_clauses(n, h1, h2)
                neg = [sum(1 << (-x - 1) for x in c) for c in clauses if c[0] < 0]
                pos = [sum(1 << (x - 1) for x in c) for c in clauses if c[0] > 0]
                good = set()
                for mask in range(1 << nv):
                    sat = all(mask & m != m for m in neg) and all(mask & m for m in pos)
                    if sat:
                        good.add(mask)
                # brute force from the definition on every colouring
                brute = set()
                for mask in range(1 << nv):
                    red = {edges[b] for b in range(nv) if (mask >> b) & 1}
                    if find_copy(n, red, h1, h2) is None:
                        brute.add(mask)
                if good != brute:
                    print(f"FAIL N = {n} ({h1}, {h2}): CNF models differ from the definition")
                    ok = False
                avoiding[(h1, h2)] = brute
        for (h1, h2), s in avoiding.items():
            if {reverse_mask(m) for m in s} != avoiding[(mirror(h1), mirror(h2))]:
                print(f"FAIL N = {n} ({h1}, {h2}): mirror image is not the mirror pair's set")
                ok = False
            if {full ^ m for m in s} != avoiding[(h2, h1)]:
                print(f"FAIL N = {n} ({h1}, {h2}): colour swap is not the swapped pair's set")
                ok = False
        counts = sorted({len(s) for s in avoiding.values()})
        print(f"N = {n}: {1 << nv} colourings x 36 ordered pairs; CNF models = definition; "
              f"mirror and colour-swap bijections hold; numbers of avoiding colourings "
              f"range {counts[0]} .. {counts[-1]}")
        # the colour-swap unit: sound for H1 = H2, not in general for H1 != H2
        bit12 = 1 << (var[(1, 2)] - 1)
        unsound = []
        for (h1, h2), s in avoiding.items():
            with_unit = any(m & bit12 for m in s)
            if bool(s) != with_unit:
                unsound.append((h1, h2))
        diag_bad = [p for p in unsound if p[0] == p[1]]
        print(f"N = {n}: pairs where 'some avoiding colouring exists' and 'one with edge (1, 2) "
              f"red exists' differ: {unsound if unsound else 'none'}")
        if diag_bad:
            ok = False
    return ok


def write_dimacs(path, nvars, clauses):
    with open(path, "w") as f:
        f.write(f"p cnf {nvars} {len(clauses)}\n")
        for c in clauses:
            f.write(" ".join(map(str, c)) + " 0\n")


def run_cadical(cnf_path, want_model=False, proof_path=None):
    """Return (answer, model, milliseconds); answer is 'SAT', 'UNSAT' or 'UNKNOWN'."""
    cmd = [CADICAL, "-q"] if not want_model else [CADICAL, "-q", "-w", cnf_path + ".model"]
    if proof_path is not None:
        cmd += ["--lrat=true", "--binary=false", cnf_path, proof_path]
    else:
        cmd += [cnf_path]
    t0 = time.monotonic_ns()
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=TIMEOUT_S)
    except subprocess.TimeoutExpired:
        return "UNKNOWN", None, (time.monotonic_ns() - t0) // 10**6
    ms = (time.monotonic_ns() - t0) // 10**6
    answer = {10: "SAT", 20: "UNSAT"}.get(p.returncode, "UNKNOWN")
    model = None
    if want_model and answer == "SAT":
        model = set()
        with open(cnf_path + ".model") as f:
            for line in f:
                if line.startswith("v "):
                    model.update(int(t) for t in line.split()[1:] if t != "0")
        os.remove(cnf_path + ".model")
    return answer, model, ms


def cmd_sat(jobs):
    table, _ = full_table()
    todo = [(NAMES[i], NAMES[j]) for i in range(6) for j in range(i, 6)]

    def one(pair):
        h1, h2 = pair
        n = table[pair] - 1
        var, clauses = my_clauses(n, h1, h2)
        path = os.path.join(SCRATCH, f"sat_{h1}_{h2}_{n}.cnf")
        write_dimacs(path, len(var), clauses)
        answer, model, ms = run_cadical(path, want_model=True)
        os.remove(path)
        if answer != "SAT":
            return pair, n, f"FAIL solver says {answer}", ms
        red = {e for e, v in var.items() if v in model}
        hit = find_copy(n, red, h1, h2)
        if hit is not None:
            return pair, n, f"FAIL model has a {hit[0]} copy on {hit[1]}", ms
        return pair, n, "ok  SAT, model passes the brute-force check", ms

    ok = True
    with ThreadPoolExecutor(jobs) as ex:
        for pair, n, msg, ms in ex.map(one, todo):
            print(f"{msg}: ({pair[0]}, {pair[1]}) at N = {n} [{ms} ms]", flush=True)
            ok = ok and msg.startswith("ok")
    return ok


def cmd_swap_unit(jobs):
    """At N = R - 1, where avoiding colourings exist: fix edge {1, 2} red, then blue.

    H1 = H2: both must be SAT (the colour swap maps one case to the other). H1 != H2: nothing
    is forced; an UNSAT answer here is a pair for which a colour-swap unit clause would turn a
    satisfiable CNF into an unsatisfiable one, that is, for which the unit is unsound.
    """
    table, _ = full_table()
    todo = [(NAMES[i], NAMES[j], c) for i in range(6) for j in range(i, 6) for c in (1, 0)]

    def one(job):
        h1, h2, colour = job
        n = table[(h1, h2)] - 1
        var, clauses = my_clauses(n, h1, h2, [((1, 2), colour)])
        path = os.path.join(SCRATCH, f"swap_{h1}_{h2}_{n}_{colour}.cnf")
        write_dimacs(path, len(var), clauses)
        answer, _, ms = run_cadical(path)
        os.remove(path)
        return job, n, answer, ms

    ok = True
    with ThreadPoolExecutor(jobs) as ex:
        for (h1, h2, colour), n, answer, ms in ex.map(one, todo):
            note = ""
            if h1 == h2 and answer != "SAT":
                note = "  FAIL: a diagonal case must stay SAT"
                ok = False
            if h1 != h2 and answer == "UNSAT":
                note = "  (a colour-swap unit would be unsound for this pair)"
            if answer == "UNKNOWN":
                ok = False
            print(f"({h1}, {h2}) at N = {n} with edge (1, 2) {'red' if colour else 'blue'}: "
                  f"{answer} [{ms} ms]{note}", flush=True)
    return ok


SINGLE_DIAGONAL = ["D12", "D34", "D23", "D13", "D24"]
SINGLE_OFF = [("D12", "D13"), ("D12", "D14"), ("D13", "D23"), ("D12", "D23")]


def cmd_unsat_single(jobs, solver):
    table, _ = full_table()
    todo = [(h, h) for h in SINGLE_DIAGONAL] + SINGLE_OFF
    todo += [(mirror(a), mirror(b)) for a, b in SINGLE_OFF]

    def one(pair):
        h1, h2 = pair
        n = table[pair]
        var, clauses = my_clauses(n, h1, h2)
        if solver == "cadical":
            path = os.path.join(SCRATCH, f"unsat_{h1}_{h2}_{n}.cnf")
            write_dimacs(path, len(var), clauses)
            answer, _, ms = run_cadical(path)
            os.remove(path)
        else:
            from pysat.solvers import Solver  # only for the cross-check with a second solver

            t0 = time.monotonic_ns()
            with Solver(name=solver, bootstrap_with=clauses) as s:
                answer = "SAT" if s.solve() else "UNSAT"
            ms = (time.monotonic_ns() - t0) // 10**6
        return pair, n, answer, ms

    ok = True
    with ThreadPoolExecutor(jobs) as ex:
        for pair, n, answer, ms in ex.map(one, todo):
            tag = "ok " if answer == "UNSAT" else "FAIL"
            print(f"{tag} {answer}: ({pair[0]}, {pair[1]}) at N = {n}, no symmetry breaking, "
                  f"{solver} [{ms} ms]", flush=True)
            ok = ok and answer == "UNSAT"
    return ok


# My split: the six edges among the vertices 1, 2, 3, 4. Every colouring agrees with exactly one
# of the 64 sign patterns on these six edges, so 64 UNSAT answers cover all colourings.
MY_SPLIT = [(1, 2), (1, 3), (1, 4), (2, 3), (2, 4), (3, 4)]


# The split the record uses for all six split entries (unsat.json, "split_edges"). With it, and
# for H1 != H2 (no colour-swap unit), the CNF of cube m built here is the recorded CNF itself,
# which the run confirms by comparing its SHA-256 with unsat.json.
RECORDED_SPLIT = [(1, 2), (1, 3), (2, 3), (2, 4), (3, 4), (3, 5)]


def cmd_unsat_cubes(key, jobs, split=None, recorded=False, lo=0, hi=63):
    table, _ = full_table()
    h1, h2 = key.split("-")
    n = table[(h1, h2)]
    split = split or (RECORDED_SPLIT if recorded else MY_SPLIT)
    assert len(set(split)) == 6
    pinned = None
    if recorded and h1 != h2:
        with open(os.path.join(PROBLEM, "unsat.json")) as f:
            for e in json.load(f)["unsat"]:
                if (e.get("red_avoids"), e.get("blue_avoids")) == (h1, h2) and e["n"] == n:
                    if [tuple(x) for x in e["split_edges"]] == split:
                        pinned = [c["cnf_sha256"] for c in e["cubes"]]
    same_as_record = [0]

    def one(k):
        units = [(split[b], (k >> b) & 1) for b in range(6)]
        var, clauses = my_clauses(n, h1, h2, units)
        path = os.path.join(SCRATCH, f"cube_{h1}_{h2}_{n}_{k}.cnf")
        write_dimacs(path, len(var), clauses)
        if pinned is not None:
            with open(path, "rb") as f:
                if hashlib.sha256(f.read()).hexdigest() == pinned[k]:
                    same_as_record[0] += 1
        answer, _, ms = run_cadical(path)
        os.remove(path)
        return k, answer, ms

    ok = True
    total = 0
    longest = 0
    answers = {}
    with ThreadPoolExecutor(jobs) as ex:
        for k, answer, ms in ex.map(one, range(lo, hi + 1)):
            answers[k] = answer
            total += ms
            longest = max(longest, ms)
            print(f"{'ok  ' if answer == 'UNSAT' else 'FAIL'} cube {k}: {answer} [{ms} ms]",
                  flush=True)
            if answer != "UNSAT":
                ok = False
    done = sum(1 for a in answers.values() if a == "UNSAT")
    want = hi - lo + 1
    print(f"{'ok ' if ok else 'FAIL'} ({h1}, {h2}) at N = {n}: cubes {lo}..{hi}, {done} of {want} UNSAT on split "
          f"{split}, no symmetry breaking; solver time {total} ms in all, longest cube "
          f"{longest} ms", flush=True)
    if pinned is not None:
        print(f"CNFs equal to the recorded ones (SHA-256 in unsat.json): {same_as_record[0]} "
              f"of {want}", flush=True)
        ok = ok and same_as_record[0] == want
    if want != 64:
        print("NOTE: a part of the 64 cubes only; the bound needs all of 0..63", flush=True)
    return ok and len(answers) == want


def cmd_unsat_subcubes(key, k, jobs, recorded):
    """One cube of the 64, split again on the pairs of {1, ..., 5} that the split leaves free.

    The six split edges and the extra ones are all pairs inside {1, ..., 5} (10 pairs when the
    split lies inside {1, ..., 5}); every colouring that satisfies cube k's six units agrees
    with exactly one sign pattern on the extra edges, so "all sub-cubes UNSAT" is "cube k UNSAT".
    """
    table, _ = full_table()
    h1, h2 = key.split("-")
    n = table[(h1, h2)]
    split = RECORDED_SPLIT if recorded else MY_SPLIT
    extra = [(i, j) for i in range(1, 6) for j in range(i + 1, 6) if (i, j) not in split]
    assert len(set(split) | set(extra)) == 6 + len(extra)
    base = [(split[b], (k >> b) & 1) for b in range(6)]

    def one(m):
        units = base + [(extra[b], (m >> b) & 1) for b in range(len(extra))]
        var, clauses = my_clauses(n, h1, h2, units)
        path = os.path.join(SCRATCH, f"subcube_{h1}_{h2}_{n}_{k}_{m}.cnf")
        write_dimacs(path, len(var), clauses)
        answer, _, ms = run_cadical(path)
        os.remove(path)
        return m, answer, ms

    ok = True
    total = 0
    longest = 0
    count = 2 ** len(extra)
    done = 0
    with ThreadPoolExecutor(jobs) as ex:
        for m, answer, ms in ex.map(one, range(count)):
            total += ms
            longest = max(longest, ms)
            print(f"{'ok  ' if answer == 'UNSAT' else 'FAIL'} cube {k} sub-cube {m}: {answer} "
                  f"[{ms} ms]", flush=True)
            done += answer == "UNSAT"
            ok = ok and answer == "UNSAT"
    print(f"{'ok ' if ok else 'FAIL'} ({h1}, {h2}) at N = {n}, cube {k} of split {split}: "
          f"{done} of {count} sub-cubes UNSAT on extra edges {extra}; solver time {total} ms "
          f"in all, longest {longest} ms", flush=True)
    return ok


# ---------------------------------------------------------------------------------------------
# A small LRAT checker (text format), written for this review.
# Line "id lits 0 hints 0" adds a clause that must follow by unit propagation along the hints;
# line "id d ids 0" deletes clauses. Only RUP steps are accepted (no RAT: a negative hint is
# rejected), which is enough for proofs CaDiCaL writes for these CNFs.
# ---------------------------------------------------------------------------------------------
def check_lrat(cnf_path, lrat_path):
    """Return (True, steps) if the proof derives the empty clause, else (False, reason)."""
    db = {}
    with open(cnf_path) as f:
        idx = 0
        for line in f:
            if line.startswith(("c", "p")):
                continue
            lits = [int(t) for t in line.split()]
            if not lits:
                continue
            if lits[-1] != 0:
                return False, "clause without final 0"
            idx += 1
            db[idx] = lits[:-1]
    steps = 0
    with open(lrat_path) as f:
        for line in f:
            toks = line.split()
            if not toks:
                continue
            if len(toks) >= 2 and toks[1] == "d":
                for t in toks[2:]:
                    if t != "0":
                        db.pop(int(t), None)
                continue
            nums = [int(t) for t in toks]
            cid = nums[0]
            z = nums.index(0, 1)
            lits = nums[1:z]
            hints = nums[z + 1:]
            if not hints or hints[-1] != 0:
                return False, f"step {cid}: hints not terminated"
            hints = hints[:-1]
            true = set(-x for x in lits)  # literals made true: the negation of the new clause
            if any(-x in true for x in true):
                # the clause is a tautology; accept it without hints
                db[cid] = lits
                continue
            conflict = False
            for h in hints:
                if h <= 0:
                    return False, f"step {cid}: RAT hint, not supported"
                c = db.get(h)
                if c is None:
                    return False, f"step {cid}: hint {h} is not a live clause"
                unit = None
                more = False
                for x in c:
                    if x in true:
                        # literal true under the assignment: the hint is not unit, reject
                        unit = None
                        more = True
                        break
                    if -x in true:
                        continue
                    if unit is None or unit == x:
                        unit = x
                    else:
                        more = True
                        break
                if more:
                    return False, f"step {cid}: hint {h} is not unit or falsified"
                if unit is None:
                    conflict = True
                    break
                true.add(unit)
            if not conflict:
                return False, f"step {cid}: no conflict after the hints"
            if cid in db:
                return False, f"step {cid}: id already in use"
            db[cid] = lits
            steps += 1
            if not lits:
                return True, steps
    return False, "the empty clause was never derived"


def cmd_lrat_small(jobs):
    table, _ = full_table()
    todo = [("D12", "D12"), ("D34", "D34"), ("D23", "D23"), ("D12", "D23"), ("D34", "D23")]

    def one(pair):
        h1, h2 = pair
        n = table[pair]
        var, clauses = my_clauses(n, h1, h2)
        cnf = os.path.join(SCRATCH, f"lrat_{h1}_{h2}_{n}.cnf")
        proof = cnf[:-4] + ".lrat"
        write_dimacs(cnf, len(var), clauses)
        answer, _, ms = run_cadical(cnf, proof_path=proof)
        if answer != "UNSAT":
            return pair, n, f"FAIL solver says {answer}", ms, 0
        size = os.path.getsize(proof)
        t0 = time.monotonic_ns()
        good, info = check_lrat(cnf, proof)
        ms2 = (time.monotonic_ns() - t0) // 10**6
        os.remove(proof)
        os.remove(cnf)
        if not good:
            return pair, n, f"FAIL proof rejected: {info}", ms, size
        return pair, n, f"ok  LRAT proof accepted ({info} steps, checked in {ms2} ms)", ms, size

    ok = True
    with ThreadPoolExecutor(jobs) as ex:
        for pair, n, msg, ms, size in ex.map(one, todo):
            print(f"{msg}: ({pair[0]}, {pair[1]}) at N = {n}, no symmetry breaking "
                  f"[solve {ms} ms, proof {size} bytes]", flush=True)
            ok = ok and msg.startswith("ok")
    return ok


# ---------------------------------------------------------------------------------------------
# Added AFTER reading verify_unsat.py (its docstring gives the byte layout): compare the
# recorded CNF hashes with CNFs built from my_clauses above. The layout is "p cnf V C", one
# clause per line with a final " 0", clauses in the order my_clauses already produces
# (4-subsets in lexicographic order, the red clause then the blue clause, literals in the
# lexicographic order of the pattern's pairs), variables numbered by the lexicographic rank of
# the pair, then the unit clauses. So the only thing taken from the author is the order of the
# unit clauses: the colour-swap unit first (diagonal only), then one unit per split edge.
# ---------------------------------------------------------------------------------------------
def dimacs_author_format(nvars, clauses):
    return (f"p cnf {nvars} {len(clauses)}\n"
            + "".join(" ".join(map(str, c)) + " 0\n" for c in clauses)).encode("ascii")


def cmd_hashes(path):
    with open(path) as f:
        data = json.load(f)
    entries = data.get("unsat") if isinstance(data, dict) else None
    if not isinstance(entries, list) or not entries:
        print("FAIL: no unsat list")
        return False
    table, _ = full_table()
    ok = True
    seen = {}
    total_cnfs = 0
    total_bytes = {"diagonal": 0, "off-diagonal": 0}
    count = {"diagonal": 0, "off-diagonal": 0}
    for e in entries:
        diagonal = "ordering" in e
        if diagonal and ("red_avoids" in e or "blue_avoids" in e):
            print("FAIL: entry has both ordering and red_avoids/blue_avoids")
            ok = False
            continue
        h1 = e["ordering"] if diagonal else e["red_avoids"]
        h2 = e["ordering"] if diagonal else e["blue_avoids"]
        n = e["n"]
        kind = "diagonal" if h1 == h2 else "off-diagonal"
        if (h1 == h2) != diagonal:
            print(f"FAIL ({h1}, {h2}): entry shape does not match H1 = H2")
            ok = False
        split = [tuple(s) for s in e["split_edges"]]
        cubes = e["cubes"]
        k = len(split)
        problems = []
        if not is_int(n) or table.get((h1, h2)) != n:
            problems.append(f"n = {n!r} is not the claimed value {table.get((h1, h2))}")
        if e.get("claim") != f"R_ord({h1}, {h2}) <= {n}":
            problems.append("claim text does not match")
        if len(set(split)) != k or any(not (1 <= i < j <= n) for i, j in split):
            problems.append("split edges repeated or out of range")
        if [c.get("cube") for c in cubes] != list(range(2 ** k)):
            problems.append(f"cubes are not exactly 0 .. {2 ** k - 1} in order")
        mismatches = 0
        swap_unit_matches = 0
        patterns = set()
        for c in cubes:
            m = c["cube"]
            signs = tuple((m >> b) & 1 for b in range(k))
            patterns.add(signs)
            cube_units = [(split[b], signs[b]) for b in range(k)]
            # H1 = H2: colour-swap unit "edge {1, 2} red" first. H1 != H2: no such unit.
            with_unit = [((1, 2), 1)] + cube_units
            var, cl_with = my_clauses(n, h1, h2, with_unit)
            _, cl_without = my_clauses(n, h1, h2, cube_units)
            sha_with = hashlib.sha256(dimacs_author_format(len(var), cl_with)).hexdigest()
            sha_without = hashlib.sha256(dimacs_author_format(len(var), cl_without)).hexdigest()
            if c["cnf_sha256"] == sha_with:
                swap_unit_matches += 1
                if h1 != h2:
                    mismatches += 1  # a colour-swap unit in an off-diagonal CNF is unsound
            elif c["cnf_sha256"] == sha_without:
                if h1 == h2:
                    pass  # no unit on a diagonal case is sound (only harder); note it
            else:
                mismatches += 1
            total_bytes[kind] += c["lrat_bytes"]
        if len(patterns) != 2 ** k:
            problems.append("the cubes do not give all sign patterns")
        if mismatches:
            problems.append(f"{mismatches} CNF hash(es) differ from my rebuild")
        unit_note = (f"colour-swap unit in {swap_unit_matches} of {len(cubes)} CNFs")
        count[kind] += len(cubes)
        total_cnfs += len(cubes)
        key = tuple(sorted((h1, h2)))
        seen[key] = seen.get(key, 0) + 1
        if problems:
            ok = False
            print(f"FAIL ({h1}, {h2}) at N = {n}: " + "; ".join(problems))
        else:
            print(f"ok  ({h1}, {h2}) at N = {n}: {len(cubes)} CNF(s) equal my rebuild byte for "
                  f"byte; split {list(split)}; {unit_note}")
        if (h1 == h2) != (swap_unit_matches == len(cubes)) or (
                h1 != h2 and swap_unit_matches != 0):
            print(f"FAIL ({h1}, {h2}): colour-swap unit used where it must not be, or mixed")
            ok = False
    if os.path.basename(path) == "unsat.json":
        want = {(h, h) for h in NAMES}
        reps = set()
        for (a, b) in seen:
            if a != b:
                reps.add(min((a, b), tuple(sorted((mirror(a), mirror(b))))))
        diag_seen = {k for k in seen if k[0] == k[1]}
        all_reps = set()
        for i in range(6):
            for j in range(i + 1, 6):
                p = (NAMES[i], NAMES[j])
                all_reps.add(min(p, tuple(sorted((mirror(p[0]), mirror(p[1]))))))
        if diag_seen != want:
            print(f"FAIL: diagonal entries cover {sorted(diag_seen)}")
            ok = False
        if reps != all_reps:
            print(f"FAIL: off-diagonal entries miss mirror classes {sorted(all_reps - reps)}")
            ok = False
        if any(v != 1 for v in seen.values()):
            print("FAIL: a pair is recorded twice")
            ok = False
        print(f"entries: {len(entries)}; all six diagonal orderings and one pair from each of "
              f"the nine mirror classes: {diag_seen == want and reps == all_reps}")
        print(f"CNFs: {total_cnfs} ({count['diagonal']} diagonal, {count['off-diagonal']} "
              f"off-diagonal); recorded LRAT bytes: diagonal {total_bytes['diagonal']}, "
              f"off-diagonal {total_bytes['off-diagonal']}, total "
              f"{total_bytes['diagonal'] + total_bytes['off-diagonal']}")
    return ok


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    cmd = argv[1]
    jobs = 1
    solver = "cadical"
    rest = []
    it = iter(argv[2:])
    recorded = False
    lo, hi = 0, 63
    for a in it:
        if a == "--recorded-split":
            recorded = True
        elif a == "--cubes":
            lo, hi = (int(t) for t in next(it).split("-"))
        elif a == "--jobs":
            jobs = int(next(it))
        elif a == "--solver":
            solver = next(it)
        else:
            rest.append(a)
    if jobs < 1 or jobs > 3:
        print("--jobs must be 1, 2 or 3")
        return 2
    os.makedirs(SCRATCH, exist_ok=True)
    if cmd == "table":
        ok = cmd_table()
    elif cmd == "lower":
        ok = cmd_lower(rest[0] if rest else os.path.join(PROBLEM, "result.json"))
    elif cmd == "sat":
        ok = cmd_sat(jobs)
    elif cmd == "unsat-single":
        ok = cmd_unsat_single(jobs, solver)
    elif cmd == "unsat-cubes":
        if not 0 <= lo <= hi <= 63:
            print("--cubes LO-HI needs 0 <= LO <= HI <= 63")
            return 2
        ok = cmd_unsat_cubes(rest[0], jobs, recorded=recorded, lo=lo, hi=hi)
    elif cmd == "unsat-subcubes":
        ok = cmd_unsat_subcubes(rest[0], int(rest[1]), jobs, recorded)
    elif cmd == "lrat-small":
        ok = cmd_lrat_small(jobs)
    elif cmd == "selftest":
        ok = cmd_selftest()
    elif cmd == "swap-unit":
        ok = cmd_swap_unit(jobs)
    elif cmd == "hashes":
        ok = cmd_hashes(rest[0] if rest else os.path.join(PROBLEM, "unsat.json"))
    else:
        print(__doc__)
        return 2
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
