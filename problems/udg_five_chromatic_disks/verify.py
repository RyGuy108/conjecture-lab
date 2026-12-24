"""Independently re-check the claimed result: 5-chromatic unit-distance graphs in small disks.

Run from the repo root:
    uv run python problems/udg_five_chromatic_disks/verify.py            # the recorded result
    uv run python problems/udg_five_chromatic_disks/verify.py PATH       # another input, e.g. a control

The record (JSON) gives points in K = Q(√3, √5, √11): each point is 16 integers a_0..a_15
and equals (x, y) / denominator with x = sum a_m b_m, y = sum a_{8+m} b_m over the basis
b = (1, √3, √5, √15, √11, √33, √55, √165). It also gives a closed disk (rational centre and
radius), an edge list, a triangle, a 5-colouring, and an LRAT refutation of 4-colourability.

This script checks, with integers only:
  1. the points are distinct;
  2. every point p satisfies |p - c|^2 <= r^2 (exact sign of an element of K, decided by
     integer square-root bounds refined until the sign is certain);
  3. every listed edge joins two points at distance exactly 1 (|p - q|^2 = 1 in K);
  4. the triangle's three edges are listed; the 5-colouring is proper (so chi <= 5);
  5. when an LRAT proof is supplied (--proof PATH, or a "file" entry next to the record) and
     its SHA-256 matches the record: the 4-colouring CNF built here from the edge list
     (colouring_cnf, fixed clause order, triangle colours built in) is refuted by that proof,
     checked by the small RUP checker below, so chi >= 5. Without a proof this step is
     skipped and the output says so.
With step 5, the listed graph is a 5-chromatic unit-distance graph (a subgraph of the
unit-distance graph on its points) inside the stated closed disk.

Usage: verify.py [RECORD] [--proof PROOF.lrat]

The LRAT checker is written here and is not an established checker (drat-trim, cake_lpr);
see RESULT.md for how the claim words this.
Exit 0 only if every check passes. Does not import search.py or other code in problems/.
"""

from __future__ import annotations

import gzip
import hashlib
import json
import math
import sys
from fractions import Fraction
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
PRIMES = (3, 5, 11)
RADICAND = [math.prod(p for k, p in enumerate(PRIMES) if m >> k & 1) for m in range(8)]


class Bad(Exception):
    pass


def need(cond, msg):
    if not cond:
        raise Bad(msg)


def is_int(v):
    return type(v) is int


def mul(a, b):
    """Product in K of two integer coordinate vectors over the basis above."""
    out = [0] * 8
    for i in range(8):
        if a[i]:
            for j in range(8):
                if b[j]:
                    c = a[i] * b[j]
                    for k in range(3):
                        if (i & j) >> k & 1:
                            c *= PRIMES[k]
                    out[i ^ j] += c
    return out


def sign(v):
    """Exact sign of sum v_m * sqrt(RADICAND[m]) for integers v_m."""
    if not any(v):
        return 0
    scale = 1 << 20
    while True:
        lo = hi = 0
        for c, d in zip(v, RADICAND):
            if c == 0:
                continue
            s = math.isqrt(c * c * d * scale * scale)  # floor(|c| sqrt(d) scale)
            exact = s * s == c * c * d * scale * scale
            if c > 0:
                lo += s
                hi += s if exact else s + 1
            else:
                lo -= s if exact else s + 1
                hi -= s
        if lo > 0:
            return 1
        if hi < 0:
            return -1
        scale *= scale  # nonzero element of K: refining always ends (basis is independent)


def parse_proof(data: bytes):
    for line in data.decode("ascii").splitlines():
        t = line.split()
        if not t or t[0] == "c":
            continue
        need(all(x.lstrip("-").isdigit() for x in t), "non-integer token in proof")
        if t[1] == "d":
            need(t[-1] == "0", "deletion line not 0-terminated")
            yield ("d", int(t[0]), [int(x) for x in t[2:-1]], None)
        else:
            nums = [int(x) for x in t]
            z = nums.index(0, 1)
            need(nums[-1] == 0 and len(nums) > z + 1, "addition line malformed")
            yield ("a", nums[0], nums[1:z], nums[z + 1:-1])


def check_lrat(clauses, data: bytes):
    db = {i + 1: cl for i, cl in enumerate(clauses)}
    last = len(clauses)
    for kind, cid, lits, hints in parse_proof(data):
        if kind == "d":
            for h in lits:
                db.pop(h, None)
            continue
        need(cid > last, "clause id not increasing")
        last = cid
        need(len(set(lits)) == len(lits), "repeated literal")
        assigned = {-x for x in lits}  # literals made true by assuming the clause false
        need(not any(-x in assigned for x in assigned), "tautology")
        conflict = False
        for h in hints:
            need(h > 0, "RAT hints are not accepted")
            need(h in db, "hint refers to a missing clause")
            free = []
            for x in db[h]:
                need(x not in assigned, "hint clause is satisfied")
                if -x not in assigned:
                    free.append(x)
            if not free:
                conflict = True
                break
            need(len(free) == 1, "hint clause is not unit")
            assigned.add(free[0])
        need(conflict, "hints do not reach a conflict")
        if not lits:
            return True
        db[cid] = lits
    return False


def colouring_cnf(n, edges, tri):
    """4-colouring CNF with the triangle's colours 0, 1, 2 built in (no unit clauses).

    Variable 4v + c + 1 means "vertex v has colour c". Triangle vertices get no clauses; a
    vertex adjacent to tri[k] may not take colour k; edges touching the triangle are left
    out. Any proper 4-colouring, with colours renamed so tri gets 0, 1, 2, satisfies it, so
    a refutation shows the graph has no proper 4-colouring.
    """
    ts = set(tri)
    banned = [set() for _ in range(n)]
    for i, j in edges:
        if j in ts:
            banned[i].add(tri.index(j))
        if i in ts:
            banned[j].add(tri.index(i))
    clauses = [[4 * v + c + 1 for c in range(4) if c not in banned[v]]
               for v in range(n) if v not in ts]
    for i, j in edges:
        if i not in ts and j not in ts:
            for c in range(4):
                clauses.append([-(4 * i + c + 1), -(4 * j + c + 1)])
    return clauses


def check(path: Path, proof_path: Path | None = None) -> str:
    rec = json.loads(path.read_text(encoding="utf-8"))
    need(isinstance(rec, dict), "record is not an object")
    for key in ("denominator", "disk", "points", "edges", "triangle", "five_colouring", "proof"):
        need(key in rec, f"missing key {key}")
    den = rec["denominator"]
    need(is_int(den) and den > 0, "bad denominator")
    pts = rec["points"]
    need(isinstance(pts, list) and pts, "no points")
    for p in pts:
        need(isinstance(p, list) and len(p) == 16 and all(map(is_int, p)), "bad point")
    n = len(pts)
    need(len({tuple(p) for p in pts}) == n, "repeated point")

    disk = rec["disk"]
    (cxn, cxd), (cyn, cyd) = disk["centre"]
    rn, rd = disk["radius"]
    need(all(map(is_int, (cxn, cxd, cyn, cyd, rn, rd))), "disk entries must be integers")
    need(cxd > 0 and cyd > 0 and rd > 0 and rn > 0, "bad disk")
    # scale everything by L = den * cxd * cyd * rd so the centre and radius are integral
    L = den * cxd * cyd * rd
    f = L // den
    cx, cy = cxn * L // cxd, cyn * L // cyd  # exact: cxd and cyd divide L
    r2 = (rn * L // rd) ** 2
    on_circle = 0
    for p in pts:
        x = [a * f for a in p[:8]]
        y = [a * f for a in p[8:]]
        x[0] -= cx
        y[0] -= cy
        d2 = [u + v for u, v in zip(mul(x, x), mul(y, y))]
        d2[0] -= r2
        sg = sign(d2)
        need(sg <= 0, "point outside the disk")
        on_circle += sg == 0

    edges = rec["edges"]
    need(isinstance(edges, list), "bad edges")
    seen = set()
    for e in edges:
        need(isinstance(e, list) and len(e) == 2 and all(map(is_int, e)), "bad edge")
        i, j = e
        need(0 <= i < j < n, "edge out of range or not ordered")
        need((i, j) not in seen, "repeated edge")
        seen.add((i, j))
        dx = [a - b for a, b in zip(pts[i][:8], pts[j][:8])]
        dy = [a - b for a, b in zip(pts[i][8:], pts[j][8:])]
        d2 = [u + v for u, v in zip(mul(dx, dx), mul(dy, dy))]
        need(d2 == [den * den] + [0] * 7, f"edge {i}-{j} is not of length exactly 1")

    tri = rec["triangle"]
    need(isinstance(tri, list) and len(tri) == 3 and all(map(is_int, tri)), "bad triangle")
    a, b, c = sorted(tri)
    need(a != b != c and {(a, b), (a, c), (b, c)} <= seen, "triangle edges not listed")

    col = rec["five_colouring"]
    need(isinstance(col, list) and len(col) == n, "bad colouring length")
    need(all(is_int(k) and 0 <= k < 5 for k in col), "colour out of range")
    need(all(col[i] != col[j] for i, j in seen), "5-colouring is not proper")

    pr = rec["proof"]
    need(isinstance(pr, dict) and isinstance(pr.get("sha256"), str), "bad proof entry")
    note = "LRAT proof not supplied: non-4-colourability NOT checked (see RESULT.md)"
    if proof_path is None and "file" in pr:  # a proof committed next to the record
        proof_path = path.parent.joinpath(pr["file"])
    if proof_path is not None:
        raw = proof_path.read_bytes()
        need(hashlib.sha256(raw).hexdigest() == pr["sha256"], "proof hash mismatch")
        data = gzip.decompress(raw) if proof_path.suffix == ".gz" else raw
        need(check_lrat(colouring_cnf(n, edges, tri), data), "proof does not refute 4-colourability")
        note = "no 4-colouring (LRAT refutation checked)"

    if "claimed" in rec:
        cl = rec["claimed"]
        need(cl.get("vertices") == n and cl.get("edges") == len(edges), "claimed counts differ")
    where = "strictly inside" if on_circle == 0 else f"{on_circle} on the boundary of"
    inside = "strictly inside" if on_circle == 0 else "inside or on"
    print(f"CLAIM: there is a unit-distance graph on {n} points with {len(edges)} edges, {inside} the disk of "
          f"centre ({Fraction(cxn, cxd)},{Fraction(cyn, cyd)}) and radius {Fraction(rn, rd)}, that has a proper 5-colouring")
    return f"{n} vertices, {len(edges)} unit edges, {where} the closed disk centre ({cxn}/{cxd}, " \
           f"{cyn}/{cyd}) radius {rn}/{rd}; 5-colouring proper; {note}"


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    proof = None
    if "--proof" in args:
        k = args.index("--proof")
        proof = Path(args[k + 1])
        del args[k:k + 2]
    path = Path(args[0]) if args else RECORDED
    try:
        msg = check(path, proof)
    except (Bad, KeyError, TypeError, ValueError, OSError) as exc:
        print(f"verify.py: REJECT {path}: {exc}", file=sys.stderr)
        return 1
    print(f"verify.py: OK {path}: {msg}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
