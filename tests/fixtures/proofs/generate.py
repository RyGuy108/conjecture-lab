"""How the files in this folder were made. They are committed because CI has no SAT solver.

    python3 tests/fixtures/proofs/generate.py          # rewrites the three .cnf files
    cadical --unsat --lrat=true --binary=false -q schur2_n5.cnf schur2_n5.lrat
    cadical --unsat --lrat=true --binary=false -q php_4_3.cnf php_4_3.lrat

(CaDiCaL 3.1.1; run the two cadical commands in this folder.) cake_lpr accepts both proofs.

- schur2_n5.cnf: 2-colourings of [1, 5] with no monochromatic a + b = c. Unsatisfiable,
  because S(2) = 4. Variable i is true when i is in the second colour class.
- schur2_n4.cnf: the same for [1, 4]. Satisfiable (1, 4 | 2, 3), so "S(2) <= 3" is false.
- php_4_3.cnf: four pigeons in three holes. Unsatisfiable; a different formula with its own
  proof, used as "a proof of something else".
"""

from pathlib import Path

HERE = Path(__file__).parent


def schur(n: int) -> list[list[int]]:
    clauses = []
    for a in range(1, n + 1):
        for b in range(a, n + 1):
            c = a + b
            if c <= n:
                clauses.append(sorted({-a, -b, -c}, key=abs))
                clauses.append(sorted({a, b, c}, key=abs))
    return clauses


def pigeonhole(pigeons: int, holes: int) -> tuple[int, list[list[int]]]:
    def var(i: int, j: int) -> int:
        return i * holes + j + 1

    clauses = [[var(i, j) for j in range(holes)] for i in range(pigeons)]
    for j in range(holes):
        for i in range(pigeons):
            for k in range(i + 1, pigeons):
                clauses.append([-var(i, j), -var(k, j)])
    return pigeons * holes, clauses


def write(name: str, variables: int, clauses: list[list[int]], comment: str) -> None:
    lines = [f"c {comment}", f"p cnf {variables} {len(clauses)}"]
    lines += [" ".join(map(str, clause)) + " 0" for clause in clauses]
    (HERE / name).write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    write("schur2_n5.cnf", 5, schur(5), "2-colourings of [1,5] with no monochromatic a+b=c: none (S(2) = 4)")
    write("schur2_n4.cnf", 4, schur(4), "2-colourings of [1,4] with no monochromatic a+b=c: satisfiable")
    write("php_4_3.cnf", *pigeonhole(4, 3), "4 pigeons in 3 holes: unsatisfiable")
