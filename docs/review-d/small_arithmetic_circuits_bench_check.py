"""Account D: check a .bench circuit (the format of github.com/alexanderskulikov/boolean-circuits)
for SORT_n or MAJ_n on all 2^n inputs, counting binary gates (NOT and BUFF are free, as in
B2 / XAIG size). Used for the prior-art finding in the review of small_arithmetic_circuits.

    python3 docs/review-d/small_arithmetic_circuits_bench_check.py FILE.bench sort|maj N SIZE

Truth tables are Python ints (bit x = value on input x); integers only. Lines must be in
topological order (operands defined earlier). Binary gate names accepted: AND, OR, XOR,
NAND, NOR, XNOR; anything else fails.
"""
import re
import sys


def main(path, family, n, size):
    full = (1 << (1 << n)) - 1
    val, ins, outs, binary = {}, [], [], 0
    for raw in open(path):
        line = raw.split("#")[0].strip()
        if not line:
            continue
        m = re.fullmatch(r"(INPUT|OUTPUT)\((\w+)\)", line)
        if m:
            (ins if m.group(1) == "INPUT" else outs).append(m.group(2))
            if m.group(1) == "INPUT":
                i = len(ins) - 1
                assert i < n, "too many inputs"
                t, block = 0, (1 << (1 << i)) - 1
                for start in range(1 << i, 1 << n, 1 << (i + 1)):
                    t |= block << start
                val[m.group(2)] = t
            continue
        m = re.fullmatch(r"(\w+)\s*=\s*(\w+)\(\s*(\w+)\s*(?:,\s*(\w+)\s*)?\)", line)
        assert m, "bad line: " + line
        name, op, a, b = m.groups()
        assert name not in val, "duplicate " + name
        assert a in val and (b is None or b in val), "operand not defined earlier: " + line
        if b is None:
            assert op in ("NOT", "BUFF"), "bad unary gate: " + line
            val[name] = val[a] ^ full if op == "NOT" else val[a]
            continue
        assert a != b, "same operand twice: " + line
        va, vb = val[a], val[b]
        r = {"AND": va & vb, "OR": va | vb, "XOR": va ^ vb, "NAND": (va & vb) ^ full,
             "NOR": (va | vb) ^ full, "XNOR": va ^ vb ^ full}[op]
        val[name] = r
        binary += 1
    assert len(ins) == n == len(set(ins)), "inputs"
    assert binary == size, f"binary gate count {binary} != {size}"
    ge = [full] + [0] * n
    for x in ins:
        for i in range(n, 0, -1):
            ge[i] |= ge[i - 1] & val[x]
    got = [val[o] for o in outs]
    if family == "sort":
        assert got == ge[1:] or got == ge[1:][::-1], "not SORT"
    else:
        assert n % 2 == 1 and got == [ge[(n + 1) // 2]], "not MAJ"
    print(f"ok   {family}{n}: {binary} binary gates, all 2^{n} inputs ({path.split('/')[-1]})")


if __name__ == "__main__":
    try:
        main(sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))
    except (AssertionError, KeyError) as err:
        print("FAIL", err)
        raise SystemExit(1)
