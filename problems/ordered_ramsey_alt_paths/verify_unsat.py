"""Check the recorded UNSAT certificates for R_ord(K_a, P_b^alt) <= n (upper bounds).

Run from the repo root:
    uv run python problems/ordered_ramsey_alt_paths/verify_unsat.py          # unsat.json
    uv run python problems/ordered_ramsey_alt_paths/verify_unsat.py PATH

Input: JSON {"unsat": [entry, ...]}, each entry
    {"a", "b", "n": int, "claim": "R_ord(K_a,P_b^alt) <= n", "encoding": "dp",
     "cnf_vars", "cnf_clauses": int, "cnf_sha256", "lrat_sha256": hex str,
     "lrat_bytes": int, "lrat_checks": [str, ...] (non-empty)}

What this script checks: it rebuilds, with its own code (not search.py), the DIMACS text of
the CNF described below, and requires its variable count, clause count and SHA-256 to equal
the record, and the claim to say exactly R_ord(K_a,P_b^alt) <= n. If the environment
variable ORD_RAMSEY_LRAT_DIR names a folder holding K{a}_P{b}_N{n}_dp.lrat, it also checks
that file's SHA-256 against the record (the proofs are too large for the repo; RESULT.md says
where they are and which LRAT checkers accepted them, the `lrat_checks` field).

The CNF (vertices 0..n-1; x(i,j) for i < j is variable 1 + the rank of (i,j) in
lexicographic order; true = blue):
 1. for each a-subset S in lexicographic order: the clause of x over the pairs of S in
    lexicographic order (no red K_a);
 2. for m = 3..b, with the start side LEFT iff b - m is even: for each i, then each
    j >= i + m - 1: unless m = b, a fresh variable A_m(i,j) (numbered consecutively in this
    order); for each k = i+1..j-1 whose sub-interval (k,j) (LEFT) or (i,k) (RIGHT) has at
    least m-1 vertices: the clause  -x(i,j) -A_{m-1}(sub) [+A_m(i,j) unless m = b],
    where A_2 = x.
Why UNSAT proves the bound: given a colouring with no red K_a and no blue P_b^alt, set
A_m(i,j) true iff there is a blue path on m vertices v_1, ..., v_m inside [i,j] following
the alternating pattern that starts at the side's end (LEFT: v_1 = i, v_2 = j, then
v_3 = k > i, inward; RIGHT: v_1 = j, v_2 = i, ...). Clauses 1 hold; each clause of 2 holds
because the edge {i,j} followed by the sub-path is such a path on m vertices; the top-level
clauses hold because a blue path at level b is a blue copy of P_b^alt (pattern 0, b-1, 1,
b-2, ... on the chosen vertices). So a good colouring gives a model, and UNSAT means every
colouring of ordered K_n has a red K_a or a blue P_b^alt.

Cube-split entries (a second kind of entry, used when one proof would be too large): the same
keys except that "lrat_sha256", "lrat_bytes" are replaced by
    "split": "cubes", "cubes": [{"edges": [[i, j, "blue" | "red"], ...],
                                 "cnf_sha256": hex, "lrat_sha256": hex, "lrat_bytes": int}, ...]
(vertices 0..n-1, i < j, each edge at most once per cube); cnf_vars, cnf_clauses, cnf_sha256
describe the CNF F above. For a cube with literals l_1..l_k (l = +x(i,j) for blue, -x(i,j) for
red), its CNF is F's DIMACS text with the header "p cnf V+1 C+2k" and, after F's clauses, the
2k clauses "l_t y 0" and "l_t -y 0" (t = 1..k, y = V + 1). (The pair stands for the unit l_t:
resolving on y gives l_t, and any model of F with l_1..l_k true extends to the cube CNF with
either value of y. Units are not given directly because CaDiCaL 1.9.5 numbers LRAT clause ids
wrongly for unit input clauses.) This script rebuilds every cube CNF and checks its SHA-256,
and checks exactly that the cubes cover every assignment of the edge variables: cover(S) holds
iff S has an empty cube, or S is non-empty and, for the first variable v of the first cube,
both cover(S | v) and cover(S | -v) hold, where S | l keeps the cubes without the literal -l
and drops l from them. If every cube CNF is UNSAT (each has an LRAT proof; `lrat_checks` says
which checkers accepted them) and the cubes cover every assignment, then F is UNSAT, because a
model of F would satisfy some cube and then give a model of that cube's CNF.

A cube-split entry may instead have "encoding": "dp+reddeg<K>" (K a positive integer). Then F
is the dp CNF above followed by, for each vertex v = 0..n-1 in order, a sequential counter
saying that at most K of the n-1 literals l_0, ..., l_{n-2} are true, where l_t = -x(v, u_t)
("the edge from v to u_t is red") and u_0 < u_1 < ... are the other vertices: fresh variables
s(t, r) for t = 0..n-2, r = 0..K-1 (numbered consecutively, t major), and for each t the
clauses -l_t s(t,0); then, if t > 0, for r = 0..K-1: -s(t-1,r) s(t,r) and, if r > 0,
-l_t -s(t-1,r-1) s(t,r); then -l_t -s(t-1,K-1). Setting s(t, r) true iff at least r + 1 of
l_0..l_t are true satisfies these clauses whenever at most K of the l_t are true, so these
clauses only add the constraint "every vertex has red degree at most K". That constraint holds
in every colouring with no red K_a and no blue P_b^alt when R_ord(K_{a-1}, P_b^alt) <= K + 1:
the red neighbourhood S of v, in its induced order, has no red K_{a-1} (else v and it give a
red K_a) and no blue P_b^alt (a copy inside S is a copy in [n]), so |S| <= K. This script
therefore also requires an entry in the same file that passes and claims exactly
R_ord(K_{a-1},P_b^alt) <= m for some m <= K + 1, except when a - 1 = 2 and b <= K + 1
(R_ord(K_2, P_b^alt) = b, since b vertices with no red edge span a blue K_b). With
ORD_RAMSEY_LRAT_DIR set, proofs stored gzip-compressed as <name>.lrat.gz, <name> being the
cube's edges written i-j followed by B or R and joined by "_", are hashed after decompression.
"""

from __future__ import annotations

import gzip
import hashlib
import json
import os
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("unsat.json")
KEYS = {"a", "b", "n", "claim", "encoding", "cnf_vars", "cnf_clauses", "cnf_sha256",
        "lrat_sha256", "lrat_bytes", "lrat_checks"}


def fail(msg: str) -> int:
    print(f"verify_unsat.py: FAIL: {msg}", file=sys.stderr)
    return 1


def subsets(n: int, r: int, start: int = 0):
    if r == 0:
        yield ()
        return
    for v in range(start, n - r + 1):
        for rest in subsets(n, r - 1, v + 1):
            yield (v,) + rest


def dimacs(n: int, a: int, b: int) -> tuple[int, int, bytes]:
    edge = {}
    for i in range(n):
        for j in range(i + 1, n):
            edge[i, j] = len(edge) + 1
    nvars = len(edge)
    lines = []
    for S in subsets(n, a):
        lits = [edge[S[p], S[q]] for p in range(a) for q in range(p + 1, a)]
        lines.append(" ".join(str(v) for v in lits) + " 0")
    below = dict(edge)  # A_2
    for m in range(3, b + 1):
        left_start = (b - m) % 2 == 0
        here = {}
        for i in range(n):
            for j in range(i + m - 1, n):
                head = 0
                if m < b:
                    nvars += 1
                    head = nvars
                    here[i, j] = head
                for k in range(i + 1, j):
                    lo, hi = (k, j) if left_start else (i, k)
                    if hi - lo + 1 < m - 1:
                        continue
                    lits = [-edge[i, j], -below[lo, hi]] + ([head] if head else [])
                    lines.append(" ".join(str(v) for v in lits) + " 0")
        below = here
    text = f"p cnf {nvars} {len(lines)}\n" + "\n".join(lines) + "\n"
    return nvars, len(lines), text.encode("ascii")


CUBE_KEYS = (KEYS - {"lrat_sha256", "lrat_bytes"}) | {"split", "cubes"}
CUBE_ITEM_KEYS = {"edges", "cnf_sha256", "lrat_sha256", "lrat_bytes"}


def is_hex64(h: object) -> bool:
    return isinstance(h, str) and len(h) == 64 and all(c in "0123456789abcdef" for c in h)


def covers(cubes: list[frozenset[int]]) -> bool:
    """True iff every assignment satisfies at least one cube (cubes are sets of literals)."""
    if not cubes:
        return False
    if any(not c for c in cubes):
        return True
    v = abs(min(cubes[0], key=abs))
    for lit in (v, -v):
        sub = [c - {lit} for c in cubes if -lit not in c]
        if not covers(sub):
            return False
    return True


def check_cube_entry(e: dict) -> str | None:
    a, b, n = e["a"], e["b"], e["n"]
    if not all(type(v) is int for v in (a, b, n, e["cnf_vars"], e["cnf_clauses"])):
        return "a, b, n, cnf_vars, cnf_clauses must be integers"
    if not (2 <= a <= 6 and 3 <= b <= 12 and b <= n <= 30):
        return "a, b, n out of the supported range"
    enc = e["encoding"]
    k = None
    if isinstance(enc, str) and enc.startswith("dp+reddeg") and enc[9:].isdigit() and enc[9:] == str(int(enc[9:])):
        k = int(enc[9:])
        if not 1 <= k < n:
            return "red degree bound out of range"
    elif enc != "dp":
        return "encoding must be dp or dp+reddeg<K>"
    if e["split"] != "cubes":
        return "split must be cubes"
    want = f"R_ord(K_{a},P_{b}^alt) <= {n}"
    if e["claim"] != want:
        return f"claim {e['claim']!r} should be {want!r}"
    if not (isinstance(e["lrat_checks"], list) and e["lrat_checks"]
            and all(isinstance(s, str) and s for s in e["lrat_checks"])):
        return "lrat_checks must be a non-empty list of strings"
    if not is_hex64(e["cnf_sha256"]):
        return "cnf_sha256 must be 64 lower-case hex digits"
    nvars, ncl, text = dimacs(n, a, b) if k is None else dimacs_reddeg(n, a, b, k)
    if (nvars, ncl) != (e["cnf_vars"], e["cnf_clauses"]):
        return f"rebuilt CNF has {nvars} vars, {ncl} clauses; record says {e['cnf_vars']}, {e['cnf_clauses']}"
    if hashlib.sha256(text).hexdigest() != e["cnf_sha256"]:
        return "rebuilt CNF has a different SHA-256 from the record"
    body = text[text.index(b"\n") + 1:]
    edge = {}
    for i in range(n):
        for j in range(i + 1, n):
            edge[i, j] = len(edge) + 1
    cubes = e["cubes"]
    if not isinstance(cubes, list) or not cubes:
        return "cubes must be a non-empty list"
    lit_sets = []
    matched = 0
    d = os.environ.get("ORD_RAMSEY_LRAT_DIR")
    for k, c in enumerate(cubes):
        if not isinstance(c, dict) or set(c) != CUBE_ITEM_KEYS:
            return f"cube {k} must have exactly the keys {sorted(CUBE_ITEM_KEYS)}"
        if not (is_hex64(c["cnf_sha256"]) and is_hex64(c["lrat_sha256"])):
            return f"cube {k}: hashes must be 64 lower-case hex digits"
        if type(c["lrat_bytes"]) is not int or c["lrat_bytes"] <= 0:
            return f"cube {k}: lrat_bytes must be a positive integer"
        edges = c["edges"]
        if not isinstance(edges, list):
            return f"cube {k}: edges must be a list"
        lits, seen, names = [], set(), []
        for t in edges:
            if not (isinstance(t, list) and len(t) == 3 and type(t[0]) is int and type(t[1]) is int
                    and t[2] in ("blue", "red")):
                return f"cube {k}: bad edge literal {t!r}"
            i, j, col = t
            if not (0 <= i < j < n):
                return f"cube {k}: edge {t!r} out of range"
            if (i, j) in seen:
                return f"cube {k}: edge {(i, j)} appears twice"
            seen.add((i, j))
            lits.append(edge[i, j] if col == "blue" else -edge[i, j])
            names.append(f"{i}-{j}{'B' if col == 'blue' else 'R'}")
        y = nvars + 1
        extra = "".join(f"{l} {y} 0\n{l} {-y} 0\n" for l in lits).encode("ascii")
        ctext = f"p cnf {nvars + 1} {ncl + 2 * len(lits)}\n".encode("ascii") + body + extra
        if hashlib.sha256(ctext).hexdigest() != c["cnf_sha256"]:
            return f"cube {k}: rebuilt cube CNF has a different SHA-256 from the record"
        lit_sets.append(frozenset(lits))
        if d:
            p = Path(d).joinpath("_".join(names) + ".lrat.gz")
            if p.is_file():
                h, size = hashlib.sha256(), 0
                with gzip.open(p, "rb") as f:
                    for block in iter(lambda: f.read(1 << 20), b""):
                        h.update(block)
                        size += len(block)
                if h.hexdigest() != c["lrat_sha256"] or size != c["lrat_bytes"]:
                    return f"{p} does not match the recorded proof hash or size"
                matched += 1
    if d:
        print(f"  {matched} of {len(cubes)} cube proof files found in {d} and match the record")
    if not covers(lit_sets):
        return "the cubes do not cover every assignment (the split is incomplete)"
    print(f"  {len(cubes)} cube CNFs rebuilt and match the record; the cubes cover every assignment")
    return None


def dimacs_reddeg(n: int, a: int, b: int, k: int) -> tuple[int, int, bytes]:
    nvars, ncl, text = dimacs(n, a, b)
    edge = {}
    for i in range(n):
        for j in range(i + 1, n):
            edge[i, j] = len(edge) + 1
    lines = []
    for v in range(n):
        lits = [-edge[min(u, v), max(u, v)] for u in range(n) if u != v]
        cnt = []
        for t in range(len(lits)):
            row = []
            for r in range(k):
                nvars += 1
                row.append(nvars)
            cnt.append(row)
        for t, lit in enumerate(lits):
            lines.append(f"{-lit} {cnt[t][0]} 0")
            if t > 0:
                for r in range(k):
                    lines.append(f"{-cnt[t - 1][r]} {cnt[t][r]} 0")
                    if r > 0:
                        lines.append(f"{-lit} {-cnt[t - 1][r - 1]} {cnt[t][r]} 0")
                lines.append(f"{-lit} {-cnt[t - 1][k - 1]} 0")
    body = text[text.index(b"\n") + 1:] + ("\n".join(lines) + "\n").encode("ascii")
    ncl += len(lines)
    return nvars, ncl, f"p cnf {nvars} {ncl}\n".encode("ascii") + body


def check_entry(e: object) -> str | None:
    if isinstance(e, dict) and "split" in e:
        if set(e) != CUBE_KEYS:
            return f"cube entry must have exactly the keys {sorted(CUBE_KEYS)}"
        return check_cube_entry(e)
    if not isinstance(e, dict) or set(e) != KEYS:
        return f"entry must have exactly the keys {sorted(KEYS)}"
    a, b, n = e["a"], e["b"], e["n"]
    if not all(type(v) is int for v in (a, b, n, e["cnf_vars"], e["cnf_clauses"], e["lrat_bytes"])):
        return "a, b, n, cnf_vars, cnf_clauses, lrat_bytes must be integers"
    if not (2 <= a <= 6 and 3 <= b <= 12 and b <= n <= 30):
        return "a, b, n out of the supported range"
    if e["encoding"] != "dp":
        return "only the dp encoding is supported"
    want = f"R_ord(K_{a},P_{b}^alt) <= {n}"
    if e["claim"] != want:
        return f"claim {e['claim']!r} should be {want!r}"
    if not (isinstance(e["lrat_checks"], list) and e["lrat_checks"]
            and all(isinstance(s, str) and s for s in e["lrat_checks"])):
        return "lrat_checks must be a non-empty list of strings"
    for key in ("cnf_sha256", "lrat_sha256"):
        h = e[key]
        if not (isinstance(h, str) and len(h) == 64 and all(c in "0123456789abcdef" for c in h)):
            return f"{key} must be 64 lower-case hex digits"
    nvars, ncl, text = dimacs(n, a, b)
    if (nvars, ncl) != (e["cnf_vars"], e["cnf_clauses"]):
        return f"rebuilt CNF has {nvars} vars, {ncl} clauses; record says {e['cnf_vars']}, {e['cnf_clauses']}"
    if hashlib.sha256(text).hexdigest() != e["cnf_sha256"]:
        return "rebuilt CNF has a different SHA-256 from the record"
    d = os.environ.get("ORD_RAMSEY_LRAT_DIR")
    if d:
        p = Path(d).joinpath(f"K{a}_P{b}_N{n}_dp.lrat")
        if p.is_file():
            h = hashlib.sha256()
            with open(p, "rb") as f:
                for block in iter(lambda: f.read(1 << 20), b""):
                    h.update(block)
            if h.hexdigest() != e["lrat_sha256"] or p.stat().st_size != e["lrat_bytes"]:
                return f"{p} does not match the recorded proof hash or size"
            print(f"  proof file {p} matches the record")
    return None


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return fail(f"cannot read {path}: {exc}")
    if not isinstance(data, dict) or set(data) != {"unsat"}:
        return fail("top level must be {\"unsat\": [...]}")
    entries = data["unsat"]
    if not isinstance(entries, list) or not entries:
        return fail("unsat must be a non-empty list")
    passed = []
    for k, e in enumerate(entries):
        err = check_entry(e)
        if err:
            return fail(f"entry {k}: {err}")
        passed.append((e["a"], e["b"], e["n"]))
    for k, e in enumerate(entries):
        enc = e["encoding"]
        if enc.startswith("dp+reddeg"):
            bound = int(enc[9:]) + 1
            if e["a"] - 1 == 2 and e["b"] <= bound:
                continue  # R_ord(K_2, P_b^alt) = b: b vertices with no red edge span a blue K_b
            if not any(pa == e["a"] - 1 and pb == e["b"] and pn <= bound for pa, pb, pn in passed):
                return fail(f"entry {k}: {enc} needs an entry proving R_ord(K_{e['a'] - 1},P_{e['b']}^alt) <= {bound}")
    for e in entries:
        print(f"ok: {e['claim']}: CNF rebuilt and matches the record; LRAT checked by "
              + "; ".join(e["lrat_checks"]))
    for e in entries:
        print(f"CLAIM: R_ord(K_{e['a']},P_{e['b']}^alt) <= {e['n']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
