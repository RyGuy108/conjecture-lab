"""Separate checker for problems/ordered_ramsey_k4_minus_edge (review by account D).

Own code: nothing is imported from problems/. Integers only. Run from the repo root:

    python3 docs/review-d/ordered_ramsey_k4_minus_edge_check.py lower  [result.json]
    python3 docs/review-d/ordered_ramsey_k4_minus_edge_check.py reflect
    python3 docs/review-d/ordered_ramsey_k4_minus_edge_check.py cnf    [unsat.json] [--cnf-dir DIR]
    python3 docs/review-d/ordered_ramsey_k4_minus_edge_check.py cubes  [unsat.json]
    python3 docs/review-d/ordered_ramsey_k4_minus_edge_check.py write  ORDERING N OUT.cnf [--no-swap]
    python3 docs/review-d/ordered_ramsey_k4_minus_edge_check.py decode ORDERING N CADICAL_OUTPUT
    python3 docs/review-d/ordered_ramsey_k4_minus_edge_check.py all    [--cnf-dir DIR]

Definition used everywhere (STATEMENT.md): D<ab> is the ordered graph on 1 < 2 < 3 < 4 with all
six pairs except {a, b}. In a red/blue colouring of the pairs of {1..N}, a copy of D<ab> in
colour c is a choice v1 < v2 < v3 < v4 such that the five pairs {v_p, v_q}, {p, q} != {a, b},
all have colour c. R_ord(D<ab>) <= N says every colouring of {1..N} has a copy in some colour.

Three separate constructions are compared for the upper-bound CNFs:

1. `definition_clauses`: the clause SET from the definition in this file's own variables.
   My variable for the pair {u, v}, 1 <= u < v <= N, is y(u, v) = (v-1)(v-2)/2 + u (colex
   rank, 1-based) and TRUE MEANS BLUE. For every increasing 4-tuple, found by filtering all of
   {1..N}^4 for strict increase, there is one clause "not all five pairs red" (all literals
   positive: some pair is blue) and one clause "not all five pairs blue" (all negative).
2. `format_dimacs`: the byte-exact DIMACS text written from the format description in the
   docstring of verify_unsat.py (lexicographic variables, true = red, clause order, the unit
   x(0, 1), then the cube units). Its SHA-256 is compared with the hash pinned in unsat.json.
3. With --cnf-dir DIR: the files <ordering>_N<n>_c<m>.cnf in DIR, written by the repository's
   own builder, are hashed, parsed, and compared with (1) as sets of clauses after the variable
   mapping below. The clauses beyond the definition are listed and must be exactly the
   colour-swap unit and the cube's unit clauses.

Variable mapping between (1) and the recorded format: the recorded variable for the 0-based
pair (i, j), i < j, is x(i, j) = i*N - i(i+1)/2 + (j - i), true = red. The pair is {i+1, j+1}
in 1-based labels, so the recorded literal +x(i, j) is my literal -y(i+1, j+1) and the
recorded literal -x(i, j) is my literal +y(i+1, j+1).
"""

from __future__ import annotations

import hashlib
import itertools
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROBLEM = ROOT / "problems" / "ordered_ramsey_k4_minus_edge"
ORDERINGS = ("D12", "D13", "D14", "D23", "D24", "D34")
# The values under review: ordering -> claimed R_ord.
CLAIMED = {"D12": 12, "D34": 12, "D23": 13, "D13": 14, "D24": 14, "D14": 15}


# ---------------------------------------------------------------- definition

def missing_pair(name: str) -> frozenset[int]:
    if name not in ORDERINGS:
        raise ValueError(f"unknown ordering {name!r}")
    return frozenset((int(name[1]), int(name[2])))


def present_pairs(name: str) -> list[frozenset[int]]:
    """The five position pairs of D<ab>: every 2-subset of {1,2,3,4} except {a, b}."""
    gap = missing_pair(name)
    out = [frozenset((p, q)) for p in (1, 2, 3, 4) for q in (1, 2, 3, 4) if p < q]
    out = [e for e in out if e != gap]
    assert len(out) == 5
    return out


def increasing_4tuples(n: int):
    """All v1 < v2 < v3 < v4 in {1..n}, by filtering the full product (not combinations)."""
    for v in itertools.product(range(1, n + 1), repeat=4):
        if v[0] < v[1] < v[2] < v[3]:
            yield v


def copy_pairs(name: str, v: tuple[int, int, int, int]) -> list[tuple[int, int]]:
    """The five vertex pairs (u < w) of the copy of D<name> on v1 < v2 < v3 < v4."""
    out = []
    for e in present_pairs(name):
        p, q = sorted(e)
        out.append((v[p - 1], v[q - 1]))
    return out


# ---------------------------------------------------------------- lower bounds

def find_copy(name: str, n: int, colour_of: dict[tuple[int, int], int], colour: int):
    """First 4-tuple carrying a copy of D<name> in `colour`, or None."""
    for v in increasing_4tuples(n):
        if all(colour_of[pr] == colour for pr in copy_pairs(name, v)):
            return v
    return None


def colouring_from_red(n: int, red_edges) -> dict[tuple[int, int], int]:
    """colour 1 = red, 0 = blue; every pair of {1..n} gets a colour."""
    col = {(u, w): 0 for u in range(1, n + 1) for w in range(u + 1, n + 1)}
    seen = set()
    for pair in red_edges:
        if (not isinstance(pair, list) or len(pair) != 2
                or any(type(t) is not int for t in pair)):
            raise ValueError(f"bad edge {pair!r}")
        u, w = pair
        if not 1 <= u < w <= n:
            raise ValueError(f"edge {pair!r} out of range for n = {n}")
        if (u, w) in seen:
            raise ValueError(f"edge {pair!r} listed twice")
        seen.add((u, w))
        col[(u, w)] = 1
    return col


def check_colouring(h_red: str, h_blue: str, n: int, red_edges) -> str | None:
    """None if the colouring has no red copy of h_red and no blue copy of h_blue."""
    col = colouring_from_red(n, red_edges)
    v = find_copy(h_red, n, col, 1)
    if v is not None:
        return f"red copy of {h_red} on {v}"
    v = find_copy(h_blue, n, col, 0)
    if v is not None:
        return f"blue copy of {h_blue} on {v}"
    return None


def cmd_lower(path: Path) -> int:
    data = json.loads(path.read_text(), parse_float=_no_float)
    entries = data["lower_bounds"]
    if not isinstance(entries, list) or not entries:
        print("FAIL: lower_bounds must be a non-empty list")
        return 1
    bad = 0
    diagonal_seen = {}
    for e in entries:
        h1, h2, n, red = e["red_avoids"], e["blue_avoids"], e["n"], e["red_edges"]
        if type(n) is not int or n < 4:
            print(f"FAIL: bad n {n!r}")
            bad += 1
            continue
        try:
            msg = check_colouring(h1, h2, n, red)
        except ValueError as err:
            msg = str(err)
        want_claim = f"R_ord({h1}, {h2}) >= {n + 1}"
        if msg is None and e.get("claim") != want_claim:
            msg = f"claim text {e.get('claim')!r} is not {want_claim!r}"
        tuples = sum(1 for _ in increasing_4tuples(n))
        if msg is None:
            note = ""
            if h1 == h2:
                diagonal_seen[h1] = n
                note = (" [n = claimed value - 1]" if CLAIMED[h1] - 1 == n
                        else f" [NOTE: claimed value - 1 is {CLAIMED[h1] - 1}]")
            print(f"OK   red avoids {h1}, blue avoids {h2}, n = {n}: {len(red)} red of "
                  f"{n * (n - 1) // 2} pairs, {tuples} 4-subsets checked in both colours{note}")
        else:
            print(f"FAIL red avoids {h1}, blue avoids {h2}, n = {n}: {msg}")
            bad += 1
    if path == PROBLEM / "result.json":
        for name in ORDERINGS:
            if diagonal_seen.get(name) != CLAIMED[name] - 1:
                print(f"FAIL: no accepted diagonal colouring of K_{CLAIMED[name] - 1} for {name}")
                bad += 1
    return 1 if bad else 0


# ---------------------------------------------------------------- reflection

def cmd_reflect() -> int:
    """i -> N+1-i maps copies of D<ab> onto copies of D<(5-b)(5-a)>, checked by enumeration."""
    bad = 0
    table = {}
    for name in ORDERINGS:
        a, b = int(name[1]), int(name[2])
        target = f"D{5 - b}{5 - a}"
        table[name] = target
        for n in (4, 5, 6, 7, 8):
            for other in ORDERINGS:
                img = set()
                for v in increasing_4tuples(n):
                    refl = [tuple(sorted((n + 1 - u, n + 1 - w))) for u, w in copy_pairs(name, v)]
                    img.add(frozenset(refl))
                direct = {frozenset(copy_pairs(other, v)) for v in increasing_4tuples(n)}
                same = img == direct
                if same != (other == target):
                    print(f"FAIL: reflection of {name} copies vs {other} copies at n = {n}: {same}")
                    bad += 1
    print("reflection i -> N+1-i, copy sets compared for N = 4..8:",
          ", ".join(f"{k} -> {v}" for k, v in table.items()))
    # And on the recorded witnesses: the reflected colouring avoids the reflected ordering.
    data = json.loads((PROBLEM / "result.json").read_text(), parse_float=_no_float)
    for e in data["lower_bounds"]:
        h1, h2, n = e["red_avoids"], e["blue_avoids"], e["n"]
        refl = sorted([n + 1 - w, n + 1 - u] for u, w in e["red_edges"])
        msg = check_colouring(table[h1], table[h2], n, refl)
        print(f"{'OK  ' if msg is None else 'FAIL'} reflected ({h1}, {h2}) colouring of K_{n} "
              f"avoids ({table[h1]}, {table[h2]})" + ("" if msg is None else f": {msg}"))
        bad += msg is not None
        if h1 == h2 and table[h1] != h1:
            # the unreflected colouring must NOT be assumed to avoid the mirror ordering
            direct = check_colouring(table[h1], table[h2], n, e["red_edges"])
            print(f"     (unreflected, the same colouring against {table[h1]}: "
                  f"{'also avoids it' if direct is None else direct})")
    return 1 if bad else 0


# ---------------------------------------------------------------- CNFs

def y(u: int, w: int) -> int:
    """My variable for the pair {u, w}, 1 <= u < w: colex rank; TRUE = BLUE."""
    assert 1 <= u < w
    return (w - 1) * (w - 2) // 2 + u


def definition_clauses(name: str, n: int) -> set[frozenset[int]]:
    """'No monochromatic ordered copy of D<name> in a colouring of {1..n}' as a clause set."""
    out = set()
    for v in increasing_4tuples(n):
        prs = copy_pairs(name, v)
        out.add(frozenset(y(u, w) for u, w in prs))    # not all red: some pair blue
        out.add(frozenset(-y(u, w) for u, w in prs))   # not all blue: some pair red
    return out


def x_recorded(i: int, j: int, n: int) -> int:
    """Recorded variable of the 0-based pair (i, j): 1 + lexicographic rank; true = red."""
    assert 0 <= i < j < n
    rank = 0
    for a in range(n):
        for b in range(a + 1, n):
            if (a, b) == (i, j):
                return rank + 1
            rank += 1
    raise AssertionError


def recorded_to_mine(lit: int, n: int, table: dict[int, tuple[int, int]]) -> int:
    i, j = table[abs(lit)]
    mine = y(i + 1, j + 1)
    return -mine if lit > 0 else mine


def format_dimacs(name: str, n: int, split_1based: list[list[int]], m: int,
                  swap_unit: bool = True) -> bytes:
    """DIMACS text written from the format description in verify_unsat.py's docstring."""
    gap = tuple(sorted(missing_pair(name)))
    pos_pairs = [(p, q) for p in range(4) for q in range(p + 1, 4) if (p + 1, q + 1) != gap]
    var = {}
    for a in range(n):
        for b in range(a + 1, n):
            var[(a, b)] = len(var) + 1
    rows = []
    for t in itertools.combinations(range(n), 4):
        lits = [var[(t[p], t[q])] for p, q in pos_pairs]
        rows.append(" ".join(str(-l) for l in lits) + " 0\n")
        rows.append(" ".join(str(l) for l in lits) + " 0\n")
    if swap_unit:
        rows.append(f"{var[(0, 1)]} 0\n")
    for t, (i, j) in enumerate(split_1based):
        v = var[(i - 1, j - 1)]
        rows.append(f"{v if (m >> t) & 1 else -v} 0\n")
    return (f"p cnf {len(var)} {len(rows)}\n" + "".join(rows)).encode("ascii")


def parse_dimacs(data: bytes) -> tuple[int, int, list[list[int]]]:
    lines = data.decode("ascii").split("\n")
    head = lines[0].split()
    if head[:2] != ["p", "cnf"] or len(head) != 4:
        raise ValueError("bad DIMACS header")
    nv, nc = int(head[2]), int(head[3])
    cls = []
    for ln in lines[1:]:
        if not ln:
            continue
        toks = ln.split()
        if toks[0] in ("c", "p") or toks[-1] != "0":
            raise ValueError(f"unexpected line {ln!r}")
        c = [int(t) for t in toks[:-1]]
        if not c or any(l == 0 or abs(l) > nv for l in c):
            raise ValueError(f"bad clause {ln!r}")
        cls.append(c)
    if len(cls) != nc:
        raise ValueError(f"header says {nc} clauses, file has {len(cls)}")
    return nv, nc, cls


def check_split(e: dict) -> tuple[str | None, list[tuple[int, int]]]:
    """Cube coverage: 2^k cubes numbered 0..2^k-1, k distinct split edges."""
    n, split, cubes = e["n"], e["split_edges"], e["cubes"]
    edges = []
    for s in split:
        if (not isinstance(s, list) or len(s) != 2 or any(type(t) is not int for t in s)
                or not 1 <= s[0] < s[1] <= n):
            return f"bad split edge {s!r}", []
        edges.append((s[0], s[1]))
    if len(set(edges)) != len(edges):
        return "repeated split edge", []
    k = len(edges)
    if [c["cube"] for c in cubes] != list(range(2 ** k)):
        return f"cubes are not numbered 0..{2 ** k - 1} in order", []
    return None, edges


def cmd_cnf(path: Path, cnf_dir: Path | None) -> int:
    data = json.loads(path.read_text(), parse_float=_no_float)
    bad = 0
    total = 0
    for e in data["unsat"]:
        name, n = e["ordering"], e["n"]
        msg, edges = check_split(e)
        if msg:
            print(f"FAIL {name} N={n}: {msg}")
            bad += 1
            continue
        table = {}
        for a in range(n):
            for b in range(a + 1, n):
                table[len(table) + 1] = (a, b)
        assert all(x_recorded(a, b, n) == k for k, (a, b) in table.items())
        dfn = definition_clauses(name, n)
        ntup = sum(1 for _ in increasing_4tuples(n))
        assert len(dfn) == 2 * ntup, "definition clauses are not pairwise distinct"
        swap_mine = frozenset([recorded_to_mine(x_recorded(0, 1, n), n, table)])  # {1,2} red
        assert swap_mine == frozenset([-y(1, 2)])
        n_hash = n_file = n_set = 0
        for c in e["cubes"]:
            m = c["cube"]
            total += 1
            text = format_dimacs(name, n, e["split_edges"], m)
            if hashlib.sha256(text).hexdigest() != c["cnf_sha256"]:
                print(f"FAIL {name} N={n} cube {m}: my format rebuild has a different SHA-256")
                bad += 1
                continue
            n_hash += 1
            cube_mine = [frozenset([(-y(u, w)) if (m >> t) & 1 else y(u, w)])
                         for t, (u, w) in enumerate(edges)]
            # (a) my own byte-exact text, parsed back, against the definition
            for label, blob in (("format rebuild", text),) + (
                    (("repository file", (cnf_dir / f"{name}_N{n}_c{m}.cnf").read_bytes()),)
                    if cnf_dir else ()):
                if label == "repository file":
                    if hashlib.sha256(blob).hexdigest() != c["cnf_sha256"]:
                        print(f"FAIL {name} N={n} cube {m}: repository file hash differs")
                        bad += 1
                        continue
                    n_file += 1
                nv, nc, cls = parse_dimacs(blob)
                mapped = [frozenset(recorded_to_mine(l, n, table) for l in cl) for cl in cls]
                if nv != n * (n - 1) // 2 or any(len(cl) != len(set(map(abs, cl))) for cl in cls):
                    print(f"FAIL {name} N={n} cube {m} ({label}): header or repeated variable")
                    bad += 1
                    continue
                extra = [cl for cl in mapped if cl not in dfn]
                core = [cl for cl in mapped if cl in dfn]
                ok = (set(core) == dfn and len(core) == len(dfn)
                      and extra == [swap_mine] + cube_mine)
                if not ok:
                    print(f"FAIL {name} N={n} cube {m} ({label}): clause set is not "
                          "definition + swap unit + cube units")
                    bad += 1
                elif label == "format rebuild":
                    n_set += 1
        k = len(edges)
        print(f"{'OK  ' if n_hash == n_set == 2 ** k else 'FAIL'} {name} N={n}: {2 ** k} CNF(s), "
              f"{n * (n - 1) // 2} variables, {len(dfn)} definition clauses "
              f"(2 x {ntup} 4-subsets) + 1 swap unit [pair {{1,2}} red] + {k} cube unit(s); "
              f"my byte rebuild = pinned SHA-256: {n_hash}/{2 ** k}; clause set = definition "
              f"+ listed units: {n_set}/{2 ** k}"
              + (f"; repository files hashed and set-compared: {n_file}/{2 ** k}"
                 if cnf_dir else ""))
        if cnf_dir and n_file != 2 ** k:
            bad += 1
    print(f"total CNFs: {total}")
    return 1 if bad else 0


def cmd_cubes(path: Path) -> int:
    data = json.loads(path.read_text(), parse_float=_no_float)
    bad = 0
    for e in data["unsat"]:
        name, n = e["ordering"], e["n"]
        msg, edges = check_split(e)
        if msg:
            print(f"FAIL {name} N={n}: {msg}")
            bad += 1
            continue
        k = len(edges)
        if not k:
            print(f"OK   {name} N={n}: no split (1 CNF)")
            continue
        # The sign pattern of cube m, read off the units my format rebuild appends.
        patterns = []
        for c in e["cubes"]:
            m = c["cube"]
            _, _, cls = parse_dimacs(format_dimacs(name, n, e["split_edges"], m))
            units = cls[-k:]
            assert all(len(u) == 1 for u in units)
            assert [abs(u[0]) for u in units] == [x_recorded(u - 1, w - 1, n) for u, w in edges]
            patterns.append(tuple(1 if u[0] > 0 else 0 for u in units))
        distinct_vars = len({x_recorded(u - 1, w - 1, n) for u, w in edges}) == k
        all_patterns = set(itertools.product((0, 1), repeat=k))
        cover = set(patterns) == all_patterns and len(patterns) == len(all_patterns)
        # every colouring of the split edges satisfies exactly one cube
        exactly_one = all(sum(1 for p in patterns if p == a) == 1 for a in all_patterns)
        swap_var = x_recorded(0, 1, n)
        split_vars = [x_recorded(u - 1, w - 1, n) for u, w in edges]
        print(f"{'OK  ' if distinct_vars and cover and exactly_one else 'FAIL'} {name} N={n}: "
              f"split edges (1-based) {edges}, recorded variables {split_vars}; "
              f"{len(patterns)} cubes, {len(set(patterns))} distinct sign patterns of {k} "
              f"distinct variables; every assignment of them satisfies exactly one cube: "
              f"{exactly_one}")
        bad += not (distinct_vars and cover and exactly_one)
        if swap_var in split_vars:
            t = split_vars.index(swap_var)
            dead = [c["cube"] for c, p in zip(e["cubes"], patterns) if p[t] == 0]
            print(f"     the swap-fixed pair {{1,2}} (variable {swap_var}) IS split edge "
                  f"number {t}: the {len(dead)} cubes with that bit 0 contain both unit "
                  f"clauses {swap_var} and -{swap_var} (refuted by one resolution step); "
                  f"cubes: {dead}")
            print(f"     so the case split that carries the weight is over the other "
                  f"{k - 1} edges: {2 ** (k - 1)} cubes, all with pair {{1,2}} red")
        else:
            print(f"     the swap-fixed pair {{1,2}} (variable {swap_var}) is not a split edge")
    return 1 if bad else 0


def cmd_write(name: str, n: int, out: Path, swap: bool) -> int:
    out.write_bytes(format_dimacs(name, n, [], 0, swap_unit=swap))
    print(f"wrote {out} ({name}, N = {n}, swap unit: {swap})")
    return 0


def cmd_decode(name: str, n: int, solver_output: Path) -> int:
    """Read CaDiCaL's 'v' lines, turn the model into a colouring, and check it here."""
    lits = []
    status = None
    for ln in solver_output.read_text().split("\n"):
        if ln.startswith("s "):
            status = ln[2:].strip()
        elif ln.startswith("v "):
            lits.extend(int(t) for t in ln[2:].split())
    if status != "SATISFIABLE":
        print(f"FAIL: solver status is {status!r}")
        return 1
    true = {l for l in lits if l > 0}
    red = [[a + 1, b + 1] for a in range(n) for b in range(a + 1, n)
           if x_recorded(a, b, n) in true]
    msg = check_colouring(name, name, n, red)
    print(f"{'OK  ' if msg is None else 'FAIL'} {name}: model decoded to a colouring of K_{n} "
          f"with {len(red)} red pairs; " + ("no monochromatic copy" if msg is None else msg))
    return 0 if msg is None else 1


def _no_float(text: str):
    raise ValueError(f"non-integer number {text!r}")


def main(argv: list[str]) -> int:
    cnf_dir = None
    if "--cnf-dir" in argv:
        k = argv.index("--cnf-dir")
        cnf_dir = Path(argv[k + 1])
        argv = argv[:k] + argv[k + 2:]
    swap = "--no-swap" not in argv
    argv = [a for a in argv if a != "--no-swap"]
    cmd = argv[0] if argv else ""
    if cmd == "lower":
        return cmd_lower(Path(argv[1]) if len(argv) > 1 else PROBLEM / "result.json")
    if cmd == "reflect":
        return cmd_reflect()
    if cmd == "cnf":
        return cmd_cnf(Path(argv[1]) if len(argv) > 1 else PROBLEM / "unsat.json", cnf_dir)
    if cmd == "cubes":
        return cmd_cubes(Path(argv[1]) if len(argv) > 1 else PROBLEM / "unsat.json")
    if cmd == "write":
        return cmd_write(argv[1], int(argv[2]), Path(argv[3]), swap)
    if cmd == "decode":
        return cmd_decode(argv[1], int(argv[2]), Path(argv[3]))
    if cmd == "all":
        rc = [cmd_lower(PROBLEM / "result.json"), cmd_reflect(),
              cmd_cnf(PROBLEM / "unsat.json", cnf_dir), cmd_cubes(PROBLEM / "unsat.json")]
        print("ALL OK" if not any(rc) else f"FAILED: {rc}")
        return 1 if any(rc) else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
