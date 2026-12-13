"""Independently re-check a recorded graph: girth at least 6 and no proper 3-colouring.

Run from the repo root:
    uv run python problems/girth6_four_chromatic/verify.py            # the recorded result
    uv run python problems/girth6_four_chromatic/verify.py PATH       # another input, e.g. a control

A record is a JSON object
    {"n": N, "orbit_size": S, "edges": [[u, v], ...], "lrat": FILE, "lrat_sha256": HEX, ...}
with integer vertices 0..N-1, edges listed once each as u < v in strictly increasing order,
and FILE (a path relative to the record's folder) a gzipped text LRAT proof. This script checks, with its own
code and integers only (nothing from search.py, sampler.c or sat_filter.py):

1. the edge list is a simple graph on N vertices;
2. girth >= 6: from every vertex r a breadth-first search; any edge {x, y} other than the
   tree edge with dist(x) + dist(y) + 1 <= 5 closes a closed walk of length <= 5, and every
   cycle of length L <= 5 shows up this way from a root on it, so none means no 3-, 4- or
   5-cycle;
3. if "orbit_size" S is given, v -> S*(v // S) + (v + 1) mod S maps the edge set onto itself
   (the semiregular cyclic automorphism the search used; a description check only);
4. no proper 3-colouring: it rebuilds the CNF (variable 3v + c + 1 = "v has colour c";
   clauses: for each v "v has some colour", for each edge u < v in order and each c
   "not both u and v have colour c", then the unit "vertex 0 has colour 0"), and checks the
   LRAT proof against it step by step (RUP steps only; every hint clause must be unit or
   falsified under the negation of the new clause and the units derived so far; a falsified
   hint ends the step; the proof must add the empty clause). A proper 3-colouring could be
   recoloured so that vertex 0 has colour 0 and would then satisfy the CNF, so a refutation
   rules out every proper 3-colouring. The SHA-256 is an integrity check of the file only.

The LRAT checker here is our own small checker, not an established verified one (such as
cake_lpr), so the non-colourability it accepts is recorded as checked by this script.
Exits 0 only if every check passes.
"""

from __future__ import annotations

import gzip
import hashlib
import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")


def fail(msg: str) -> int:
    print(f"REJECT: {msg}", file=sys.stderr)
    return 1


def is_int(x: object) -> bool:
    return type(x) is int


def girth_at_least_6(n: int, adj: list[list[int]]) -> bool:
    for r in range(n):
        dist = [-1] * n
        parent = [-1] * n
        dist[r] = 0
        queue = [r]
        head = 0
        while head < len(queue):
            x = queue[head]
            head += 1
            if dist[x] >= 3:
                continue  # edges from depth >= 3 only close walks of length >= 7 - not needed
            for y in adj[x]:
                if dist[y] < 0:
                    dist[y] = dist[x] + 1
                    parent[y] = x
                    queue.append(y)
                elif y != parent[x] and dist[x] + dist[y] + 1 <= 5:
                    return False
    return True


def check_lrat(clauses: list[list[int]], proof_text: str) -> str | None:
    """None if the proof derives the empty clause from `clauses`, else a reason."""
    db: dict[int, list[int]] = {i + 1: c for i, c in enumerate(clauses)}
    last_id = len(clauses)
    for lineno, line in enumerate(proof_text.splitlines(), 1):
        tok = line.split()
        if not tok:
            continue
        if tok[0] == "c":
            continue
        if len(tok) >= 2 and tok[1] == "d":
            if tok[-1] != "0":
                return f"line {lineno}: deletion not 0-terminated"
            for t in tok[2:-1]:
                db.pop(int(t), None)
            continue
        nums = [int(t) for t in tok]
        cid = nums[0]
        if cid <= last_id or cid in db:
            return f"line {lineno}: clause id {cid} not fresh"
        try:
            z = nums.index(0, 1)
        except ValueError:
            return f"line {lineno}: no 0 after literals"
        lits = nums[1:z]
        hints = nums[z + 1:]
        if not hints or hints[-1] != 0:
            return f"line {lineno}: hints not 0-terminated"
        hints = hints[:-1]
        val: dict[int, bool] = {}
        for lit in lits:
            v, want = abs(lit), lit < 0  # make lit false
            if v in val and val[v] != want:
                return f"line {lineno}: complementary literals"
            val[v] = want
        conflict = False
        for h in hints:
            if h <= 0:
                return f"line {lineno}: non-RUP hint {h}"
            cl = db.get(h)
            if cl is None:
                return f"line {lineno}: hint {h} is not an active clause"
            free = []
            for lit in cl:
                v = abs(lit)
                if v in val:
                    if val[v] == (lit > 0):
                        return f"line {lineno}: hint {h} is satisfied"
                else:
                    free.append(lit)
            if len(free) == 0:
                conflict = True
                break
            if len(free) > 1:
                return f"line {lineno}: hint {h} is not unit"
            val[abs(free[0])] = free[0] > 0
        if not conflict:
            return f"line {lineno}: hints end without a conflict"
        db[cid] = lits
        last_id = cid
        if not lits:
            return None
    return "proof ends without the empty clause"


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        rec = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return fail(f"cannot read {path}: {exc}")
    if not isinstance(rec, dict):
        return fail("record is not an object")
    n = rec.get("n")
    edges = rec.get("edges")
    if not is_int(n) or n < 1:
        return fail("n must be a positive integer")
    if not isinstance(edges, list) or not edges:
        return fail("edges must be a non-empty list")
    pairs: list[tuple[int, int]] = []
    for e in edges:
        if not (isinstance(e, list) and len(e) == 2 and is_int(e[0]) and is_int(e[1])):
            return fail(f"bad edge {e!r}")
        u, v = e
        if not (0 <= u < v < n):
            return fail(f"edge {e!r} is not u < v within 0..n-1")
        pairs.append((u, v))
    for a, b in zip(pairs, pairs[1:]):
        if not a < b:
            return fail(f"edges not strictly increasing at {a} {b}")
    adj: list[list[int]] = [[] for _ in range(n)]
    for u, v in pairs:
        adj[u].append(v)
        adj[v].append(u)

    if not girth_at_least_6(n, adj):
        return fail("graph has a cycle of length at most 5")

    s = rec.get("orbit_size")
    if s is not None:
        if not is_int(s) or s < 1 or n % s != 0:
            return fail("orbit_size must be a positive divisor of n")
        edge_set = set(pairs)

        def step(v: int) -> int:
            return s * (v // s) + (v + 1) % s

        image = {(min(step(u), step(v)), max(step(u), step(v))) for u, v in pairs}
        if image != edge_set:
            return fail("the cyclic map is not an automorphism")

    lrat = rec.get("lrat")
    sha = rec.get("lrat_sha256")
    if not isinstance(lrat, str) or not lrat or lrat.startswith("/") or not isinstance(sha, str):
        return fail("lrat must be a path relative to the record's folder, with lrat_sha256")
    try:
        raw = gzip.decompress(path.parent.joinpath(lrat).read_bytes())
    except (OSError, EOFError, gzip.BadGzipFile) as exc:
        return fail(f"cannot read proof {lrat}: {exc}")
    if hashlib.sha256(raw).hexdigest() != sha:
        return fail("proof SHA-256 does not match the record")
    try:
        text = raw.decode("ascii")
    except UnicodeDecodeError:
        return fail("proof is not text LRAT")

    clauses = [[3 * v + 1, 3 * v + 2, 3 * v + 3] for v in range(n)]
    for u, v in pairs:
        for c in range(3):
            clauses.append([-(3 * u + c + 1), -(3 * v + c + 1)])
    clauses.append([1])
    try:
        why = check_lrat(clauses, text)
    except ValueError as exc:
        why = f"malformed proof: {exc}"
    if why is not None:
        return fail(f"LRAT proof rejected: {why}")
    print(f"OK: n={n}, {len(pairs)} edges, girth >= 6, no proper 3-colouring (LRAT checked)"
          + (f", Z_{s}-semiregular" if s is not None else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
