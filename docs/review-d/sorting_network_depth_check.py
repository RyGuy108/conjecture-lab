"""Account D checker for sorting_network_depth records (exact, integers only).

Usage: python3 docs/review-d/sorting_network_depth_check.py FILE.json ...

Method: track the set of reachable 0/1 wire states, as independent components that are
merged (Cartesian product) only when a comparator joins them. No bit-parallel columns.
A network sorts iff, after all comparators, the merged set is exactly the n+1 states
whose ones sit on the highest-numbered channels (0-1 principle).
Checks structure, recorded size and depth, and sorting. Does not judge record status.
"""

import json
import sys


def no_float(token):
    raise ValueError("float in exact data: " + token)


def sorts(n, comparators):
    comp = list(range(n))                      # wire -> component id
    states = {i: {0, 1 << i} for i in range(n)}  # states use global wire bits
    wires = {i: [i] for i in range(n)}
    for a, b in comparators:
        x, y = comp[a], comp[b]
        if x != y:
            merged = {s | t for s in states[x] for t in states[y]}
            for w in wires[y]:
                comp[w] = x
            wires[x] += wires.pop(y)
            del states[y]
            states[x] = merged
        flip = (1 << a) | (1 << b)
        lo, hi = 1 << a, 1 << b
        states[x] = {s ^ flip if (s & lo) and not (s & hi) else s for s in states[x]}
    if len(states) != 1:
        return False
    (final,) = states.values()
    return final == {((1 << k) - 1) << (n - k) for k in range(n + 1)}


def check(rec):
    n, layers = rec["n"], rec["layers"]
    assert type(n) is int and type(rec["size"]) is int and type(rec["depth"]) is int
    assert len(layers) == rec["depth"], "depth mismatch"
    flat = []
    for layer in layers:
        used = []
        for a, b in layer:
            assert type(a) is int and type(b) is int and 0 <= a < b < n, "bad pair"
            used += [a, b]
            flat.append((a, b))
        assert layer and len(used) == len(set(used)), "empty or overlapping layer"
    assert len(flat) == rec["size"], "size mismatch"
    assert sorts(n, flat), "does not sort"
    return n, len(flat), len(layers)


def main(paths):
    bad = 0
    for path in paths:
        try:
            with open(path, encoding="utf-8") as fh:
                data = json.load(fh, parse_float=no_float, parse_constant=no_float)
            for rec in data.get("networks", [data]):
                n, s, d = check(rec)
                print(f"OK {path}: n={n} size={s} depth={d} sorts all 2^{n} inputs")
        except Exception as exc:
            bad += 1
            print(f"FAIL {path}: {type(exc).__name__}: {exc}")
    return 1 if bad or not paths else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
