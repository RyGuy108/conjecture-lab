"""Independently re-check the recorded values of W(e x^2 + f x; 4).

Run from the repo root:
    uv run python problems/quadratic_vdw_four_colour/verify.py            # the recorded result
    uv run python problems/quadratic_vdw_four_colour/verify.py PATH       # another input, e.g. a control

W(P; 4) is the least N such that every 4-colouring of [N] = {1, ..., N} has distinct u, v of
one colour with |u - v| = |P(d)| != 0 for some integer d (arXiv:2611.14913, Definition 1.3).
For each entry (e, f, W, colouring) of the record this checks both halves of W = N exactly:

1. lower bound W > N - 1: the recorded colouring of [N - 1] uses colours 0-3 and has no two
   integers of one colour at a distance in D(P);
2. upper bound W <= N: an exhaustive backtracking search finds no proper 4-colouring of [N].

D(P) is rebuilt here from e and f by solving e d^2 + f d = +-g for an integer d with exact
integer square roots, not by listing values of P as search.py does. The backtracking colours
the most constrained vertex first (fewest colours left, then most neighbours), removes a
vertex's colour from its uncoloured neighbours and backtracks when one has none left, and
tries colours in order of first use: at each step the colours not used so far are
interchangeable, so it tries only the first of them. No SAT solver and no code from
search.py is used. Exit 0 only if every entry passes.
"""

from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
COLOURS = 4


def is_int(x: object) -> bool:
    return type(x) is int


def in_d(e: int, f: int, g: int) -> bool:
    """Is g = |e d^2 + f d| for some integer d with e d^2 + f d != 0? (g >= 1)"""
    for t in (g, -g):
        disc = f * f + 4 * e * t
        if disc < 0:
            continue
        s = math.isqrt(disc)
        if s * s != disc:
            continue
        # d = (-f +- s) / (2e) must be an integer
        if (s - f) % (2 * e) == 0 or (-s - f) % (2 * e) == 0:
            return True
    return False


def distance_set(e: int, f: int, n: int) -> list[int]:
    """All g in [1, n - 1] that lie in D(e x^2 + f x)."""
    return [g for g in range(1, n) if in_d(e, f, g)]


def proper(colouring: list[int], dists: list[int]) -> bool:
    """No two positions at a distance in dists share a colour."""
    n = len(colouring)
    for u in range(n):
        for g in dists:
            v = u + g
            if v < n and colouring[u] == colouring[v]:
                return False
    return True


def colourable(n: int, dists: list[int], k: int = COLOURS) -> tuple[bool, int]:
    """(does the graph on n vertices with u ~ v iff |u - v| in dists have a proper k-colouring,
    number of search nodes). Exhaustive; see the module docstring."""
    dset = set(dists)
    nbrs = [[v for v in range(n) if abs(u - v) in dset] for u in range(n)]
    colour = [-1] * n
    allowed = [(1 << k) - 1] * n  # bit c set: colour c not used by a coloured neighbour
    nodes = 0

    def choose() -> int:
        best, best_key = -1, None
        for u in range(n):
            if colour[u] < 0:
                key = (bin(allowed[u]).count("1"), -len(nbrs[u]))
                if best_key is None or key < best_key:
                    best, best_key = u, key
        return best

    def extend(used: int) -> bool:
        nonlocal nodes
        nodes += 1
        u = choose()
        if u < 0:
            return True
        for c in range(min(used + 1, k)):
            bit = 1 << c
            if not allowed[u] & bit:
                continue
            colour[u] = c
            removed = []
            dead = False
            for v in nbrs[u]:
                if colour[v] < 0 and allowed[v] & bit:
                    allowed[v] &= ~bit
                    removed.append(v)
                    if allowed[v] == 0:
                        dead = True
            if not dead and extend(max(used, c + 1)):
                return True
            for v in removed:
                allowed[v] |= bit
            colour[u] = -1
        return False

    return extend(0), nodes


def check_entry(ent: object) -> str | None:
    """None if the entry verifies, else the reason it does not."""
    if not isinstance(ent, dict):
        return "entry is not an object"
    e, f, w, col = ent.get("e"), ent.get("f"), ent.get("W"), ent.get("colouring")
    if not (is_int(e) and is_int(f) and is_int(w)):
        return "e, f and W must be integers"
    if e < 1:
        return "need e >= 1"
    if w < 2:
        return "need W >= 2"
    if not isinstance(col, str) or len(col) != w - 1:
        return f"colouring must be a string of length W - 1 = {w - 1}"
    if any(ch not in "0123" for ch in col):
        return "colours must be the digits 0-3"
    if not isinstance(ent.get("source"), str):
        return "missing source"
    dists = distance_set(e, f, w)
    if not proper([int(ch) for ch in col], distance_set(e, f, w - 1)):
        return f"colouring of [{w - 1}] has a monochromatic pair"
    ok, nodes = colourable(w, dists)
    if ok:
        return f"[{w}] has a proper 4-colouring, so W > {w}"
    print(f"  W({e}x^2 + {f}x; 4) = {w}: colouring of [{w - 1}] proper; [{w}] not 4-colourable "
          f"({nodes} search nodes); D = {dists}")
    return None


def reject_float(text: str) -> None:
    raise ValueError(f"float {text} in record")


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        data = json.loads(path.read_text(), parse_float=reject_float)
    except (OSError, ValueError) as exc:
        print(f"FAIL: cannot read {path}: {exc}", file=sys.stderr)
        return 1
    if not isinstance(data, dict) or data.get("colours") != COLOURS or not is_int(data.get("colours")):
        print("FAIL: record must say colours = 4", file=sys.stderr)
        return 1
    entries = data.get("entries")
    if not isinstance(entries, list) or not entries:
        print("FAIL: no entries", file=sys.stderr)
        return 1
    seen = set()
    start = time.monotonic()
    for ent in entries:
        key = (ent.get("e"), ent.get("f")) if isinstance(ent, dict) else None
        if key in seen:
            print(f"FAIL: duplicate entry {key}", file=sys.stderr)
            return 1
        seen.add(key)
        reason = check_entry(ent)
        if reason is not None:
            print(f"FAIL: {key}: {reason}", file=sys.stderr)
            return 1
    print(f"OK: {len(entries)} values of W(e x^2 + f x; 4) verified in "
          f"{int(time.monotonic() - start)} s ({path})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
