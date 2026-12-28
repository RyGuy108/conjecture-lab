"""Independently re-check nine voters in space with more than one finagle point and more than one point in the least epsilon-core.

Run from the repo root:
    uv run python problems/election_solution_points/verify.py            # result.json
    uv run python problems/election_solution_points/verify.py PATH       # another record, e.g. a control

A point z beats x if more than half of the voters are strictly closer to z than to x. With a = "radius" and p = "point" this script checks, in
whole numbers, that
  1. the voters are nine different points, in the same positions after a change of sign of the third coordinate, and p is not in the plane x3 = 0;
  2. each of the three "centres" y lies in that plane, and |y - v| + a <= |v| holds for a majority of the voters v;
  3. every unit vector w of that plane has w.y >= a for one of the three centres y: the triangle of the vectors w with w.y <= a for all three
     lies inside the unit circle;
  4. no open ball of radius a has only points that beat p. All points that beat p lie in the cube with centre 0 and half side "half_side". The
     string "tree" tells how the cube is split: "s" stands for a cube that is split into eight halves, which follow in the order of their
     signs (-, -, -), (-, -, +), ..., (+, +, +); "d" for a cube without a point that beats p, because a majority of the voters has no point
     in it that is closer than p; "w" for a cube with a witness, a point that does not beat p and is less than a away from every point of the cube.
By PROOF.md, section 4, it follows from 1 to 3 that both radii are at least a at every point of the plane x3 = 0, and from 4 that both are below
a at p, so that by symmetry neither least value is attained at one point only. Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from itertools import product
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
KEYS = {"voters", "radius", "point", "centres", "centre_unit", "half_side", "unit", "tree", "witnesses"}
VOTERS = 9
MAJORITY = 5
BIGGEST = 10**9
LONGEST = 10**5


class Refused(Exception):
    """The record does not hold what it says."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Refused(message)


def no_repeats(pairs: list[tuple[str, object]]) -> dict[str, object]:
    out = dict(pairs)
    need(len(out) == len(pairs), "a key is given twice")
    return out


def whole(x: object, low: int = -BIGGEST) -> int:
    need(type(x) is int and low <= x <= BIGGEST, "a whole number of moderate size is needed")
    return x


def point(x: object) -> tuple[int, int, int]:
    need(type(x) is list and len(x) == 3, "a point needs three coordinates")
    return tuple(whole(t) for t in x)


def square(x: tuple[int, ...]) -> int:
    return sum(t * t for t in x)


def minus(x: tuple[int, ...], y: tuple[int, ...]) -> tuple[int, ...]:
    return tuple(s - t for s, t in zip(x, y, strict=True))


def check_balls(voters: list[tuple[int, ...]], centres: list[tuple[int, ...]], unit: int, a: int, b: int) -> None:
    """Parts 2 and 3 for the radius a/b; the centres are in units of 1/unit."""
    for y in centres:
        need(y[2] == 0, "a centre is not in the plane x3 = 0")
        inside = 0
        for v in voters:
            # in units of 1/(b unit): r = a unit, |v| = b unit |v|, and |y - v| <= |v| - r is the same as |v| >= r and
            # 2 r |v| <= |v|^2 + r^2 - |y - v|^2, which is squared once more
            r, vv = a * unit, square(v) * (b * unit) ** 2
            gap = vv + r * r - square(tuple(b * (s - unit * t) for s, t in zip(y, v, strict=True)))
            inside += vv >= r * r and gap >= 0 and 4 * r * r * vv <= gap * gap
        need(inside >= MAJORITY, "a ball is not inside the balls of a majority")
    for i in range(3):
        y, z = centres[i], centres[(i + 1) % 3]
        det = y[0] * z[1] - y[1] * z[0]
        need(det > 0, "the centres do not go once round 0 in the positive sense")
        # the corner w with w.y = w.z = a/b has |w|^2 = (a/b)^2 |y - z|^2 / det^2
        need(a * a * unit * unit * square(minus(y, z)) < b * b * det * det, "a direction of the plane is not covered by a ball")


def check_cover(voters: list[tuple[int, ...]], p: tuple[int, ...], half: int, unit: int, a: int, b: int, tree: str, witnesses: list[object]) -> None:
    """Part 4, with all lengths in units of 1/unit."""
    reach = [unit * unit * square(minus(p, v)) for v in voters]
    place = [tuple(unit * t for t in v) for v in voters]
    for v, r in zip(voters, reach, strict=True):
        for t in v:
            need(half >= abs(t) and r <= (unit * (half - abs(t))) ** 2, "the first cube is too small")
    left = [((0, 0, 0), half * unit)]
    used = 0
    for letter in tree:
        need(bool(left), "the tree goes on after its last cube")
        c, h = left.pop()
        if letter == "s":
            need(h % 2 == 0, "a cube is too small to be split")
            h //= 2
            left += [tuple([tuple(s + e * h for s, e in zip(c, signs, strict=True)), h]) for signs in reversed(list(product((-1, 1), repeat=3)))]
        elif letter == "d":
            far = sum(sum(max(0, abs(s - t) - h) ** 2 for s, t in zip(c, v, strict=True)) >= r for v, r in zip(place, reach, strict=True))
            need(far >= MAJORITY, "a cube marked d may hold a point that beats p")
        elif letter == "w":
            need(used < len(witnesses), "a witness is missing")
            z = point(witnesses[used])
            used += 1
            need(sum(square(minus(z, v)) >= r for v, r in zip(place, reach, strict=True)) >= MAJORITY, "a witness beats p")
            need(b * b * sum((abs(s - t) + h) ** 2 for s, t in zip(z, c, strict=True)) < (a * unit) ** 2, "a witness is too far away")
        else:
            raise Refused("the tree has a letter other than s, d and w")
    need(not left, "the tree stops too early")
    need(used == len(witnesses), "there are witnesses left over")


def check(record: object) -> str:
    need(type(record) is dict and set(record) == KEYS, "wrong keys")
    need(type(record["voters"]) is list and len(record["voters"]) == VOTERS, f"{VOTERS} voters are needed")
    voters = [point(v) for v in record["voters"]]
    need(len(set(voters)) == VOTERS, "two voters are at the same place")
    need({(x, y, -z) for x, y, z in voters} == set(voters), "the voters are not symmetric in the third coordinate")
    need(type(record["radius"]) is list and len(record["radius"]) == 2, "the radius must be a fraction")
    a, b = (whole(t, 1) for t in record["radius"])
    p = point(record["point"])
    need(p[2] != 0, "the point is in the plane x3 = 0")
    need(type(record["centres"]) is list and len(record["centres"]) == 3, "three centres are needed")
    check_balls(voters, [point(y) for y in record["centres"]], whole(record["centre_unit"], 1), a, b)
    tree, witnesses = record["tree"], record["witnesses"]
    need(type(tree) is str and len(tree) <= LONGEST and type(witnesses) is list, "the tree must be a string and the witnesses a list")
    check_cover(voters, p, whole(record["half_side"], 1), whole(record["unit"], 1), a, b, tree, witnesses)
    return (
        f"for majority rule with the nine voters {', '.join(str(v) for v in voters)} the finagle radius and the epsilon radius are at least {a}/{b} "
        f"at every point of the plane x3 = 0 and less than {a}/{b} at {p}"
    )


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        statement = check(json.loads(path.read_text(), object_pairs_hook=no_repeats))
    except (Refused, ValueError) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    print(f"CLAIM: {statement}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
