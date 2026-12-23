"""Separate checker for problems/ordered_ramsey_k4_minus_edge (review by account D).

Own code: nothing is imported from problems/. Integers only. Run from the repo root:

    python3 docs/review-d/ordered_ramsey_k4_minus_edge_check.py lower  [result.json]
    python3 docs/review-d/ordered_ramsey_k4_minus_edge_check.py reflect
    python3 docs/review-d/ordered_ramsey_k4_minus_edge_check.py symmetry
    python3 docs/review-d/ordered_ramsey_k4_minus_edge_check.py cover
    python3 docs/review-d/ordered_ramsey_k4_minus_edge_check.py cnf    [unsat.json] [--cnf-dir DIR]
    python3 docs/review-d/ordered_ramsey_k4_minus_edge_check.py cubes  [unsat.json]
    python3 docs/review-d/ordered_ramsey_k4_minus_edge_check.py write  RED BLUE N OUT.cnf [--no-swap]
    python3 docs/review-d/ordered_ramsey_k4_minus_edge_check.py decode RED BLUE N CADICAL_OUTPUT
    python3 docs/review-d/ordered_ramsey_k4_minus_edge_check.py all    [--cnf-dir DIR]

`--dir DIR` (any command) reads result.json and unsat.json from DIR instead of
problems/ordered_ramsey_k4_minus_edge, e.g. an export of another commit.

Definition used everywhere (STATEMENT.md): D<ab> is the ordered graph on 1 < 2 < 3 < 4 with all
six pairs except {a, b}. In a red/blue colouring of the pairs of {1..N}, a copy of D<ab> in
colour c is a choice v1 < v2 < v3 < v4 such that the five pairs {v_p, v_q}, {p, q} != {a, b},
all have colour c. R_ord(H1, H2) <= N says every colouring of {1..N} has a red copy of H1 or a
blue copy of H2; R_ord(H) = R_ord(H, H).

Three separate constructions are compared for the upper-bound CNFs:

1. `definition_clauses`: the clause SET from the definition in this file's own variables.
   My variable for the pair {u, v}, 1 <= u < v <= N, is y(u, v) = (v-1)(v-2)/2 + u (colex
   rank, 1-based) and TRUE MEANS BLUE. For every increasing 4-tuple, found by filtering all of
   {1..N}^4 for strict increase, there is one clause "the five pairs of the red-avoided
   pattern are not all red" (all literals positive: some pair is blue) and one clause "the
   five pairs of the blue-avoided pattern are not all blue" (all negative).
2. `format_dimacs`: the byte-exact DIMACS text written from the format description in the
   docstring of verify_unsat.py (lexicographic variables, true = red, clause order, the unit
   x(0, 1) for a diagonal entry only, then the cube units). Its SHA-256 is compared with the
   hash pinned in unsat.json.
3. With --cnf-dir DIR: the files <label>_N<n>_c<m>.cnf in DIR (label = D<ab>, or
   D<ab>_D<cd> for an off-diagonal entry), written by the repository's own builder, are
   hashed, parsed, and compared with (1) as sets of clauses after the variable mapping below.
   The clauses beyond the definition are listed and must be exactly: the colour-swap unit
   (diagonal entries only), then the cube's unit clauses.

Variable mapping between (1) and the recorded format: the recorded variable for the 0-based
pair (i, j), i < j, is x(i, j) = i*N - i(i+1)/2 + (j - i), true = red. The pair is {i+1, j+1}
in 1-based labels, so the recorded literal +x(i, j) is my literal -y(i+1, j+1) and the
recorded literal -x(i, j) is my literal +y(i+1, j+1).

Symmetries (`symmetry`, exhaustive over all colourings of K_5 and K_6): reflection
i -> N+1-i sends colourings avoiding (red H1, blue H2) onto those avoiding (red rho(H1), blue
rho(H2)), rho(D<ab>) = D<(5-b)(5-a)>; exchanging the colours sends them onto those avoiding
(red H2, blue H1). `cover` then derives each of the 36 ordered cells from a recorded
refutation by these two maps and matches it against the recorded colourings.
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

# Table 1 of Overman, Alm, Coffey, Langhoff, Australas. J. Combin. 88(3) (2024), p. 280,
# "Table of r<(K4 - e, K4 - e), with missing edge indicated", typed in by the reviewer's helper
# from the PDF page on 2026-12-22 (upper triangular, rows and columns 1-2 .. 3-4).
OVERMAN_TABLE_1 = {
    ("D12", "D12"): 12, ("D12", "D13"): 14, ("D12", "D14"): 14, ("D12", "D23"): 13,
    ("D12", "D24"): 14, ("D12", "D34"): 13,
    ("D13", "D13"): 14, ("D13", "D14"): 15, ("D13", "D23"): 14, ("D13", "D24"): 15,
    ("D13", "D34"): 14,
    ("D14", "D14"): 15, ("D14", "D23"): 14, ("D14", "D24"): 15, ("D14", "D34"): 14,
    ("D23", "D23"): 13, ("D23", "D24"): 14, ("D23", "D34"): 13,
    ("D24", "D24"): 14, ("D24", "D34"): 14,
    ("D34", "D34"): 12,
}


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


def reflected(name: str) -> str:
    """The ordering obtained from D<ab> by reversing the vertex order: D<(5-b)(5-a)>."""
    a, b = int(name[1]), int(name[2])
    return f"D{5 - b}{5 - a}"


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
            print(f"OK   red avoids {h1}, blue avoids {h2}, n = {n}: {len(red)} red of "
                  f"{n * (n - 1) // 2} pairs, {tuples} 4-subsets checked in both colours")
        else:
            print(f"FAIL red avoids {h1}, blue avoids {h2}, n = {n}: {msg}")
            bad += 1
    print(f"lower bounds: {len(entries) - bad} of {len(entries)} colourings accepted")
    return 1 if bad else 0


# ---------------------------------------------------------------- symmetries

def cmd_reflect(result_path: Path) -> int:
    """i -> N+1-i maps copies of D<ab> onto copies of D<(5-b)(5-a)>, checked by enumeration."""
    bad = 0
    table = {}
    for name in ORDERINGS:
        target = reflected(name)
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
    # And on the recorded witnesses: the reflected colouring avoids the reflected orderings.
    data = json.loads(result_path.read_text(), parse_float=_no_float)
    good = 0
    for e in data["lower_bounds"]:
        h1, h2, n = e["red_avoids"], e["blue_avoids"], e["n"]
        refl = sorted([n + 1 - w, n + 1 - u] for u, w in e["red_edges"])
        msg = check_colouring(table[h1], table[h2], n, refl)
        # colours exchanged: avoids (red h2, blue h1)
        allp = [[u, w] for u in range(1, n + 1) for w in range(u + 1, n + 1)]
        swapped = [p for p in allp if p not in e["red_edges"]]
        msg2 = check_colouring(h2, h1, n, swapped)
        if msg is None and msg2 is None:
            good += 1
        else:
            print(f"FAIL ({h1}, {h2}) colouring of K_{n}: reflected {msg}; colours swapped {msg2}")
            bad += 1
    print(f"recorded colourings: {good} of {len(data['lower_bounds'])} avoid (rho(H1), rho(H2)) "
          "after reflection and (H2, H1) after exchanging the colours")
    return 1 if bad else 0


def cmd_symmetry() -> int:
    """Exhaustive over every colouring of K_5 and K_6 (bit masks over the pairs)."""
    bad = 0
    for n in (5, 6):
        pairs = [(u, w) for u in range(1, n + 1) for w in range(u + 1, n + 1)]
        bit = {p: 1 << k for k, p in enumerate(pairs)}
        full = (1 << len(pairs)) - 1
        masks = {name: [sum(bit[p] for p in copy_pairs(name, v)) for v in increasing_4tuples(n)]
                 for name in ORDERINGS}
        # colouring c: bit set = red
        no_red = {name: frozenset(c for c in range(full + 1)
                                  if all(c & m != m for m in masks[name])) for name in ORDERINGS}
        no_blue = {name: frozenset(c for c in range(full + 1)
                                   if all(c & m for m in masks[name])) for name in ORDERINGS}
        refl_bit = {bit[(u, w)]: bit[(n + 1 - w, n + 1 - u)] for u, w in pairs}

        def reflect(c: int) -> int:
            out = 0
            for b, rb in refl_bit.items():
                if c & b:
                    out |= rb
            return out

        refl = [reflect(c) for c in range(full + 1)]
        for name in ORDERINGS:
            t = reflected(name)
            if frozenset(refl[c] for c in no_red[name]) != no_red[t]:
                print(f"FAIL n={n}: reflection does not map 'no red {name}' onto 'no red {t}'")
                bad += 1
            if frozenset(refl[c] for c in no_blue[name]) != no_blue[t]:
                print(f"FAIL n={n}: reflection does not map 'no blue {name}' onto 'no blue {t}'")
                bad += 1
            if frozenset(full ^ c for c in no_red[name]) != no_blue[name]:
                print(f"FAIL n={n}: colour exchange does not map 'no red {name}' onto "
                      f"'no blue {name}'")
                bad += 1
            # and reflection maps onto no other ordering's set
            for other in ORDERINGS:
                if other != t and frozenset(refl[c] for c in no_red[name]) == no_red[other]:
                    print(f"FAIL n={n}: reflected 'no red {name}' also equals 'no red {other}'")
                    bad += 1
        pairs_checked = 0
        for h1 in ORDERINGS:
            for h2 in ORDERINGS:
                a = no_red[h1] & no_blue[h2]
                if frozenset(refl[c] for c in a) != no_red[reflected(h1)] & no_blue[reflected(h2)]:
                    bad += 1
                    print(f"FAIL n={n}: ({h1}, {h2}) under reflection")
                if frozenset(full ^ c for c in a) != no_red[h2] & no_blue[h1]:
                    bad += 1
                    print(f"FAIL n={n}: ({h1}, {h2}) under colour exchange")
                pairs_checked += 1
        print(f"N = {n}: all {full + 1} colourings; for each of the {pairs_checked} ordered pairs "
              f"(H1, H2) the set avoiding (red H1, blue H2) is mapped by reflection onto the set "
              f"avoiding (rho H1, rho H2) and by colour exchange onto the set avoiding (H2, H1): "
              f"{'yes' if not bad else 'NO'}")
    return 1 if bad else 0


def entry_pair(e: dict) -> tuple[str, str]:
    if "ordering" in e:
        return e["ordering"], e["ordering"]
    return e["red_avoids"], e["blue_avoids"]


def cmd_cover(result_path: Path, unsat_path: Path) -> int:
    """Every ordered cell (H1, H2): value from a recorded refutation via reflection / colour
    exchange, a recorded colouring one vertex below it, and the table of Overman et al."""
    unsat = json.loads(unsat_path.read_text(), parse_float=_no_float)["unsat"]
    lower = json.loads(result_path.read_text(), parse_float=_no_float)["lower_bounds"]
    upper = {}
    for e in unsat:
        upper[entry_pair(e)] = e["n"]
    low = {}
    for e in lower:
        key = (e["red_avoids"], e["blue_avoids"])
        low[key] = max(low.get(key, 0), e["n"])
    bad = 0
    cells = 0
    print("cell (red H1, blue H2) | upper bound N and how it follows | colouring of K_(N-1) "
          "recorded for | Overman Table 1")
    for i, h1 in enumerate(ORDERINGS):
        for h2 in ORDERINGS[i:]:
            cells += 1
            routes = [("recorded as is", (h1, h2)),
                      ("colour exchange", (h2, h1)),
                      ("reflection", (reflected(h1), reflected(h2))),
                      ("reflection + colour exchange", (reflected(h2), reflected(h1)))]
            found = [(how, src) for how, src in routes if src in upper]
            if not found:
                print(f"FAIL ({h1}, {h2}): no recorded refutation gives an upper bound")
                bad += 1
                continue
            vals = {upper[src] for _, src in found}
            how, src = found[0]
            n = upper[src]
            lows = [(w, k) for w, k in (("as is", (h1, h2)), ("colours exchanged", (h2, h1)))
                    if low.get(k) == n - 1]
            tab = OVERMAN_TABLE_1[(h1, h2)]
            ok = len(vals) == 1 and bool(lows) and tab == n
            bad += not ok
            print(f"{'OK  ' if ok else 'FAIL'} ({h1}, {h2}) = {n} | <= {n}: {how} from the "
                  f"recorded ({src[0]}, {src[1]}) at N = {n} | "
                  + (", ".join(f"({k[0]}, {k[1]}) {w}" for w, k in lows) if lows else "NONE")
                  + f" | {tab}{'' if tab == n else '  <-- differs'}")
    print(f"cells: {cells} unordered pairs (6 diagonal, 15 off-diagonal); recorded refutation "
          f"entries: {len(unsat)}; recorded colourings: {len(lower)}; "
          f"table reflection-symmetric: "
          f"{all(OVERMAN_TABLE_1[tuple(sorted((reflected(a), reflected(b))))] == v for (a, b), v in OVERMAN_TABLE_1.items())}")
    return 1 if bad else 0


# ---------------------------------------------------------------- CNFs

def y(u: int, w: int) -> int:
    """My variable for the pair {u, w}, 1 <= u < w: colex rank; TRUE = BLUE."""
    assert 1 <= u < w
    return (w - 1) * (w - 2) // 2 + u


def definition_clauses(red_name: str, blue_name: str, n: int) -> set[frozenset[int]]:
    """'No red ordered copy of D<red_name> and no blue ordered copy of D<blue_name> in a
    colouring of {1..n}' as a clause set in my variables."""
    out = set()
    for v in increasing_4tuples(n):
        out.add(frozenset(y(u, w) for u, w in copy_pairs(red_name, v)))     # some pair blue
        out.add(frozenset(-y(u, w) for u, w in copy_pairs(blue_name, v)))   # some pair red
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


def recorded_to_mine(lit: int, table: dict[int, tuple[int, int]]) -> int:
    i, j = table[abs(lit)]
    mine = y(i + 1, j + 1)
    return -mine if lit > 0 else mine


def format_dimacs(red_name: str, blue_name: str, n: int, split_1based: list[list[int]], m: int,
                  swap_unit: bool | None = None) -> bytes:
    """DIMACS text written from the format description in verify_unsat.py's docstring.
    swap_unit None means: present exactly when the two orderings are the same."""
    if swap_unit is None:
        swap_unit = red_name == blue_name

    def positions(name: str) -> list[tuple[int, int]]:
        gap = tuple(sorted(missing_pair(name)))
        return [(p, q) for p in range(4) for q in range(p + 1, 4) if (p + 1, q + 1) != gap]

    red_pos, blue_pos = positions(red_name), positions(blue_name)
    var = {}
    for a in range(n):
        for b in range(a + 1, n):
            var[(a, b)] = len(var) + 1
    rows = []
    for t in itertools.combinations(range(n), 4):
        rows.append(" ".join(str(-var[(t[p], t[q])]) for p, q in red_pos) + " 0\n")
        rows.append(" ".join(str(var[(t[p], t[q])]) for p, q in blue_pos) + " 0\n")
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
        if not c or any(lit == 0 or abs(lit) > nv for lit in c):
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


def label_of(e: dict) -> str:
    h1, h2 = entry_pair(e)
    return h1 if "ordering" in e else f"{h1}_{h2}"


def cmd_cnf(path: Path, cnf_dir: Path | None) -> int:
    data = json.loads(path.read_text(), parse_float=_no_float)
    bad = 0
    total = 0
    tot_hash = tot_set = tot_file = 0
    for e in data["unsat"]:
        h1, h2 = entry_pair(e)
        n = e["n"]
        diagonal = h1 == h2
        if ("ordering" in e) != diagonal:
            print(f"FAIL ({h1}, {h2}) N={n}: entry style does not match the pair")
            bad += 1
            continue
        if e.get("claim") != f"R_ord({h1}, {h2}) <= {n}":
            print(f"FAIL ({h1}, {h2}) N={n}: claim text {e.get('claim')!r}")
            bad += 1
            continue
        msg, edges = check_split(e)
        if msg:
            print(f"FAIL ({h1}, {h2}) N={n}: {msg}")
            bad += 1
            continue
        table = {}
        for a in range(n):
            for b in range(a + 1, n):
                table[len(table) + 1] = (a, b)
        assert all(x_recorded(a, b, n) == k for k, (a, b) in table.items())
        dfn = definition_clauses(h1, h2, n)
        ntup = sum(1 for _ in increasing_4tuples(n))
        assert len(dfn) == 2 * ntup, "definition clauses are not pairwise distinct"
        assert all(len(cl) == 5 for cl in dfn)
        swap_mine = frozenset([recorded_to_mine(x_recorded(0, 1, n), table)])  # {1,2} red
        assert swap_mine == frozenset([-y(1, 2)])
        want_swap = [swap_mine] if diagonal else []
        n_hash = n_file = n_set = 0
        unit_counts = set()
        for c in e["cubes"]:
            m = c["cube"]
            total += 1
            text = format_dimacs(h1, h2, n, e["split_edges"], m)
            if hashlib.sha256(text).hexdigest() != c["cnf_sha256"]:
                print(f"FAIL ({h1}, {h2}) N={n} cube {m}: my format rebuild has a different "
                      "SHA-256")
                bad += 1
                continue
            n_hash += 1
            cube_mine = [frozenset([(-y(u, w)) if (m >> t) & 1 else y(u, w)])
                         for t, (u, w) in enumerate(edges)]
            blobs = [("format rebuild", text)]
            if cnf_dir:
                blobs.append(("repository file",
                              (cnf_dir / f"{label_of(e)}_N{n}_c{m}.cnf").read_bytes()))
            for label, blob in blobs:
                if label == "repository file":
                    if hashlib.sha256(blob).hexdigest() != c["cnf_sha256"] or blob != text:
                        print(f"FAIL ({h1}, {h2}) N={n} cube {m}: repository file differs")
                        bad += 1
                        continue
                    n_file += 1
                nv, nc, cls = parse_dimacs(blob)
                mapped = [frozenset(recorded_to_mine(lit, table) for lit in cl) for cl in cls]
                if nv != n * (n - 1) // 2 or any(len(cl) != len(set(map(abs, cl))) for cl in cls):
                    print(f"FAIL ({h1}, {h2}) N={n} cube {m} ({label}): header or repeated "
                          "variable")
                    bad += 1
                    continue
                extra = [cl for cl in mapped if cl not in dfn]
                core = [cl for cl in mapped if cl in dfn]
                units = [cl for cl in mapped if len(cl) == 1]
                ok = (set(core) == dfn and len(core) == len(dfn)
                      and extra == want_swap + cube_mine and units == extra)
                unit_counts.add(len(units))
                if not ok:
                    print(f"FAIL ({h1}, {h2}) N={n} cube {m} ({label}): clause set is not "
                          "definition + expected units")
                    bad += 1
                elif label == "format rebuild":
                    n_set += 1
        k = len(edges)
        tot_hash += n_hash
        tot_set += n_set
        tot_file += n_file
        good = n_hash == n_set == 2 ** k and (not cnf_dir or n_file == 2 ** k)
        print(f"{'OK  ' if good else 'FAIL'} ({h1}, {h2}) N={n}: {2 ** k} CNF(s), "
              f"{n * (n - 1) // 2} variables, {len(dfn)} definition clauses "
              f"(2 x {ntup} 4-subsets) + {'1 swap unit [pair {1,2} red]' if diagonal else 'NO symmetry unit'}"
              f" + {k} cube unit(s); unit clauses per CNF: {sorted(unit_counts)}; "
              f"byte rebuild = pinned SHA-256: {n_hash}/{2 ** k}; clause set = definition "
              f"+ listed units: {n_set}/{2 ** k}"
              + (f"; repository files identical and set-compared: {n_file}/{2 ** k}"
                 if cnf_dir else ""))
        if not good:
            bad += 1
    print(f"total CNFs: {total}; byte rebuild = pinned hash: {tot_hash}; clause-set equal: "
          f"{tot_set}" + (f"; repository files: {tot_file}" if cnf_dir else ""))
    return 1 if bad else 0


def cmd_cubes(path: Path) -> int:
    data = json.loads(path.read_text(), parse_float=_no_float)
    bad = 0
    for e in data["unsat"]:
        h1, h2 = entry_pair(e)
        n = e["n"]
        msg, edges = check_split(e)
        if msg:
            print(f"FAIL ({h1}, {h2}) N={n}: {msg}")
            bad += 1
            continue
        k = len(edges)
        if not k:
            print(f"OK   ({h1}, {h2}) N={n}: no split (1 CNF)")
            continue
        # The sign pattern of cube m, read off the units my format rebuild appends.
        patterns = []
        for c in e["cubes"]:
            m = c["cube"]
            _, _, cls = parse_dimacs(format_dimacs(h1, h2, n, e["split_edges"], m))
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
        print(f"{'OK  ' if distinct_vars and cover and exactly_one else 'FAIL'} ({h1}, {h2}) "
              f"N={n}: split edges (1-based) {edges}, recorded variables {split_vars}; "
              f"{len(patterns)} cubes, {len(set(patterns))} distinct sign patterns of {k} "
              f"distinct variables; every assignment of them satisfies exactly one cube: "
              f"{exactly_one}")
        bad += not (distinct_vars and cover and exactly_one)
        if h1 != h2:
            print("     off-diagonal: the CNF has no symmetry unit, so no split edge can "
                  "coincide with one; all 64 cubes are genuine cases")
        elif swap_var in split_vars:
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


def cmd_write(h1: str, h2: str, n: int, out: Path, no_swap: bool) -> int:
    out.write_bytes(format_dimacs(h1, h2, n, [], 0, swap_unit=False if no_swap else None))
    print(f"wrote {out} (red avoids {h1}, blue avoids {h2}, N = {n}, "
          f"swap unit: {h1 == h2 and not no_swap})")
    return 0


def cmd_decode(h1: str, h2: str, n: int, solver_output: Path) -> int:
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
    true = {lit for lit in lits if lit > 0}
    red = [[a + 1, b + 1] for a in range(n) for b in range(a + 1, n)
           if x_recorded(a, b, n) in true]
    msg = check_colouring(h1, h2, n, red)
    print(f"{'OK  ' if msg is None else 'FAIL'} ({h1}, {h2}): model decoded to a colouring of "
          f"K_{n} with {len(red)} red pairs; "
          + ("no red copy of the first, no blue copy of the second" if msg is None else msg))
    return 0 if msg is None else 1


def _no_float(text: str):
    raise ValueError(f"non-integer number {text!r}")


def main(argv: list[str]) -> int:
    cnf_dir = None
    folder = PROBLEM
    if "--cnf-dir" in argv:
        k = argv.index("--cnf-dir")
        cnf_dir = Path(argv[k + 1])
        argv = argv[:k] + argv[k + 2:]
    if "--dir" in argv:
        k = argv.index("--dir")
        folder = Path(argv[k + 1])
        argv = argv[:k] + argv[k + 2:]
    no_swap = "--no-swap" in argv
    argv = [a for a in argv if a != "--no-swap"]
    cmd = argv[0] if argv else ""
    result, unsat = folder / "result.json", folder / "unsat.json"
    if cmd == "lower":
        return cmd_lower(Path(argv[1]) if len(argv) > 1 else result)
    if cmd == "reflect":
        return cmd_reflect(result)
    if cmd == "symmetry":
        return cmd_symmetry()
    if cmd == "cover":
        return cmd_cover(result, unsat)
    if cmd == "cnf":
        return cmd_cnf(Path(argv[1]) if len(argv) > 1 else unsat, cnf_dir)
    if cmd == "cubes":
        return cmd_cubes(Path(argv[1]) if len(argv) > 1 else unsat)
    if cmd == "write":
        return cmd_write(argv[1], argv[2], int(argv[3]), Path(argv[4]), no_swap)
    if cmd == "decode":
        return cmd_decode(argv[1], argv[2], int(argv[3]), Path(argv[4]))
    if cmd == "all":
        rc = [cmd_lower(result), cmd_reflect(result), cmd_symmetry(), cmd_cover(result, unsat),
              cmd_cnf(unsat, cnf_dir), cmd_cubes(unsat)]
        print("ALL OK" if not any(rc) else f"FAILED: {rc}")
        return 1 if any(rc) else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
