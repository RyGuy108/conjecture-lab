"""Independently re-check the recorded two-colour Rado numbers of Dwivedi and Tripathi's equations.

Run from the repo root:
    uv run python problems/rado_numbers_dwivedi_tripathi/verify.py          # result.json
    uv run python problems/rado_numbers_dwivedi_tripathi/verify.py PATH     # another record, e.g. a control

Definitions (STATEMENT.md). For integers k >= 1, a >= 1 and d >= 0, a solution of
    x_1 + ... + x_k + a w + d = z                                                    (E)
in [1, n] is a tuple of integers x_1, ..., x_k, w, z in [1, n] satisfying it; entries may repeat. Under a colouring
chi: [1, n] -> {0, 1} it is monochromatic when all its entries have one colour. The Rado number of (E) is the least n
such that every colouring of [1, n] has a monochromatic solution. With k = 1 and d = -c, (E) is x1 + a x2 - x3 = c,
whose Rado number is Rad_2(1, a, -1; c) (Dwivedi and Tripathi, INTEGERS 20 (2020) #A36); with k = m - 2 and d = -c it
is x_1 + ... + x_(m-2) + a x_(m-1) - x_m = c, whose Rado number is R(a, c; m) (INTEGERS 22 (2022) #A90).

For every recorded case (k, a, d) with N the recorded value this script checks, from these definitions only:
  1. N is the formula: (a+3)(a-c)+1 for the three-variable cases, (a+m)(a+m-c-3)+1 for the m-variable ones;
  2. the recorded colouring (runs [first, last, colour]) covers [1, N-1] exactly, is the colouring of PROOF.md,
     section 1 (0 on [1, T], 1 on [T+1, (S+1)T], 0 on [(S+1)T+1, N-1], S = k + a, T = S-1+d), and has no
     monochromatic solution (for each colour class C, the k-fold sums of C plus a w, w in C, plus d, are compared
     with C). Restricting it to [1, n] keeps this, so the Rado number is at least N;
  3. no colouring of [1, N] with chi(1) = 0 avoids monochromatic solutions, by a complete depth-first search that
     colours 1, 2, ..., N in order and rejects a colour for v exactly when it completes a monochromatic solution
     with largest entry z = v (in every solution z exceeds every other entry, because k >= 1, a >= 1 and every
     entry is at least 1). Swapping the colours shows that chi(1) = 0 loses nothing. So the Rado number is at most N;
  4. the recorded cases are exactly those of the stated box (the three-variable box: 1 <= a <= a_max,
     0 <= -c <= d_max, nu2(a) <= nu2(c); the m-variable box: 4 <= m <= m_max, 1 <= a <= a_max, 0 <= -c <= d_max,
     c(a+m) even), plus the listed extra m-variable cases outside the box;
  5. for every pair of the boxes left out (where the number does not exist) a colouring of [1, M] with no
     monochromatic solution, M = obstructed_checked_to: chi(n) = floor((n-1)/2^beta) mod 2 with 2^beta || c for
     the three-variable pairs (Dwivedi and Tripathi 2020, Theorem 1), the parity of n for the m-variable ones.
  6. the cases with c > 0 and a < m (positive_c; no formula, PROOF.md, section 6): the cases are exactly the box
     4 <= m <= m_max, 1 <= a <= m-1, 1 <= c <= c_max, c(a+m) even; for each, N is at most every bound of PROOF.md,
     section 6, that applies, the recorded colouring of [1, N-1] has no monochromatic solution, and no colouring
     of [1, N] with chi(1) = 0 avoids one, by a second complete search that allows the entry x_m anywhere (for
     c > 0 it need not be the largest entry); for the pairs of that box with c(a+m) odd, the parity colouring of
     [1, M] has no monochromatic solution.
Integers only. Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
KEYS = {"problem", "source", "three_variable", "m_variable", "positive_c", "obstructed_checked_to"}
P_KEYS = {"equation", "m_max", "c_max", "cases"}
THREE_KEYS = {"equation", "a_max", "d_max", "cases"}
M_KEYS = {"equation", "m_max", "a_max", "d_max", "cases", "extra"}
CASE3_KEYS = {"a", "c", "N", "colouring"}
CASEM_KEYS = {"a", "m", "c", "N", "colouring"}
A3_MOST, D3_MOST = 6, 8  # larger boxes take too long for CI
MM_MOST, AM_MOST, DM_MOST = 7, 6, 6
PM_MOST, PC_MOST = 6, 6
N_MOST = 160
M_MOST = 2000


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


def no_float(text: str) -> object:
    raise Refused(f"a float in the record: {text}")


def nu2(n: int) -> int:
    """2-adic valuation; nu2(0) is taken as larger than every other value"""
    if n == 0:
        return 10**9
    n = abs(n)
    v = 0
    while n % 2 == 0:
        n //= 2
        v += 1
    return v


# ---- a colouring of [1, n] ----------------------------------------------------------------------------------------


def expand(runs: object, n: int) -> list[int]:
    """chi as a list indexed 0..n (index 0 unused), from runs that must cover [1, n] in order"""
    need(isinstance(runs, list) and len(runs) >= 1, "the colouring is not a non-empty list of runs")
    chi = [-1] * (n + 1)
    nxt = 1
    for run in runs:
        need(isinstance(run, list) and len(run) == 3 and all(whole(v) for v in run), f"bad run {run!r}")
        first, last, colour = run
        need(first == nxt and last >= first, f"run {run!r} does not continue at {nxt}")
        need(colour in (0, 1), f"run {run!r} has a colour other than 0 and 1")
        need(last <= n, f"run {run!r} goes past {n}")
        for i in range(first, last + 1):
            chi[i] = colour
        nxt = last + 1
    need(nxt == n + 1, f"the runs end at {nxt - 1}, not at {n}")
    return chi


def lower_colouring(k: int, a: int, d: int) -> list[int]:
    """the colouring of PROOF.md, section 1, on [1, (S+2)T]"""
    s = k + a
    t = s - 1 + d
    n = (s + 2) * t
    return [-1] + [1 if t + 1 <= i <= (s + 1) * t else 0 for i in range(1, n + 1)]


def monochromatic(k: int, a: int, d: int, chi: list[int]) -> int | None:
    """the largest entry z of some monochromatic solution of (E) in [1, n], or None"""
    n = len(chi) - 1
    full = (1 << (n + 1)) - 1
    for colour in (0, 1):
        cls = [v for v in range(1, n + 1) if chi[v] == colour]
        sums = 1  # the 0-fold sums: {0}
        for _ in range(k):
            nxt = 0
            for e in cls:
                nxt |= sums << e
            sums = nxt & full
        left = 0  # every x_1 + ... + x_k + a w with all entries in the class
        for w in cls:
            left |= sums << (a * w)
        left &= full
        for z in cls:
            if z - d >= 0 and (left >> (z - d)) & 1:
                return z
    return None


def periodic(n: int, half: int) -> list[int]:
    """chi(v) = floor((v-1)/half) mod 2 on [1, n]"""
    return [-1] + [((v - 1) // half) % 2 for v in range(1, n + 1)]


# ---- complete search on [1, n] ------------------------------------------------------------------------------------


def none_avoids(k: int, a: int, d: int, n: int) -> tuple[bool, int]:
    """(True, nodes) if no colouring of [1, n] with chi(1) = 0 avoids monochromatic solutions of (E)"""
    full = (1 << (n + 1)) - 1
    nodes = 0

    def grow(sums: list[int], e: int) -> list[int]:
        # sums[j] = set of j-fold sums of the class, as a bit mask; add the element e
        out = [1]
        for j in range(1, k + 1):
            out.append((sums[j] | (out[j - 1] << e)) & full)
        return out

    def completes(sums: list[int], members: list[int], v: int) -> bool:
        target = v - d
        for w in members:
            rest = target - a * w
            if rest >= k and (sums[k] >> rest) & 1:
                return True
        return False

    def dfs(v: int, state: list[tuple[list[int], list[int]]]) -> bool:
        """True if some colouring of [v, n] extends the current one without a monochromatic solution"""
        nonlocal nodes
        nodes += 1
        if v > n:
            return True
        for colour in (0, 1):
            sums, members = state[colour]
            if completes(sums, members, v):
                continue
            nxt = list(state)
            nxt[colour] = (grow(sums, v), members + [v])
            if dfs(v + 1, nxt):
                return True
        return False

    empty = [1] + [0] * k
    start = [(grow(empty, 1), [1]), (empty, [])]
    old = sys.getrecursionlimit()
    sys.setrecursionlimit(max(old, 4 * n + 100))
    try:
        found = dfs(2, start)
    finally:
        sys.setrecursionlimit(old)
    return (not found), nodes


# ---- c > 0: x_m need not be the largest entry ------------------------------------------------------------------


def mono_any(k: int, a: int, c: int, members: list[int]) -> int | None:
    """an entry x_m = z of some solution of x_1 + ... + x_k + a w - z = c with every entry in members, or None"""
    sums = 1
    for _ in range(k):  # the k-fold sums of the class (no bound: they are at most k * max(members))
        nxt = 0
        for e in members:
            nxt |= sums << e
        sums = nxt
    left = 0
    for w in members:
        left |= sums << (a * w)
    for z in members:
        if z + c >= 0 and (left >> (z + c)) & 1:
            return z
    return None


def none_avoids_any(k: int, a: int, c: int, n: int) -> bool:
    """True if no colouring of [1, n] with chi(1) = 0 has no monochromatic solution of the equation with constant c
    (colour 1, 2, ..., n in order; a class takes v only if it then still has no monochromatic solution)"""
    if mono_any(k, a, c, [1]) is not None:
        return True

    def dfs(v: int, classes: tuple[list[int], list[int]]) -> bool:
        if v > n:
            return True
        for colour in (0, 1):
            grown = classes[colour] + [v]
            if mono_any(k, a, c, grown) is not None:
                continue
            nxt = (grown, classes[1]) if colour == 0 else (classes[0], grown)
            if dfs(v + 1, nxt):
                return True
        return False

    old = sys.getrecursionlimit()
    sys.setrecursionlimit(max(old, 4 * n + 100))
    try:
        return not dfs(2, ([1], []))
    finally:
        sys.setrecursionlimit(old)


def bounds_pos(a: int, m: int, c: int) -> list[int]:
    """the upper bounds of PROOF.md, section 6, for c > 0: sigma = a+m-3, B = a+m-4, S = a+m-2"""
    sigma, bb, s = a + m - 3, a + m - 4, a + m - 2
    if c == sigma:
        return [1]
    out = []
    if (c - sigma) % 2 == 0:  # Corollary 6.3 and Remark 6.4 (any B), with the scaling of Lemma 6.1
        lam = (c - sigma) // 2
        out.append(lam * s + 1 if lam > 0 else -lam * (2 * s + 4) + 1)
    if bb % 2 == 0:  # Lemmas 6.5 and 6.6 (B even), with the scaling
        lam = c - sigma
        out.append(2 * bb * lam + 1 if lam > 0 else -lam * (2 * bb + 4) + 1)
    return out


def check_positive(pos: object, top: int) -> list[str]:
    need(isinstance(pos, dict) and set(pos) == P_KEYS, "positive_c does not have the expected keys")
    need(pos["equation"] == "x1 + ... + x(m-2) + a x(m-1) - xm = c", "positive_c is for another equation")
    m_max, c_max = pos["m_max"], pos["c_max"]
    need(whole(m_max) and 4 <= m_max <= PM_MOST, f"positive_c m_max is not an integer in [4, {PM_MOST}]")
    need(whole(c_max) and 1 <= c_max <= PC_MOST, f"positive_c c_max is not an integer in [1, {PC_MOST}]")
    box = [(a, m, c) for m in range(4, m_max + 1) for a in range(1, m) for c in range(1, c_max + 1)
           if (c * (a + m)) % 2 == 0]
    cases = pos["cases"]
    need(isinstance(cases, list), "positive_c cases is not a list")
    for case in cases:
        need(isinstance(case, dict) and set(case) == CASEM_KEYS, f"a positive-c case has bad keys: {case!r}")
        need(all(whole(case[x]) for x in ("a", "m", "c", "N")), f"a positive-c case has a non-integer: {case!r}")
    need([(case["a"], case["m"], case["c"]) for case in cases] == box, "the positive-c cases are not exactly the box")
    lines = []
    for case in cases:
        a, m, c, n_rec = case["a"], case["m"], case["c"], case["N"]
        label = f"R({a},{c};{m})"
        need(1 <= n_rec <= N_MOST, f"{label}: N = {n_rec} is not in [1, {N_MOST}]")
        for bound in bounds_pos(a, m, c):
            need(n_rec <= bound, f"{label}: N = {n_rec} is above the bound {bound} of PROOF.md, section 6")
        if n_rec == 1:
            need(case["colouring"] == [], f"{label}: N = 1, but a colouring is given")
        else:
            chi = expand(case["colouring"], n_rec - 1)
            for colour in (0, 1):
                bad = mono_any(m - 2, a, c, [v for v in range(1, n_rec) if chi[v] == colour])
                need(bad is None, f"{label}: the colouring of [1, N-1] has a monochromatic solution with x_m = {bad}")
        need(none_avoids_any(m - 2, a, c, n_rec), f"{label}: some colouring of [1, N] avoids monochromatic solutions")
        lines.append(f"CLAIM: {label} = {n_rec}")
    odd = [v for v in range(1, top + 1) if v % 2 == 1]
    even = [v for v in range(1, top + 1) if v % 2 == 0]
    for m in range(4, m_max + 1):
        for a in range(1, m):
            for c in range(1, c_max + 1):
                if (c * (a + m)) % 2 == 1:
                    for cls in (odd, even):
                        bad = mono_any(m - 2, a, c, cls)
                        need(bad is None, f"a = {a}, m = {m}, c = {c}: the parity colouring fails at x_m = {bad}")
    lines.append(
        "CLAIM: R(a,c;m) exists iff c(a+m) is even, with the recorded values, for every 4 <= m <= "
        f"{m_max}, 1 <= a <= m-1 and 1 <= c <= {c_max}"
    )
    return lines


# ---- the record ---------------------------------------------------------------------------------------------------


def check_case(k: int, a: int, d: int, n_rec: int, runs: object, formula: int, label: str) -> None:
    need(n_rec == formula, f"{label}: N = {n_rec}, but the formula gives {formula}")
    need(n_rec <= N_MOST, f"{label}: N = {n_rec} is too large for this check")
    chi = expand(runs, n_rec - 1)
    need(chi == lower_colouring(k, a, d), f"{label}: the colouring is not the one of PROOF.md, section 1")
    bad = monochromatic(k, a, d, chi)
    need(bad is None, f"{label}: the colouring of [1, N-1] has a monochromatic solution with z = {bad}")
    done, _ = none_avoids(k, a, d, n_rec)
    need(done, f"{label}: some colouring of [1, N] avoids monochromatic solutions")


def check(record: object) -> list[str]:
    need(isinstance(record, dict) and set(record) == KEYS, "the record does not have the expected keys")
    need(record["problem"] == "rado_numbers_dwivedi_tripathi", "the record is for another problem")
    need(isinstance(record["source"], str), "source is not a text")
    top = record["obstructed_checked_to"]
    need(whole(top) and 1 <= top <= M_MOST, "obstructed_checked_to is not an integer in [1, 2000]")
    lines: list[str] = []

    three = record["three_variable"]
    need(isinstance(three, dict) and set(three) == THREE_KEYS, "three_variable does not have the expected keys")
    need(three["equation"] == "x1 + a x2 - x3 = c", "three_variable is for another equation")
    a_max, d_max = three["a_max"], three["d_max"]
    need(whole(a_max) and 1 <= a_max <= A3_MOST, f"three_variable a_max is not an integer in [1, {A3_MOST}]")
    need(whole(d_max) and 0 <= d_max <= D3_MOST, f"three_variable d_max is not an integer in [0, {D3_MOST}]")
    box = [(a, -d) for a in range(1, a_max + 1) for d in range(0, d_max + 1) if nu2(a) <= nu2(d)]
    cases = three["cases"]
    need(isinstance(cases, list), "three_variable cases is not a list")
    for case in cases:
        need(isinstance(case, dict) and set(case) == CASE3_KEYS, f"a three-variable case has bad keys: {case!r}")
        need(all(whole(case[x]) for x in ("a", "c", "N")), f"a three-variable case has a non-integer: {case!r}")
    need([(case["a"], case["c"]) for case in cases] == box, "the three-variable cases are not exactly the box")
    for case in cases:
        a, c, n_rec = case["a"], case["c"], case["N"]
        check_case(1, a, -c, n_rec, case["colouring"], (a + 3) * (a - c) + 1, f"Rad_2(1,{a},-1;{c})")
        lines.append(f"CLAIM: Rad_2(1,{a},-1;{c}) = {n_rec}")
    for a in range(1, a_max + 1):
        for d in range(1, d_max + 1):
            if nu2(a) > nu2(d):
                bad = monochromatic(1, a, d, periodic(top, 2 ** nu2(d)))
                need(bad is None, f"a = {a}, c = {-d}: the periodic colouring fails at {bad}")
    lines.append(
        "CLAIM: Rad_2(1,a,-1;c) = (a+3)(a-c)+1 for every a >= 1 and c <= 0 with nu2(a) <= nu2(c), "
        f"-c <= {d_max} and a <= {a_max}"
    )

    mv = record["m_variable"]
    need(isinstance(mv, dict) and set(mv) == M_KEYS, "m_variable does not have the expected keys")
    need(mv["equation"] == "x1 + ... + x(m-2) + a x(m-1) - xm = c", "m_variable is for another equation")
    m_max, a_max, d_max = mv["m_max"], mv["a_max"], mv["d_max"]
    need(whole(m_max) and 4 <= m_max <= MM_MOST, f"m_variable m_max is not an integer in [4, {MM_MOST}]")
    need(whole(a_max) and 1 <= a_max <= AM_MOST, f"m_variable a_max is not an integer in [1, {AM_MOST}]")
    need(whole(d_max) and 0 <= d_max <= DM_MOST, f"m_variable d_max is not an integer in [0, {DM_MOST}]")
    box_m = [
        (a, m, -d)
        for m in range(4, m_max + 1)
        for a in range(1, a_max + 1)
        for d in range(0, d_max + 1)
        if (d * (a + m)) % 2 == 0
    ]
    for key in ("cases", "extra"):
        need(isinstance(mv[key], list), f"m_variable {key} is not a list")
        for case in mv[key]:
            need(isinstance(case, dict) and set(case) == CASEM_KEYS, f"an m-variable case has bad keys: {case!r}")
            need(all(whole(case[x]) for x in ("a", "m", "c", "N")), f"an m-variable case has a non-integer: {case!r}")
    need(
        [(case["a"], case["m"], case["c"]) for case in mv["cases"]] == box_m,
        "the m-variable cases are not exactly the box",
    )
    extra = [(case["a"], case["m"], case["c"]) for case in mv["extra"]]
    need(len(set(extra)) == len(extra), "an extra m-variable case is listed twice")
    for a, m, c in extra:
        need(a >= 1 and m >= 4 and c <= 0, f"extra case a = {a}, m = {m}, c = {c} is out of range")
        need((c * (a + m)) % 2 == 0, f"extra case a = {a}, m = {m}, c = {c} has c(a+m) odd")
        need((a, m, c) not in box_m, f"extra case a = {a}, m = {m}, c = {c} is in the box")
    for case in mv["cases"] + mv["extra"]:
        a, m, c, n_rec = case["a"], case["m"], case["c"], case["N"]
        check_case(m - 2, a, -c, n_rec, case["colouring"], (a + m) * (a + m - c - 3) + 1, f"R({a},{c};{m})")
        lines.append(f"CLAIM: R({a},{c};{m}) = {n_rec}")
    parity = periodic(top, 1)
    for m in range(4, m_max + 1):
        for a in range(1, a_max + 1):
            for d in range(1, d_max + 1):
                if (d * (a + m)) % 2 == 1:
                    bad = monochromatic(m - 2, a, d, parity)
                    need(bad is None, f"a = {a}, m = {m}, c = {-d}: the parity colouring fails at {bad}")
    lines.append(
        "CLAIM: R(a,c;m) = (a+m)(a+m-c-3)+1 for every a >= 1, m >= 4 and c <= 0 with c(a+m) even, "
        f"a <= {a_max}, -c <= {mv['d_max']} and m <= {m_max}"
    )
    lines += check_positive(record["positive_c"], top)
    values = [case["N"] for case in three["cases"] + mv["cases"] + mv["extra"] + record["positive_c"]["cases"]]
    need(top >= max(values), "obstructed_checked_to is below a recorded value, so the colourings say too little")
    return lines


def main(argv: list[str]) -> int:
    path = Path(argv[0]) if argv else RECORDED
    try:
        try:
            record = json.loads(path.read_text(), object_pairs_hook=no_repeats, parse_float=no_float, parse_constant=no_float)
        except (ValueError, UnicodeDecodeError) as exc:
            raise Refused(f"not JSON: {exc}") from exc
        lines = check(record)
    except Refused as exc:
        print(f"REFUSED: {exc}")
        return 1
    print("\n".join(lines))
    print("ok: every recorded value, colouring and search checked")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
