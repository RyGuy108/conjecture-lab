"""Independently re-check the claimed densities of locating-dominating sets in hexagonal strips.

Run from the repo root:
    uv run python problems/hex_strip_locating/verify.py            # the recorded result
    uv run python problems/hex_strip_locating/verify.py PATH       # another input, e.g. a control

H_k has the vertices (i, x), 0 <= i < k and x an integer, the edges (i, x)-(i, x+1), and the edges
(i, x)-(i+1, x) for i + x odd. For each recorded k the record holds one period of a set S (rows of
'O' and '.') and a density p/q, and the script checks both halves of d*(H_k) = p/q:

upper: S, repeated for ever, is locating-dominating by the definition, and has density p/q;
lower: every locating-dominating set has density at least p/q. This is a complete search over the
    edge-label automaton of PROOF.md, section 3; that a finished search proves the bound is
    Lemmas 1 to 5 there. No data from any other program is used.

Exit 0 only if every recorded case passes. Exact integer arithmetic only.
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from itertools import product
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
MAX_K = 23  # k = 14 takes about 2 s, k = 17 about 20 s, k = 19 about 7 min; lower_a.cpp and lower_b.cpp are faster


class Reject(Exception):
    """The input does not verify."""


# Upper half: the recorded set, checked by the definition ------------------------------------


def neighbours(k: int, i: int, x: int) -> list[tuple[int, int]]:
    out = [(i, x - 1), (i, x + 1)]
    j = i + 1 if (i + x) % 2 == 1 else i - 1
    if 0 <= j < k:
        out.append((j, x))
    return out


def density_of(k: int, rows: list[str]) -> Fraction:
    """The density of the periodic set, or Reject if it is not locating-dominating."""
    if len(rows) != k or not rows or not all(isinstance(r, str) for r in rows):
        raise Reject(f"k={k}: expected {k} rows")
    length = len(rows[0])
    if (
        length < 2
        or length % 2
        or any(len(r) != length or set(r) - {"O", "."} for r in rows)
    ):
        raise Reject(f"k={k}: rows must have one even length and hold only 'O' and '.'")

    def in_set(v: tuple[int, int]) -> bool:
        return rows[v[0]][v[1] % length] == "O"

    def trace(v: tuple[int, int]) -> frozenset:
        return frozenset(w for w in neighbours(k, *v) if in_set(w))

    for i in range(k):
        for x in range(length):
            if in_set((i, x)):
                continue
            mine = trace((i, x))
            if not mine:
                raise Reject(f"k={k}: vertex {(i, x)} has no neighbour in S")
            # Two vertices with the same nonempty trace have a common neighbour.
            for w in neighbours(k, i, x):
                for u in neighbours(k, *w):
                    if u != (i, x) and not in_set(u) and trace(u) == mine:
                        raise Reject(
                            f"k={k}: vertices {(i, x)} and {u} have the same neighbours in S"
                        )
    return Fraction(sum(r.count("O") for r in rows), k * length)


# Lower half: a complete search ---------------------------------------------------------------
# Label of an edge as seen from one end v, the other end being w:
#   0 both in S;  1 both outside S;  2 v in S, w outside and w has no other neighbour in S;
#   3 v in S, w outside with another neighbour in S;  4 and 5: 2 and 3 with v and w exchanged.
FLIP = (0, 1, 4, 5, 2, 3)
LABELS = range(6)


def defects(seen: tuple[int, ...]) -> int | None:
    """The number of defects at a vertex whose edges carry these labels, or None if impossible."""
    if all(a in (0, 2, 3) for a in seen):  # a vertex of S
        private = seen.count(2)
        return None if private > 1 else (1 - private) + (3 - len(seen)) + seen.count(0)
    if all(a in (1, 4, 5) for a in seen):  # a vertex outside S
        number = len(seen) - seen.count(1)
        if number == 0 or (4 in seen) != (number == 1):
            return None
        return 1 if number == 3 else 0
    return None


# TWO[a] and THREE[a, u]: pairs (defects, right label) for left label a (seen from the left end) and
# vertical label u (seen from the vertex).
TWO = {
    a: [(c, b) for b in LABELS if (c := defects((FLIP[a], b))) is not None]
    for a in LABELS
}
THREE = {
    (a, u): [(c, b) for b in LABELS if (c := defects((FLIP[a], b, u))) is not None]
    for a in LABELS
    for u in LABELS
}


def half_windows(
    k: int, order: range, first: int, width: int
) -> dict[tuple, set[tuple]]:
    """Defect-free fillings of the rows in `order` (from a boundary row inward) on the columns
    first..first+width-1: labels of the vertical edges to the next row -> right-hand labels."""
    step = order.step
    table: dict[tuple, set[tuple]] = {(): {()}}
    for i in order:
        new: dict[tuple, set[tuple]] = {}
        for incoming, ends in table.items():
            partial = {(a, ()) for a in LABELS}
            used = 0
            for x in range(first, first + width):
                other = i + 1 if (i + x) % 2 == 1 else i - 1
                grown = set()
                if not 0 <= other < k:
                    for a, out in partial:
                        grown.update((b, out) for c, b in TWO[a] if c == 0)
                elif other == i - step:
                    u = FLIP[incoming[used]]
                    used += 1
                    for a, out in partial:
                        grown.update((b, out) for c, b in THREE[a, u] if c == 0)
                else:
                    for a, out in partial:
                        for u in LABELS:
                            grown.update(
                                (b, (*out, u)) for c, b in THREE[a, u] if c == 0
                            )
                partial = grown
            for b, out in partial:
                new.setdefault(out, set()).update((*e, b) for e in ends)
        table = new
    return table


def window_ends(k: int, first: int, width: int) -> set[tuple]:
    """Right-hand labels, row by row, of all defect-free fillings of k rows and `width` columns."""
    cut = k // 2
    top = half_windows(k, range(cut), first, width)
    bottom = half_windows(k, range(k - 1, cut - 1, -1), first, width)
    ends = set()
    for vertical, above in top.items():
        below = bottom.get(tuple(FLIP[u] for u in vertical), ())
        ends.update(a + b[::-1] for a in above for b in below)
    return ends


def column_blocks(k: int, parity: int) -> list[tuple[int, dict]]:
    """The column splits into single rows and pairs of rows joined by a vertical edge: for each,
    the number of rows and left labels -> [(defects, right labels)], cheapest first."""
    single = {(a,): sorted((c, (b,)) for c, b in TWO[a]) for a in LABELS}
    pair: dict[tuple, list] = {}
    for a, a2 in product(LABELS, repeat=2):
        best: dict[tuple, int] = {}
        for u in LABELS:
            for c, b in THREE[a, u]:
                for c2, b2 in THREE[a2, FLIP[u]]:
                    best[b, b2] = min(c + c2, best.get((b, b2), c + c2))
        pair[a, a2] = sorted((c, b) for b, c in best.items())
    blocks, i = [], 0
    while i < k:
        joined = (i + parity) % 2 == 1 and i + 1 < k
        blocks.append((2, pair) if joined else (1, single))
        i += 2 if joined else 1
    return blocks


def lower_bound_holds(k: int, rate: Fraction) -> tuple[int, int] | None:
    """Whether every locating-dominating set of H_k has at least `rate` defects per column on
    average. Returns (number of states, least value) if the search ends, None if it goes on past
    the depth where it is given up."""
    p, q = rate.numerator, rate.denominator
    width = (
        q // p
    )  # a stretch whose prefix sums q * defects - p * columns are all negative starts with this many clean columns
    if width < 1:
        return None
    blocks = [column_blocks(k, 0), column_blocks(k, 1)]
    value: list[dict[tuple, int]] = [{}, {}]  # value[parity of the next column][labels]
    for first in (0, 1):
        for labels in window_ends(k, first, width):
            value[(first + width) % 2][labels] = -p * width
    todo = [(parity, labels) for parity in (0, 1) for labels in value[parity]]
    least = -p * width
    while todo:
        changed = set()
        for parity, labels in todo:
            partial = [((), value[parity][labels] - p)]
            i = 0
            for size, table in blocks[parity]:
                options = table[labels[i : i + size]]
                i += size
                grown = []
                for done, v in partial:
                    for c, right in options:
                        if v + q * c >= 0:
                            break
                        grown.append((done + right, v + q * c))
                partial = grown
            target = value[1 - parity]
            for right, v in partial:
                if v < target.get(right, 0):
                    target[right] = v
                    changed.add((1 - parity, right))
                    least = min(least, v)
        if least < -8 * q:
            return None
        todo = list(changed)
    return len(value[0]) + len(value[1]), least


# The record ----------------------------------------------------------------------------------


def integer(value: object, low: int) -> int:
    if not isinstance(value, int) or isinstance(value, bool) or value < low:
        raise Reject(f"expected an integer >= {low}, got {value!r}")
    return value


def check(document: object) -> list[str]:
    if not isinstance(document, dict) or set(document) != {"problem", "cases"}:
        raise Reject("the record must have exactly the fields problem and cases")
    if (
        document["problem"]
        != "minimum density of a locating-dominating set in the k-row hexagonal strip"
    ):
        raise Reject("the record is about another problem")
    cases = document["cases"]
    if not isinstance(cases, list) or not cases:
        raise Reject("no cases recorded")
    lines, parsed = [], []
    for case in cases:  # first everything quick
        if not isinstance(case, dict) or set(case) != {"k", "density", "rows"}:
            raise Reject("a case must have exactly the fields k, density and rows")
        k = integer(case["k"], 1)
        if k > MAX_K:
            raise Reject(f"k={k} is beyond what this script checks ({MAX_K})")
        if (
            not isinstance(case["density"], list)
            or len(case["density"]) != 2
            or not isinstance(case["rows"], list)
        ):
            raise Reject(f"k={k}: density must be [p, q] and rows a list")
        top, bottom = (integer(n, 1) for n in case["density"])
        density = Fraction(top, bottom)
        if (density.numerator, density.denominator) != (top, bottom):
            raise Reject(f"k={k}: density {top}/{bottom} is not in lowest terms")
        found = density_of(k, case["rows"])
        if found != density:
            raise Reject(f"k={k}: the set has density {found}, not {density}")
        parsed.append((k, density))
    if len({k for k, _ in parsed}) != len(parsed):
        raise Reject("a value of k is recorded twice")
    for k, density in parsed:
        rate = (
            2 * k * (3 * density - 1)
        )  # defects per column that this density stands for (Lemma 2)
        if rate <= 0:
            raise Reject(f"k={k}: only densities above 1/3 are handled")
        outcome = lower_bound_holds(k, rate)
        if outcome is None:
            raise Reject(
                f"k={k}: the search does not confirm that {density} is a lower bound"
            )
        lines.append(
            f"k={k}: set of density {density} checked; lower bound checked, {outcome[0]} states, least value {outcome[1]}"
        )
        lines.append(f"CLAIM: d*(H_{k}) = {density}")
    return lines


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED

    def no_float(text: str) -> None:
        raise Reject(f"float {text} in the record")

    def no_double(pairs: list[tuple[str, object]]) -> dict[str, object]:
        if len(dict(pairs)) != len(pairs):
            raise Reject("a key given twice in the record")
        return dict(pairs)

    try:
        document = json.loads(
            path.read_text(encoding="utf-8"),
            object_pairs_hook=no_double,
            parse_float=no_float,
            parse_constant=no_float,
        )
        lines = check(document)
    except (Reject, OSError, ValueError) as exc:
        print(f"REJECTED {path}: {exc}", file=sys.stderr)
        return 1
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
