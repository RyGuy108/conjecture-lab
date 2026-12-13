"""SAT evidence for the upper bound R3(a) <= N(a) = a^3 + a^2 + 23a + 1.

Run from the repo root (needs the `cadical` binary on PATH, e.g. Ubuntu's `cadical` package):

    python3 problems/rado_three_colour_b11/sat_upper.py 17 18 31      # solve, check, record
    LRAT_CHECK=/path/to/drat-trim/lrat-check python3 ...sat_upper.py 17   # also run lrat-check
    python3 problems/rado_three_colour_b11/sat_upper.py --core 17     # integers in the refutation

For each a this writes the CNF "every 3-colouring of {1, ..., N(a)} avoids a monochromatic
a*x + 11*y = 11*z" (x, y, z not necessarily distinct), runs CaDiCaL with an LRAT proof,
re-checks that proof with check_lrat.py (our own small checker) and, when LRAT_CHECK names it,
with lrat-check from drat-trim (github.com/marijnheule/drat-trim), and records the results in
sat_upper.json. Proofs are not committed: CaDiCaL is deterministic,
so the recorded command, solver version and SHA-256 sums regenerate them.

Encoding: variable 3(i-1)+c+1 means "i has colour c". Since gcd(a, 11) = 1, a solution has
x = 11k and z = y + a*k. One clause per integer says it has a colour; for each solution and
colour, one clause forbids it in that colour. The last clause gives 1 colour 0 (colours are
interchangeable, so this loses no generality).
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).parent
RECORD = HERE / "sat_upper.json"
B = 11


def conjectured_value(a: int) -> int:
    return a**3 + a**2 + (2 * B + 1) * a + 1


def solutions(a: int, n: int):
    """Every (x, y, z) in [1, n]^3 with a*x + 11*y = 11*z, for gcd(a, 11) = 1."""
    for k in range(1, n // B + 1):
        for y in range(1, n - a * k + 1):
            yield B * k, y, y + a * k


def clauses(a: int, n: int):
    var = lambda i, c: 3 * (i - 1) + c + 1  # noqa: E731
    for i in range(1, n + 1):
        yield (var(i, 0), var(i, 1), var(i, 2))
    for sol in solutions(a, n):
        members = sorted(set(sol))
        for c in range(3):
            yield tuple(-var(i, c) for i in members)
    yield (var(1, 0),)


def clause_count(a: int, n: int) -> int:
    triples = sum(n - a * k for k in range(1, n // B + 1) if n - a * k > 0)
    return n + 3 * triples + 1


def write_cnf(a: int, n: int, path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "w", encoding="ascii") as f:
        def put(line: str) -> None:
            f.write(line)
            h.update(line.encode())
        put(f"p cnf {3 * n} {clause_count(a, n)}\n")
        for cl in clauses(a, n):
            put(" ".join(map(str, cl)) + " 0\n")
    return h.hexdigest()


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def solve(a: int) -> dict:
    n = conjectured_value(a)
    with tempfile.TemporaryDirectory() as tmp:
        cnf, proof = Path(tmp) / "f.cnf", Path(tmp) / "f.lrat"
        cnf_sha = write_cnf(a, n, cnf)
        start = time.time()
        rc = subprocess.run(
            ["cadical", "-q", "--lrat=true", "--binary=false", str(cnf), str(proof)],
            stdout=subprocess.DEVNULL, check=False).returncode
        seconds = round(time.time() - start)
        entry = {"a": a, "n": n, "result": {10: "SAT", 20: "UNSAT"}.get(rc, f"exit {rc}"),
                 "solver_seconds": seconds, "cnf_sha256": cnf_sha}
        if rc == 20:
            entry["lrat_sha256"] = sha256(proof)
            check = subprocess.run(
                [sys.executable, str(HERE / "check_lrat.py"), str(cnf), str(proof)],
                capture_output=True, text=True, check=False)
            entry["lrat_checked"] = check.returncode == 0
            if os.environ.get("LRAT_CHECK"):
                trim = subprocess.run([os.environ["LRAT_CHECK"], str(cnf), str(proof)],
                                      capture_output=True, text=True, check=False)
                entry["drat_trim_lrat_check"] = (trim.returncode == 0
                                                 and "c VERIFIED" in trim.stdout.splitlines())
    return entry


def core_integers(a: int) -> list[int]:
    """Integers appearing in the original clauses that the LRAT refutation uses."""
    n = conjectured_value(a)
    with tempfile.TemporaryDirectory() as tmp:
        cnf, proof = Path(tmp) / "f.cnf", Path(tmp) / "f.lrat"
        write_cnf(a, n, cnf)
        subprocess.run(["cadical", "-q", "--lrat=true", "--binary=false", str(cnf), str(proof)],
                       stdout=subprocess.DEVNULL, check=False)
        hints, first, empty = {}, None, None
        for line in open(proof, encoding="ascii"):
            t = line.split()
            if t[1] == "d":
                continue
            cid, z = int(t[0]), t.index("0", 1)
            first = cid if first is None else first
            hints[cid] = [abs(int(h)) for h in t[z + 1:-1]]
            empty = cid if z == 1 else empty
        used, stack, seen = set(), [empty], set()
        while stack:
            c = stack.pop()
            if c not in seen:
                seen.add(c)
                (used.add(c) if c < first else stack.extend(hints[c]))
        return sorted({(abs(lit) - 1) // 3 + 1 for i, cl in enumerate(clauses(a, n), 1)
                       if i in used for lit in cl})


def main(argv: list[str]) -> int:
    if argv[:1] == ["--core"]:
        for a in map(int, argv[1:]):
            core = core_integers(a)
            print(f"a = {a}: {len(core)} integers:", *core)
        return 0
    version = subprocess.run(["cadical", "--version"], capture_output=True, text=True).stdout.strip()
    trim_commit = os.environ.get("DRAT_TRIM_COMMIT")
    record = json.loads(RECORD.read_text()) if RECORD.exists() else {"b": B, "runs": []}
    for a in map(int, argv):
        entry = solve(a) | {"cadical": version}
        if "drat_trim_lrat_check" in entry and trim_commit:
            entry["drat_trim_commit"] = trim_commit
        print(json.dumps(entry))
        record["runs"] = sorted([r for r in record["runs"] if r["a"] != a] + [entry],
                                key=lambda r: r["a"])
        RECORD.write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
