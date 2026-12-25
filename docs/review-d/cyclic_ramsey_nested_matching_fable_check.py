"""Reviewer's checks for problems/cyclic_ramsey_nested_matching (account D, 2026-12-25).

Written from STATEMENT.md; nothing is imported from problems/. The record result.json is read as data.

A colouring of K_n^cyc is a symmetric table red[u][v] on the vertices 0, ..., n-1 in their cyclic order.
  red cyclic NM_2k   2k vertices which, read from some starting point, are x_1 < ... < x_k < y_k < ... < y_1 with every
                     {x_i, y_i} red
  blue K_l           l vertices, all pairs blue
  blue cyclic MP_l   l vertices which, read from some starting point, are v_1 < ... < v_l with every {v_i, v_(i+1)} blue

Three ways to decide these are compared with each other: `literal_*` goes through all vertex sets and starting points;
`fast_*` uses a recursion over arcs (nested matchings), bit masks (cliques) and longest paths (monotone paths); and the
formula of `build`, which has one variable for every edge and, for the nested matchings, a variable g(a, m, j) for
"the arc of m vertices starting at a holds j nested red chords", with the three implications of the recursion.

    selftest              the three ways against each other on small cases, the least n by a search through all
                          colourings for tiny (k, l), and the symmetry clauses on all colourings of up to 5 points
    record PATH           every colouring of result.json with `fast_*`, and the `residue` colouring for k, l <= 10
    solve KIND K L N [--lex]   KIND is K or MP. CaDiCaL on the formula; a colouring found is tested with `fast_*`;
                          for UNSATISFIABLE the LRAT proof is checked by the program named in LRATCHK, if set

`--lex` adds, for every rotation and reflection s of the circle, clauses saying that the colouring is not larger
than its image under s (edges compared in a fixed order). Every colouring has an image under the group that satisfies
them, namely the least one, and rotations and reflections keep all three patterns; `selftest` tests both statements.

Environment: CADICAL (default /opt/homebrew/bin/cadical), LRATCHK (takes the CNF and the LRAT path, exit 0 = accepted),
CADICAL_SECONDS (a time limit for one solver run; none by default).
"""

from __future__ import annotations

import itertools
import json
import os
import random
import subprocess
import sys
import tempfile
import time

CADICAL = os.environ.get("CADICAL", "/opt/homebrew/bin/cadical")
LRATCHK = os.environ.get("LRATCHK", "")
SECONDS = os.environ.get("CADICAL_SECONDS", "")  # a time limit for one solver run


# ---------------------------------------------------------------------------------------------------------------
# the definitions, literally


def literal_nm(red, n: int, k: int) -> bool:
    for chosen in itertools.combinations(range(n), 2 * k):
        for start in range(2 * k):
            order = chosen[start:] + chosen[:start]
            if all(red[order[i]][order[2 * k - 1 - i]] for i in range(k)):
                return True
    return False


def literal_clique(red, n: int, size: int) -> bool:
    return any(all(not red[u][v] for u, v in itertools.combinations(chosen, 2))
               for chosen in itertools.combinations(range(n), size))


def literal_path(red, n: int, size: int) -> bool:
    for chosen in itertools.combinations(range(n), size):
        for start in range(size):
            order = chosen[start:] + chosen[:start]
            if all(not red[order[i]][order[i + 1]] for i in range(size - 1)):
                return True
    return False


# ---------------------------------------------------------------------------------------------------------------
# faster ways


def fast_nm(red, n: int) -> int:
    """The largest k with a red cyclic NM_2k."""
    best = [[0] * (n + 1) for _ in range(n)]  # best[a][m]: nested red chords inside the arc a, a+1, ..., a+m-1
    for m in range(2, n + 1):
        for a in range(n):
            b = (a + m - 1) % n
            inner = best[(a + 1) % n][m - 2] if m > 2 else 0
            best[a][m] = max(best[a][m - 1], best[(a + 1) % n][m - 1], inner + (1 if red[a][b] else 0))
    return max(best[a][n] for a in range(n))


def fast_clique(red, n: int) -> int:
    blue = [sum(1 << v for v in range(n) if v != u and not red[u][v]) for u in range(n)]
    best = 0

    def grow(size: int, cand: int) -> None:
        nonlocal best
        best = max(best, size)
        while cand:
            if size + cand.bit_count() <= best:
                return
            v = cand.bit_length() - 1
            cand &= ~(1 << v)
            grow(size + 1, cand & blue[v])

    grow(0, (1 << n) - 1)
    return best


def fast_path(red, n: int) -> int:
    """The largest l with a blue cyclic MP_l."""
    best = 1
    for start in range(n):
        order = [(start + i) % n for i in range(n)]
        longest = [1] * n
        for j in range(n):
            for i in range(j):
                if not red[order[i]][order[j]]:
                    longest[j] = max(longest[j], longest[i] + 1)
        best = max(best, max(longest))
    return best


def good(red, n: int, kind: str, k: int, size: int) -> bool:
    if fast_nm(red, n) >= k:
        return False
    return (fast_clique(red, n) if kind == "K" else fast_path(red, n)) < size


# ---------------------------------------------------------------------------------------------------------------
# the formula


def build(kind: str, k: int, size: int, n: int, lex: bool) -> tuple[int, list[list[int]], dict]:
    edge = {}
    for u, v in itertools.combinations(range(n), 2):
        edge[u, v] = edge[v, u] = len(edge) // 2 + 1
    count = n * (n - 1) // 2
    clauses: list[list[int]] = []
    g: dict = {}
    for m in range(2, n + 1):
        for a in range(n):
            for j in range(1, min(k, m // 2) + 1):
                count += 1
                g[a, m, j] = count
    for (a, m, j), var in g.items():
        b, nxt = (a + m - 1) % n, (a + 1) % n
        for smaller in ((a, m - 1, j), (nxt, m - 1, j)):
            if smaller in g:
                clauses.append([-g[smaller], var])
        if j == 1:
            clauses.append([-edge[a, b], var])
        else:
            clauses.append([-edge[a, b], -g[nxt, m - 2, j - 1], var])
        if j == k:
            clauses.append([-var])
    if k == 0 or 2 * k > n:
        pass  # no NM_2k can exist (k = 0 never happens in the calls below)
    if kind == "K":
        for chosen in itertools.combinations(range(n), size):
            clauses.append([edge[u, v] for u, v in itertools.combinations(chosen, 2)])
    else:
        for chosen in itertools.combinations(range(n), size):
            for start in range(size):
                order = chosen[start:] + chosen[:start]
                clauses.append([edge[order[i], order[i + 1]] for i in range(size - 1)])
    if lex:
        count, extra = lex_clauses(n, edge, count)
        clauses += extra
    return count, clauses, edge


def lex_clauses(n: int, edge: dict, count: int) -> tuple[int, list[list[int]]]:
    """For every rotation and reflection: the colouring is not larger than its image (false < true)."""
    clauses: list[list[int]] = []
    pairs = list(itertools.combinations(range(n), 2))
    for shift in range(n):
        for flip in (False, True):
            if shift == 0 and not flip:
                continue
            equal = None  # the variable "all earlier edges have the same colour as their images"
            for u, v in pairs:
                iu, iv = ((shift - u) % n, (shift - v) % n) if flip else ((u + shift) % n, (v + shift) % n)
                x, y = edge[u, v], edge[iu, iv]
                if x == y:
                    continue
                head = [] if equal is None else [-equal]
                clauses.append(head + [-x, y])
                count += 1
                clauses.append(head + [x, y, count])
                clauses.append(head + [-x, -y, count])
                equal = count
    return count, clauses


def write(path: str, variables: int, clauses: list[list[int]]) -> None:
    with open(path, "w") as out:
        out.write(f"p cnf {variables} {len(clauses)}\n")
        out.write("".join(" ".join(map(str, c)) + " 0\n" for c in clauses))


def cadical(path: str, proof: str | None = None) -> tuple[int, set[int]]:
    args = [CADICAL, "-q"] + (["-t", SECONDS] if SECONDS else []) + (["--no-binary", "--lrat", path, proof] if proof else [path])
    out = subprocess.run(args, capture_output=True, text=True)
    true = {int(t) for line in out.stdout.splitlines() if line.startswith("v ") for t in line.split()[1:] if int(t) > 0}
    return out.returncode, true


def table(n: int, is_red) -> list[list[bool]]:
    return [[u != v and bool(is_red(min(u, v), max(u, v))) for v in range(n)] for u in range(n)]


# ---------------------------------------------------------------------------------------------------------------


def selftest() -> int:
    rng = random.Random(5)
    bad = 0

    def report(text: str, ok: bool) -> None:
        nonlocal bad
        bad += not ok
        print(f"{'ok    ' if ok else 'FAILED'} {text}", flush=True)

    # 1. literal against fast, all colourings of 5 points and random ones of 6 to 9
    cases = wrong = 0
    samples = []
    pairs5 = list(itertools.combinations(range(5), 2))
    for bits in range(1 << 10):
        samples.append((5, table(5, lambda u, v, bits=bits: bits >> pairs5.index((u, v)) & 1)))
    for _ in range(700):
        n = rng.randrange(6, 10)
        p = rng.choice((0.2, 0.35, 0.5, 0.65, 0.8))
        colour = {e: rng.random() < p for e in itertools.combinations(range(n), 2)}
        samples.append((n, table(n, lambda u, v, colour=colour: colour[u, v])))
    for n, red in samples:
        nm, cl, pa = fast_nm(red, n), fast_clique(red, n), fast_path(red, n)
        for k in range(1, n // 2 + 1):
            cases += 1
            wrong += literal_nm(red, n, k) != (nm >= k)
        for size in range(2, n + 1):
            cases += 2
            wrong += literal_clique(red, n, size) != (cl >= size)
            wrong += literal_path(red, n, size) != (pa >= size)
    report(f"the definitions against the faster functions: {cases} comparisons, {wrong} differences", wrong == 0)

    with tempfile.TemporaryDirectory(prefix="nm_fable_") as tmp:
        path = os.path.join(tmp, "f.cnf")

        def satisfiable(kind, k, size, n, lex, units=()):
            variables, clauses, edge = build(kind, k, size, n, lex)
            write(path, variables, clauses + [list(u) for u in units])
            code, true = cadical(path)
            assert code in (10, 20)
            return code == 10, true, edge

        # 2. the formula with the colouring fixed against the definitions
        cases = wrong = 0
        for n, red in samples[::9] + samples[1024:1124]:
            for kind in ("K", "MP"):
                k, size = rng.randrange(1, n // 2 + 1), rng.randrange(2, min(n, 5) + 1)
                _, _, edge = build(kind, k, size, n, False)
                units = [[edge[u, v] if red[u][v] else -edge[u, v]] for u, v in itertools.combinations(range(n), 2)]
                want = not literal_nm(red, n, k) and not (literal_clique if kind == "K" else literal_path)(red, n, size)
                got, _, _ = satisfiable(kind, k, size, n, False, units)
                cases += 1
                wrong += got != want
        report(f"the formula with every edge fixed against the definitions: {cases} colourings, {wrong} differences",
               wrong == 0)

        # 3. the least n by a search through all colourings, against the formula with and without the symmetry clauses
        cases = wrong = 0
        for kind, k, size in (("K", 1, 3), ("K", 1, 5), ("K", 2, 2), ("K", 2, 3), ("K", 3, 2), ("MP", 1, 4),
                              ("MP", 2, 3), ("MP", 2, 4), ("MP", 2, 5)):
            for n in range(2, 7):
                pairs = list(itertools.combinations(range(n), 2))
                exists = False
                for bits in range(1 << len(pairs)):
                    red = table(n, lambda u, v: bits >> pairs.index((u, v)) & 1)
                    if not literal_nm(red, n, k) and not (literal_clique if kind == "K" else literal_path)(red, n, size):
                        exists = True
                        break
                for lex in (False, True):
                    got, true, edge = satisfiable(kind, k, size, n, lex)
                    cases += 1
                    wrong += got != exists
                    if got:
                        red = table(n, lambda u, v: edge[u, v] in true)
                        wrong += not good(red, n, kind, k, size)
        report(f"a good colouring exists (all colourings of 2 to 6 points searched) exactly when the formula is "
               f"satisfiable, with and without the symmetry clauses: {cases} formulas, {wrong} differences", wrong == 0)

        # 4. the symmetry clauses: every colouring of 4 and 5 points has an image that satisfies them, and images
        #    keep the three patterns
        cases = wrong = 0
        for n in (4, 5):
            pairs = list(itertools.combinations(range(n), 2))
            base, _, edge = build("K", 1, 2, n, False)
            variables, lex_only = lex_clauses(n, edge, base)
            maps = [(lambda v, s=s, f=f: (s - v) % n if f else (v + s) % n) for s in range(n) for f in (False, True)]
            allowed = set()
            for bits in range(1 << len(pairs)):
                units = [[edge[p] if bits >> i & 1 else -edge[p]] for i, p in enumerate(pairs)]
                write(path, variables, lex_only + units)
                if cadical(path)[0] == 10:
                    allowed.add(bits)
            for bits in range(1 << len(pairs)):
                red = table(n, lambda u, v: bits >> pairs.index((u, v)) & 1)
                images = set()
                for f in maps:
                    moved = table(n, lambda u, v, f=f: red[f(u)][f(v)])
                    images.add(sum(1 << i for i, (u, v) in enumerate(pairs) if moved[u][v]))
                    cases += 1
                    wrong += (fast_nm(moved, n), fast_clique(moved, n), fast_path(moved, n)) != (
                        fast_nm(red, n), fast_clique(red, n), fast_path(red, n))
                wrong += not (images & allowed)
            cases += 1 << len(pairs)
        report(f"symmetry: every colouring of 4 and 5 points has an image under a rotation or reflection that "
               f"satisfies the symmetry clauses, and its images have the same largest patterns: {cases} cases, "
               f"{wrong} failures", wrong == 0)
    print("selftest:", "ok" if not bad else "FAILED")
    return 1 if bad else 0


def record(path: str) -> int:
    with open(path) as handle:
        data = json.load(handle)
    bad = 0
    for entry in data["colourings"]:
        kind, k, size, n, rows = entry["kind"], entry["k"], entry["l"], entry["n"], entry["colouring"]
        ok = len(rows) == n and all(len(r) == n for r in rows)
        ok = ok and all(rows[u][v] == rows[v][u] and rows[u][v] in ("R", "B") for u in range(n) for v in range(n) if u != v)
        red = table(n, lambda u, v: rows[u][v] == "R") if ok else None
        ok = ok and good(red, n, kind, k, size)
        bad += not ok
        print(f"{'ok    ' if ok else 'FAILED'} recorded colouring: {kind} k = {k}, l = {size}, n = {n}"
              + (f": largest red NM has {fast_nm(red, n)} chords, largest blue "
                 f"{'clique' if kind == 'K' else 'monotone path'} has "
                 f"{fast_clique(red, n) if kind == 'K' else fast_path(red, n)} vertices" if red else ""), flush=True)
    cases = wrong = literal = 0
    for k in range(1, 11):
        for size in range(2, 11):
            n = k * size - 1
            red = table(n, lambda u, v: ((v - u) % n) % size in (0, size - 1))
            sym = all(((v - u) % n % size in (0, size - 1)) == ((u - v) % n % size in (0, size - 1))
                      for u in range(n) for v in range(n) if u != v)
            cases += 1
            wrong += not (sym and fast_nm(red, n) < k and fast_clique(red, n) < size)
            if n <= 11:
                literal += 1
                wrong += literal_nm(red, n, k) or literal_clique(red, n, size)
    bad += wrong
    print(f"{'ok    ' if not wrong else 'FAILED'} the residue colouring on kl - 1 points is symmetric, has no red NM_2k "
          f"and no blue K_l: {cases} pairs (k, l) with k <= 10, l <= 10, {literal} of them also by the definitions, "
          f"{wrong} failures")
    return 1 if bad else 0


def solve(kind: str, k: int, size: int, n: int, lex: bool) -> int:
    t0 = time.time()
    variables, clauses, edge = build(kind, k, size, n, lex)
    folder = tempfile.mkdtemp(prefix="nm_fable_")
    path, proof = os.path.join(folder, "f.cnf"), os.path.join(folder, "f.lrat")
    write(path, variables, clauses)
    code, true = cadical(path, proof)
    line = f"{kind} k = {k}, l = {size}, n = {n}{', symmetry clauses' if lex else ''}: {variables} variables, {len(clauses)} clauses, "
    status = 1
    if code == 10:
        red = table(n, lambda u, v: edge[u, v] in true)
        ok = good(red, n, kind, k, size)
        line += f"SATISFIABLE, the colouring found is {'good' if ok else 'NOT GOOD'} by the reviewer's functions"
        status = 0 if ok else 1
    elif code == 20:
        line += f"UNSATISFIABLE in {time.time() - t0:.0f} s, LRAT proof of {os.path.getsize(proof)} bytes "
        if LRATCHK:
            accepted = subprocess.run([LRATCHK, path, proof], capture_output=True, text=True).returncode == 0
            line += "ACCEPTED" if accepted else "REJECTED"
            status = 0 if accepted else 1
        else:
            line += "not checked (LRATCHK is not set): a solver answer only"
            status = 0
    else:
        line += f"no answer (exit {code})"
    for name in (path, proof):
        if os.path.exists(name):
            os.remove(name)
    os.rmdir(folder)
    print(line + f"  [{time.time() - t0:.0f} s]", flush=True)
    return status


def main(argv: list[str]) -> int:
    if len(argv) >= 2 and argv[1] == "selftest":
        return selftest()
    if len(argv) >= 3 and argv[1] == "record":
        return record(argv[2])
    if len(argv) >= 6 and argv[1] == "solve":
        return solve(argv[2], int(argv[3]), int(argv[4]), int(argv[5]), "--lex" in argv)
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
