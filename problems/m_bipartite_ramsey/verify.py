"""Re-check the recorded m-bipartite Ramsey values BR_m(K_{s,s}, K_{t,t}) from result.json.

Run from the repo root:
    python3 problems/m_bipartite_ramsey/verify.py            # result.json
    python3 problems/m_bipartite_ramsey/verify.py PATH       # another input, e.g. a control

Input: JSON {"witnesses": [W, ...], "values": [V, ...]} with
    W = {"id": str, "m": int, "n": int, "s": int, "t": int, "red": [str, ...]}
        an explicit red/blue colouring of K_{m,n}: "red" has m strings of n characters
        '0'/'1', and character b of string a is '1' iff edge (a, b) is red.
    V = {"m": int, "s": int, "t": int, "value": int, "lower": W id, "upper": U id}
        the claim BR_m(K_{s,s}, K_{t,t}) = value, where U is an entry id of unsat.json.

Checks, with exact integer arithmetic only:
1. Every witness is a good colouring: for every k-subset A of the m rows (k = s for red,
   k = t for blue) the number of columns b with all of A x {b} in that colour is at most
   k - 1, so no k columns complete a monochromatic K_{k,k}. Rows and columns are not
   distinguished (K_{k,k} is balanced), so this covers every copy.
2. Every value V: the witness `lower` has the same s, t, has m_w >= m and n_w = value - 1
   (restricting it to m rows gives a good colouring of K_{m, value-1}, so BR_m > value - 1);
   the unsat.json entry `upper` (in this folder; its certificate is checked by
   verify_unsat.py) has the same s, t, m_u <= m and n_u = value (K_{m_u, value} forced, hence
   K_{m, value} forced, so BR_m <= value). Also value >= m, so the Bi-Chartrand-Zhang
   convention (least n >= m) gives the same number.
This script does not import search.py or any other code in this folder.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
RECORDED = HERE.joinpath("result.json")
UNSAT = HERE.joinpath("unsat.json")


def reject_float(text: str) -> None:
    raise ValueError(f"non-integer number {text!r}")


def subsets(n: int, k: int):
    """All k-subsets of range(n) as tuples, by an explicit recursion."""
    out: list[tuple[int, ...]] = []

    def rec(prefix: tuple[int, ...], start: int) -> None:
        if len(prefix) == k:
            out.append(prefix)
            return
        for v in range(start, n - (k - len(prefix)) + 1):
            rec(prefix + (v,), v + 1)

    rec((), 0)
    return out


def popcount(v: int) -> int:
    c = 0
    while v:
        v &= v - 1
        c += 1
    return c


def check_witness(w: object) -> str | None:
    if not isinstance(w, dict) or set(w) != {"id", "m", "n", "s", "t", "red"}:
        return "witness keys must be id, m, n, s, t, red"
    for k in ("m", "n", "s", "t"):
        if type(w[k]) is not int or w[k] < 1:
            return f"witness {k} must be a positive integer"
    m, n, s, t = w["m"], w["n"], w["s"], w["t"]
    rows = w["red"]
    if not isinstance(rows, list) or len(rows) != m:
        return f"witness {w['id']}: red must list {m} rows"
    for r in rows:
        if not isinstance(r, str) or len(r) != n or set(r) - {"0", "1"}:
            return f"witness {w['id']}: each row must be {n} characters 0/1"
    full = (1 << n) - 1
    red = [int(r[::-1], 2) for r in rows]          # bit b = column b
    blue = [full ^ v for v in red]
    for k, masks, name in ((s, red, "red"), (t, blue, "blue")):
        if k > m or k > n:
            continue
        for A in subsets(m, k):
            common = full
            for a in A:
                common &= masks[a]
            if popcount(common) >= k:
                return f"witness {w['id']}: {name} K_{{{k},{k}}} on rows {A}"
    return None


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        data = json.loads(Path(path).read_text(), parse_float=reject_float)
        unsat = json.loads(UNSAT.read_text(), parse_float=reject_float)
    except (OSError, ValueError) as err:
        print(f"verify.py: FAIL: cannot read input: {err}", file=sys.stderr)
        return 1
    if not isinstance(data, dict) or set(data) != {"witnesses", "values"}:
        print("verify.py: FAIL: top level must be {witnesses, values}", file=sys.stderr)
        return 1
    ws, vs = data["witnesses"], data["values"]
    if not isinstance(ws, list) or not ws or not isinstance(vs, list) or not vs:
        print("verify.py: FAIL: witnesses and values must be non-empty lists", file=sys.stderr)
        return 1
    by_id: dict[str, dict] = {}
    for w in ws:
        msg = check_witness(w)
        if msg:
            print(f"verify.py: FAIL: {msg}", file=sys.stderr)
            return 1
        if w["id"] in by_id:
            print(f"verify.py: FAIL: duplicate witness id {w['id']}", file=sys.stderr)
            return 1
        by_id[w["id"]] = w
    ub = {e.get("id"): e for e in unsat.get("unsat", []) if isinstance(e, dict)}
    for v in vs:
        if not isinstance(v, dict) or set(v) != {"m", "s", "t", "value", "lower", "upper"}:
            print("verify.py: FAIL: value keys must be m, s, t, value, lower, upper", file=sys.stderr)
            return 1
        for k in ("m", "s", "t", "value"):
            if type(v[k]) is not int or v[k] < 1:
                print(f"verify.py: FAIL: value {k} must be a positive integer", file=sys.stderr)
                return 1
        m, s, t, val = v["m"], v["s"], v["t"], v["value"]
        w, u = by_id.get(v["lower"]), ub.get(v["upper"])
        name = f"BR_{m}(K_{{{s},{s}}}, K_{{{t},{t}}}) = {val}"
        if w is None or (w["s"], w["t"]) != (s, t) or w["m"] < m or w["n"] != val - 1:
            print(f"verify.py: FAIL: {name}: lower witness missing or wrong", file=sys.stderr)
            return 1
        if (u is None or (u.get("s"), u.get("t")) != (s, t) or type(u.get("m")) is not int
                or u["m"] > m or u.get("n") != val):
            print(f"verify.py: FAIL: {name}: upper entry missing or wrong", file=sys.stderr)
            return 1
        if val < m:
            print(f"verify.py: FAIL: {name}: value below m", file=sys.stderr)
            return 1
        print(f"verify.py: OK {name} (good colouring of K_{{{w['m']},{w['n']}}}; "
              f"K_{{{u['m']},{val}}} forced per unsat.json)")
    print(f"verify.py: {len(ws)} witnesses, {len(vs)} values checked")
    for w in ws:
        print(f"CLAIM: BR_{w['m']}(K_{{{w['s']},{w['s']}}},K_{{{w['t']},{w['t']}}}) >= {w['n'] + 1}")
    for v in vs:
        print(f"CLAIM: BR_{v['m']}(K_{{{v['s']},{v['s']}}},K_{{{v['t']},{v['t']}}}) >= {v['value']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
