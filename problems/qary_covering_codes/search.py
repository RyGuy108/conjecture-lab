"""Search for small q-ary covering codes K_q(n,R) (6 <= q <= 21) and record them.

Run from the repo root:
    uv run python problems/qary_covering_codes/search.py            # rebuild result.json
    uv run python problems/qary_covering_codes/search.py local Q N R M SECONDS SEED OUTPREFIX [INIT|-] [MAXCAND] [ORBIT]

The default run rebuilds result.json from deterministic constructions: a seeded random
search for linear codes over the prime field Z_q whose generator contains the all-ones
word, each checked here with a breadth-first covering count. `local` compiles
covsearch.c with gcc and runs its focused local search (see that file); every code it
writes is a candidate only until verify.py accepts it.

result.json lists codes as {"q", "n", "R", "M", "incumbent", "reproduction", "source",
"code"}; "incumbent" is the best upper bound in Kéri's tables as merged in
github.com/Mapika/coldcase cov/bounds.json (commit 56a8cce) with the improvements of
arXiv:2608.19872.
"""

from __future__ import annotations

import itertools
import json
import random
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
RESULT = HERE / "result.json"

# (q, n, k, R, seed, incumbent): linear [n,k]_q codes (q prime) with covering radius R
# that reproduce the incumbent q^k; found by `linear_code` below.
LINEAR_TARGETS = [
    (7, 7, 3, 3, 1, 343),  # K_7(7,3) <= 343 (Kéri key c: <= K_7(6,2))
    (7, 8, 2, 5, 1, 49),  # K_7(8,5) <= 49 (Kéri key c: <= K_7(7,4))
]


def uncovered_bfs(q: int, n: int, R: int, code: list[tuple[int, ...]]) -> int:
    """Number of words at distance > R from the code: breadth-first search, R layers."""
    seen = bytearray(q**n)
    powers = [q**k for k in range(n)]
    frontier = []
    for w in code:
        x = sum(d * p for d, p in zip(w, powers))
        if not seen[x]:
            seen[x] = 1
            frontier.append(x)
    for _ in range(R):
        nxt = []
        for x in frontier:
            for p in powers:
                low = x - ((x // p) % q) * p
                for v in range(q):
                    y = low + v * p
                    if not seen[y]:
                        seen[y] = 1
                        nxt.append(y)
        frontier = nxt
    return len(seen) - sum(seen)


def span(q: int, gens: list[list[int]]) -> list[tuple[int, ...]]:
    n = len(gens[0])
    words = {
        tuple(sum(c * g[i] for c, g in zip(coef, gens)) % q for i in range(n))
        for coef in itertools.product(range(q), repeat=len(gens))
    }
    return sorted(words)


def linear_code(q: int, n: int, k: int, R: int, seed: int, tries: int = 500) -> list[tuple[int, ...]]:
    """First random [n,k]_q code (generator: all-ones row and k-1 random rows) with
    covering radius <= R, in a seeded order."""
    rng = random.Random(seed)
    for _ in range(tries):
        gens = [[1] * n] + [[rng.randrange(q) for _ in range(n)] for _ in range(k - 1)]
        code = span(q, gens)
        if len(code) == q**k and uncovered_bfs(q, n, R, code) == 0:
            return code
    raise RuntimeError("no linear code found")


def record() -> dict:
    codes = []
    for q, n, k, R, seed, inc in LINEAR_TARGETS:
        code = linear_code(q, n, k, R, seed)
        codes.append(
            {
                "q": q,
                "n": n,
                "R": R,
                "M": len(code),
                "incumbent": inc,
                "reproduction": True,
                "source": f"linear [{n},{k}]_{q} code containing the all-ones word (search.linear_code, seed {seed})",
                "code": [list(w) for w in code],
            }
        )
    return {"codes": codes}


def local(args: list[str]) -> int:
    exe = Path("/tmp") / "covsearch_qary"
    subprocess.run(["gcc", "-O3", "-o", str(exe), str(HERE / "covsearch.c")], check=True)
    return subprocess.run([str(exe), *args], check=False).returncode


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args and args[0] == "local":
        return local(args[1:])
    data = record()
    RESULT.write_text(json.dumps(data, separators=(",", ":")) + "\n")
    for e in data["codes"]:
        print(f"K_{e['q']}({e['n']},{e['R']}) <= {e['M']} (incumbent {e['incumbent']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
