"""Tests for problems/representation_number_chessboards: the constructions, the lemmas on examples, and the controls."""

from __future__ import annotations

import json
import random
from itertools import combinations, pairwise
from pathlib import Path

import pytest

from problems.representation_number_chessboards import (
    gen_cnf,
    search,
    verify,
    verify_knight,
)

HERE = Path(__file__).parent


def controls(script: str, kind: str) -> list[Path]:
    return sorted((HERE / "controls" / script / kind).glob("*.json"))


@pytest.mark.parametrize("path", controls("verify", "good"), ids=lambda p: p.name)
def test_good_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize("path", controls("verify", "bad"), ids=lambda p: p.name)
def test_bad_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 1


@pytest.mark.parametrize("path", controls("verify_knight", "good"), ids=lambda p: p.name)
def test_good_knight_controls(path: Path) -> None:
    assert verify_knight.main([str(path)]) == 0


@pytest.mark.parametrize("path", controls("verify_knight", "bad"), ids=lambda p: p.name)
def test_bad_knight_controls(path: Path) -> None:
    assert verify_knight.main([str(path)]) == 1


def represents_rook(word: list[int], m: int, n: int) -> bool:
    for x, y in combinations(range(m * n), 2):
        run = [z for z in word if z in (x, y)]
        same_line = x // n == y // n or x % n == y % n
        if all(a != b for a, b in pairwise(run)) != same_line:
            return False
    return True


def test_words_of_section_3() -> None:
    for m in range(2, 8):
        for n in range(m, 10):
            word = search.rook_word(m, n)
            assert len(word) == (m + (n > m)) * m * n
            assert represents_rook(word, m, n), (m, n)
    assert not represents_rook(search.rook_word(3, 3)[::-1] + search.rook_word(3, 3)[:-1], 3, 3)


def random_word(m: int, n: int, rng: random.Random) -> list[int] | None:
    """The word of a random closed walk (Proposition 8) that meets all classes, then random exchanges of
    neighbours that keep it a representing word."""
    downs, rights = rng.randint(1, 3), rng.randint(1, 4)
    walk = ["D"] * (downs * m) + ["R"] * (rights * n)
    rng.shuffle(walk)
    a = b = 0
    seen, word = set(), []
    for step in walk:
        seen.add((a % m, b % n))
        if step == "R":
            word += [(a + i) % m * n + b % n for i in range(m)]
            b += 1
        else:
            word += [a % m * n + (b + j) % n for j in range(n)]
            a += 1
    if len(seen) < m * n:
        return None
    for _ in range(30):
        i = rng.randrange(len(word) - 1)
        word[i], word[i + 1] = word[i + 1], word[i]
        if not represents_rook(word, m, n):
            word[i], word[i + 1] = word[i + 1], word[i]
    return word


def test_lemmas_on_random_representing_words() -> None:
    rng = random.Random(7)
    tried = 0
    while tried < 40:
        m, n = rng.randint(2, 4), rng.randint(2, 4)
        word = random_word(m, n, rng)
        if word is None:
            continue
        tried += 1
        length = len(word)
        k = length // (m * n)
        periodic = word * (3 + 2 * n)
        # Lemma 2: one cyclic order for all rows, one for all columns
        row_orders = {tuple(x % n for x in word if x // n == r)[:n] for r in range(m)}
        column_orders = {tuple(x // n for x in word if x % n == c)[:m] for c in range(n)}
        assert len({min(o[i:] + o[:i] for i in range(n)) for o in row_orders}) == 1
        assert len({min(o[i:] + o[:i] for i in range(m)) for o in column_orders}) == 1

        def step(p: int, line: str, periodic: list[int] = periodic, n: int = n) -> int:
            x = periodic[p]
            q = p + 1
            while (periodic[q] // n != x // n) if line == "row" else (periodic[q] % n != x % n):
                q += 1
            return q

        corners = set()
        for p in range(length):
            right, down = step(p, "row"), step(p, "column")
            assert step(right, "column") == step(down, "row")  # Lemma 3
            # p = T(a-1, b-1), so T(a, b) = D R (p) and T(a-1, b+n-1) = S(p)
            same = p + 1
            while periodic[same] != periodic[p]:
                same += 1
            if step(right, "column") > same:
                corners.add(periodic[step(right, "column")])
        assert len(corners) == m * n  # Lemma 5
        assert any(l * m + (k - l) * n >= m * n for l in range(1, k))  # Proposition 7


def test_two_ways_to_build_the_knight_formula() -> None:
    import hashlib

    entries = json.loads((HERE / "knight.json").read_text())["refutations"]
    assert {e["cnf_sha256"] for e in entries} == verify_knight.PROVED
    for entry in entries:
        squares = [x for x in range(entry["m"] * entry["n"]) if x not in entry["removed"]]
        variables, clauses, _ = gen_cnf.cnf(squares, entry["n"], entry["k"], entry["first"])
        text = f"p cnf {variables} {len(clauses)}\n" + "".join(" ".join(map(str, c)) + " 0\n" for c in clauses)
        assert hashlib.sha256(text.encode()).hexdigest() == entry["cnf_sha256"]


def alternate(word: list, x: object, y: object) -> bool:
    return all(a != b for a, b in pairwise([z for z in word if z in (x, y)]))


def test_bishop_embeddings_and_words() -> None:
    """PROOF.md, Corollary 9 and the remark after it, for 4 <= m <= n <= 8."""

    def adjacent(x: tuple[int, int], y: tuple[int, int]) -> bool:
        return x != y and (sum(x) == sum(y) or x[0] - x[1] == y[0] - y[1])

    for m in range(4, 9):
        for n in range(m, 9):
            a, b = m // 2, (m + 1) // 2 + 1
            tilted = {(i, j): (i + j, i - j + b - 1) for i in range(a) for j in range(b)}
            assert all(0 <= r < m and 0 <= c < n for r, c in tilted.values())
            for p, q in combinations(tilted, 2):
                assert adjacent(tilted[p], tilted[q]) == (p[0] == q[0] or p[1] == q[1])
            size = (m + n) // 2
            letters = search.rook_word(size, size)
            word = []
            for colour in (0, 1):
                squares = [(r, c) for r in range(m) for c in range(n) if (r + c) % 2 == colour]
                sums, differences = sorted({r + c for r, c in squares}), sorted({r - c for r, c in squares})
                assert max(len(sums), len(differences)) <= size
                name = {sums.index(r + c) * size + differences.index(r - c): (r, c) for r, c in squares}
                assert len(name) == len(squares)
                word += [name[x] for x in letters if x in name]
                path = [(c % 2 ^ colour, c) for c in range(n)]
                assert all(adjacent(x, y) == (y[1] - x[1] == 1) for x, y in combinations(path, 2))
            assert len(word) == size * m * n
            if n <= 6:
                board = [(r, c) for r in range(m) for c in range(n)]
                assert all(alternate(word, x, y) == adjacent(x, y) for x, y in combinations(board, 2))


def test_the_four_cube_sits_in_the_seven_board() -> None:
    steps = ((1, -2), (1, 2), (2, -1), (2, 1))
    squares = []
    for bits in range(16):
        chosen = [s for i, s in enumerate(steps) if bits >> i & 1]
        r, c = sum(s[0] for s in chosen), 3 + sum(s[1] for s in chosen)
        assert 0 <= r < 7 and 0 <= c < 7
        squares.append(r * 7 + c)
    assert len(set(squares)) == 16
    for x, y in combinations(range(16), 2):
        assert verify.adjacent("knight", 7, squares[x], squares[y]) == ((x ^ y).bit_count() == 1)


def test_check_lemmas_from_the_definitions() -> None:
    """PROOF.md's statements on small cases (METHOD.md section 7), and that the check can fail."""
    from problems.representation_number_chessboards import check_lemmas

    assert check_lemmas.main([]) == 0
    assert check_lemmas.main(["--self-test"]) == 0
