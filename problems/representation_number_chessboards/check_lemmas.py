"""Small-case check of PROOF.md from the definitions (METHOD.md, section 7).

Run from the repo root:
    uv run python problems/representation_number_chessboards/check_lemmas.py              # every statement
    uv run python problems/representation_number_chessboards/check_lemmas.py --self-test  # the check can fail

Nothing here uses a formula of the proof to produce the objects it tests. The representing words of the small
rook graphs come from a backtracking search over all words (`all_words`), which uses the definition only: a letter
is refused when it would make two adjacent letters repeat, and a full word is kept when every pair of letters
alternates exactly when it is adjacent. For Rook_{2,2} (k = 2, 3), Rook_{2,3} (k = 3) and Rook_{2,4} (k = 3) these
are all representing words that begin with the square 0, so words of every kind and not only the words of
Section 3. On each of them the counting functions N_x, the relations <_t, the maps R, D, S, the table T and the
corners are computed as they are defined, and Lemmas 0 to 6, (1), (2) and the chain of Proposition 7 are compared
with them. The lower bound of Theorem 1 is compared with the same search on the boards where it ends.

The two programs of Section 6 are the subject of Lemmas 12 and 13, so gen_cnf.py and verify.py are loaded for
those two tests and for nothing else.

Not reached: Theorem 1 for boards larger than the ones named in `main`; Proposition 10's two formulas (they are
checked outside CI); that Knight_{4,4} has no 2-uniform word (cited in the proof).
"""

from __future__ import annotations

import json
import random
import sys
from itertools import combinations, permutations, product
from pathlib import Path

HERE = Path(__file__).parent
MUTANT = ""  # in the self-test: the name of one statement that is replaced by a wrong one
COUNT: dict[str, list[int]] = {}  # statement -> [cases, failures]


def claim(name: str, ok: bool) -> None:
    entry = COUNT.setdefault(name, [0, 0])
    entry[0] += 1
    entry[1] += not ok


def wrong(name: str) -> bool:
    return name == MUTANT


# ---------------------------------------------------------------- the definitions


def alternate(word: list[int] | tuple[int, ...], x: int, y: int) -> bool:
    rest = [a for a in word if a in (x, y)]
    return all(a != b for a, b in zip(rest, rest[1:], strict=False))


def represents(word: list[int] | tuple[int, ...], adj: list[list[bool]], k: int) -> bool:
    """`word` is k-uniform over 0 .. len(adj)-1 and two letters alternate exactly when they are adjacent."""
    nv = len(adj)
    places: list[list[int]] = [[] for _ in range(nv)]
    for p, x in enumerate(word):
        if not 0 <= x < nv:
            return False
        places[x].append(p)
    if any(len(q) != k for q in places):
        return False
    for x, y in combinations(range(nv), 2):
        merged = sorted([(p, x) for p in places[x]] + [(p, y) for p in places[y]])
        if all(a[1] != b[1] for a, b in zip(merged, merged[1:], strict=False)) != adj[x][y]:
            return False
    return True


def graph(squares: list[tuple[int, int]], rule: str) -> list[list[bool]]:
    def adjacent(a: tuple[int, int], b: tuple[int, int]) -> bool:
        if a == b:
            return False
        if rule == "rook":
            return a[0] == b[0] or a[1] == b[1]
        if rule == "bishop":
            return a[0] + a[1] == b[0] + b[1] or a[0] - a[1] == b[0] - b[1]
        if rule == "king":
            return max(abs(a[0] - b[0]), abs(a[1] - b[1])) == 1
        return sorted((abs(a[0] - b[0]), abs(a[1] - b[1]))) == [1, 2]

    return [[adjacent(a, b) for b in squares] for a in squares]


def board(m: int, n: int) -> list[tuple[int, int]]:
    return [(r, c) for r in range(m) for c in range(n)]


def all_words(adj: list[list[bool]], k: int, first: int | None = None, cap: int = 0) -> list[tuple[int, ...]] | None:
    """All k-uniform words that represent the graph, optionally only those that begin with `first`.
    None when more than `cap` prefixes were visited (cap = 0: no limit)."""
    nv = len(adj)
    count = [0] * nv
    last = [[-1] * nv for _ in range(nv)]  # last[a][b], a < b: which of the two letters came last
    broken = [[False] * nv for _ in range(nv)]  # the two letters no longer alternate
    word: list[int] = []
    out: list[tuple[int, ...]] = []
    nodes = 0

    def visit() -> bool:
        nonlocal nodes
        nodes += 1
        if cap and nodes > cap:
            return False
        if len(word) == nv * k:
            if all(broken[x][y] != adj[x][y] for x in range(nv) for y in range(x + 1, nv)):
                out.append(tuple(word))
            return True
        for x in range(nv):
            if count[x] == k or (first is not None and not word and x != first):
                continue
            undo: list[tuple[int, int, int]] = []
            fits = True
            for y in range(nv):
                if y == x:
                    continue
                a, b = (x, y) if x < y else (y, x)
                if last[a][b] == x:
                    if adj[x][y]:  # the factor xx: x and y can never alternate in a longer word
                        fits = False
                        break
                    if not broken[a][b]:
                        undo.append((a, b, -2))
                        broken[a][b] = True
                else:
                    undo.append((a, b, last[a][b]))
                    last[a][b] = x
            if fits:
                count[x] += 1
                # x is used up; a non-adjacent y that alternates with x so far and has at most one copy left
                # (which would come after the last x) can no longer repeat, so the two would alternate
                stuck = count[x] == k and any(
                    y != x and not adj[x][y] and not broken[min(x, y)][max(x, y)] and count[y] >= k - 1 for y in range(nv)
                )
                if not stuck:
                    word.append(x)
                    alive = visit()
                    word.pop()
                else:
                    alive = True
                count[x] -= 1
            else:
                alive = True
            for a, b, old in undo:
                if old == -2:
                    broken[a][b] = False
                else:
                    last[a][b] = old
            if not alive:
                return False
        return True

    return out if visit() else None


# ---------------------------------------------------------------- Sections 1 and 2 on one representing word


def structure(w: tuple[int, ...], m: int, n: int, k: int, deep: bool) -> None:
    """Lemmas 0 to 6, (1), (2) and Proposition 7 for a k-uniform word w that represents Rook_{m,n} (square r*n + c)."""
    nv, length = m * n, len(w)
    adj = graph(board(m, n), "rook")
    lo, hi = -length, 2 * length

    def W(t: int) -> int:  # the periodic word, W_1 ... W_L = w
        return w[(t - 1) % length]

    # N_x(t): the number of x at 1 .. t for t >= 0, and the rule N(t) - N(t-1) = [W_t = x] below 0
    N = [[0] * (hi - lo + 1) for _ in range(nv)]
    for x in range(nv):
        for t in range(1, hi + 1):
            N[x][t - lo] = N[x][t - 1 - lo] + (W(t) == x)
        for t in range(0, lo, -1):
            N[x][t - 1 - lo] = N[x][t - lo] - (W(t) == x)

    def nxt(t: int, x: int) -> int:  # the first position after t that holds x
        t += 1
        while W(t) != x:
            t += 1
        return t

    def before(t: int, x: int, p: int) -> bool:  # x <_t p
        return nxt(t, x) < nxt(t, p)

    for x, y in combinations(range(nv), 2):
        values = {N[x][i] - N[y][i] for i in range(hi - lo + 1)}
        in_w, in_W = alternate(w, x, y), alternate(w * 3, x, y)
        claim("Lemma 0: alternate in w, in W, and N_x - N_y has two values", in_w == in_W == (len(values) == 2))
        claim("Lemma 0: otherwise at least three values", in_w or len(values) >= (4 if wrong("lemma0") else 3))
        if adj[x][y]:
            for a, b in ((x, y), (y, x)):
                diff = [N[a][i] - N[b][i] for i in range(hi - lo + 1)]
                low, high = min(diff), max(diff)
                for t in range(length):
                    first = before(t, a, b) != wrong("eq1")
                    here = diff[t - lo]
                    claim("(1)", (0 <= low - here and high - here <= 1) if first else (-1 <= low - here and high - here <= 0))

    for r, r2 in permutations(range(m), 2):
        for c, c2 in permutations(range(n), 2):
            x, y, p, q = r * n + c, r2 * n + c2, r * n + c2, r2 * n + c
            for t in range(length if deep else 3):
                left = before(t, x, p) + before(t, p, y)
                right = before(t, x, q) + (before(t, y, q) if wrong("lemma1") else before(t, q, y))
                claim("Lemma 1 (rectangle rule)", left == right)

    # Lemma 2
    def cyclic(order: tuple[int, ...]) -> tuple[int, ...]:
        i = order.index(min(order))
        return order[i:] + order[:i]

    rows = [[W(t) % n for t in range(1, 2 * length + 1) if W(t) // n == r] for r in range(m)]
    columns = [[W(t) // n for t in range(1, 2 * length + 1) if W(t) % n == c] for c in range(n)]
    for lines, size in ((rows, n), (columns, m)):
        for line in lines:
            claim("Lemma 2: a line repeats one cyclic order", all(line[i] == line[i + size] for i in range(len(line) - size)) and len(set(line[:size])) == size)
        if wrong("lemma2"):
            claim("Lemma 2: the same order for all lines", len({tuple(line[:size]) for line in lines}) == 1)
        else:
            claim("Lemma 2: the same cyclic order for all lines", len({cyclic(tuple(line[:size])) for line in lines}) == 1)

    # the maps R, D, S and their inverses, as defined before (2)
    def step(p: int, same, direction: int = 1) -> int:
        x = W(p)
        p += direction
        while not same(W(p), x):
            p += direction
        return p

    def R(p: int, d: int = 1) -> int:
        return step(p, lambda a, b: a // n == b // n, d)

    def D(p: int, d: int = 1) -> int:
        return step(p, lambda a, b: a % n == b % n, d)

    def S(p: int, d: int = 1) -> int:
        return step(p, lambda a, b: a == b, d)

    def power(f, e: int, p: int) -> int:
        for _ in range(abs(e)):
            p = f(p, 1 if e > 0 else -1)
        return p

    for p in range(1, length + 1):
        claim("(2): R^n = D^m = S", power(R, n - wrong("eq2"), p) == power(D, m, p) == S(p))
        claim("(2): S^k(p) = p + L", power(S, k, p) == p + length)
        claim("Lemma 3: RD = DR", R(D(p)) == D(R(R(p)) if wrong("lemma3") else R(p)))

    # the names of rows and columns after the renaming, and T(i, j) = D^i R^j (p_0) with p_0 = 1
    row_name = {W(power(D, i, 1)) // n: i for i in range(m)}
    column_name = {W(power(R, j, 1)) % n: j for j in range(n)}
    claim("the renaming is a bijection", len(row_name) == m and len(column_name) == n)
    table: dict[tuple[int, int], int] = {}

    def T(i: int, j: int) -> int:
        if (i, j) not in table:
            table[i, j] = power(D, i, power(R, j, 1))
        return table[i, j]

    tau = (m, n) if wrong("lemma4b") else (m, -n)
    span_i, span_j = range(-m, 2 * m + 1), range(-n, (k + 1) * n + 1)
    for i, j in product(span_i, span_j):
        x = W(T(i, j))
        claim("Lemma 4(a): the letter at T(i, j)", (row_name[x // n], column_name[x % n]) == (i % m, j % n))
        claim("Lemma 4(a): T increases in i and in j", T(i, j) < T(i + 1, j) and T(i, j) < T(i, j + 1))
        claim("Lemma 4(b): T(u + tau) = T(u)", T(i + tau[0], j + tau[1]) == T(i, j))
        claim("Lemma 4(c): T(i, j + n) = S(T(i, j))", T(i, j + n) == S(T(i, j)))
        claim("Lemma 4(c): T(i, j + kn) = T(i, j) + L", T(i, j + k * n) == T(i, j) + length)
    seen: dict[int, tuple[int, int]] = {}
    for i, j in product(span_i, span_j):
        if T(i, j) in seen:
            a, b = seen[T(i, j)]
            claim("Lemma 4(b): equal values differ by a multiple of tau", (i - a) % m == 0 and (i - a) * (-n) == (j - b) * m)
        else:
            seen[T(i, j)] = (i, j)
    claim("Lemma 4(b): every position is a value of T", all(p in seen for p in range(1, length + 1)))

    def corner(a: int, b: int) -> bool:
        return T(a, b) > T(a - 1, b + n - 1 + wrong("lemma5"))

    base = [(a, b) for a in range(m) for b in range(k * n)]
    for a, b in base:
        claim("corners are kept by tau and by (0, kn)", corner(a, b) == corner(a + m, b - n) == corner(a, b + k * n))
    corners = [u for u in base if corner(*u)]
    claim("Lemma 5: every class contains a corner", len({(a % m, b % n) for a, b in corners}) == m * n)

    if deep:
        tests = base if wrong("lemma6") else corners
        for a, b in tests:
            for e, f in product(range(a - m, a + 2 * m), range(b - 2 * n, b + 2 * n)):
                if T(e, f) >= T(a, b):
                    claim("Lemma 6", any(e + l * m >= a and f - l * n >= b for l in range(-4, 5)))

    # Proposition 7: the chain of corners in one period, moved by multiples of tau
    if not corners:
        return
    q0 = corners[0]
    period = sorted(
        {T(a, b): (a, b) for a in range(m) for b in range(-2 * k * n, 3 * k * n) if corner(a, b) and T(q0[0], q0[1]) <= T(a, b) < T(q0[0], q0[1]) + length}.items()
    )
    chain = [u for _, u in period] + [(q0[0], q0[1] + k * n)]
    claim("Proposition 7: the corners of a period meet all classes", len({(a % m, b % n) for a, b in chain}) == m * n and len(chain) - 1 >= m * n)
    here, moved = q0, [q0]
    for a, b in chain[1:]:
        shifts = [l for l in range(-3 * k - 3, 3 * k + 4) if a + l * m >= here[0] and b - l * n >= here[1]]
        claim("Proposition 7: the next corner can be moved above the last one", bool(shifts))
        if not shifts:
            return
        here = (a + shifts[0] * m, b - shifts[0] * n)
        claim("Proposition 7: each step raises the sum of the coordinates", sum(here) > sum(moved[-1]))
        moved.append(here)
    l = (here[0] - q0[0]) // m
    claim("Proposition 7: the end is q_0 + (lm, (k - l)n) with 1 <= l <= k - 1", here == (q0[0] + l * m, q0[1] + (k - l) * n) and 1 <= l <= k - 1)
    claim("Proposition 7: lm + (k - l)n >= mn", l * m + (k - l) * n >= m * n + wrong("prop7"))


# ---------------------------------------------------------------- Section 3


def walk_word(m: int, n: int, steps: str) -> tuple[list[int], list[tuple[int, int]], bool]:
    """The word of a walk, its points, and whether the pointers of all rows and columns are (b, a) at each point."""
    a = b = 0
    word: list[int] = []
    points = [(0, 0)]
    row_pointer, column_pointer = [0] * m, [0] * n
    pointers = True
    for s in steps:
        if (s == "R") != wrong("prop8"):
            block = [((a + i) % m, b % n) for i in range(m)]
        else:
            block = [(a % m, (b + i) % n) for i in range(n)]
        for r, c in block:  # pointer: the column (row) after the last one read in this row (column)
            word.append(r * n + c)
            row_pointer[r], column_pointer[c] = (c + 1) % n, (r + 1) % m
        a, b = (a, b + 1) if s == "R" else (a + 1, b)
        points.append((a, b))
        pointers &= all(p == b % n for p in row_pointer) and all(p == a % m for p in column_pointer)
    return word, points, pointers


def theorem_walk(m: int, n: int) -> tuple[str, int]:
    if m == n:
        return ("R" * (m - 1) + "D") * m, m
    return ("R" * (n - 1) + "D") * m + ("" if wrong("thm") else "R" * m), m + 1


def section_3() -> None:
    for m, n, l, h in [(2, 2, 1, 1), (2, 2, 1, 2), (2, 2, 2, 1), (2, 3, 1, 2), (2, 3, 2, 1), (3, 3, 1, 2), (3, 3, 2, 1), (2, 4, 1, 2), (3, 4, 1, 3)]:
        adj = graph(board(m, n), "rook")
        for downs in combinations(range(l * m + h * n), l * m):
            steps = "".join("D" if i in downs else "R" for i in range(l * m + h * n))
            word, points, pointers = walk_word(m, n, steps)
            claim("Proposition 8: the word is (l + h)-uniform", sorted(word) == sorted(list(range(m * n)) * (l + h)))
            if len({(a % m, b % n) for a, b in points}) == m * n:
                claim("Proposition 8: the pointers at (a, b) are b and a", pointers)
                claim("Proposition 8: the word represents Rook", represents(word, adj, l + h))
    for m in range(2, 7):
        for n in range(m, 8):
            steps, k = theorem_walk(m, n)
            word, points, _ = walk_word(m, n, steps)
            claim("Theorem 1, upper bound: the walk meets all classes", len({(a % m, b % n) for a, b in points}) == m * n)
            claim("Theorem 1, upper bound: the word is k-uniform and represents", represents(word, graph(board(m, n), "rook"), k))
    printed = "00 10 20 | 01 11 21 | 02 00 01 | 12 22 02 | 10 20 00 | 11 12 10 | 21 01 11 | 22 02 12 | 20 21 22"
    example = [int(s[0]) * 3 + int(s[1]) for s in printed.replace("|", " ").split()]
    claim("the printed example for m = n = 3", example == walk_word(3, 3, theorem_walk(3, 3)[0])[0] and represents(example, graph(board(3, 3), "rook"), 3))
    for m in range(2, 13):  # the remark after Theorem 1
        for n in range(m, 13):
            value = m if m == n else m + 1
            for l, h in product(range(1, 15), repeat=2):
                if l * m + h * n >= m * n:
                    claim("remark: lm + hn >= mn gives l + h >= the value of Theorem 1", l + h >= value)


def lower_bound(quick: bool = False) -> dict[tuple[int, int, int], list[tuple[int, ...]]]:
    """All representing words that begin with the square 0, for the small boards; none below the value of Theorem 1."""
    found = {}
    boards = [(2, 2, 1), (2, 2, 2), (2, 2, 3), (2, 3, 1), (2, 3, 2), (2, 3, 3), (2, 4, 1), (2, 4, 2), (2, 4, 3), (3, 3, 1), (3, 3, 2)]
    for m, n, k in boards[:6] if quick else boards:
        words = all_words(graph(board(m, n), "rook"), k, first=0)
        assert words is not None
        found[m, n, k] = words
        value = (m if m == n else m + 1) + wrong("value")
        claim("Theorem 1: a k-uniform word exists exactly when k is at least the value (boards of the search)", bool(words) == (k >= value))
    return found


# ---------------------------------------------------------------- Section 4


def embeds(small: list[list[bool]], big: list[list[bool]]) -> bool:
    """Is `small` an induced subgraph of `big`?"""
    image: list[int] = []

    def place() -> bool:
        i = len(image)
        if i == len(small):
            return True
        for v in range(len(big)):
            if v not in image and all(big[v][image[j]] == small[i][j] for j in range(i)):
                image.append(v)
                if place():
                    return True
                image.pop()
        return False

    return place()


def section_4() -> None:
    for m in range(4, 8):
        for n in range(m, 8):
            a, b = m // 2, (m + 1) // 2 + 1
            squares = [(i + j, i - j + b - 1) for i in range(a) for j in range(b)]
            claim("Corollary 9: the squares lie on the board and are different", len(set(squares)) == a * b and all(0 <= r < m and 0 <= c < n for r, c in squares))
            claim("Corollary 9: they induce Rook_{a,b}", graph(squares, "bishop") == graph([(i, j) for i in range(a) for j in range(b)], "rook"))
            q = (m + n) // 2 - wrong("cor9")
            steps, k = theorem_walk(q, q)
            rook_word = walk_word(q, q, steps)[0]
            word: list[int] = []
            fits = True
            for colour in (0, 1):
                cells = [s for s in board(m, n) if (s[0] + s[1]) % 2 == colour]
                sums, differences = sorted({r + c for r, c in cells}), sorted({r - c for r, c in cells})
                fits &= len(sums) <= q and len(differences) <= q
                if not fits:
                    break
                image = {sums.index(r + c) * q + differences.index(r - c): r * n + c for r, c in cells}
                claim("Corollary 9: a colour class is an induced subgraph of Rook_{q,q}", len(image) == len(cells) and graph(cells, "bishop") == graph([divmod(v, q) for v in image], "rook"))
                word += [image[v] for v in rook_word if v in image]
            claim("Corollary 9: sums and differences of a class take at most q values", fits)
            if fits:
                claim("Corollary 9: the product of the two words is q-uniform and represents Bishop", represents(word, graph(board(m, n), "bishop"), q))
    for m, n in [(2, 2), (2, 3), (3, 3), (2, 4), (3, 4)]:
        claim("remark: Bishop_{m,n} is not an induced subgraph of Rook_{n,n}", not embeds(graph(board(m, n), "bishop"), graph(board(n, n), "rook")))
        for colour in (0, 1):
            cells = [s for s in board(m, n) if (s[0] + s[1]) % 2 == colour]
            claim("remark: each colour class is one", embeds(graph(cells, "bishop"), graph(board(n, n), "rook")))
            path = [s for s in cells if s[0] < 2]
            adj = graph(sorted(path, key=lambda s: s[1]), "bishop")
            claim("remark: the first two rows hold an induced path on n vertices in each class", len(path) == n and all(adj[i][j] == (abs(i - j) == 1) for i in range(n) for j in range(n)))


# ---------------------------------------------------------------- Sections 5 and 6


def with_first_occurrences(word: tuple[int, ...] | list[int]) -> list[int]:
    first = list(dict.fromkeys(word))
    return (first[::-1] if wrong("pi") else first) + list(word)


def section_5(found: dict[tuple[int, int, int], list[tuple[int, ...]]]) -> None:
    exceptions = {(4, 4), (4, 5), (4, 6), (4, 7), (5, 6) if wrong("boards") else (5, 5)}
    for m in range(4, 15):
        for n in range(m, 15):
            holds = any((a <= m and b <= n) or (b <= m and a <= n) for a, b in ((5, 6), (4, 8)))
            claim("Proposition 10: the boards without a 5 x 6 or 4 x 8 board are the five named", holds != ((m, n) in exceptions))
    for (m, n, k), words in found.items():
        adj = graph(board(m, n), "rook")
        for w in words:
            claim("Proposition 10: the word pi v is (k + 1)-uniform and represents", represents(with_first_occurrences(w), adj, k + 1))
            claim("Lemma 12: moving the first letter to the end keeps the word representing", represents(w[1:] + w[:1], adj, k))
    record = json.loads((HERE / "result.json").read_text())
    knight = {(e["m"], e["n"]): (e["k"], e["word"]) for e in record["words"] if e["board"] == "knight"}
    for (m, n), (k, word) in knight.items():
        claim("Corollary 11: the recorded knight words represent", represents(word, graph(board(m, n), "knight"), k))
    claim("Corollary 11: uniformity 4 for 8 x 8 and 3 for 5 x 5 and 4 x 7", [knight[b][0] for b in ((8, 8), (5, 5), (4, 7))] == [4, 3, 3])
    for (m, n), parts in (((8, 8), [(4, 8), (5, 6), (6, 6), (6, 7), (7, 8), (5, 8)]), ((4, 7), [(4, 4), (4, 5), (4, 6)])):
        k, word = knight[m, n]
        for a, b in parts:  # deleting letters leaves a word for the induced subgraph
            names = {r * n + c: r * b + c for r in range(a) for c in range(b)}
            claim("Corollary 11: deleting letters gives a word for the smaller board", represents([names[x] for x in word if x in names], graph(board(a, b), "knight"), k))
    four = graph(board(4, 4), "knight")
    claim("Corollary 11: Knight_{4,4} is not complete", not all(four[x][y] for x, y in combinations(range(16), 2)))
    cube = [(0 + e1 + e2 + 2 * e3 + 2 * e4, 3 - 2 * e1 + 2 * e2 - e3 + e4) for e1, e2, e3, e4 in product((0, 1), repeat=4)]
    q4 = [[sum(a != b for a, b in zip(u, v, strict=True)) == 1 for v in product((0, 1), repeat=4)] for u in product((0, 1), repeat=4)]
    claim("remark: the 16 squares lie on the 7 x 7 board and induce Q_4", len(set(cube)) == 16 and all(0 <= r < 7 and 0 <= c < 7 for r, c in cube) and graph(cube, "knight") == q4)


def section_6() -> None:
    from pysat.solvers import Solver

    from problems.representation_number_chessboards import gen_cnf, verify

    cases = [(2, 2, []), (2, 3, []), (2, 4, []), (3, 3, []), (3, 3, [4]), (3, 4, [0, 3, 5, 6]), (3, 4, [1, 2, 9, 10, 4])]
    for (m, n, removed), k in product(cases, (1, 2, 3)):
        squares = [x for x in range(m * n) if x not in removed]
        if len(squares) * k > 16:  # beyond this the search over all words is too long
            continue
        cells = [divmod(x, n) for x in squares]
        adj = graph(cells, "king" if wrong("lemma12") else "knight")
        for z in squares[:3]:
            variables, formula, lt = gen_cnf.cnf(squares, n, k, z)
            with Solver(name="cadical153", bootstrap_with=formula) as solver:
                satisfiable = solver.solve()
                model = set(solver.get_model() or [])
            words = all_words(adj, k, first=squares.index(z), cap=400_000)
            if words is None:
                claim("Lemma 12: the search ended within its limit", False)
                continue
            claim("Lemma 12: the formula is satisfiable exactly when a representing word exists", satisfiable == bool(words))
            if satisfiable:
                events = [(x, i) for x in squares for i in range(k)]
                position = {e: sum(lt(f, e) in model for f in events if f[0] != e[0]) + e[1] for e in events}
                word = [squares.index(e[0]) for e in sorted(events, key=lambda e: (position[e], e[1]))]
                claim("Lemma 12: a satisfying assignment gives a representing word that begins with z", word[0] == squares.index(z) and represents(word, graph(cells, "knight"), k))
    record = json.loads((HERE / "result.json").read_text())
    for entry in record["none"]:
        m, n, k = entry["m"], entry["n"], entry["k"]
        if m * n * k > 12:
            continue
        verify.check_none(entry)  # raises when it does not accept
        claim("Lemma 13: an accepted entry of 'none' has no word (boards of the search)", all_words(graph(board(m, n), "rook"), k) == [])
    for m, n, k in [(2, 2, 2), (2, 3, 3)]:
        for tree in ([], [0, 1], [k, 1, 2 * k, 1]):
            try:
                verify.check_none({"board": "rook", "m": m, "n": n, "k": k, "tree": tree})
                accepted = True
            except ValueError:
                accepted = False
            claim("Lemma 13: no tree is accepted for a board that has a word", not accepted)
    for m, n, k in [(2, 3, 3), (2, 4, 3)]:  # the normal form used in Lemma 13
        words = all_words(graph(board(m, n), "rook"), k, first=0)
        assert words is not None
        normal = [w for w in words if [x for x in dict.fromkeys(w) if x < n] == list(range(n)) and [x for x in dict.fromkeys(w) if x % n == 0] == list(range(0, m * n, n))]
        orbit = 1
        for i in range(2, max(m, n)):
            orbit *= (i if i < m else 1) * (i if i < n else 1)
        claim("Lemma 13: every word that begins with 0 has one image in the normal form", bool(normal) and len(normal) * orbit == len(words))


# ---------------------------------------------------------------- all of it


def run(parts: str = "words 3 4 5 6", quick: bool = False) -> None:
    """`quick` (self-test only): fewer boards and words, so that each wrong statement is tried in seconds."""
    COUNT.clear()
    found = lower_bound(quick)
    rng = random.Random(20261225)
    if "3" in parts:
        section_3()
    if "4" in parts:
        section_4()
    if "5" in parts:
        section_5(found)
    if "6" in parts:
        section_6()
    if "words" not in parts:
        return
    most = 40 if quick else 250
    for (m, n, k), words in found.items():
        chosen = words if len(words) <= most else rng.sample(words, most)
        for i, w in enumerate(chosen):
            structure(w, m, n, k, deep=i % 8 == 0 or len(words) <= 40)
    for m, n in [(3, 3)] if quick else [(3, 3), (3, 4), (4, 4), (2, 5), (3, 5)]:  # larger boards: the words of Section 3, shifted, with exchanges
        steps, k = theorem_walk(m, n)
        word = walk_word(m, n, "".join(steps))[0]
        adj = graph(board(m, n), "rook")
        if not represents(word, adj, k):
            continue
        for trial in range(6):
            cut = rng.randrange(len(word))
            v = word[cut:] + word[:cut]
            for _ in range(60 * trial):  # exchange two neighbours when the word still represents the graph
                i = rng.randrange(len(v) - 1)
                v[i], v[i + 1] = v[i + 1], v[i]
                if adj[v[i]][v[i + 1]] or not represents(v, adj, k):
                    v[i], v[i + 1] = v[i + 1], v[i]
            structure(tuple(v), m, n, k, deep=trial == 0)


MUTANTS = {  # a wrong statement -> the part of `run` that has to notice it
    **dict.fromkeys(["lemma0", "eq1", "lemma1", "lemma2", "eq2", "lemma3", "lemma4b", "lemma5", "lemma6", "prop7", "value"], "words"),
    **dict.fromkeys(["prop8", "thm"], "3"),
    "cor9": "4",
    **dict.fromkeys(["pi", "boards"], "5"),
    "lemma12": "6",
}


def main(argv: list[str] | None = None) -> int:
    global MUTANT
    argv = sys.argv[1:] if argv is None else argv
    if argv == ["--self-test"]:
        missed = []
        for name, part in MUTANTS.items():
            MUTANT = name
            run(part, quick=True)
            if not sum(f for _, f in COUNT.values()):
                missed.append(name)
        MUTANT = ""
        print(f"self-test: {len(MUTANTS)} wrong statements, {len(missed)} not noticed {missed if missed else ''}".rstrip())
        return 1 if missed else 0
    if argv:
        print(__doc__)
        return 2
    MUTANT = ""
    run()
    failures = 0
    for name, (cases, failed) in COUNT.items():
        failures += failed
        print(f"{'FAIL' if failed else 'ok  '} {cases:>8} cases  {name}" + (f"  ({failed} failed)" if failed else ""))
    print(f"{len(COUNT)} statements, {sum(c for c, _ in COUNT.values())} cases, {failures} failures")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
