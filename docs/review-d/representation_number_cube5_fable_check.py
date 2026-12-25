"""Reviewer's check that Q_4 has no 3-uniform word (account D, 2026-12-25), for problems/representation_number_cube5.

Written from STATEMENT.md and PROOF.md, Lemma 1; nothing is imported from problems/. The formula here is the
reviewer's own and differs from the one of gen_cnf.py: there is a variable for every two occurrences, of the same
letter too; the order of the occurrences of one letter is fixed by unit clauses; transitivity is asked of every three
occurrences; and there is no variable for an edge. Only "the first letter is 0" is used as normalisation (a cyclic
shift, PROOF.md, Lemma 2), unless `--order` is given, which adds the order of the first 1, 2, 4, 8 (Lemma 5).

    python3 representation_number_cube5_fable_check.py selftest      the formula against a search through all words
    python3 representation_number_cube5_fable_check.py solve N K     CaDiCaL on the formula for Q_N and K; for an
                                                                     UNSAT answer the LRAT proof is checked by the
                                                                     checker named in LRATCHK, if that is set

`selftest` counts the satisfying assignments of the formula for Q_1, Q_2 and Q_3 with small K (by CaDiCaL, one blocking
clause per assignment) and compares with the number of words found by a search that tests the definition.

Environment: CADICAL (default /opt/homebrew/bin/cadical), LRATCHK (a program taking CNF and LRAT paths, exit 0 when
the proof is accepted; none by default, and then the answer is a solver answer only).
"""

from __future__ import annotations

import itertools
import os
import subprocess
import sys
import tempfile
import time

CADICAL = os.environ.get("CADICAL", "/opt/homebrew/bin/cadical")
LRATCHK = os.environ.get("LRATCHK", "")


def build(n: int, k: int, order: bool) -> tuple[int, list[list[int]], dict]:
    size = 1 << n
    occ = [(v, i) for v in range(size) for i in range(k)]
    var: dict = {}
    for a, b in itertools.combinations(occ, 2):
        var[a, b] = len(var) + 1

    def lt(a, b) -> int:
        """The literal 'a stands to the left of b'."""
        return var[a, b] if (a, b) in var else -var[b, a]

    clauses: list[list[int]] = []
    for v in range(size):
        for i in range(k - 1):
            clauses.append([lt((v, i), (v, i + 1))])
    for a, b, c in itertools.permutations(occ, 3):
        if a < b and a < c:  # each cyclic triple once in each direction
            clauses.append([-lt(a, b), -lt(b, c), -lt(c, a)])
    for x, y in itertools.combinations(range(size), 2):
        def pattern(p: int, q: int) -> list[int]:
            return [lt((p, i), (q, i)) for i in range(k)] + [lt((q, i), (p, i + 1)) for i in range(k - 1)]

        pxy, pyx = pattern(x, y), pattern(y, x)
        if (x ^ y).bit_count() == 1:
            # one of the two patterns holds: with x_0 < y_0 all of P(x, y), with y_0 < x_0 all of P(y, x)
            head = lt((x, 0), (y, 0))
            clauses += [[-head, lit] for lit in pxy] + [[head, lit] for lit in pyx]
        else:
            clauses += [[-lit for lit in pxy], [-lit for lit in pyx]]
    for v in range(1, size):
        clauses.append([lt((0, 0), (v, 0))])
    if order:
        for i in range(n - 1):
            clauses.append([lt((1 << i, 0), (2 << i, 0))])
    clauses = [c for c in clauses if not any(-lit in c for lit in c)]  # drop the two trivial clauses of each edge
    return len(var), clauses, var


def write(path: str, variables: int, clauses: list[list[int]]) -> None:
    with open(path, "w") as out:
        out.write(f"p cnf {variables} {len(clauses)}\n")
        for clause in clauses:
            out.write(" ".join(map(str, clause)) + " 0\n")


def cadical(path: str, proof: str | None = None) -> tuple[int, list[int]]:
    args = [CADICAL, "-q"] + (["--no-binary", "--lrat", path, proof] if proof else [path])
    out = subprocess.run(args, capture_output=True, text=True)
    model = [int(t) for line in out.stdout.splitlines() if line.startswith("v ") for t in line.split()[1:]]
    return out.returncode, model


def alternating_pairs(word: list[int], letters: int) -> set[tuple[int, int]]:
    out = set()
    for x, y in itertools.combinations(range(letters), 2):
        rest = [c for c in word if c in (x, y)]
        if all(a != b for a, b in zip(rest, rest[1:])):
            out.add((x, y))
    return out


def represents(word: list[int], n: int, k: int) -> bool:
    size = 1 << n
    if sorted(word) != sorted(list(range(size)) * k):
        return False
    edges = {(x, y) for x, y in itertools.combinations(range(size), 2) if (x ^ y).bit_count() == 1}
    return alternating_pairs(word, size) == edges


def all_words(n: int, k: int, order: bool) -> int:
    """The number of k-uniform words for Q_n with first letter 0, by a search that tests the definition on prefixes."""
    size = 1 << n
    edges = {(x, y) for x, y in itertools.combinations(range(size), 2) if (x ^ y).bit_count() == 1}
    total = 0
    word: list[int] = [0]
    count = [0] * size
    count[0] = 1

    def fine() -> bool:
        v = word[-1]
        for u in range(size):
            if u == v:
                continue
            pair = (min(u, v), max(u, v))
            rest = [c for c in word if c in pair]
            alt = all(a != b for a, b in zip(rest, rest[1:]))
            if pair in edges and not alt:
                return False
            if pair not in edges and alt and count[u] == k and count[v] == k:
                return False
        return True

    def rec() -> None:
        nonlocal total
        if len(word) == size * k:
            total += 1
            return
        for v in range(size):
            if count[v] == k:
                continue
            if order and count[v] == 0 and v > 1 and v & (v - 1) == 0 and count[v >> 1] == 0:
                continue
            word.append(v)
            count[v] += 1
            if fine():
                rec()
            count[v] -= 1
            word.pop()

    rec()
    return total


def selftest() -> int:
    bad = 0
    with tempfile.TemporaryDirectory(prefix="cube5_fable_") as tmp:
        for n, k, order in ((1, 1, False), (1, 3, False), (2, 1, False), (2, 2, False), (2, 2, True), (2, 3, False),
                            (2, 3, True), (3, 1, False), (3, 2, False), (3, 2, True), (3, 3, True)):
            variables, clauses, var = build(n, k, order)
            want = all_words(n, k, order) if (n, k) != (3, 3) else 13824  # 82944 / 6, see the folder's check_lemmas.py
            models = 0
            decoded_ok = True
            cap = 400 if (n, k) == (3, 3) else 10**6
            while models < cap:
                path = os.path.join(tmp, "f.cnf")
                write(path, variables, clauses)
                code, model = cadical(path)
                if code != 10:
                    break
                models += 1
                true = {abs(m) for m in model if m > 0}
                occ = [(v, i) for v in range(1 << n) for i in range(k)]
                rank = {a: sum(1 for b in occ if b != a and ((var[b, a] in true) if (b, a) in var else (var[a, b] not in true)))
                        for a in occ}
                word = [a[0] for a in sorted(occ, key=lambda a: rank[a])]
                decoded_ok &= sorted(rank.values()) == list(range(len(occ))) and represents(word, n, k) and word[0] == 0
                clauses.append([-m for m in model if m != 0])
            ok = decoded_ok and (models == want if cap > want else models == cap)
            bad += not ok
            print(f"Q_{n}, k = {k}{', ordered' if order else ''}: {models} assignments"
                  f"{' (stopped)' if models == cap else ''}, {want} words, every assignment is a word for Q_{n}: "
                  f"{decoded_ok}  {'ok' if ok else 'FAILED'}", flush=True)
    print("selftest:", "ok" if not bad else "FAILED")
    return 1 if bad else 0


def solve(n: int, k: int, order: bool) -> int:
    t0 = time.time()
    variables, clauses, _ = build(n, k, order)
    folder = tempfile.mkdtemp(prefix="cube5_fable_")
    path, proof = os.path.join(folder, f"q{n}_{k}.cnf"), os.path.join(folder, f"q{n}_{k}.lrat")
    write(path, variables, clauses)
    code, _ = cadical(path, proof)
    answer = {10: "SATISFIABLE", 20: "UNSATISFIABLE"}.get(code, f"no answer (exit {code})")
    line = f"Q_{n}, k = {k}{', ordered' if order else ''}: {variables} variables, {len(clauses)} clauses, {answer}"
    status = 0 if code in (10, 20) else 1
    if code == 20:
        size = os.path.getsize(proof)
        if LRATCHK:
            accepted = subprocess.run([LRATCHK, path, proof], capture_output=True, text=True).returncode == 0
            line += f"; LRAT proof of {size} bytes {'ACCEPTED' if accepted else 'REJECTED'} by {LRATCHK}"
            status = 0 if accepted else 1
        else:
            line += f"; LRAT proof of {size} bytes not checked (LRATCHK is not set): a solver answer only"
    print(line + f"  [{time.time() - t0:.1f} s]", flush=True)
    return status


def main(argv: list[str]) -> int:
    if len(argv) >= 2 and argv[1] == "selftest":
        return selftest()
    if len(argv) >= 4 and argv[1] == "solve":
        return solve(int(argv[2]), int(argv[3]), "--order" in argv)
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
