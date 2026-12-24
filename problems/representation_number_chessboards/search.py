"""Build result.json: words for rook and knight graphs, and case trees for the small rook lower bounds.

Run from the repo root: uv run python problems/representation_number_chessboards/search.py

Rook words are written by the rule of PROOF.md, Section 3. Knight words were found with CaDiCaL on the CNF of
gen_cnf.py and are kept in knight_words.json (`search.py --knight` finds them again; another solver version may
find other ones; the 8 x 8 board takes minutes). The trees come from tree.cpp, which uses no SAT solver.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).parent
KNIGHTS = ((5, 5, 3), (8, 8, 4), (4, 7, 3))
REFUTATIONS = ((2, 2, 1), (2, 3, 2), (3, 4, 3), (4, 5, 4))


def rook_word(m: int, n: int) -> list[int]:
    """The word of the walk (R^(m-1) D)^m if n = m, and (R^(n-1) D)^m R^m if n > m."""
    walk = ("R" * (m - 1) + "D") * m if m == n else ("R" * (n - 1) + "D") * m + "R" * m
    a = b = 0
    word: list[int] = []
    for step in walk:
        if step == "R":
            word += [(a + i) % m * n + b for i in range(m)]
            b = (b + 1) % n
        else:
            word += [a * n + (b + j) % n for j in range(n)]
            a = (a + 1) % m
    return word


def knight_words() -> list[dict]:
    from pysat.solvers import Solver

    sys.path.insert(0, str(HERE))
    import gen_cnf

    out = []
    for m, n, k in KNIGHTS:
        squares = [r * n + c for r in range(m) for c in range(n)]
        _, clauses, lt = gen_cnf.cnf(squares, n, k, m // 2 * n + n // 2)
        with Solver(name="cadical195", bootstrap_with=clauses) as solver:
            assert solver.solve()
            true = {lit for lit in solver.get_model() if lit > 0}
        events = [(x, i) for x in squares for i in range(k)]

        def before(a: tuple[int, int], b: tuple[int, int], true: set[int] = true, lt: gen_cnf.Compare = lt) -> bool:
            if a[0] == b[0]:
                return a[1] < b[1]
            return lt(a, b) in true if lt(a, b) > 0 else -lt(a, b) not in true

        word = sorted(events, key=lambda e: sum(before(f, e) for f in events if f != e))
        out.append({"board": "knight", "m": m, "n": n, "k": k, "word": [x for x, _ in word]})
    return out


def main(argv: list[str]) -> int:
    if argv == ["--knight"]:
        (HERE / "knight_words.json").write_text("[\n" + ",\n".join(map(json.dumps, knight_words())) + "\n]\n")
    words = [
        {"board": "rook", "m": m, "n": n, "k": m + (n > m), "word": rook_word(m, n)}
        for m in range(2, 7)
        for n in range(m, m + 3)
    ]
    small, large, narrow = json.loads((HERE / "knight_words.json").read_text())
    part = [x // 8 * 6 + x % 8 for x in large["word"] if x // 8 < 5 and x % 8 < 6]  # deleting letters keeps the rest right
    words += [small, {"board": "knight", "m": 5, "n": 6, "k": 4, "word": part}, large]
    four = [x for x in large["word"] if x < 32]  # the first four rows
    words += [narrow, {"board": "knight", "m": 4, "n": 8, "k": 4, "word": four}]
    none = []
    with tempfile.TemporaryDirectory() as tmp:
        binary = str(Path(tmp) / "tree")
        subprocess.run(["g++", "-O2", "-o", binary, str(HERE / "tree.cpp")], check=True)
        for m, n, k in REFUTATIONS:
            run = subprocess.run([binary, "rook", str(m), str(n), str(k)], check=True, capture_output=True, text=True)
            out = run.stdout.split()
            assert out[0] == "TREE"
            none.append({"board": "rook", "m": m, "n": n, "k": k, "tree": [int(t) for t in out[1:]]})
    lower = [(2, 2, 2), (2, 3, 3), (3, 3, 3), (3, 4, 4), (4, 4, 4), (4, 5, 5)]
    record = {
        "words": words,
        "none": none,
        "at_least": [{"board": "rook", "m": m, "n": n, "value": v} for m, n, v in lower],
    }
    text = json.dumps(record)
    for key in ('"none"', '"at_least"', '{"board"'):
        text = text.replace(key, "\n" + key)
    (HERE / "result.json").write_text(text + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
