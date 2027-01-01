"""Independently re-check the recorded even-shift Rado numbers R^e_0(a,b) and their lower-bound colourings.

Run from the repo root:
    uv run python problems/even_shift_rado_numbers/verify.py          # result.json
    uv run python problems/even_shift_rado_numbers/verify.py PATH     # another record, e.g. a control

Definitions (B. Hopkins, "Introducing shift-constrained Rado numbers", INTEGERS 21A (2021) A16, pp. 2-4). A colouring
of [1, n] is a map chi: [1, n] -> {0, 1}. It lies in the even shift when every maximal run of 0s that is followed by a
1 inside [1, n] has even length (a terminal run of 0s may be odd). A solution of a x + b y = z is a triple of integers
x, y, z in [1, n], repeats allowed; it is monochromatic when chi(x) = chi(y) = chi(z). For 1 <= a <= b, R^e_0(a, b) is
the least n such that every even-shift colouring of [1, n] with chi(1) = 0 has a monochromatic solution.

For every recorded pair (a, b) this script checks, from these definitions only:
  1. the recorded colouring (given as runs [first, last, colour]) covers [1, N-1] exactly, has chi(1) = 0, lies in the
     even shift and has no monochromatic solution (every pair x, y with a x + b y <= N-1 is tried). Restricting it to
     [1, n] keeps both properties, so R^e_0(a, b) >= N;
  2. no colouring of [1, N] with chi(1) = 0 whose first 1 (if any) is at an odd position avoids monochromatic
     solutions, by a complete depth-first search with unit propagation (a colouring is rejected only when a triple is
     forced monochromatic or the first 1 is forced to an even position; a full colouring found is re-checked triple by
     triple). Every even-shift colouring with chi(1) = 0 is of this kind: its first 1, at c, ends the non-terminal run
     [1, c-1] of 0s, so c - 1 is even. So R^e_0(a, b) <= N, and the stronger statement of the folder (any colouring
     whose first 1 is at an odd position) holds too.
Then it checks the recorded N against a s (s-1) + b, s = a + b, the colouring against the one of PROOF.md, section 2
(0 on [1, s-2], 1 on [s-1, s(s-1)-1], 0 on [s(s-1), N-1]), that the pairs are exactly all 2 <= a <= b with a + b
even and a + b <= s_max, and (item 1 only, no search) the colouring of PROOF.md, section 2, for every such pair with
a + b <= lower_s_max. Integers only. Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
SEARCH_MOST = 30  # the search for larger pairs takes too long for CI
LOWER_MOST = 40
KEYS = {"problem", "equation", "source", "s_max", "lower_s_max", "pairs"}
PAIR_KEYS = {"a", "b", "N", "colouring"}


class Refused(Exception):
    """The record does not hold what it says."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Refused(message)


def whole(x: object) -> bool:
    return type(x) is int


def no_repeats(pairs: list[tuple[str, object]]) -> dict[str, object]:
    out = dict(pairs)
    need(len(out) == len(pairs), "a key is given twice")
    return out


# ---- item 1: a colouring of [1, n] --------------------------------------------------------------------------------


def expand(runs: object, n: int) -> list[int]:
    """chi as a list indexed 0..n (index 0 unused), from runs that must cover [1, n] in order"""
    need(
        isinstance(runs, list) and len(runs) >= 1,
        "the colouring is not a non-empty list of runs",
    )
    chi = [-1] * (n + 1)
    nxt = 1
    for run in runs:
        need(
            isinstance(run, list) and len(run) == 3 and all(whole(v) for v in run),
            f"bad run {run!r}",
        )
        first, last, colour = run
        need(first == nxt and last >= first, f"run {run!r} does not continue at {nxt}")
        need(colour in (0, 1), f"run {run!r} has a colour other than 0 and 1")
        need(last <= n, f"run {run!r} goes past {n}")
        for i in range(first, last + 1):
            chi[i] = colour
        nxt = last + 1
    need(nxt == n + 1, f"the runs end at {nxt - 1}, not at {n}")
    return chi


def in_even_shift(chi: list[int]) -> bool:
    n = len(chi) - 1
    run = 0
    for i in range(1, n + 1):
        if chi[i] == 0:
            run += 1
        else:
            if run % 2:
                return False
            run = 0
    return True


def monochromatic(a: int, b: int, chi: list[int]) -> tuple[int, int, int] | None:
    n = len(chi) - 1
    for x in range(1, n + 1):
        y = 1
        while a * x + b * y <= n:
            z = a * x + b * y
            if chi[x] == chi[y] == chi[z]:
                return (x, y, z)
            y += 1
    return None


def check_colouring(a: int, b: int, chi: list[int]) -> None:
    need(len(chi) >= 2 and chi[1] == 0, "chi(1) is not 0")
    need(in_even_shift(chi), "the colouring is not in the even shift")
    bad = monochromatic(a, b, chi)
    need(bad is None, f"monochromatic solution {bad}")


def explicit(a: int, b: int) -> list[int]:
    """the colouring of PROOF.md, section 2, on [1, N-1]"""
    s = a + b
    n = a * s * (s - 1) + b - 1
    return [-1] + [0 if i <= s - 2 or i >= s * (s - 1) else 1 for i in range(1, n + 1)]


# ---- item 2: complete search on [1, n] ----------------------------------------------------------------------------


def triples_through(a: int, b: int, n: int) -> list[list[tuple[int, int, int]]]:
    inc: list[list[tuple[int, int, int]]] = [[] for _ in range(n + 1)]
    for x in range(1, n + 1):
        y = 1
        while a * x + b * y <= n:
            t = (x, y, a * x + b * y)
            for e in set(t):
                inc[e].append(t)
            y += 1
    return inc


def none_avoids(a: int, b: int, n: int) -> tuple[bool, int]:
    """(True, nodes) if no colouring of [1, n] with chi(1) = 0 and its first 1 at an odd position (or no 1) avoids
    monochromatic solutions of a x + b y = z"""
    inc = triples_through(a, b, n)
    col = [-1] * (n + 1)
    trail: list[int] = []
    nodes = 0

    def assign(e: int, v: int) -> bool:
        if col[e] >= 0:
            return col[e] == v
        col[e] = v
        trail.append(e)
        return True

    def propagate(head: int) -> bool:
        while True:
            while head < len(trail):
                e = trail[head]
                head += 1
                for x, y, z in inc[e]:
                    cx, cy, cz = col[x], col[y], col[z]
                    if cx >= 0 and cx == cy:
                        ok = assign(z, 1 - cx)
                    elif cx >= 0 and cx == cz:
                        ok = assign(y, 1 - cx)
                    elif cy >= 0 and cy == cz:
                        ok = assign(x, 1 - cy)
                    else:
                        ok = True
                    if not ok:
                        return False
            # the first position not coloured 0: if it is coloured 1 it must be odd; if open and even, it is 0
            i = 1
            while i <= n and col[i] == 0:
                i += 1
            if i <= n and i % 2 == 0:
                if col[i] == 1:
                    return False
                assign(i, 0)
                continue
            return True

    def undo(mark: int) -> None:
        while len(trail) > mark:
            col[trail.pop()] = -1

    def leaf_ok() -> bool:
        first_one = next((i for i in range(1, n + 1) if col[i] == 1), None)
        return (
            col[1] == 0
            and (first_one is None or first_one % 2 == 1)
            and monochromatic(a, b, col) is None
        )

    def dfs() -> bool:
        """True if a colouring avoiding monochromatic solutions extends the current one"""
        nonlocal nodes
        nodes += 1
        v = next((i for i in range(1, n + 1) if col[i] < 0), None)
        if v is None:
            need(
                leaf_ok(),
                "internal: the search reached a colouring that fails the definitions",
            )
            return True
        for c in (0, 1):
            mark = len(trail)
            if assign(v, c) and propagate(mark) and dfs():
                return True
            undo(mark)
        return False

    if not (assign(1, 0) and propagate(0)):
        return True, nodes
    sys.setrecursionlimit(max(sys.getrecursionlimit(), 4 * n + 1000))
    return (not dfs()), nodes


# ---- the record ---------------------------------------------------------------------------------------------------


def pairs_up_to(smax: int) -> list[tuple[int, int]]:
    return [(a, s - a) for s in range(4, smax + 1, 2) for a in range(2, s // 2 + 1)]


def check(record: object, search: bool = True) -> list[str]:
    need(isinstance(record, dict), "the record is not an object")
    need(set(record) == KEYS, f"keys {sorted(record)} are not {sorted(KEYS)}")
    smax, lmax = record["s_max"], record["lower_s_max"]
    need(
        whole(smax) and 4 <= smax <= SEARCH_MOST and smax % 2 == 0, "s_max out of range"
    )
    need(
        whole(lmax) and smax <= lmax <= LOWER_MOST and lmax % 2 == 0,
        "lower_s_max out of range",
    )
    need(record["equation"] == "a x + b y = z", "wrong equation")
    pairs = record["pairs"]
    need(isinstance(pairs, list), "pairs is not a list")
    seen = []
    lines = []
    for entry in pairs:
        need(
            isinstance(entry, dict) and set(entry) == PAIR_KEYS,
            f"bad pair entry {entry!r}",
        )
        a, b, n = entry["a"], entry["b"], entry["N"]
        need(
            all(whole(v) for v in (a, b, n))
            and 2 <= a <= b
            and (a + b) % 2 == 0
            and n >= 2,
            f"bad pair {a, b}",
        )
        chi = expand(entry["colouring"], n - 1)
        check_colouring(a, b, chi)
        if search:
            unsat, _ = none_avoids(a, b, n)
            need(
                unsat,
                f"({a},{b}): a colouring of [1,{n}] avoids monochromatic solutions",
            )
        s = a + b
        need(n == a * s * (s - 1) + b, f"({a},{b}): N = {n} is not a s (s-1) + b")
        need(
            chi == explicit(a, b),
            f"({a},{b}): not the colouring of PROOF.md, section 2",
        )
        seen.append((a, b))
        lines.append(f"CLAIM: R^e_0({a},{b}) = {n}")
    need(
        seen == pairs_up_to(smax),
        "the pairs are not exactly all 2 <= a <= b, a + b even, a + b <= s_max, in order",
    )
    for a, b in pairs_up_to(lmax):
        check_colouring(a, b, explicit(a, b))
    lines.append(
        f"CLAIM: R^e_0(a,b) = a(a+b)(a+b-1)+b for every 2 <= a <= b with a+b even, a+b <= {smax}"
    )
    lines.append(
        "CLAIM: the colouring of PROOF.md, section 2, shows R^e_0(a,b) >= a(a+b)(a+b-1)+b for every 2 <= a <= b "
        f"with a+b even, a+b <= {lmax}"
    )
    return lines


def load(path: Path) -> object:
    return json.loads(path.read_text(), object_pairs_hook=no_repeats)


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        record = load(path)
        lines = check(record)
    except (Refused, ValueError, KeyError, TypeError) as e:
        print(f"REFUSED {path.name}: {e}")
        return 1
    for line in lines:
        print(line)
    print(f"ok: {path.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
