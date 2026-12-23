"""Link (a) in miniature: the verify script of the fixture problem in negative_tests.py.

    python verify.py          # unsat.json beside this script
    python verify.py PATH

Input: {"unsat": [entry, ...]} (non-empty). Each entry gives the parameters of one formula
and the SHA-256 of its CNF:

    {"n": N, "cnf_sha256": HEX}                      2-colourings of [1, N] with no
                                                     monochromatic a + b = c
    {"pigeons": P, "holes": H, "cnf_sha256": HEX}    P pigeons in H holes

and may add "claim": "S(2) <= N - 1" (the bound that an unsatisfiable Schur formula for
[1, N] gives). Other keys are not read.

The script rebuilds each CNF from those parameters alone, byte for byte as generate.py in
tests/fixtures/proofs writes it, and requires its SHA-256 to be the recorded one. It does
not look at any proof: that the CNF with this hash is unsatisfiable is link (b).
"""

import hashlib
import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("unsat.json")


def dimacs(comment, variables, clauses):
    lines = [f"c {comment}", f"p cnf {variables} {len(clauses)}"]
    lines += [" ".join(map(str, clause)) + " 0" for clause in clauses]
    return ("\n".join(lines) + "\n").encode("ascii")


def schur(n):
    clauses = []
    for a in range(1, n + 1):
        for b in range(a, n + 1):
            c = a + b
            if c <= n:
                clauses.append(sorted({-a, -b, -c}, key=abs))
                clauses.append(sorted({a, b, c}, key=abs))
    # generate.py's comment line: such a colouring exists exactly when n <= 4
    verdict = "satisfiable" if n <= 4 else "none (S(2) = 4)"
    return dimacs(f"2-colourings of [1,{n}] with no monochromatic a+b=c: {verdict}", n, clauses)


def pigeonhole(pigeons, holes):
    def var(i, j):
        return i * holes + j + 1

    clauses = [[var(i, j) for j in range(holes)] for i in range(pigeons)]
    for j in range(holes):
        for i in range(pigeons):
            for k in range(i + 1, pigeons):
                clauses.append([-var(i, j), -var(k, j)])
    return dimacs(f"{pigeons} pigeons in {holes} holes: unsatisfiable", pigeons * holes, clauses)


def small(value):
    return type(value) is int and 1 <= value <= 64


def check_entry(entry):
    """None when the entry's hash is the hash of the CNF its parameters give, else why not."""
    if not isinstance(entry, dict):
        return "an entry must be a JSON object"
    recorded = entry.get("cnf_sha256")
    if not isinstance(recorded, str) or len(recorded) != 64:
        return "cnf_sha256 must be a SHA-256 in hex"
    if "n" in entry:
        if "pigeons" in entry or "holes" in entry or not small(entry["n"]):
            return "give either n (1 to 64) or pigeons and holes"
        what, cnf = f"n = {entry['n']}", schur(entry["n"])
        claim = f"S(2) <= {entry['n'] - 1}"
    elif small(entry.get("pigeons")) and small(entry.get("holes")):
        what, cnf = f"{entry['pigeons']} pigeons, {entry['holes']} holes", pigeonhole(entry["pigeons"], entry["holes"])
        claim = None
    else:
        return "give either n (1 to 64) or pigeons and holes"
    if "claim" in entry and entry["claim"] != claim:
        gives = repr(claim) if claim else "no claim this script knows"
        return f"{what}: the claim is {entry['claim']!r}, but these parameters give {gives}"
    rebuilt = hashlib.sha256(cnf).hexdigest()
    if rebuilt != recorded:
        return f"{what}: the rebuilt CNF hashes to {rebuilt}, but the record pins {recorded}"
    return None


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else RECORDED
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"verify.py: FAIL: cannot read {path.name}: {exc}", file=sys.stderr)
        return 1
    entries = data.get("unsat") if isinstance(data, dict) else None
    if not isinstance(entries, list) or not entries:
        print(f"verify.py: FAIL: {path.name} must be {{\"unsat\": [entry, ...]}}, not empty", file=sys.stderr)
        return 1
    for number, entry in enumerate(entries, start=1):
        wrong = check_entry(entry)
        if wrong:
            print(f"verify.py: FAIL: {path.name} entry {number}: {wrong}", file=sys.stderr)
            return 1
    print(f"verify.py: {len(entries)} CNF hash(es) rebuilt from the parameters")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
