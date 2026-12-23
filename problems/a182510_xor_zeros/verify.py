"""Independently re-check the recorded scan of OEIS A182510 (formal-conjectures OeisA182510).

    python3 problems/a182510_xor_zeros/verify.py [PATH]            # default: result.json
    python3 problems/a182510_xor_zeros/verify.py --segment K [PATH] # also re-run checkpoint K-1 -> K in full

a(0) = 0, a(1) = 1, a(n) = (a(n-1) XOR n) - a(n-2), Python's two's complement XOR on ints.
A state is [n, a(n-1), a(n), pos, neg, zeros, L, minD, maxD]: pos, neg, zeros count 0 <= k <= n with
a(k) > 0, < 0, = 0; D(m) = pos(m) - neg(m); L = largest m <= n with D(m) <= 0 (L = 0 since D(0) = 0);
minD, maxD = min and max of D(m) over 0 <= m <= n.

Input: {"sequence": "A182510", "N", "step", "window", "zeros", "prefix", "checkpoints", "windows"}.
Claim checked: zeros (the sorted list of all k <= N with a(k) = 0) and every recorded state.
What is recomputed here, with plain ints and no code from this folder:
  1. the sequence from a(0), a(1) to prefix[0] (55 <= prefix[0] <= 2*10^7): the prefix state, the
     zeros found (must equal "zeros"), and every checkpoint or window with n <= prefix[0];
  2. for every checkpoint c with c[0] + window <= N, the window: from c's state, `window` more steps,
     compared with the recorded window state in full;
  3. consistency of every state: pos + neg + zeros = n + 1, zeros = #{z in zeros list : z <= n} (so no
     zero in (max zeros, N]), minD <= D(n) <= maxD, L <= n and L = n when D(n) <= 0; along the checkpoints
     L and maxD do not decrease and minD does not increase; checkpoints are exactly step, 2*step, ...
     and N.
The steps between a checkpoint's window and the next checkpoint come from the C scan alone;
--segment K re-runs checkpoint K-1 (K = 1: a(0), a(1)) to checkpoint K here (minutes per 10^9).
Exact integers only.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
PREFIX_MAX = 2 * 10**7
KEYS = {"sequence", "N", "step", "window", "zeros", "prefix", "checkpoints", "windows"}


def is_int(x: object) -> bool:
    return type(x) is int


def run(state: list[int], stop: int, targets: set[int] | None = None) -> tuple[list[int], list[int], dict[int, list[int]]]:
    """Advance a state to n = stop. Returns the final state, zeros met, and states at targets."""
    n, a0, a1, pos, neg, zer, last, lo, hi = state
    zeros: list[int] = []
    seen: dict[int, list[int]] = {}
    tg = targets or set()
    for k in range(n + 1, stop + 1):
        a0, a1 = a1, (a1 ^ k) - a0
        if a1 > 0:
            pos += 1
        elif a1 < 0:
            neg += 1
        else:
            zer += 1
            zeros.append(k)
        d = pos - neg
        if d <= 0:
            last = k
            if d < lo:
                lo = d
        elif d > hi:
            hi = d
        if k in tg:
            seen[k] = [k, a0, a1, pos, neg, zer, last, lo, hi]
    return [stop, a0, a1, pos, neg, zer, last, lo, hi], zeros, seen


def start_state() -> list[int]:
    # n = 1: a(0) = 0, a(1) = 1; pos = 1, neg = 0, zeros = 1; D(0) = 0, D(1) = 1; L = 0.
    return [1, 0, 1, 1, 0, 1, 0, 0, 1]


def check(data: object, segment: int | None = None) -> str | None:
    if not isinstance(data, dict) or set(data) != KEYS:
        return "keys must be exactly " + ", ".join(sorted(KEYS))
    if data["sequence"] != "A182510":
        return "sequence must be A182510"
    N, step, window = data["N"], data["step"], data["window"]
    if not (is_int(N) and is_int(step) and is_int(window)) or not (0 < window < step <= N):
        return "need integers 0 < window < step <= N"
    zl, pre, cps, wins = data["zeros"], data["prefix"], data["checkpoints"], data["windows"]
    if not isinstance(zl, list) or not all(is_int(z) for z in zl) or zl != sorted(set(zl)):
        return "zeros must be a sorted list of distinct integers"
    states = [pre, *cps, *wins] if isinstance(cps, list) and isinstance(wins, list) else None
    if states is None or not all(isinstance(s, list) and len(s) == 9 and all(is_int(x) for x in s) for s in states):
        return "every state must be a list of 9 integers"
    for s in states:
        n, _, _, pos, neg, zer, last, lo, hi = s
        d = pos - neg
        if not 1 <= n <= N or pos + neg + zer != n + 1 or zer != sum(1 for z in zl if z <= n):
            return f"state at n = {n}: counts inconsistent or zero count differs from the zeros list"
        if not (lo <= min(d, 0) and hi >= d and 0 <= last <= n and (d > 0 or last == n)):
            return f"state at n = {n}: D, minD, maxD or L inconsistent"
    want = list(range(step, N + 1, step)) + ([] if N % step == 0 else [N])
    if [c[0] for c in cps] != want:
        return "checkpoints must be at step, 2*step, ... and N"
    for c0, c1 in zip(cps, cps[1:]):
        if c1[6] < c0[6] or c1[7] > c0[7] or c1[8] < c0[8]:
            return f"L, minD, maxD not monotone between {c0[0]} and {c1[0]}"
    wn = [c[0] + window for c in cps if c[0] + window <= N]
    if [w[0] for w in wins] != wn:
        return "need exactly one window state at c + window for each checkpoint c with c + window <= N"
    p = pre[0]
    if not 55 <= p <= PREFIX_MAX:
        return f"prefix n must be in [55, {PREFIX_MAX}]"
    targets = {s[0]: s for s in [*cps, *wins] if s[0] <= p}
    got, zs, seen = run(start_state(), p, set(targets))
    if got != pre:
        return f"prefix state at n = {p} does not match the recomputation"
    if [0, *zs] != [z for z in zl if z <= p] or any(z > p for z in zl):
        return "zeros list does not match the recomputed zeros"
    for n, s in targets.items():
        if seen[n] != s:
            return f"state at n = {n} does not match the recomputation"
    byn = {w[0]: w for w in wins}
    for c in cps:
        if c[0] + window <= N:
            got, zs, _ = run(c, c[0] + window)
            if got != byn[c[0] + window]:
                return f"window after checkpoint {c[0]} does not match the recomputation"
    if segment is not None:
        if not 1 <= segment <= len(cps):
            return f"segment must be in 1..{len(cps)}"
        a = start_state() if segment == 1 else cps[segment - 2]
        got, _, _ = run(a, cps[segment - 1][0])
        if got != cps[segment - 1]:
            return f"segment {segment} does not match the recomputation"
    return None


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    segment = None
    if args[:1] == ["--segment"]:
        segment = int(args[1])
        args = args[2:]
    path = Path(args[0]) if args else RECORDED
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError) as e:
        print(f"FAIL {path}: {e}")
        return 1
    err = check(data, segment)
    if err:
        print(f"FAIL {path}: {err}")
        return 1
    last = data["checkpoints"][-1]
    print(f"OK {path}: zeros {data['zeros']} for n <= {data['N']}; pos {last[3]}, neg {last[4]}, "
          f"L = {last[6]}, D in [{last[7]}, {last[8]}]; prefix to {data['prefix'][0]} and "
          f"{len(data['windows'])} windows of {data['window']} recomputed")
    pre = data["prefix"]
    zero = max(z for z in data["zeros"] if z <= pre[0])
    print(f"CLAIM: a(n) of OEIS A182510 is not zero for any n with {zero} < n <= {pre[0]}")
    print(f"CLAIM: largest m <= {pre[0]} with pos(m) <= neg(m) in OEIS A182510 = {pre[6]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
