"""Search for short uniform words that represent the n-cube, and for the proofs that none is shorter.

Run from the repo root:
    uv run python problems/representation_number_cube5/search.py            # rebuild result.json
    uv run python problems/representation_number_cube5/search.py N K CYCLES # one symmetric search

A symmetric search looks for a k-uniform word w = u s(u) s^2(u) ... s^(r-1)(u) representing Q_n, where s
is an automorphism of the cube of order r, no letter occurs twice in u, and u begins with the letter 0. CYCLES gives s up to
conjugacy as signed cycles of the coordinates, e.g. "-4 -1 -1" is a 4-cycle with one flip and two flipped
fixed coordinates. The variables are: is letter v in u; does letter v precede letter v' in u; for a pair
of letters and a block, which of them came last. "None" only says that no word of this shape exists.

The lower bounds come from tree.cpp (no SAT solver). verify.py checks both and shares no code with this file.
"""

from __future__ import annotations

import itertools
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).parent
WITNESSES = ((1, 1, (-1,)), (2, 2, (-2,)), (4, 4, (-4,)), (5, 4, (-4, 1)), (6, 4, (-4, -1, -1)))  # Q_3, Q_7 by a product
REFUTATIONS = ((2, 1), (3, 1), (3, 2), (4, 1), (4, 2), (4, 3))


def automorphism(n: int, cycles: tuple[int, ...]) -> tuple[list[int], int]:
    """(image of each coordinate, flip mask): bit i of v moves to bit image[i], then the mask is added."""
    assert sum(abs(c) for c in cycles) == n
    image, flip, base = [0] * n, 0, 0
    for c in cycles:
        size = abs(c)
        for i in range(size):
            image[base + i] = base + (i + 1) % size
        if c < 0:
            flip |= 1 << base
        base += size
    return image, flip


def permutation(n: int, image: list[int], flip: int) -> list[int]:
    return [sum(1 << image[i] for i in range(n) if v >> i & 1) ^ flip for v in range(1 << n)]


def symmetric_word(n: int, k: int, cycles: tuple[int, ...]) -> tuple[list[int], list[int]] | None:
    """(u, w) or None if no word of the shape above exists. Raises ValueError if the lengths do not fit."""
    from pysat.solvers import Solver

    size = 1 << n
    s = permutation(n, *automorphism(n, cycles))
    powers = [list(range(size))]
    while (q := [s[x] for x in powers[-1]]) != powers[0]:
        powers.append(q)
    r = len(powers)
    orbit_sizes = {len({p[v] for p in powers}) for v in range(size)}
    if k * size % r or any(k * o % r for o in orbit_sizes):
        raise ValueError(f"no {k}-uniform word can have a symmetry of order {r} of this type")

    count = 0

    def new() -> int:
        nonlocal count
        count += 1
        return count

    solver = Solver(name="cadical195")
    add = solver.add_clause
    present = [new() for _ in range(size)]
    before = {pair: new() for pair in itertools.combinations(range(size), 2)}

    def lt(a: int, b: int) -> int:
        return before[a, b] if a < b else -before[b, a]

    for a, b, c in itertools.combinations(range(size), 3):
        add([-before[a, b], -before[b, c], before[a, c]])
        add([before[a, b], before[b, c], -before[a, c]])
    # each letter k times: enough for one orbit, since adjacent letters then occur equally often
    orbit = sorted({p[0] for p in powers})
    need = k * len(orbit) // r
    for part in itertools.combinations(orbit, need + 1):
        add([-present[v] for v in part])
    for part in itertools.combinations(orbit, len(orbit) - need + 1):
        add([present[v] for v in part])
    add([present[0]])  # the block is taken to begin with the letter 0
    for v in range(1, size):
        add([lt(0, v)])

    done: set[tuple[int, int]] = set()
    for x, y in itertools.combinations(range(size), 2):
        if (x, y) in done:
            continue
        done |= {(min(p[x], p[y]), max(p[x], p[y])) for p in powers}
        period = next(j for j in range(1, r + 1) if {powers[j % r][x], powers[j % r][y]} == {x, y})
        swapped = powers[period % r][x] != x
        block = [(powers[-j % r][x], powers[-j % r][y]) for j in range(period)]  # their names in u
        if (x ^ y).bit_count() == 1:
            turn = [new() for _ in range(period)]  # x is the next of the two when block j begins
            for j, (a, b) in enumerate(block):
                follow = turn[j + 1] if j + 1 < period else (-turn[0] if swapped else turn[0])
                for t, c, d, f in ((turn[j], a, b, follow), (-turn[j], b, a, -follow)):
                    add([-t, -present[d], present[c]])
                    add([-t, -present[d], lt(c, d)])
                    add([-t, -present[c], present[d], -f])
                    add([-t, -present[d], f])
                    add([-t, present[c], f])
            continue
        last = [(new(), new()) for _ in range(period)]  # last[j][0] implies x came last before block j
        witnesses = []
        for j, (a, b) in enumerate(block):
            for side, c, d in ((0, a, b), (1, b, a)):
                after = last[j + 1][side] if j + 1 < period else last[0][side ^ swapped]
                here, still = new(), new()
                add([-after, here, still])
                add([-here, present[c]])
                add([-here, -present[d], lt(d, c)])
                add([-still, -present[c]])
                add([-still, -present[d]])
                add([-still, last[j][side]])
                twice = new()  # c came last before block j and comes first in it
                witnesses.append(twice)
                add([-twice, last[j][side]])
                add([-twice, present[c]])
                add([-twice, -present[d], lt(c, d)])
        add(witnesses)
    if not solver.solve():
        return None
    true = {lit for lit in solver.get_model() if lit > 0}
    letters = [v for v in range(size) if present[v] in true]
    u = sorted(letters, key=lambda v: sum((lt(a, v) in true) if lt(a, v) > 0 else (-lt(a, v) not in true) for a in letters if a != v))
    return u, [p[v] for p in powers for v in u]


def product_with_edge(word: list[int], n: int, k: int) -> list[int]:
    """Broere and Zantema, Theorem 7: a (k+1)-uniform word for Q_(n+1) from a k-uniform one for Q_n."""
    top = 1 << n
    out: list[int] = []
    seen: dict[int, int] = {}
    for x in word:
        seen[x] = seen.get(x, 0) + 1
        out += [x] if seen[x] == 1 else [x | top, x]
    seen = {}
    for x in word:
        seen[x] = seen.get(x, 0) + 1
        out += {1: [x | top], 2: [x, x | top]}.get(seen[x], [])
    assert len(out) == (k + 1) << (n + 1)
    return out


def tree(n: int, k: int, binary: Path) -> list[int]:
    out = subprocess.run([str(binary), "cube", str(n), str(k)], check=True, capture_output=True, text=True).stdout.split()
    assert out[0] == "TREE", f"Q_{n} has a {k}-uniform word"
    return [int(t) for t in out[1:]]


def main(argv: list[str]) -> int:
    if argv:
        n, k = int(argv[0]), int(argv[1])
        found = symmetric_word(n, k, tuple(int(c) for c in " ".join(argv[2:]).split()))
        print("none of this shape" if found is None else f"u = {found[0]}")
        return 0
    words: list[dict] = []
    for n, k, cycles in WITNESSES:
        found = symmetric_word(n, k, cycles)
        assert found is not None
        image, flip = automorphism(n, cycles)
        words.append({"n": n, "k": k, "image": image, "flip": flip, "block": found[0], "word": found[1]})
        if n in (2, 6):
            words.append({"n": n + 1, "k": k + 1, "word": product_with_edge(found[1], n, k)})
    with tempfile.TemporaryDirectory() as tmp:
        binary = Path(tmp) / "tree"
        subprocess.run(["g++", "-O2", "-o", str(binary), str(HERE / "tree.cpp")], check=True)
        none = [{"n": n, "k": k, "tree": tree(n, k, binary)} for n, k in REFUTATIONS]
    record = {
        "words": words,
        "none": none,
        "at_least": [{"n": n, "value": min(n, 4)} for n in range(1, 7)],
        "least_n_below": 5,
    }
    text = json.dumps(record, separators=(", ", ": "))
    for key in ('"none"', '"at_least"', '"least_n_below"', '{"n"'):
        text = text.replace(key, "\n" + key)
    (HERE / "result.json").write_text(text + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
