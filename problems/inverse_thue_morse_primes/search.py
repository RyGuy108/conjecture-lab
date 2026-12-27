"""Count the states of the automata of the inverse generalized Thue-Morse sequences for p = 3, 5, 7, and find the words that PROOF.md needs.

Run from the repo root: uv run python problems/inverse_thue_morse_primes/search.py [OUT]

A state in W is a polynomial of degree at most p - 1 in z, given by its coefficients. The operators L_r come from formula (6) of PROOF.md;
verify.py computes them again from X = z + z^2 - z^(p+1).
"""

from __future__ import annotations

import json
import sys
from functools import cache
from itertools import product
from math import comb
from pathlib import Path

import numpy as np

COUNTED = (3, 5, 7)
WORDS = (5, 11)

Poly = tuple[int, ...]


def y_power(p: int, e: int) -> Poly:
    """(1 - z)^e with p coefficients"""
    return tuple((-1) ** j * comb(e, j) % p for j in range(p))


@cache
def matrix(p: int, r: int) -> tuple[Poly, ...]:
    """Row i holds L_r(z^i), by formula (6)."""
    rows = []
    for i in range(p):
        if i <= r and 2 * r - i <= p - 1:
            rows.append(tuple(comb(p - 1 - r, r - i) * c % p for c in y_power(p, p - 1 - 2 * r + i)))
        elif i >= 2 * r + 1:
            rows.append(tuple(comb(p - 1 - r, p + r - i) * c % p for c in (0, *y_power(p, i - 1 - 2 * r)[:-1])))
        else:
            rows.append((0,) * p)
    return tuple(rows)


def apply(p: int, r: int, g: Poly) -> Poly:
    rows = matrix(p, r)
    return tuple(sum(a * row[j] for a, row in zip(g, rows, strict=True)) % p for j in range(p))


def entries(p: int) -> list[Poly]:
    """The states of W that follow the start and the two cycles, up to sign."""

    def pad(*g: int) -> Poly:
        return tuple(x % p for x in g) + (0,) * (p - len(g))

    out = [tuple(pow(i, -1, p) * x % p for x in apply(p, i - 1, pad(1))) for i in range(2, p)]
    h = pad(1)
    for k in range(1, p + 1):
        h = apply(p, 0, h)
        out += [apply(p, i, h) for i in range(1, p)]
        out += [apply(p, i, pad(0, -k, 1)) for i in range(1, p)]
    return [tuple(-x % p for x in g) for g in out]


def count_nonzero_states(p: int) -> int:
    """States of W reached from the entries, without 0."""
    weights = p ** np.arange(p)
    seen = np.zeros(p**p, dtype=bool)
    front = np.unique(np.array(entries(p)) @ weights)
    steps = [np.array(matrix(p, r)) for r in range(p)]
    while len(front):
        seen[front] = True
        digits = front[:, None] // weights % p
        after = np.unique(np.concatenate([(digits @ step % p) @ weights for step in steps]))
        front = after[~seen[after]]
    return int(seen.sum()) - int(seen[0])


def reset_word(p: int) -> list[int]:
    """A shortest word that sends every state, the start and the cycles included, to 0: it does so if its first letter leaves the start and
    the cycles, and the word sends W and the entries to 0."""
    basis = [tuple(int(i == j) for j in range(p)) for i in range(p)]
    for length in range(1, 9):
        for word in product(range(p), repeat=length):
            if word[0] in (0, p - 1):
                continue
            images = basis
            for r in word:
                images = [apply(p, r, g) for g in images]
            later = entries(p)
            for r in word[1:]:
                later = [apply(p, r, g) for g in later]
            if not any(map(any, images)) and not any(map(any, later)):
                return list(word)
    raise RuntimeError("no word found")


def words_to_quadratics(p: int) -> list[list[int]]:
    """For k = 0, ..., p - 1 a word (first letter applied first) that sends 1 to a multiple of z(z - k)."""

    def scaled(g: Poly) -> Poly:
        lead = next(x for x in reversed(g) if x)
        return tuple(x * pow(lead, -1, p) % p for x in g)

    n = (p - 1) // 2
    one = (1,) + (0,) * (p - 1)
    found = {one: []}
    front = [one]
    goals = [(0, -k % p, 1) + (0,) * (p - 3) for k in range(p)]
    while not all(g in found for g in goals):
        after = []
        for g in front:
            for r in (n - 1, n, n + 1):
                image = apply(p, r, g)
                if any(image) and scaled(image) not in found:
                    found[scaled(image)] = [*found[g], r]
                    after.append(scaled(image))
        front = after
    return [found[g] for g in goals]


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    out = Path(args[0]) if args else Path(__file__).with_name("result.json")
    automata = []
    for p in COUNTED:
        core = count_nonzero_states(p)
        automata.append({"p": p, "states": core + 2 * p + 2, "core": core, "reset_word": reset_word(p)})
        print(automata[-1])
    words = [{"p": p, "words": words_to_quadratics(p)} for p in WORDS]
    out.write_text(json.dumps({"automata": automata, "quadratics": words}) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
