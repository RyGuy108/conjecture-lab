"""Re-check words and small lower bounds for rook and knight graphs in result.json from the definitions.

Run from the repo root:
    uv run python problems/representation_number_chessboards/verify.py            # the recorded result
    uv run python problems/representation_number_chessboards/verify.py PATH       # another input, e.g. a control

The m x n board has the squares r*n + c, 0 <= r < m, 0 <= c < n. Two squares are adjacent in Rook_{m,n} when they
have the same r or the same c, and in Knight_{m,n} when they differ by 1 in one of r, c and by 2 in the other. A
word is k-uniform when each square occurs k times in it, and represents the graph when two distinct squares
alternate in it exactly when they are adjacent. R is the least such k.

* "words": counts and all pairs of letters are tested. This gives R <= k.
* "none": a case tree showing that Rook_{m,n} has no k-uniform word. The search goes through all orders of the
  letter occurrences; the tree only says on which two occurrences to split next. A wrong tree can make the
  check fail, not pass: at each split both orders are tried, and a branch is closed only when its order contradicts
  itself or the definition (PROOF.md, Lemma 13).
"""

from __future__ import annotations

import json
import sys
from itertools import combinations, pairwise
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
NAME = {"rook": "Rook", "knight": "Knight"}


def fail(message: str) -> None:
    raise ValueError(message)


def integer(value: object, low: int, high: int, what: str) -> int:
    if type(value) is not int or not low <= value <= high:
        fail(f"{what}: {str(value)[:40]} is not an integer in [{low}, {high}]")
    return value  # type: ignore[return-value]


def adjacent(board: str, n: int, x: int, y: int) -> bool:
    rows, columns = abs(x // n - y // n), abs(x % n - y % n)
    if board == "rook":
        return (rows == 0) != (columns == 0)
    return {rows, columns} == {1, 2}


def size(entry: dict, boards: tuple[str, ...]) -> tuple[str, int, int]:
    if entry.get("board") not in boards:
        fail(f"board is not one of {boards}")
    m = integer(entry.get("m"), 2, 12, "m")
    return entry["board"], m, integer(entry.get("n"), m, 12, "n (at least m)")


def check_word(entry: dict) -> tuple[str, int, int, int]:
    if set(entry) != {"board", "m", "n", "k", "word"}:
        fail(f"unexpected keys {sorted(entry)}")
    board, m, n = size(entry, ("rook", "knight"))
    k = integer(entry["k"], 1, 100, "k")
    where = f"{board} {m} x {n}"
    word = entry["word"]
    if not isinstance(word, list) or len(word) != k * m * n:
        fail(f"{where}: the word does not have length {k} * {m * n}")
    places: list[list[int]] = [[] for _ in range(m * n)]
    for p, x in enumerate(word):
        places[integer(x, 0, m * n - 1, f"{where}: letter {p}")].append(p)
    if any(len(q) != k for q in places):
        fail(f"{where}: some letter does not occur exactly {k} times")
    for x, y in combinations(range(m * n), 2):
        merged = sorted([(p, x) for p in places[x]] + [(p, y) for p in places[y]])
        alternate = all(a[1] != b[1] for a, b in pairwise(merged))
        if alternate != adjacent(board, n, x, y):
            fail(f"{where}: squares {x} and {y} {'alternate' if alternate else 'do not alternate'}")
    return board, m, n, k


class Contradiction(Exception):
    pass


class Order:
    """A partial order on the events 0 .. size-1, closed under transitivity, as bit sets."""

    def __init__(self, later: list[int], earlier: list[int]) -> None:
        self.later, self.earlier = later, earlier  # later[a] holds b when a is before b

    def copy(self) -> Order:
        return Order(self.later[:], self.earlier[:])

    def put(self, a: int, b: int) -> None:
        """Add 'a is before b'."""
        later, earlier = self.later, self.earlier
        if later[a] >> b & 1:
            return
        if a == b or later[b] >> a & 1:
            raise Contradiction
        low, high = earlier[a] | 1 << a, later[b] | 1 << b
        for chosen, sets, new in ((low, later, high), (high, earlier, low)):
            while chosen:
                bit = chosen & -chosen
                sets[bit.bit_length() - 1] |= new
                chosen ^= bit


def close(order: Order, pairs: list) -> bool:
    """Add what the definition forces. True when every pair of letters is settled, that is, when a
    representing word exists; Contradiction when none can."""
    later = order.later
    while True:
        changed, settled = False, True
        for edge, first, second in pairs:
            if edge:  # one of the two patterns holds; a pattern with a refuted comparison is out
                out1 = any(later[b] >> a & 1 for a, b in first)
                out2 = any(later[b] >> a & 1 for a, b in second)
                if out1 and out2:
                    raise Contradiction
                if not out1 and not out2:
                    settled = False
                    continue
                for a, b in second if out1 else first:
                    if not later[a] >> b & 1:
                        order.put(a, b)
                        changed = True
                continue
            for run in (first, second):  # neither pattern holds: each needs a refuted comparison
                if any(later[b] >> a & 1 for a, b in run):
                    continue
                unknown = [(a, b) for a, b in run if not later[a] >> b & 1]
                if not unknown:
                    raise Contradiction
                if len(unknown) == 1:
                    order.put(unknown[0][1], unknown[0][0])
                    changed = True
                else:
                    settled = False
        if not changed:
            return settled


def check_none(entry: dict) -> None:
    """Rook_{m,n} has no k-uniform word."""
    _, m, n = size(entry, ("rook",))
    k = integer(entry["k"], 1, 6, "k")
    where = f"rook {m} x {n}, k = {k}"
    tree = entry["tree"]
    if not isinstance(tree, list) or len(tree) % 2:
        fail(f"{where}: the tree is not a list of pairs")
    for e in tree:
        integer(e, 0, m * n * k - 1, "event")

    def pattern(x: int, y: int) -> list[tuple[int, int]]:  # x y x y ...; event x*k + i is the i-th x
        return list(pairwise([e for i in range(k) for e in (x * k + i, y * k + i)]))

    pairs = [
        (adjacent("rook", n, x, y), pattern(x, y), pattern(y, x)) for x, y in combinations(range(m * n), 2)
    ]
    root = Order([0] * (m * n * k), [0] * (m * n * k))
    for x in range(m * n):
        for i in range(k - 1):
            root.put(x * k + i, x * k + i + 1)
        if x:
            root.put(0, x * k)  # the word begins with the square 0 (PROOF.md, Lemma 13)
    for c in range(n - 1):
        root.put(c * k, (c + 1) * k)  # row 0 first occurs from left to right (same lemma)
    for r in range(m - 1):
        root.put(r * n * k, (r + 1) * n * k)  # column 0 first occurs from top to bottom (same lemma)
    stack, used = [root], 0
    while stack:
        order = stack.pop()
        try:
            if close(order, pairs):
                fail(f"{where}: there is a representing word")
        except Contradiction:
            continue
        if used == len(tree):
            fail(f"{where}: the tree ends with an open branch")
        a, b = tree[used], tree[used + 1]
        used += 2
        if a == b:
            fail(f"{where}: a split on one event")
        for c, d in ((b, a), (a, b)):  # (a, b) is taken from the stack first
            branch = order.copy()
            try:
                branch.put(c, d)
            except Contradiction:
                continue
            stack.append(branch)
    if used != len(tree):
        fail(f"{where}: the tree has {len(tree) - used} unused entries")


def check(record: object) -> list[str]:
    keys = {"words", "none", "at_least"}
    if not isinstance(record, dict) or set(record) != keys:
        fail(f"the record must have exactly the keys {sorted(keys)}")
    assert isinstance(record, dict)
    for key in keys:
        if not isinstance(record[key], list) or not record[key] or any(not isinstance(e, dict) for e in record[key]):
            fail(f"{key} is not a non-empty list of objects")
    refuted = set()
    for e in record["none"]:
        if set(e) != {"board", "m", "n", "k", "tree"}:
            fail(f"unexpected keys {sorted(e)}")
        refuted.add((*size(e, ("rook",))[1:], integer(e["k"], 1, 6, "k")))
    lower: dict[tuple[str, int, int], int] = {}
    for e in record["at_least"]:
        if set(e) != {"board", "m", "n", "value"}:
            fail("a lower bound needs board, m, n and value")
        _, m, n = size(e, ("rook",))
        best = 1  # for each k below the value, a smaller or equal board without a k-uniform word
        while any(k == best and a <= m and b <= n for a, b, k in refuted):
            best += 1
        if integer(e["value"], 1, 100, "value") > best:
            fail(f"R(Rook_{{{m},{n}}}) >= {e['value']} is not supported by the refutations listed")
        lower["rook", m, n] = e["value"]
    upper: dict[tuple[str, int, int], int] = {}
    for e in record["words"]:
        board, m, n, k = check_word(e)
        if (board, m, n) in upper:
            fail(f"two words for {board} {m} x {n}")
        upper[board, m, n] = k
    for e in record["none"]:
        check_none(e)
    lines = [f"CLAIM: R({NAME[b]}_{{{m},{n}}}) <= {k}" for (b, m, n), k in upper.items()]
    lines += [f"CLAIM: R({NAME[b]}_{{{m},{n}}}) >= {k}" for (b, m, n), k in lower.items()]
    lines += [f"CLAIM: R({NAME[b]}_{{{m},{n}}}) = {k}" for (b, m, n), k in lower.items() if upper.get((b, m, n)) == k]
    return lines


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        lines = check(json.loads(path.read_text()))
    except (ValueError, OSError) as error:
        print(f"REJECTED {path.name}: {error}")
        return 1
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
