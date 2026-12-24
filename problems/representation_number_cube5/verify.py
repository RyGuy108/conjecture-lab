"""Re-check the representation numbers of the cubes in result.json from the definitions.

Run from the repo root:
    uv run python problems/representation_number_cube5/verify.py            # the recorded result
    uv run python problems/representation_number_cube5/verify.py PATH       # another input, e.g. a control

Q_n: vertices 0 .. 2^n - 1, adjacent when they differ in exactly one binary digit. A word is k-uniform
when each vertex occurs k times in it, and represents Q_n when two distinct vertices alternate in it
exactly when they are adjacent. R(Q_n) is the least k with a k-uniform word representing Q_n.

Two kinds of data are checked, with no solver and no code from this folder:

* "words": a k-uniform word for Q_n. Counts and all pairs of letters are tested. This gives R(Q_n) <= k.
  If the entry has "block", "image" and "flip", the word must be u s(u) s^2(u) ..., where u is the block
  and s moves binary digit i of a vertex to digit image[i] and then flips the digits of the mask flip.
* "none": a case tree showing that Q_n has no k-uniform word. The search below goes through all orders of
  the letter occurrences (PROOF.md, Lemma 5); the tree only says on which two occurrences to split
  next. A wrong tree can make the check fail, not pass: at each split both orders are tried, and a branch
  is closed only when its order contradicts itself or the definition.
"""

from __future__ import annotations

import json
import sys
from itertools import combinations
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
MAX_N = 9


def fail(message: str) -> None:
    raise ValueError(message)


def integer(value: object, low: int, high: int, what: str) -> int:
    if type(value) is not int or not low <= value <= high:
        fail(f"{what}: {str(value)[:40]} is not an integer in [{low}, {high}]")
    return value  # type: ignore[return-value]


def adjacent(x: int, y: int) -> bool:
    return (x ^ y).bit_count() == 1


# ---- words -------------------------------------------------------------------------------------------


def check_word(entry: dict) -> tuple[int, int]:
    """The entry's word represents Q_n and is k-uniform; returns (n, k)."""
    if not {"n", "k", "word"} <= set(entry) <= {"n", "k", "word", "block", "image", "flip"}:
        fail(f"unexpected keys {sorted(entry)}")
    n = integer(entry["n"], 1, MAX_N, "n")
    k = integer(entry["k"], 1, 100, "k")
    size = 1 << n
    word = entry["word"]
    if not isinstance(word, list) or len(word) != k * size:
        fail(f"Q_{n}: the word does not have length {k} * {size}")
    places: list[list[int]] = [[] for _ in range(size)]
    for p, x in enumerate(word):
        places[integer(x, 0, size - 1, f"Q_{n}: letter {p}")].append(p)
    if any(len(q) != k for q in places):
        fail(f"Q_{n}: some letter does not occur exactly {k} times")
    for x, y in combinations(range(size), 2):
        merged = sorted([(p, x) for p in places[x]] + [(p, y) for p in places[y]])
        alternate = all(a[1] != b[1] for a, b in zip(merged, merged[1:]))
        if alternate != adjacent(x, y):
            fail(f"Q_{n}: letters {x} and {y} {'alternate' if alternate else 'do not alternate'}")
    if set(entry) != {"n", "k", "word"}:
        check_symmetry(entry, n, word)
    return n, k


def check_symmetry(entry: dict, n: int, word: list[int]) -> None:
    image, block = entry.get("image"), entry.get("block")
    flip = integer(entry.get("flip"), 0, (1 << n) - 1, "flip")
    if not isinstance(image, list) or any(type(i) is not int for i in image) or sorted(image) != list(range(n)):
        fail(f"Q_{n}: image is not a permutation of the {n} digits")
    if not isinstance(block, list) or not block or any(type(x) is not int for x in block):
        fail(f"Q_{n}: no block")
    expected: list[int] = []
    current = block
    while len(expected) < len(word):
        expected += current
        current = [sum(1 << image[i] for i in range(n) if x >> i & 1) ^ flip for x in current]
    if expected != word or current != block:
        fail(f"Q_{n}: the word is not made of the images of its block")


# ---- no word -----------------------------------------------------------------------------------------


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
        rest = low
        while rest:
            bit = rest & -rest
            later[bit.bit_length() - 1] |= high
            rest ^= bit
        rest = high
        while rest:
            bit = rest & -rest
            earlier[bit.bit_length() - 1] |= low
            rest ^= bit


def patterns(n: int, k: int) -> list[tuple[bool, list[tuple[int, int]], list[tuple[int, int]]]]:
    """For letters x < y: whether adjacent, and the comparisons (a before b) that make up the patterns
    x y x y ... and y x y x ... . Event v*k + i is the i-th occurrence of v, counted from 0."""

    def pattern(x: int, y: int) -> list[tuple[int, int]]:
        run = [e for i in range(k) for e in (x * k + i, y * k + i)]
        return list(zip(run, run[1:]))

    return [(adjacent(x, y), pattern(x, y), pattern(y, x)) for x, y in combinations(range(1 << n), 2)]


def close(order: Order, pairs: list[tuple[bool, list[tuple[int, int]], list[tuple[int, int]]]]) -> bool:
    """Add what the definition forces. True when every pair of letters is settled, that is, when a
    representing word exists; Contradiction when none can."""
    later = order.later
    while True:
        changed, settled = False, True
        for edge, first, second in pairs:
            if edge:
                # one of the two patterns holds; a pattern with a refuted comparison is out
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
            else:
                # neither pattern holds: each needs a comparison that is refuted
                for run in (first, second):
                    if any(later[b] >> a & 1 for a, b in run):
                        continue
                    unknown = [(a, b) for a, b in run if not later[a] >> b & 1]
                    if not unknown:
                        raise Contradiction
                    if len(unknown) == 1:
                        a, b = unknown[0]
                        order.put(b, a)
                        changed = True
                    else:
                        settled = False
        if not changed:
            return settled


def check_none(entry: dict) -> tuple[int, int]:
    """Q_n has no k-uniform word; returns (n, k)."""
    if set(entry) != {"n", "k", "tree"}:
        fail(f"unexpected keys {sorted(entry)}")
    n = integer(entry["n"], 1, 4, "n")
    k = integer(entry["k"], 1, 3, "k")
    size = 1 << n
    events = size * k
    tree = entry["tree"]
    if not isinstance(tree, list) or len(tree) % 2:
        fail(f"Q_{n}, k = {k}: the tree is not a list of pairs")
    for e in tree:
        integer(e, 0, events - 1, "event")
    pairs = patterns(n, k)
    root = Order([0] * events, [0] * events)
    for v in range(size):
        for i in range(k - 1):
            root.put(v * k + i, v * k + i + 1)
        if v:
            root.put(0, v * k)  # the word begins with the letter 0 (PROOF.md, Lemma 5)
    for i in range(n - 1):
        root.put((1 << i) * k, (2 << i) * k)  # 1, 2, 4, ... first occur in this order (same lemma)
    stack, used = [root], 0
    while stack:
        order = stack.pop()
        try:
            if close(order, pairs):
                fail(f"Q_{n} has a {k}-uniform word")
        except Contradiction:
            continue
        if used == len(tree):
            fail(f"Q_{n}, k = {k}: the tree ends with an open branch")
        a, b = tree[used], tree[used + 1]
        used += 2
        if a == b:
            fail(f"Q_{n}, k = {k}: a split on one event")
        for c, d in ((b, a), (a, b)):  # (a, b) is taken from the stack first
            branch = order.copy()
            try:
                branch.put(c, d)
            except Contradiction:
                continue
            stack.append(branch)
    if used != len(tree):
        fail(f"Q_{n}, k = {k}: the tree has {len(tree) - used} unused entries")
    return n, k


# ---- the record --------------------------------------------------------------------------------------


def check(record: object) -> list[str]:
    keys = {"words", "none", "at_least", "least_n_below"}
    if not isinstance(record, dict) or set(record) != keys:
        fail(f"the record must have exactly the keys {sorted(keys)}")
    assert isinstance(record, dict)
    for key in ("words", "none", "at_least"):
        if not isinstance(record[key], list) or not record[key] or any(not isinstance(e, dict) for e in record[key]):
            fail(f"{key} is not a non-empty list of objects")
    # cheap tests of the claimed numbers against the claimed (n, k) before the long ones
    claimed_none = {(integer(e.get("n"), 1, 4, "n"), integer(e.get("k"), 1, 3, "k")) for e in record["none"]}

    def lower(n: int) -> int:
        """The bound R(Q_n) >= value: for each k below it, some Q_m with m <= n has no k-uniform word.
        (Q_m is an induced subgraph of Q_n, and the restriction of a k-uniform word is k-uniform.)"""
        value = 1
        while any(k == value and m <= n for m, k in claimed_none):
            value += 1
        return value

    for e in record["at_least"]:
        if set(e) != {"n", "value"}:
            fail("a lower bound needs n and value")
        n = integer(e["n"], 1, MAX_N, "n")
        if integer(e["value"], 1, 100, "value") > lower(n):
            fail(f"R(Q_{n}) >= {e['value']} is not supported by the refutations listed")
    upper: dict[int, int] = {}
    for e in record["words"]:
        n, k = check_word(e)
        if n in upper:
            fail(f"two words for Q_{n}")
        upper[n] = k
    least = integer(record["least_n_below"], 1, MAX_N, "least_n_below")
    if not (least in upper and upper[least] < least):
        fail(f"no word shows R(Q_{least}) < {least}")
    if any(lower(n) < n for n in range(1, least)):
        fail(f"R(Q_n) >= n is not shown for every n < {least}")
    proved = [check_none(e) for e in record["none"]]
    assert set(proved) == claimed_none
    lines = [f"CLAIM: R(Q_{n}) <= {k}" for n, k in upper.items()]
    lines += [f"CLAIM: R(Q_{e['n']}) >= {e['value']}" for e in record["at_least"]]
    lines += [f"CLAIM: R(Q_{e['n']}) = {e['value']}" for e in record["at_least"] if upper.get(e["n"]) == e["value"]]
    lines.append(f"CLAIM: min{{n : R(Q_n) < n}} = {least}")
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
