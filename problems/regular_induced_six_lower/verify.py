"""Independently re-check the recorded results for regular_induced_six_lower.

Run from the repo root:
    python3 problems/regular_induced_six_lower/verify.py            # the recorded result
    python3 problems/regular_induced_six_lower/verify.py PATH       # another input, e.g. a control

The input is a JSON object with
  "graphs": a list of {"class": "R6" or "Rge6", "n": int, "graph6": str}; each graph must
      decode to n vertices and have no regular induced subgraph on exactly 6 vertices (R6)
      or on 6 or more vertices (Rge6; n <= 22). Empty and complete subgraphs count as regular.
  "refutations" (optional): a list of {"base": {"kind": "c5c5"} or {"kind": "graph6",
      "graph6": str}, "n": int, "lrat": path relative to the input file (".gz" allowed)}.
      The base graph sits on vertices 0..m-1 and n - m vertices are free. This script builds
      its own CNF: one variable per pair with a free end, and for every 6-set meeting the free
      vertices one clause per assignment of its free pairs that makes it regular (so every
      clause holds in every graph of R_6(n) containing the base induced). It then checks the
      LRAT proof (RUP steps with hints) down to the empty clause. Success shows that no graph
      on n vertices in R_6 contains the base graph as an induced subgraph.
Exit 0 only if every entry checks. Integers only; no code from this folder is imported.
"""

from __future__ import annotations

import gzip
import itertools
import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")


def decode(s: str):
    """graph6 -> (n, rows), rows[v] = bitmask of neighbours."""
    if not isinstance(s, str) or not s or not all(63 <= ord(c) <= 126 for c in s):
        raise ValueError("bad graph6 string")
    n = ord(s[0]) - 63
    if n > 62:
        raise ValueError("graph6 long form not supported")
    need = (n * (n - 1) // 2 + 5) // 6
    if len(s) != 1 + need:
        raise ValueError(f"graph6 length {len(s)} does not fit n = {n}")
    bits = []
    for c in s[1:]:
        x = ord(c) - 63
        for sh in (5, 4, 3, 2, 1, 0):
            bits.append((x >> sh) & 1)
    rows = [0] * n
    pos = 0
    for j in range(1, n):
        for i in range(j):
            if bits[pos]:
                rows[i] |= 1 << j
                rows[j] |= 1 << i
            pos += 1
    if any(bits[pos:]):
        raise ValueError("nonzero padding bits")
    return n, rows


def regular(rows, members) -> bool:
    mask = 0
    for v in members:
        mask |= 1 << v
    degs = {bin(rows[v] & mask).count("1") for v in members}
    return len(degs) == 1


def check_r6(n, rows):
    for S in itertools.combinations(range(n), 6):
        if regular(rows, S):
            return f"regular 6-set {S}"
    return None


def check_rge6(n, rows):
    if n > 22:
        return "Rge6 check limited to n <= 22"
    # every subset of size >= 6, as a bitmask
    for mask in range(1 << n):
        c = bin(mask).count("1")
        if c < 6:
            continue
        members = [v for v in range(n) if mask >> v & 1]
        d = bin(rows[members[0]] & mask).count("1")
        if all(bin(rows[v] & mask).count("1") == d for v in members[1:]):
            return f"regular {c}-set {members}"
    return None


def lex_c5c5():
    """C_5[C_5] on (a, b) -> 5a + b: (a,b) ~ (c,d) iff a, c adjacent in C_5, or a = c and
    b, d adjacent in C_5."""
    def c5(x, y):
        return (x - y) % 5 in (1, 4)
    rows = [0] * 25
    for u, v in itertools.permutations(range(25), 2):
        (a, b), (c, d) = divmod(u, 5), divmod(v, 5)
        if c5(a, c) or (a == c and c5(b, d)):
            rows[u] |= 1 << v
    return 25, rows


def build_cnf(m, base_rows, n):
    var = {}
    for j in range(m, n):
        for i in range(j):
            var[(i, j)] = len(var) + 1
    clauses = []
    memo = {}
    for S in itertools.combinations(range(n), 6):
        if S[5] < m:
            continue
        pairs = list(itertools.combinations(S, 2))
        free = [p for p in pairs if p[1] >= m]
        # the free vertices are the largest ones, so the position pattern depends only on
        # how many of S are free; the fixed edges are read off the base graph
        key = (len(free), tuple(base_rows[i] >> j & 1 for (i, j) in pairs if j < m))
        if key not in memo:
            pos = {v: t for t, v in enumerate(S)}
            fixed_rows = [0] * 6
            for (i, j) in pairs:
                if j < m and base_rows[i] >> j & 1:
                    fixed_rows[pos[i]] |= 1 << pos[j]
                    fixed_rows[pos[j]] |= 1 << pos[i]
            free_pos = [(pos[i], pos[j]) for (i, j) in free]
            pats = []
            for vals in itertools.product((0, 1), repeat=len(free)):
                r = list(fixed_rows)
                for (a, b), x in zip(free_pos, vals):
                    if x:
                        r[a] |= 1 << b
                        r[b] |= 1 << a
                if len({bin(x).count("1") for x in r}) == 1:
                    pats.append(vals)
            memo[key] = pats
        for vals in memo[key]:
            clauses.append([-var[p] if b else var[p] for p, b in zip(free, vals)])
    return len(var), clauses


def check_lrat(clauses, nvars, lines):
    db = {i + 1: c for i, c in enumerate(clauses)}
    for line in lines:
        tok = line.split()
        if not tok or tok[0] == "c":
            continue
        cid = int(tok[0])
        if len(tok) > 1 and tok[1] == "d":
            for x in tok[2:-1]:
                db.pop(int(x), None)
            continue
        z = tok.index("0", 1)
        lits = [int(x) for x in tok[1:z]]
        hints = [int(x) for x in tok[z + 1:]]
        if not hints or hints[-1] != 0:
            return f"step {cid}: malformed"
        hints = hints[:-1]
        if any(h <= 0 for h in hints):
            return f"step {cid}: RAT hints not supported"
        if any(abs(x) > nvars for x in lits) or cid in db:
            return f"step {cid}: bad literal or id"
        val = {}
        for x in lits:
            val[abs(x)] = x < 0  # literal false
        conflict = False
        for h in hints:
            c = db.get(h)
            if c is None:
                return f"step {cid}: missing hint {h}"
            unassigned = []
            sat = False
            for x in c:
                v = val.get(abs(x))
                if v is None:
                    unassigned.append(x)
                elif v == (x > 0):
                    sat = True
                    break
            if sat:
                return f"step {cid}: hint {h} satisfied"
            if not unassigned:
                conflict = True
                break
            if len(unassigned) > 1:
                return f"step {cid}: hint {h} not unit"
            u = unassigned[0]
            val[abs(u)] = u > 0
        if not conflict:
            return f"step {cid}: no conflict"
        if not lits:
            return None
        db[cid] = lits
    return "empty clause not derived"


def check_refutation(entry, base_dir: Path):
    if set(entry) != {"base", "n", "lrat"}:
        return "refutation keys"
    base, n = entry["base"], entry["n"]
    if type(n) is not int:
        return "n must be an int"
    if base == {"kind": "c5c5"}:
        m, rows = lex_c5c5()
    elif isinstance(base, dict) and base.get("kind") == "graph6" and set(base) == {"kind", "graph6"}:
        m, rows = decode(base["graph6"])
        bad = check_r6(m, rows)
        if bad:
            return "base graph not in R6: " + bad
    else:
        return "unknown base"
    if not (m < n <= m + 4):
        return "need 1 to 4 free vertices"
    nvars, clauses = build_cnf(m, rows, n)
    name = Path(entry["lrat"])  # proofs/ itself may be a link, as in a claim probe
    p = base_dir.joinpath(name)
    if name.is_absolute() or ".." in name.parts or not p.is_file():
        return f"missing proof {entry['lrat']}"
    opener = gzip.open if p.suffix == ".gz" else open
    with opener(p, "rt") as f:
        return check_lrat(clauses, nvars, f)


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        data = json.loads(path.read_text(), parse_float=lambda s: (_ for _ in ()).throw(ValueError("float")))
    except (ValueError, OSError) as e:
        print(f"FAIL: cannot read {path}: {e}")
        return 1
    if not isinstance(data, dict) or not set(data) <= {"graphs", "refutations", "note"} or not data.get("graphs") and not data.get("refutations"):
        print("FAIL: expected keys graphs / refutations")
        return 1
    seen = set()
    for g in data.get("graphs", []):
        try:
            if not isinstance(g, dict) or set(g) != {"class", "n", "graph6"} or type(g["n"]) is not int:
                raise ValueError("entry keys")
            if g["graph6"] in seen:
                raise ValueError("repeated graph")
            seen.add(g["graph6"])
            n, rows = decode(g["graph6"])
            if n != g["n"]:
                raise ValueError(f"graph has {n} vertices, entry says {g['n']}")
            if g["class"] == "R6":
                bad = check_r6(n, rows)
            elif g["class"] == "Rge6":
                bad = check_rge6(n, rows)
            else:
                raise ValueError("class must be R6 or Rge6")
        except ValueError as e:
            print(f"FAIL: {e}")
            return 1
        if bad:
            print(f"FAIL: {g['graph6'][:12]}...: {bad}")
            return 1
        print(f"ok: n = {n}, {g['class']}")
    for r in data.get("refutations", []):
        try:
            bad = check_refutation(r, path.parent)
        except (ValueError, OSError, KeyError, TypeError) as e:
            bad = str(e)
        if bad:
            print(f"FAIL: refutation {r.get('lrat') if isinstance(r, dict) else r}: {bad}")
            return 1
        print(f"ok: no graph in R_6({r['n']}) contains {r['base']['kind']} base ({r['lrat']})")
    print_claims(data)
    return 0


def print_claims(data: dict) -> None:
    """CLAIM lines for entries that have all passed the checks in main."""
    graphs = [g for g in data.get("graphs", []) if g["class"] == "R6"]
    if graphs:
        print(f"CLAIM: N_6 >= {max(g['n'] for g in graphs) + 1}")
    _, c5c5 = lex_c5c5()
    minus_one = []  # C_5[C_5] with one vertex deleted, the others kept in order
    for x in range(25):
        keep = [i for i in range(25) if i != x]
        minus_one.append([sum(1 << b for b, j in enumerate(keep) if c5c5[i] >> j & 1) for i in keep])
    extended = set()
    for r in data.get("refutations", []):
        base, n = r["base"], r["n"]
        if base["kind"] == "c5c5":
            print(f"CLAIM: no graph in R_6({n}) contains C_5[C_5] as an induced subgraph")
            continue
        m, rows = decode(base["graph6"])
        if m == 24 and rows in minus_one:
            print(f"CLAIM: no graph in R_6({n}) contains C_5[C_5] minus a vertex as an induced subgraph")
        if n == m + 1 and base["graph6"] in {g["graph6"] for g in graphs}:
            extended.add((m, base["graph6"]))
    for m in sorted({m for m, _ in extended}):
        count = sum(1 for k, _ in extended if k == m)
        print(f"CLAIM: none of the {count} recorded graphs of R_6({m}) is an induced subgraph of a graph in R_6({m + 1})")


if __name__ == "__main__":
    raise SystemExit(main())
