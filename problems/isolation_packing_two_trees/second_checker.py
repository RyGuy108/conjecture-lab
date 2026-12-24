"""A second check of the profile lists behind Theorems A, B and C, by another author than verify.py.

Run from the repo root:
    uv run python problems/isolation_packing_two_trees/second_checker.py    # result.json and PROOF.md, about 10 s

Written by a second agent of the same model family while it checked this record, from the text of
PROOF.md, sections 2 to 6, only; tidied up for this folder. This is a cross-check,
not a claim: `conjecture-lab check` runs verify.py only.

Tables are dictionaries from pairs of states to numbers; a missing pair is infinite. Gluing runs over
all pairs of entries and asks which state two halves of a shared root make together (verify.py goes the other way,
from a state to its splits). The shift t of a covering is found by trying -12, ..., 12. It also
compares the profiles and the four case tables printed in PROOF.md, section 8, with result.json.
"""

from __future__ import annotations

import json
import re
import sys
from itertools import product
from pathlib import Path

HERE = Path(__file__).parent
# two halves of a shared vertex -> its state; all other pairs do not fit together
JOIN_S = {("I", "I"): "I", ("D", "P"): "D", ("P", "D"): "D", ("P", "P"): "P", ("U", "U"): "U"}
JOIN_Q = {("M", "M"): "M", ("A", "Z"): "A", ("Z", "A"): "A", ("Z", "Z"): "Z"}

Table = dict[tuple[str, str], int]
Pair = tuple[Table, Table]  # (cost, packing)


class Refused(Exception):
    """A condition fails."""


def need(condition: bool, what: object) -> None:
    if not condition:
        raise Refused(what)


def put(table: Table, key: tuple[str, str], value: int, better) -> None:
    table[key] = better(table[key], value) if key in table else value


def union(p: Pair, q: Pair) -> Pair:
    out: Pair = ({}, {})
    for k, (join, taken, better) in enumerate(((JOIN_S, "I", min), (JOIN_Q, "M", max))):
        for ((a, b), u), ((c, d), v) in product(p[k].items(), q[k].items()):
            if (a, c) in join and (b, d) in join:
                x, y = join[a, c], join[b, d]
                put(out[k], (x, y), u + v - (x == taken) - (y == taken), better)
    return out


def series(p: Pair, q: Pair) -> Pair:
    """The shared vertex c is no root afterwards, so nobody else can cover it: state P is not allowed."""
    out: Pair = ({}, {})
    for k, (join, taken, better) in enumerate(((JOIN_S, "I", min), (JOIN_Q, "M", max))):
        for ((x, c), u), ((d, y), v) in product(p[k].items(), q[k].items()):
            middle = join.get((c, d))
            if middle not in (None, "P"):
                put(out[k], (x, y), u + v - (middle == taken), better)
    return out


def hang(p: Pair, q: Pair) -> Pair:
    """q has the roots a, z; z is no root afterwards."""
    out: Pair = ({}, {})
    for k, (join, taken, better) in enumerate(((JOIN_S, "I", min), (JOIN_Q, "M", max))):
        for ((a, b), u), ((c, z), v) in product(p[k].items(), q[k].items()):
            if z != "P" and (a, c) in join:
                x = join[a, c]
                put(out[k], (x, b), u + v - (x == taken), better)
    return out


def mirror(p: Pair) -> Pair:
    return {(b, a): v for (a, b), v in p[0].items()}, {(b, a): v for (a, b), v in p[1].items()}


def two_vertices(states: str, edge: bool) -> Pair:
    """The tables of K2 or of two isolated vertices, both vertices roots (PROOF.md, end of section 2)."""
    cost, pack = {}, {}
    for x, y in product(states, repeat=2):
        d_fits = edge and {x, y} == {"D", "I"}
        if ("D" in x + y and not d_fits) or (edge and x == y == "U"):
            continue
        cost[x, y] = (x == "I") + (y == "I")
    for x, y in product("MAZ", repeat=2):
        if not (edge and "M" in x + y and "A" not in x + y):
            pack[x, y] = (x == "M") + (y == "M")
    return cost, pack


def numbers(p: Pair) -> tuple[int, int]:
    """(iota or gamma, rho) of the graph itself."""
    cost = [v for (x, y), v in p[0].items() if "P" not in x + y]
    need(bool(cost) and bool(p[1]), "a table without a usable entry")
    return min(cost), max(p[1].values())


def covered(h: Pair, p: Pair, s: int) -> bool:
    return any(
        all(k in h[0] and h[0][k] <= v + s * t for k, v in p[0].items())
        and all(k in h[1] and h[1][k] >= v + t for k, v in p[1].items())
        for t in range(-12, 13)
    )


def read(raw: list, states: str) -> list[tuple[Pair, bool | None]]:
    out = []
    for p in raw:
        cost = {(a, b): v for a, row in zip(states, p["cost"]) for b, v in zip(states, row) if v is not None}
        pack = {(a, b): v for a, row in zip("MAZ", p["pack"]) for b, v in zip("MAZ", row) if v is not None}
        out.append(((cost, pack), p.get("linked")))
    return out


def check_a(raw: list) -> int:
    """Conditions (A0) to (A2); returns the number of combinations."""
    parts = [p for p, _ in read(raw, "IDPU")]
    edge, nothing = two_vertices("IDPU", True), two_vertices("IDPU", False)
    closed = [union(p, edge) for p in parts]
    for i, p in enumerate(closed):
        low, high = numbers(p)
        need(low <= high, ("A0", i))
    need(any(covered(nothing, p, 1) for p in parts), "A1")
    count = 0
    for i, j in product(range(len(parts)), repeat=2):
        for name, combine in OPERATIONS_A.items():
            h = combine(parts, closed, i, j)
            need(any(covered(h, p, 1) for p in parts), ("A2", name, i, j))
            count += 1
    return count


OPERATIONS_A = {  # in the order of the tables of PROOF.md, section 8
    "series": lambda parts, closed, i, j: series(closed[i], closed[j]),
    "union": lambda parts, closed, i, j: union(parts[i], parts[j]),
    "hang at a": lambda parts, closed, i, j: hang(parts[i], closed[j]),
    "hang at b": lambda parts, closed, i, j: mirror(hang(mirror(parts[i]), closed[j])),
}


def check_b(raw: list) -> int:
    """Conditions (B0) to (B3)."""
    parts = [p for p, _ in read(raw, "IDP")]
    edge, e = two_vertices("IDP", True), two_vertices("IDP", False)
    for i, p in enumerate(parts):
        low, high = numbers(union(p, edge))
        need(low <= 2 * high - 1, ("B0", i))

    def step(x: Pair, y: Pair) -> Pair:
        return series(union(x, edge), union(y, edge))

    t = step(e, e)
    w = step(t, t)
    named = {"e": e, "T": t, "W": w, "X1": step(e, w), "X2": step(w, e)}
    values = [numbers(union(x, edge)) for x in named.values()]
    need(values == [(1, 1)] * 3 + [(2, 1)] * 2, "values of the named graphs")
    items = [*named.items(), *enumerate(parts)]
    count = 0
    for (a, x), (b, y) in product(items, repeat=2):
        if (a, b) not in {("e", "e"), ("T", "T"), ("e", "W"), ("W", "e")}:
            h = step(x, y)
            need(any(covered(h, p, 2) for p in parts), ("B", a, b))
            count += 1
    return count


def check_c(raw: list) -> int:
    """Conditions (C0) to (C2)."""
    parts = read(raw, "IDPU")
    edge, nothing = two_vertices("IDPU", True), two_vertices("IDPU", False)
    for i, (p, linked) in enumerate(parts):
        if linked:
            low, high = numbers(p)
            need(low <= 2 * high - 1, ("C0", i))
    need(any(not linked and covered(nothing, p, 2) for p, linked in parts), "C1")
    p3 = series(edge, edge)
    p4 = series(edge, p3)
    c5 = union(series(p3, p3), edge)
    need(p4 == series(p3, edge), "P4")
    need(c5 == union(series(edge, p4), edge) == union(series(p4, edge), edge), "C5")
    need([numbers(x) for x in (edge, p3, p4, c5)] == [(1, 1), (1, 1), (1, 2), (2, 1)], "values of the named parts")
    items = [("K2", edge, True), ("P3", p3, True), ("P4", p4, True), ("C5", c5, True)]
    items += [(i, p, linked) for i, (p, linked) in enumerate(parts)]
    left_out = {("K2", "K2", "open"), ("K2", "P3", "open"), ("P3", "K2", "open")}
    left_out |= {("P3", "P3", "closed"), ("K2", "P4", "closed"), ("P4", "K2", "closed")}
    count = 0
    for (a, x, first), (b, y, second) in product(items, repeat=2):
        if not (first or second):
            continue
        h = series(x, y)
        for shape, g, linked in (("open", h, first and second), ("closed", union(h, edge), True)):
            if (a, b, shape) not in left_out:
                need(any(k == linked and covered(g, p, 2) for p, k in parts), ("C2", a, b, shape))
                count += 1
    return count


def check_printed(proof: str, raw: list) -> int:
    """PROOF.md, section 8: the profiles are those of the record, and every cell names a profile that covers."""
    section = proof.split("## 8.")[1].split("## 9.")[0]
    parts = [p for p, _ in read(raw, "IDPU")]
    closed = [union(p, two_vertices("IDPU", True)) for p in parts]

    def entries(text: str) -> Table:
        words = (w.split() for w in text.split(", "))
        return {(w[0][0], w[0][1]): int(w[1]) for w in words}

    rows = re.findall(r"^\| (\d+) \| (.*?) \| (.*?) \|$", section, re.MULTILINE)
    need([(entries(f), entries(r)) for _, f, r in rows] == parts, "the printed profiles differ")
    rows = re.findall(r"^\| \*\*(\d+)\*\* \|(.*)\|$", section, re.MULTILINE)
    cells = [[int(c) for c in row.split("|")] for _, row in rows]
    n = len(parts)
    need(len(cells) == 4 * n and all(len(row) == n for row in cells), "shape of the printed tables")
    for k, (name, combine) in enumerate(OPERATIONS_A.items()):
        for i, j in product(range(n), repeat=2):
            h = combine(parts, closed, i, j)
            need(covered(h, parts[cells[k * n + i][j] - 1], 1), ("cell", name, i + 1, j + 1))
    need(covered(two_vertices("IDPU", False), parts[4], 1), "O is not covered by profile 5")
    return 4 * n * n


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    record = json.loads(Path(args[0] if args else HERE / "result.json").read_text(encoding="utf-8"))
    try:
        for name, check in (("a", check_a), ("b", check_b), ("c", check_c)):
            raw = record[f"certificate_{name}"]
            print(f"list {name}: {len(raw)} profiles, {check(raw)} combinations covered")
        if not args:
            proof = (HERE / "PROOF.md").read_text(encoding="utf-8")
            print(f"PROOF.md, section 8: {check_printed(proof, record['certificate_a'])} cells right")
    except Refused as error:
        print(f"REFUSED: {error}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
