"""Independently re-check the recorded bounds on R_cyc(NM_2k, K_l) and R_cyc(NM_2k, MP_l).

Run from the repo root:
    uv run python problems/cyclic_ramsey_nested_matching/verify.py            # result.json
    uv run python problems/cyclic_ramsey_nested_matching/verify.py PATH       # another input

The record has three lists.
- "colourings": a red/blue colouring of K_n^cyc (rows of "R"/"B", "-" on the diagonal). It is
  checked to have no red cyclic NM_2k and no blue K_l (or blue cyclic MP_l), which shows
  R_cyc > n. The checks here use dynamic programming and clique search, not the CNF.
- "unsat": a SAT run that refuted "some colouring of K_n^cyc avoids both". This script rebuilds
  that CNF itself (independently of search.py) and checks its clause count and SHA-256 against
  the record, and that the record says the LRAT proof was checked. The proof itself lives
  outside the repo (RESULT.md gives the command that regenerates and checks it).
  An "unsat" record with "enc": "dp" uses the interval-DP encoding of search_dp.py instead of
  one clause per nested matching; it is rebuilt here too (`dp_cnf_lines`), independently.
- "constructions" (optional): a family of colourings, red iff the clockwise difference
  (v - u) mod n has residue mod l in "red_residues", on n = kl + "n_offset" vertices, for every
  (k, l) in the given ranges. Each member is built and checked exactly like a recorded
  colouring (so the record is finite evidence for the general argument in RESULT.md); each
  gives R_cyc(NM_2k, K_l) >= n + 1.
- "entries": the bounds claimed for each (kind, k, l); each must be backed by the lists above.

`lower_bounds.json` has the same form with an empty "unsat" list. It holds one colouring for each
lower bound in claims.toml, so those bounds can be checked without any CNF.

For each entry the script prints a line "CLAIM: R_cyc(NM_2k,K_l) >= N" (and "<= N" if the entry has
an upper bound) at the end, after everything has been re-verified. A line with "<=" rests on more than
this script: on the LRAT proof of the rebuilt CNF, which it does not read, and on the symmetry
argument in RESULT.md where "sb" is "lex".

Exit 0 only if everything re-verifies. Integer arithmetic only.
"""

from __future__ import annotations

import hashlib
import json
import sys
from itertools import combinations
from math import comb
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")


def fail(msg: str) -> int:
    print("REJECT:", msg, file=sys.stderr)
    return 1


def parse_colouring(c: dict) -> list[list[bool]] | None:
    """Return red[i][j] (True = red) or None if the matrix is malformed."""
    n, rows = c["n"], c["colouring"]
    if type(n) is not int or n < 1 or not isinstance(rows, list) or len(rows) != n:
        return None
    red = [[False] * n for _ in range(n)]
    for i in range(n):
        if not isinstance(rows[i], str) or len(rows[i]) != n:
            return None
        for j in range(n):
            ch = rows[i][j]
            if i == j:
                if ch != "-":
                    return None
            elif ch not in "RB" or ch != rows[j][i]:
                return None
            else:
                red[i][j] = ch == "R"
    return red


def max_nested_red(red: list[list[bool]]) -> int:
    """Largest cyclic nested red matching.

    A cyclic nested matching is nested in the linear order that starts at some vertex c. For
    the order c, c+1, ..., c-1 (positions 0..n-1), f[a][b] = largest family of pairwise nested
    red chords with endpoints in positions a..b: either position a or b is unused, or the
    outermost chord is (a, b) itself.
    """
    n = len(red)
    best = 0
    for c in range(n):
        pos = [(c + t) % n for t in range(n)]
        f = [[0] * n for _ in range(n)]
        for length in range(2, n + 1):
            for a in range(0, n - length + 1):
                b = a + length - 1
                v = max(f[a + 1][b], f[a][b - 1])
                if red[pos[a]][pos[b]]:
                    inner = f[a + 1][b - 1] if a + 1 <= b - 1 else 0
                    v = max(v, inner + 1)
                f[a][b] = v
        best = max(best, f[0][n - 1])
    return best


def has_blue_clique(red: list[list[bool]], size: int) -> bool:
    n = len(red)

    def grow(clique: list[int], cands: list[int]) -> bool:
        if len(clique) == size:
            return True
        for idx, v in enumerate(cands):
            if grow(clique + [v], [w for w in cands[idx + 1:] if not red[v][w]]):
                return True
        return False

    return grow([], list(range(n)))


def longest_cyclic_blue_path(red: list[list[bool]]) -> int:
    """Most vertices on a blue path visiting vertices in cyclic order from some start c."""
    n = len(red)
    best = 1 if n else 0
    for c in range(n):
        pos = [(c + t) % n for t in range(n)]
        g = [1] * n  # g[b] = longest increasing blue path ending at position b
        for b in range(n):
            for a in range(b):
                if not red[pos[a]][pos[b]] and g[a] + 1 > g[b]:
                    g[b] = g[a] + 1
        best = max(best, max(g))
    return best


def check_colouring(c: dict) -> str | None:
    if c.get("kind") not in ("K", "MP"):
        return "kind must be K or MP"
    for key in ("k", "l", "n"):
        if type(c.get(key)) is not int:
            return f"{key} must be an integer"
    red = parse_colouring(c)
    if red is None:
        return "malformed colouring matrix"
    if max_nested_red(red) >= c["k"]:
        return f"red cyclic nested matching with {c['k']} chords"
    if c["kind"] == "K" and has_blue_clique(red, c["l"]):
        return f"blue K_{c['l']}"
    if c["kind"] == "MP" and longest_cyclic_blue_path(red) >= c["l"]:
        return f"blue cyclic monotone path on {c['l']} vertices"
    return None


# ---- independent CNF rebuild (must match the solver's input byte for byte) ----

def cnf_lines(kind: str, k: int, l: int, n: int, sb: str):
    num = {}
    for i in range(n):
        for j in range(i + 1, n):
            num[(i, j)] = len(num) + 1

    def e(a: int, b: int) -> int:
        return num[(min(a, b), max(a, b))]

    m = 2 * k
    for s in combinations(range(n), m):
        # nested matching of the rotation starting at s[r]: s[r+i] with s[r+m-1-i]
        for r in range(k):
            yield [-e(s[(r + i) % m], s[(r + m - 1 - i) % m]) for i in range(k)]
    for s in combinations(range(n), l):
        if kind == "K":
            yield [e(s[x], s[y]) for x in range(l) for y in range(x + 1, l)]
        else:
            for r in range(l):
                yield [e(s[(r + j) % l], s[(r + j + 1) % l]) for j in range(l - 1)]
    if sb == "none":
        return
    if sb != "lex":
        raise ValueError("unknown symmetry breaking " + sb)
    # Lex-leader: colouring x <=_lex x o g for each symmetry g != id of the n-gon (rotations
    # v -> v + t, then reflections v -> t - v), edges in variable order, blue < red.
    aux = n * (n - 1) // 2
    for g in lex_symmetries(n):
        pairs = [(num[(i, j)], e(g[i], g[j])) for (i, j) in num if e(g[i], g[j]) != num[(i, j)]]
        guard: list[int] = []
        for t, (x, y) in enumerate(pairs):
            yield guard + [-x, y]
            if t + 1 == len(pairs):
                break
            aux += 1
            yield guard + [x, y, aux]
            yield guard + [-x, -y, aux]
            guard = [-aux]


def lex_symmetries(n: int):
    return [[(v + t) % n for v in range(n)] for t in range(1, n)] + \
           [[(t - v) % n for v in range(n)] for t in range(n)]


def num_vars(n: int, sb: str) -> int:
    total = n * (n - 1) // 2
    if sb == "lex":
        for g in lex_symmetries(n):
            moved = sum(1 for i in range(n) for j in range(i + 1, n)
                        if {g[i], g[j]} != {i, j})
            total += moved - 1
    return total


def cnf_digest(kind: str, k: int, l: int, n: int, sb: str) -> tuple[int, str]:
    """Clause count and SHA-256 of the DIMACS text "p cnf V M" + one line per clause."""
    # clause count without a second pass: k matchings per 2k-subset, one clique clause or l
    # path clauses per l-subset, plus the symmetry clauses (counted by generating them alone)
    count = comb(n, 2 * k) * k + comb(n, l) * (1 if kind == "K" else l)
    count += sum(1 for _ in cnf_lines(kind, n + 1, n + 1, n, sb))
    h = hashlib.sha256(f"p cnf {num_vars(n, sb)} {count}\n".encode("ascii"))
    chunks = []
    for cl in cnf_lines(kind, k, l, n, sb):
        chunks.append(" ".join(str(x) for x in cl) + " 0\n")
        if len(chunks) >= 100000:
            h.update("".join(chunks).encode("ascii"))
            chunks = []
    h.update("".join(chunks).encode("ascii"))
    return count, h.hexdigest()


def dp_cnf_lines(k: int, l: int, n: int):
    """The interval-DP CNF of search_dp.py, written out again here.

    Variables: edges 1..n(n-1)/2 (row by row, true = red); then F(a, L, t) for L = 1..n-1,
    a = 0..n-1, t = 1..k-1 with 2t - 1 <= L, numbered in that order. F(a, L, t) stands for
    "the arc a, a+1, ..., a+L (mod n) holds t red chords nested in the arc's order".
    Clauses, for L, a, t in the same order: F(a+1, L-1, t) -> F(a, L, t); F(a, L-1, t) ->
    F(a, L, t); red(a, a+L) [and F(a+1, L-2, t-1) if t >= 2] -> F(a, L, t). Then for L >= 2k-1
    and each a: not (red(a, a+L) and F(a+1, L-2, k-1)). Then one clause per l-subset.
    A good colouring gives a model (F = its true values); in a model F is at least the truth
    (induction on L), so the last clauses forbid every red cyclic NM_2k.
    """
    edge = {}
    for i in range(n):
        for j in range(i + 1, n):
            edge[(i, j)] = len(edge) + 1

    def e(a: int, b: int) -> int:
        a, b = a % n, b % n
        return edge[(a, b)] if a < b else edge[(b, a)]

    first = n * (n - 1) // 2 + 1
    fv = {}
    for L in range(1, n):
        for a in range(n):
            for t in range(1, k):
                if 2 * t - 1 <= L:
                    fv[(a, L, t)] = first + len(fv)

    def f(a: int, L: int, t: int):
        return fv.get((a % n, L, t))

    for L in range(1, n):
        for a in range(n):
            for t in range(1, k):
                head = f(a, L, t)
                if head is None:
                    continue
                for sub in (f(a + 1, L - 1, t), f(a, L - 1, t)):
                    if sub is not None:
                        yield [-sub, head]
                if t == 1:
                    yield [-e(a, a + L), head]
                elif f(a + 1, L - 2, t - 1) is not None:
                    yield [-e(a, a + L), -f(a + 1, L - 2, t - 1), head]
    for L in range(2 * k - 1, n):
        for a in range(n):
            yield [-e(a, a + L)] if k == 1 else [-e(a, a + L), -f(a + 1, L - 2, k - 1)]
    for s in combinations(range(n), l):
        yield [e(s[x], s[y]) for x in range(l) for y in range(x + 1, l)]


def lex_lines_after(n: int, first_aux: int):
    """The dihedral lex-leader clauses of cnf_lines (same order, same meaning), over the edge
    variables only, with their auxiliary variables numbered from first_aux."""
    num = {}
    for i in range(n):
        for j in range(i + 1, n):
            num[(i, j)] = len(num) + 1
    aux = first_aux - 1
    for g in lex_symmetries(n):
        pairs = []
        for (i, j), v in num.items():
            w = num[(min(g[i], g[j]), max(g[i], g[j]))]
            if w != v:
                pairs.append((v, w))
        guard: list[int] = []
        for t, (x, y) in enumerate(pairs):
            yield guard + [-x, y]
            if t + 1 == len(pairs):
                break
            aux += 1
            yield guard + [x, y, aux]
            yield guard + [-x, -y, aux]
            guard = [-aux]


def dp_digest(k: int, l: int, n: int, sb: str = "none") -> tuple[int, str]:
    """Clause count and SHA-256 of the dp CNF (sb = "lex": the lex-leader clauses appended,
    sound for the dp CNF because the lex-least colouring of an orbit is good whenever the
    colouring is, and its F variables take its own DP values)."""
    if sb not in ("none", "lex"):
        raise ValueError("unknown symmetry breaking " + sb)
    nf = sum(1 for L in range(1, n) for t in range(1, k) if 2 * t - 1 <= L) * n
    first_aux = n * (n - 1) // 2 + nf + 1
    lines = dp_cnf_lines(k, l, n)
    if sb == "lex":
        from itertools import chain
        lines = chain(lines, lex_lines_after(n, first_aux))
    body = "".join(" ".join(str(x) for x in cl) + " 0\n" for cl in lines)
    count = body.count("\n")
    nv = num_vars(n, sb) + nf
    h = hashlib.sha256(f"p cnf {nv} {count}\n".encode("ascii"))
    h.update(body.encode("ascii"))
    return count, h.hexdigest()


def construction_members(c: dict):
    """Yield (k, l, colouring record) for a "constructions" entry, or raise ValueError."""
    if c.get("name") != "residue":
        raise ValueError("unknown construction")
    res, off = c.get("red_residues"), c.get("n_offset")
    kr, lr = c.get("k_range"), c.get("l_range")
    if not isinstance(res, list) or not res or any(type(r) is not int for r in res):
        raise ValueError("red_residues must be a list of integers")
    if type(off) is not int:
        raise ValueError("n_offset must be an integer")
    for rg in (kr, lr):
        if not isinstance(rg, list) or len(rg) != 2 or any(type(x) is not int for x in rg):
            raise ValueError("ranges must be [lo, hi] integer pairs")
    if kr[0] < 1 or lr[0] < 2 or kr[0] > kr[1] or lr[0] > lr[1]:
        raise ValueError("need 1 <= k_lo <= k_hi and 2 <= l_lo <= l_hi")
    for k in range(kr[0], kr[1] + 1):
        for l in range(lr[0], lr[1] + 1):
            n = k * l + off
            if n < 1:
                raise ValueError("n < 1")
            red_set = {r % l for r in res}
            rows = []
            for i in range(n):
                rows.append("".join("-" if i == j else
                                    ("R" if ((j - i) % n) % l in red_set else "B")
                                    for j in range(n)))
            yield k, l, {"kind": "K", "k": k, "l": l, "n": n, "colouring": rows}


def check_unsat(u: dict) -> str | None:
    for key in ("k", "l", "n", "clauses"):
        if type(u.get(key)) is not int:
            return f"{key} must be an integer"
    if u.get("kind") not in ("K", "MP"):
        return "kind must be K or MP"
    if u.get("result") != "UNSAT":
        return "result is not UNSAT"
    if u.get("lrat_checked") is not True:
        return "LRAT proof not recorded as checked"
    if not isinstance(u.get("lrat_sha256"), str) or len(u["lrat_sha256"]) != 64:
        return "missing LRAT SHA-256"
    enc = u.get("enc", "direct")
    if enc == "dp":
        if u["kind"] != "K" or u["k"] < 1 or u["l"] < 2:
            return "dp encoding is recorded only for kind K, k >= 1, l >= 2"
        try:
            count, digest = dp_digest(u["k"], u["l"], u["n"], u.get("sb", "none"))
        except ValueError as exc:
            return str(exc)
    elif enc != "direct":
        return "unknown encoding " + str(enc)
    else:
        try:
            count, digest = cnf_digest(u["kind"], u["k"], u["l"], u["n"], u.get("sb", "none"))
        except ValueError as exc:
            return str(exc)
    if count != u["clauses"]:
        return f"clause count {count} != recorded {u['clauses']}"
    if digest != u.get("cnf_sha256"):
        return "CNF SHA-256 does not match the rebuilt CNF"
    return None


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        rec = json.loads(path.read_text())
    except (OSError, ValueError) as exc:
        return fail(f"cannot read {path}: {exc}")
    cols, unsats, entries = rec.get("colourings"), rec.get("unsat"), rec.get("entries")
    if not isinstance(cols, list) or not isinstance(unsats, list) or not isinstance(entries, list):
        return fail("record needs lists colourings, unsat, entries")
    if not entries:
        return fail("no entries")
    if not all(isinstance(row, dict) for row in [*cols, *unsats, *entries]):
        return fail("each colouring, unsat record and entry must be an object")
    # refuse at once an upper bound that no listed refutation could give; the checks that count
    # follow, and the entries are compared again with what they have shown
    for ent in entries:
        key, hi = tuple(ent.get(x) for x in ("kind", "k", "l")), ent.get("at_most")
        if hi is not None and not any(
            tuple(u.get(x) for x in ("kind", "k", "l")) == key and u.get("n") == hi for u in unsats
        ):
            return fail(f"entry {key}: at_most {hi} not backed by an UNSAT record")
    lower: dict[tuple, int] = {}
    upper: dict[tuple, int] = {}
    for c in cols:
        err = check_colouring(c)
        if err:
            return fail(f"colouring {c.get('kind')} k={c.get('k')} l={c.get('l')} n={c.get('n')}: {err}")
        key = (c["kind"], c["k"], c["l"])
        lower[key] = max(lower.get(key, 0), c["n"] + 1)
        print(f"ok: colouring of K_{c['n']}: R_cyc(NM_{2 * c['k']}, {c['kind']}_{c['l']}) >= {c['n'] + 1}")
    cons = rec.get("constructions", [])
    if not isinstance(cons, list):
        return fail("constructions must be a list")
    for c in cons:
        try:
            members = list(construction_members(c))
        except ValueError as exc:
            return fail(f"construction: {exc}")
        for k, l, col in members:
            err = check_colouring(col)
            if err:
                return fail(f"construction member k={k} l={l} n={col['n']}: {err}")
            key = ("K", k, l)
            lower[key] = max(lower.get(key, 0), col["n"] + 1)
        print(f"ok: construction {c['name']} {c['red_residues']} on kl{c['n_offset']:+d} vertices,"
              f" k in {c['k_range']}, l in {c['l_range']}: {len(members)} colourings checked")
    for u in unsats:
        err = check_unsat(u)
        if err:
            return fail(f"unsat {u.get('kind')} k={u.get('k')} l={u.get('l')} n={u.get('n')}: {err}")
        key = (u["kind"], u["k"], u["l"])
        upper[key] = min(upper.get(key, u["n"]), u["n"])
        print(f"ok: CNF rebuilt for n={u['n']}: R_cyc(NM_{2 * u['k']}, {u['kind']}_{u['l']}) <= {u['n']}"
              " (LRAT recorded as checked)")
    for ent in entries:
        key = (ent.get("kind"), ent.get("k"), ent.get("l"))
        lo, hi = ent.get("at_least"), ent.get("at_most")
        if type(lo) is not int or lower.get(key) != lo:
            return fail(f"entry {key}: at_least {lo} not backed by a colouring (best {lower.get(key)})")
        if hi is not None and (type(hi) is not int or upper.get(key) != hi):
            return fail(f"entry {key}: at_most {hi} not backed by an UNSAT record")
        if hi is not None and hi < lo:
            return fail(f"entry {key}: at_most < at_least")
    for ent in entries:
        name = f"R_cyc(NM_{2 * ent['k']},{ent['kind']}_{ent['l']})"
        print(f"CLAIM: {name} >= {ent['at_least']}")
        if ent.get("at_most") is not None:
            print(f"CLAIM: {name} <= {ent['at_most']}")
    print("verified")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
