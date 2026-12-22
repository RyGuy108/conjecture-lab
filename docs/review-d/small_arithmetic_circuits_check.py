"""Account D's independent check of small_arithmetic_circuits (SORT_12 <= 57, SORT_16 <= 81,
MAJ_13 <= 41 over B2 / XAIG).

Run from the repo root:
    python3 docs/review-d/small_arithmetic_circuits_check.py [FILE.ckt FAMILY N SIZE ...]

Written from STATEMENT.md, not from verify.py. Method differs from verify.py: every wire is
one Python int holding its whole truth table (bit x of the int = value on input x), gates are
applied as bitwise formulas, and the targets are built by a ripple popcount on truth tables,
not from a per-input weight. Integers only.

Per circuit it checks: header "n s m"; n distinct inputs; s gate lines, each with two
operands defined on an earlier line and a 4-character 0/1 table; unique names; gate count
equals the claimed size; every gate is of AND type (table weight 1 or 3) or XOR type (0110,
1001) on two different wires (so the list is a legal XAIG and a legal B2 circuit, with no
constant, copy or NOT gates that B2-vs-XAIG counting could argue about); the outputs, as a
multiset, are exactly the required functions (SORT_n: the n thresholds [w >= i], i = 1..n,
each exactly once, in either monotone order; MAJ_n: [w >= (n+1)/2]). It also reports dead
gates and checks circuits/*.ckt against result.json.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[2] / "problems" / "small_arithmetic_circuits"
CLAIMS = [("circuits/sort12_size57.ckt", "sort", 12, 57),
          ("circuits/sort16_size81.ckt", "sort", 16, 81),
          ("circuits/maj13_size41.ckt", "maj", 13, 41)]


def input_tables(n):
    full = (1 << (1 << n)) - 1
    tabs = []
    for i in range(n):
        block = (1 << (1 << i)) - 1            # 2^i ones
        period = 1 << (i + 1)
        t = 0
        for start in range(1 << i, 1 << n, period):
            t |= block << start
        tabs.append(t)
    return tabs, full


def thresholds(tabs, full, n):
    """ge[i] = truth table of [x_1+...+x_n >= i], by dynamic programming over the inputs."""
    ge = [full] + [0] * n                       # ge[0] always true
    for t in tabs:
        for i in range(n, 0, -1):
            ge[i] = ge[i] | (ge[i - 1] & t)
    return ge


def load(text):
    lines = [ln.split() for ln in text.split("\n") if ln.strip()]
    n, s, m = (int(v) for v in lines[0])
    assert len(lines[0]) == 3 and len(lines) == s + 3, "line count"
    ins = lines[1]
    assert len(ins) == n == len(set(ins)), "inputs"
    gates = lines[2:2 + s]
    outs = lines[2 + s]
    assert len(outs) == m, "outputs"
    return n, ins, gates, outs


def check(text, family, n_claim, size_claim):
    n, ins, gates, outs = load(text)
    assert n == n_claim, "n"
    assert len(gates) == size_claim, f"gate count {len(gates)} != {size_claim}"
    tabs, full = input_tables(n)
    val = dict(zip(ins, tabs))
    kinds = {"and": 0, "xor": 0}
    readers = {}
    for g in gates:
        assert len(g) == 4, "gate line"
        name, a, b, tt = g
        assert name not in val, "duplicate name " + name
        assert a in val and b in val, "operand not defined earlier at " + name
        assert a != b, "gate reads one wire twice: " + name
        assert len(tt) == 4 and set(tt) <= {"0", "1"}, "table"
        ones = tt.count("1")
        if ones in (1, 3):
            kinds["and"] += 1
        elif tt in ("0110", "1001"):
            kinds["xor"] += 1
        else:
            raise AssertionError("degenerate gate (constant/copy/not): " + name + " " + tt)
        va, vb = val[a], val[b]
        na, nb = full ^ va, full ^ vb
        r = 0
        if tt[0] == "1":
            r |= na & nb
        if tt[1] == "1":
            r |= na & vb
        if tt[2] == "1":
            r |= va & nb
        if tt[3] == "1":
            r |= va & vb
        val[name] = r
        readers[name] = (a, b)
    assert all(o in val for o in outs), "unknown output"
    live, stack = set(), list(outs)
    while stack:
        x = stack.pop()
        if x in readers and x not in live:
            live.add(x)
            stack += readers[x]
    dead = len(gates) - len(live)
    ge = thresholds(tabs, full, n)
    got = [val[o] for o in outs]
    if family == "sort":
        want = ge[1:]
        assert len(outs) == n, "output count"
        assert got == want or got == want[::-1], "outputs are not the sorted bits"
    elif family == "maj":
        assert n % 2 == 1 and len(outs) == 1, "maj shape"
        assert got == [ge[(n + 1) // 2]], "output is not MAJ"
    else:
        raise AssertionError("family")
    return kinds, dead


def main():
    args = sys.argv[1:]
    if args:
        todo = [(args[i], args[i + 1], int(args[i + 2]), int(args[i + 3])) for i in range(0, len(args), 4)]
        rec = None
    else:
        todo = [(str(HERE / f), fam, n, s) for f, fam, n, s in CLAIMS]
        rec = json.loads((HERE / "result.json").read_text())["circuits"]
    bad = 0
    for k, (path, fam, n, size) in enumerate(todo):
        text = Path(path).read_text()
        try:
            kinds, dead = check(text, fam, n, size)
            if rec is not None:
                e = rec[k]
                assert (e["family"], e["n"], e["size"]) == (fam, n, size), "result.json entry differs"
                assert e["ckt"].split() == text.split(), "result.json text differs from .ckt file"
            print(f"ok   {fam}{n} size {size}: all 2^{n} inputs, {kinds['and']} AND-type + "
                  f"{kinds['xor']} XOR-type gates, {dead} dead")
            if dead:
                bad += 1
        except AssertionError as err:
            bad += 1
            print(f"FAIL {fam}{n} size {size}: {err}")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
