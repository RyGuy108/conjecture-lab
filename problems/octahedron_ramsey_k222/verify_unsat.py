"""Rebuild the 17 K_30 CNFs whose LRAT proofs were checked, and compare with unsat.json.

Run from the repo root:
    uv run python problems/octahedron_ramsey_k222/verify_unsat.py            # unsat.json
    uv run python problems/octahedron_ramsey_k222/verify_unsat.py PATH       # another record
    uv run python problems/octahedron_ramsey_k222/verify_unsat.py --write DIR  # write the CNFs

The CNFs (built here in plain Python, independently of c/gen.c; true = red):

* "cyclic<p>x<k>": colourings of K_30 invariant under the permutation that rotates k blocks
  of p consecutive vertices and fixes the rest (TYPES lists the 16 pairs). A variable is the
  colour of one orbit of edges. Every copy of K_{2,2,2} gives two clauses: not all its
  variables red, not all blue. build_prime says which copies suffice.
* "paley29_extension": one-vertex extensions of the Paley colouring of K_29 (red iff i - j
  is a nonzero square mod 29). Variable i + 1 (i = 0..28) is the colour of edge {i, 29}.
  For each copy through vertex 29 whose 8 edges inside Z_29 are all red (all blue), the
  clause says its 4 edges at 29 are not all red (not all blue). Copies avoiding 29 are
  Paley-only and have none (checked here too).

CNF text is canonical: literals of a clause sorted by variable, clauses sorted and unique,
header "p cnf V C". Exit 0 only if every rebuilt CNF has the SHA-256 recorded in the record
and the record states that an LRAT checker accepted a proof for each. Proofs kept in proofs/
are re-checked here with this script's own plain LRAT checker, after checking their size and
SHA-256 against the record. For the larger ones (EXTERNAL) this script checks no proof: it
only ties the CNF hash to the cycle type, and `conjecture-lab check-proofs` runs cake_lpr on
the stored proof of that hash (proofs/manifest.json). A built-in
control checks that the same builder, run on Z_29 without the extra vertex, is satisfied by
the Paley colouring and falsified by a flipped one.
"""

from __future__ import annotations

import hashlib
import json
import sys
from itertools import combinations
from pathlib import Path

RECORDED = Path(__file__).with_name("unsat.json")
P = 29
SQUARES = {(x * x) % P for x in range(1, P)}


def dist(i: int, j: int) -> int:
    d = (i - j) % P
    return min(d, P - d)


def splits(six: tuple[int, ...]):
    """The 15 ways to split 6 vertices into 3 unordered pairs, as lists of 3 pairs."""
    first, rest = six[0], six[1:]
    for k in range(5):
        partner = rest[k]
        others = rest[:k] + rest[k + 1 :]
        x = others[0]
        for m in range(1, 4):
            y = others[m]
            z = [others[t] for t in range(1, 4) if t != m]
            yield [(first, partner), (x, y), (z[0], z[1])]


def cross_edges(parts) -> list[tuple[int, int]]:
    out = []
    for i in range(3):
        for j in range(i + 1, 3):
            for u in parts[i]:
                for v in parts[j]:
                    out.append((u, v))
    return out


def canonical(nvars: int, clauses: set[tuple[int, ...]]) -> str:
    lines = [f"p cnf {nvars} {len(clauses)}"]
    for c in sorted(clauses):
        lines.append(" ".join(str(x) for x in c) + " 0")
    return "\n".join(lines) + "\n"


def clause(lits) -> tuple[int, ...]:
    return tuple(sorted(set(lits), key=lambda x: (abs(x), x)))


PAIRS15 = list(combinations(range(6), 2))


def split_index_lists() -> list[list[int]]:
    """For each of the 15 splits of positions 0..5 into pairs, the indices (into PAIRS15)
    of its 12 cross-part pairs."""
    out = []
    for parts in splits(tuple(range(6))):
        out.append(sorted(PAIRS15.index(tuple(sorted(e))) for e in cross_edges(parts)))
    return out


SPLIT_IDX = split_index_lists()


def build_prime(p: int, k: int, n: int) -> tuple[int, set[tuple[int, ...]]]:
    """Orbit CNF for colourings of K_n invariant under sigma, which rotates each block
    [j*p, (j+1)*p) for j < k (i -> next in its block, cyclically) and fixes k*p..n-1.

    Each edge orbit under <sigma> is numbered by the rank of its least member (as a sorted
    pair) among all orbits. Every orbit of copies either meets a cycle, and then, with j the
    least cycle it meets, has a member through vertex j*p that avoids cycles below j; or it
    lies inside the fixed vertices. So those copies suffice."""

    def sig(v: int) -> int:
        if v >= k * p:
            return v
        j = v // p
        return j * p + (v - j * p + 1) % p

    rep = {}
    for u, v in combinations(range(n), 2):
        best = (u, v)
        a, b = u, v
        for _ in range(p - 1):
            a, b = sig(a), sig(b)
            best = min(best, (min(a, b), max(a, b)))
        rep[(u, v)] = best
    ids = {r: i + 1 for i, r in enumerate(sorted(set(rep.values())))}
    V = [[0] * n for _ in range(n)]
    for (u, v), r in rep.items():
        V[u][v] = V[v][u] = ids[r]
    sets: set[tuple[int, ...]] = set()

    def add(six: tuple[int, ...]) -> None:
        E = [V[six[x]][six[y]] for x, y in PAIRS15]
        for idx in SPLIT_IDX:
            sets.add(tuple(sorted({E[i] for i in idx})))

    for j in range(k):
        start = j * p
        for five in combinations(range(start + 1, n), 5):
            add((start,) + five)
    for six in combinations(range(k * p, n), 6):
        add(six)
    clauses = set()
    for t in sets:
        clauses.add(tuple(-x for x in t))
        clauses.add(t)
    return len(ids), clauses


def paley_red(u: int, v: int) -> bool:
    return (u - v) % P in SQUARES


def build_extension() -> tuple[int, set[tuple[int, ...]]]:
    clauses: set[tuple[int, ...]] = set()
    for five in combinations(range(P), 5):
        for parts in splits((P,) + five):
            inner = [(u, v) for u, v in cross_edges(parts) if P not in (u, v)]
            at29 = [u if v == P else v for u, v in cross_edges(parts) if P in (u, v)]
            assert len(inner) == 8 and len(at29) == 4
            cols = {paley_red(u, v) for u, v in inner}
            if cols == {True}:
                clauses.add(clause(-(x + 1) for x in at29))
            elif cols == {False}:
                clauses.add(clause(x + 1 for x in at29))
    return P, clauses


def paley_has_copy() -> bool:
    """True if the Paley colouring of K_29 has a monochromatic copy (it must not)."""
    adj = {True: [set() for _ in range(P)], False: [set() for _ in range(P)]}
    for u, v in combinations(range(P), 2):
        c = paley_red(u, v)
        adj[c][u].add(v)
        adj[c][v].add(u)
    for g in adj.values():
        for b, b2 in combinations(range(P), 2):
            com = g[b] & g[b2]
            for c, c2 in combinations(sorted(com), 2):
                if len(com & g[c] & g[c2]) >= 2:
                    return True
    return False


def satisfied(clauses: set[tuple[int, ...]], assign: dict[int, bool]) -> bool:
    return all(any(assign[abs(x)] == (x > 0) for x in c) for c in clauses)


def self_test() -> str | None:
    nv, cl = build_prime(P, 1, P)
    paley = {d: (d in SQUARES) for d in range(1, 15)}
    if not satisfied(cl, paley):
        return "Paley colouring does not satisfy the Z_29 orbit CNF"
    flipped = dict(paley)
    flipped[1] = not flipped[1]
    if satisfied(cl, flipped):
        return "flipped Paley colouring satisfies the Z_29 orbit CNF"
    if paley_has_copy():
        return "Paley colouring of K_29 has a monochromatic copy"
    return None


# prime-order cycle types (p, k): k cycles of length p, the other 30 - k*p vertices fixed
TYPES = (
    (29, 1), (23, 1), (19, 1), (17, 1), (13, 1), (13, 2), (11, 1), (11, 2),
    (7, 1), (7, 2), (7, 3), (7, 4), (5, 5), (5, 4), (5, 3), (5, 2),
)


def lrat_check(cnf_text: str, proof_text: str) -> str | None:
    """Plain LRAT check (RUP steps with hints only; RAT steps are rejected). Returns an
    error, or None when the proof derives the empty clause. Clause ids 1..C are the CNF's
    clauses in file order."""
    db: dict[int, tuple[int, ...]] = {}
    lines = cnf_text.splitlines()
    ncl = len(lines) - 1
    used = set()
    for ln in proof_text.splitlines():
        tok = ln.split()
        if len(tok) > 1 and tok[1] != "d":
            used.update(int(x) for x in tok[1:] if 0 < int(x) <= ncl)
    for idx in sorted(used):  # only original clauses that the proof mentions are loaded
        lits = [int(x) for x in lines[idx].split()]
        if not lits or lits[-1] != 0:
            return f"bad CNF line {idx}"
        db[idx] = tuple(lits[:-1])
    for ln in proof_text.splitlines():
        tok = ln.split()
        if not tok:
            continue
        cid = int(tok[0])
        if tok[1] == "d":
            for x in tok[2:-1]:
                db.pop(int(x), None)
            continue
        nums = [int(x) for x in tok[1:]]
        z = nums.index(0)
        lits, hints = nums[:z], nums[z + 1 :]
        if not hints or hints[-1] != 0:
            return f"step {cid}: malformed"
        hints = hints[:-1]
        if any(h <= 0 for h in hints):
            return f"step {cid}: RAT hints not supported"
        assign = {-x for x in lits}
        conflict = False
        for h in hints:
            if h not in db:
                return f"step {cid}: hint {h} not live"
            if any(x in assign for x in db[h]):
                return f"step {cid}: hint {h} is satisfied, not unit"
            free = [x for x in db[h] if -x not in assign]
            if len(free) == 0:
                conflict = True
                break
            if len(free) > 1:
                return f"step {cid}: hint {h} is not unit"
            assign.add(free[0])
        if not conflict:
            return f"step {cid}: hints do not reach a conflict"
        db[cid] = tuple(lits)
        if not lits:
            return None
    return "proof ends without the empty clause"


# the small one first, so that a bad record of it fails at once
NAMES = ["paley29_extension"] + [f"cyclic{p}x{k}" for p, k in TYPES]
# instances whose LRAT proofs (0.4 MB to 352 MB) are not in the repo; for these the script
# rebuilds and hashes the CNF only, and cake_lpr checks the proof stored for that hash
EXTERNAL = {
    "cyclic7x1", "cyclic7x2", "cyclic7x3", "cyclic7x4", "cyclic5x5", "cyclic5x4", "cyclic5x3",
    "cyclic5x2",
}


def build_one(name: str) -> str:
    if name == "paley29_extension":
        nv, cl = build_extension()
    else:
        p, k = (int(x) for x in name[len("cyclic") :].split("x"))
        nv, cl = build_prime(p, k, 30)
    return canonical(nv, cl)


def check_structure(data: object) -> str | None:
    """Checks that need no CNF: fields, stated results, proof files and their hashes."""
    if not isinstance(data, dict) or not isinstance(data.get("instances"), dict):
        return "record has no instances object"
    inst = data["instances"]
    if set(inst) != set(NAMES):
        return f"instances must be exactly {sorted(NAMES)}"
    for name in NAMES:
        rec = inst[name]
        if not isinstance(rec, dict):
            return f"{name}: not an object"
        if rec.get("result") != "UNSAT" or rec.get("lrat_check") != "accepted":
            return f"{name}: record must say UNSAT with lrat_check accepted"
        if type(rec.get("lrat_bytes")) is not int or not isinstance(rec.get("lrat_sha256"), str):
            return f"{name}: LRAT size and SHA-256 missing"
        if type(rec.get("cnf_clauses")) is not int or not isinstance(rec.get("cnf_sha256"), str):
            return f"{name}: CNF size and SHA-256 missing"
        if len(rec["lrat_sha256"]) != 64:
            return f"{name}: LRAT SHA-256 malformed"
        if rec.get("lrat_file") == "external":
            if name not in EXTERNAL:
                return f"{name}: only {sorted(EXTERNAL)} may keep their proof outside the repo"
            continue
        proof = Path(__file__).parent.joinpath(str(rec.get("lrat_file", "")))
        if not proof.is_file():
            return f"{name}: LRAT file {proof} missing"
        pbytes = proof.read_bytes()
        if len(pbytes) != rec["lrat_bytes"] or hashlib.sha256(pbytes).hexdigest() != rec["lrat_sha256"]:
            return f"{name}: LRAT file does not match its recorded size and SHA-256"
    return None


def check_instance(name: str, rec: dict, text: str) -> str | None:
    sha = hashlib.sha256(text.encode()).hexdigest()
    if rec["cnf_sha256"] != sha:
        return f"{name}: CNF SHA-256 {sha} does not match the record"
    if rec["cnf_clauses"] != text.count("\n") - 1:
        return f"{name}: clause count does not match"
    if rec["lrat_file"] == "external":
        return None  # proof too large for the repo; the stored one is checked by check-proofs
    proof = Path(__file__).parent.joinpath(rec["lrat_file"]).read_text()
    err = lrat_check(text, proof)
    if err:
        return f"{name}: LRAT proof rejected by the in-script checker: {err}"
    return None


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args and args[0] == "--write":
        out = Path(args[1])
        out.mkdir(parents=True, exist_ok=True)
        for name in NAMES:
            text = build_one(name)
            out.joinpath(f"{name}.cnf").write_text(text)
            print(name, hashlib.sha256(text.encode()).hexdigest(), text.count("\n") - 1)
        return 0
    path = Path(args[0]) if args else RECORDED
    try:
        data = json.loads(path.read_text())
    except (json.JSONDecodeError, OSError) as e:
        print(f"REJECT {path}: {e}")
        return 1
    err = check_structure(data)
    if err is None:
        err = self_test()
    if err is None:
        for name in NAMES:
            err = check_instance(name, data["instances"][name], build_one(name))
            if err:
                break
    if err:
        print(f"REJECT {path}: {err}")
        return 1
    print(
        f"OK {path}: all {len(NAMES)} CNFs rebuilt and match the record; the "
        f"{len(NAMES) - len(EXTERNAL)} in-repo LRAT proofs re-check here; the "
        f"proofs of the other {len(EXTERNAL)} are not checked by this script"
    )
    print_claims(data["instances"])
    return 0


def print_claims(instances: dict) -> None:
    """One CLAIM line per statement that the checked cycle types cover."""
    types = {tuple(int(x) for x in name[len("cyclic") :].split("x")) for name in instances if name.startswith("cyclic")}
    colouring = "2-colouring of K_30 without a monochromatic K_{2,2,2}"
    least = None
    for p in (q for q in range(30, 1, -1) if all(q % d for d in range(2, q))):
        if not all((p, k) in types for k in range(1, 30 // p + 1)):
            break
        least = p
    if least is not None:
        print(f"CLAIM: no {colouring} has an automorphism of prime order {least} or more")
    fives = sorted(k for p, k in types if p == 5)
    if fives:
        print(
            f"CLAIM: no {colouring} is invariant under a permutation made of k 5-cycles and 30 - 5k "
            f"fixed points, for k in {', '.join(map(str, fives))}"
        )
    if "paley29_extension" in instances:
        print(f"CLAIM: the Paley colouring of K_29 has no one-vertex extension to a {colouring}")


if __name__ == "__main__":
    raise SystemExit(main())
