import json, sys
d = json.load(open(sys.argv[1]))
for c in d["codes"]:
    n, r, C = c["n"], c["r"], c["code"] if "code" in c else c["words"]
    assert len(set(C)) == len(C) and all(0 <= w < 2**n for w in C)
    seen = set(); ok = True
    for x in range(2**n):
        I = frozenset(i for i, w in enumerate(C) if bin(w ^ x).count("1") <= r)
        if not I or I in seen: ok = False; break
        seen.add(I)
    print(f"n={n} r={r} |C|={len(C)} identifying={ok}")
