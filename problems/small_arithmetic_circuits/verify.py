"""Independently re-check the recorded circuits for small_arithmetic_circuits.

Run from the repo root:
    uv run python problems/small_arithmetic_circuits/verify.py            # the recorded result
    uv run python problems/small_arithmetic_circuits/verify.py PATH       # another input, e.g. a control

The input is a JSON file: {"circuits": [{"family": "sum"|"maj"|"sort", "n": int,
"size": int, "ckt": "<circuit text>"}, ...]}. The circuit text is in Kulikov's .ckt format:
line 1 "n s m", line 2 the n input names, then s gate lines "name in1 in2 tttt" where tttt
is the gate's truth table phi(0,0) phi(0,1) phi(1,0) phi(1,1), then one line of m output
names. Each entry passes only if the text is well formed, the gates form an acyclic circuit
(every operand is an input or a gate defined on an EARLIER line), s equals the stated size,
and on every one of the 2^n inputs each output equals the function computed from the input
weight. Output order is free for sum (LSB first or MSB first) and sort (ascending or
descending threshold), as the size does not depend on it. Plain per-input evaluation, ints
only; this file does not import search.py.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
MAX_N = 18


def parse(text: str):
    rows = [line.split() for line in text.strip().split("\n")]
    if len(rows) < 3:
        raise ValueError("too few lines")
    head = rows[0]
    if len(head) != 3 or not all(t.isdigit() for t in head):
        raise ValueError("bad header")
    n, s, m = int(head[0]), int(head[1]), int(head[2])
    if len(rows) != s + 3:
        raise ValueError("line count does not match header")
    names = rows[1]
    if len(names) != n or len(set(names)) != n:
        raise ValueError("bad input line")
    known = {}
    for i, name in enumerate(names):
        known[name] = ("in", i)
    gates = []
    for row in rows[2 : 2 + s]:
        if len(row) != 4:
            raise ValueError("bad gate line")
        name, a, b, tt = row
        if name in known:
            raise ValueError("duplicate name " + name)
        if a not in known or b not in known:
            raise ValueError("operand not defined earlier: " + name)
        if len(tt) != 4 or any(c not in "01" for c in tt):
            raise ValueError("bad truth table")
        known[name] = ("gate", len(gates))
        gates.append((name, a, b, tt))
    outs = rows[2 + s]
    if len(outs) != m or any(o not in known for o in outs):
        raise ValueError("bad output line")
    return names, gates, outs


def expected(family: str, n: int, w: int) -> list[int]:
    if family == "sum":
        k = n.bit_length()
        return [(w >> j) & 1 for j in range(k)]
    if family == "maj":
        return [1 if 2 * w > n else 0]
    if family == "sort":
        return [1 if w >= i else 0 for i in range(1, n + 1)]
    raise ValueError("unknown family")


def check_entry(e: dict) -> str | None:
    if not isinstance(e, dict) or set(e) != {"family", "n", "size", "ckt"}:
        return "entry keys"
    fam, n, size, text = e["family"], e["n"], e["size"], e["ckt"]
    if fam not in ("sum", "maj", "sort"):
        return "family"
    if type(n) is not int or type(size) is not int or not isinstance(text, str):
        return "types"
    if not 1 <= n <= MAX_N:
        return "n out of range"
    if fam == "maj" and n % 2 == 0:
        return "maj needs odd n"
    try:
        names, gates, outs = parse(text)
    except ValueError as err:
        return "parse: " + str(err)
    if len(names) != n:
        return "input count"
    if len(gates) != size:
        return "size mismatch"
    m = len(expected(fam, n, 0))
    if len(outs) != m:
        return "output count"
    ok_orders = {"fwd", "rev"} if fam != "maj" else {"fwd"}
    for x in range(1 << n):
        val = {}
        w = 0
        for i, name in enumerate(names):
            bit = (x >> i) & 1
            val[name] = bit
            w += bit
        for name, a, b, tt in gates:
            val[name] = int(tt[2 * val[a] + val[b]])
        got = [val[o] for o in outs]
        want = expected(fam, n, w)
        if "fwd" in ok_orders and got != want:
            ok_orders.discard("fwd")
        if "rev" in ok_orders and got != want[::-1]:
            ok_orders.discard("rev")
        if not ok_orders:
            return f"wrong output at input {x}"
    return None


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError) as err:
        print(f"verify.py: cannot read {path}: {err}", file=sys.stderr)
        return 1
    entries = data.get("circuits") if isinstance(data, dict) else None
    if not isinstance(entries, list) or not entries:
        print("verify.py: no circuits", file=sys.stderr)
        return 1
    bad = 0
    for e in entries:
        err = check_entry(e)
        label = f"{e.get('family')}{e.get('n')} size {e.get('size')}" if isinstance(e, dict) else "?"
        if err:
            bad += 1
            print(f"FAIL {label}: {err}")
        else:
            print(f"ok   {label}")
    if bad:
        return 1
    for e in entries:
        print(f"CLAIM: C_B2({e['family'].upper()}_{e['n']}) <= {e['size']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
