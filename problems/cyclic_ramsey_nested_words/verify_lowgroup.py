"""The finite check inside the proof of Theorem 9 (PROOF.md): no low group has more than L chords.

Run from the repo root:
    uv run python problems/cyclic_ramsey_nested_words/verify_lowgroup.py         # families.json
    uv run python problems/cyclic_ramsey_nested_words/verify_lowgroup.py PATH    # another input

What is checked. For j >= 1 and r >= 4 let p = jr + 1, and take runs of points indexed by s in Z, where
the run s has the length c(s mod p). The record lists the "heavy" types ar + b with their lengths
c >= 2; all other lengths are 1. A *low configuration* consists of numbers g_0, ..., g_D >= 0 and, for
each q with g_q > 0, a run X^q; put Y^q = X^q + rq. It satisfies

  (order)     X^q' <= X^q and Y^q <= Y^q' whenever q < q' and g_q, g_q' > 0;
  (counting)  every run s holds at most c(s) end points, where g_q chords put g_q end points into
              X^q and g_q into Y^q (so 2 g_0 into X^0 = Y^0).

PROOF.md shows that the chords with 0 <= q <= D of a red nested system form such a configuration. The
script shows g_0 + ... + g_D <= low_group_max for every r >= 4, and that the bound computed here is
exactly low_group_max. It does not check the rest of the proof of Theorem 9, which is written out in
PROOF.md, so it prints no CLAIM line. It also checks the two numerical facts that proof uses: the
values a - jb of the heavy types spread over exactly D, and 4j + 1 > 2D.

Why the enumeration is complete.
- Call q *placed* if g_q >= 2. Then the runs X^q and Y^q are both heavy. A level that is not placed has
  g_q <= 1. The enumeration runs over all sets of placed levels, all heavy runs for them that satisfy
  (order), and all g_q >= 2 that satisfy (counting) for the placed levels.
- A level that is not placed is counted with one chord, unless it lies between two consecutive placed
  levels q1 < q2 with X^q1 = X^q2 or Y^q1 = Y^q2. By (order) its left (right) end then lies in that very
  run, so all such levels together take at most the points that are left there. Every number of them
  from 0 up to that limit is tried. (If X and Y both agreed, q1 = q2.) This only drops
  conditions, so the maximum found is an upper bound for every low configuration.
- Shifting all runs by p changes nothing, so the first placed run is taken in the period 0 <= s < p.
- A heavy run is (a + jm) r + (b + m) for a heavy type ar + b and an integer m. By (order) every X^q and
  Y^q of a placed level lies within Dr of the first placed run, so |m| <= D // j + 2 is enough:
  |m| p <= Dr + p. The script uses twice that range.
- All steps are additions of rq and comparisons of numbers A r + B. For 4 <= r <= 2 B_max they are done
  with integers, one r at a time. For r > 2 B_max, where B_max bounds |B| over all runs in use, the sign
  of a difference A r + B, |B| <= 2 B_max < r, is the sign of A, or of B if A = 0. So the order is the
  lexicographic order of the pairs (A, B), the same for all these r, and one enumeration with pairs
  settles them all.

Exit 0 only if every family passes. Integers only.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("families.json")
KEYS = {"j", "D", "low_group_max", "heavy"}


class Reject(Exception):
    """The input is malformed or the bound does not hold."""


def _no_float(text: str) -> int:
    raise Reject(f"non-integer number {text}")


def _object(pairs: list[tuple[str, object]]) -> dict:
    out = dict(pairs)
    if len(out) != len(pairs):
        raise Reject("repeated key in an object")
    return out


def load(path: Path) -> object:
    try:
        return json.loads(
            path.read_text(encoding="utf-8"),
            parse_float=_no_float, parse_constant=_no_float, object_pairs_hook=_object,
        )
    except (OSError, ValueError, RecursionError) as exc:
        raise Reject(f"cannot read {path}: {exc}") from exc


def low_maximum(length: dict, first: list, shift, top: int) -> int:
    """The largest g_0 + ... + g_top. `length` gives the heavy runs; runs are integers or pairs and
    are compared with <=; `first` are the heavy runs of one period; `shift(s, q)` is s + rq."""
    best = 0

    def extend(level: int, left, right, used: dict, total: int) -> None:
        """`level` is the last placed level (-1 if none), with runs left and right."""
        nonlocal best
        best = max(best, total + top - level)  # no further placed level: at most one chord each
        for q in range(level + 1, top + 1):
            between = q - level - 1
            for x in first if level < 0 else length:
                y = shift(x, q)
                if y not in length:
                    continue
                shared = None
                if level >= 0:
                    if not (x <= left and right <= y):
                        continue
                    shared = x if x == left else y if y == right else None
                for single in (between,) if shared is None else range(between + 1):
                    now = dict(used)
                    if shared is not None:
                        now[shared] += single
                        if now[shared] > length[shared]:
                            break
                    room_x, room_y = length[x] - now.get(x, 0), length[y] - now.get(y, 0)
                    for g in range(2, (room_x // 2 if q == 0 else min(room_x, room_y)) + 1):
                        then = dict(now)
                        then[x] = then.get(x, 0) + g
                        then[y] = then.get(y, 0) + g
                        extend(q, x, y, then, total + single + g)

    extend(-1, None, None, {}, 0)
    return best


def check_family(family: object) -> tuple[int, int, int, int, int]:
    """(j, D, L, E, the largest r tried on its own); E is the sum of the lengths minus p."""
    if not isinstance(family, dict) or set(family) != KEYS:
        raise Reject(f"a family must have exactly the keys {', '.join(sorted(KEYS))}")
    j, top, bound, heavy = family["j"], family["D"], family["low_group_max"], family["heavy"]
    if any(type(v) is not int for v in (j, top, bound)) or not 1 <= j <= 6 or not 0 <= top <= 12:
        raise Reject("j, D and low_group_max must be integers with 1 <= j <= 6 and 0 <= D <= 12")
    if not isinstance(heavy, list) or not 1 <= len(heavy) <= 10:
        raise Reject("heavy must be a list of 1 to 10 runs")
    for row in heavy:
        if not isinstance(row, list) or len(row) != 3 or any(type(v) is not int for v in row):
            raise Reject("each heavy run must be [a, b, length] with three integers")
        a, b, c = row
        # 0 <= ar + b <= jr for every r >= 4, and different (a, b) give different types
        if not (0 <= a <= j and 0 <= b <= (3 if a < j else 0) and 2 <= c <= 50):
            raise Reject(f"heavy run {row} is out of range")
    if len({(a, b) for a, b, _ in heavy}) != len(heavy):
        raise Reject("a heavy type is listed twice")
    values = [a - j * b for a, b, _ in heavy]
    if max(values) - min(values) != top:
        raise Reject(f"j = {j}: the heavy types spread over {max(values) - min(values)}, not D = {top}")
    if not 4 * j + 1 > 2 * top:
        raise Reject(f"j = {j}: the low and the high group overlap for r = 4")

    reach = 2 * (top // j + 2)
    pairs = {(a + j * m, b + m): c for a, b, c in heavy for m in range(-reach, reach + 1)}
    limit = 2 * max(abs(b) for _, b in pairs)
    period = [(a, b) for a, b, _ in heavy]
    found = {"r > " + str(limit): low_maximum(pairs, period, lambda s, q: (s[0] + q, s[1]), top)}
    for r in range(4, limit + 1):
        runs = {a * r + b: c for (a, b), c in pairs.items()}
        if len(runs) != len(pairs):
            raise Reject(f"j = {j}, r = {r}: two heavy runs coincide")
        found[f"r = {r}"] = low_maximum(runs, [a * r + b for a, b in period], lambda s, q: s + r * q, top)
    for case, value in found.items():
        if value > bound:
            raise Reject(f"j = {j}, {case}: a low group may have {value} chords, more than {bound}")
    if max(found.values()) != bound:
        raise Reject(f"j = {j}: the computed bound is {max(found.values())}, not {bound}")
    return j, top, bound, sum(c - 1 for _, _, c in heavy), limit


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        document = load(path)
        if not isinstance(document, dict) or set(document) != {"definition", "families"}:
            raise Reject("the record must have exactly the keys definition, families")
        if not isinstance(document["definition"], str):
            raise Reject("definition must be text")
        families = document["families"]
        if not isinstance(families, list) or not families:
            raise Reject("families must be a non-empty list")
        rows = [check_family(family) for family in families]
        if len({row[0] for row in rows}) != len(rows):
            raise Reject("two families with the same j")
    except Reject as exc:
        print("REJECT:", exc, file=sys.stderr)
        return 1
    for j, top, bound, extra, limit in rows:
        print(
            f"ok: j = {j}: g_0 + ... + g_{top} <= {bound} for r = 4..{limit} one by one and for all r > {limit}; "
            f"with PROOF.md the word of length r * ({j}r + {extra + 1}) has at most "
            f"{j}r + {2 * bound - 2 * top} nested red chords"
        )
    print("verified")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
