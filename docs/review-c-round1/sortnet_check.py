"""0-1 check of a recorded sorting network: channel c holds a 2^n-bit integer whose bit x is
the value on channel c for input x; a comparator (i, j) maps (a, b) to (a & b, a | b)."""
import json, sys

d = json.load(open(sys.argv[1])); n = d["n"]; L = d["layers"]
N = 1 << n
vals = []
for c in range(n):
    v = 0
    for x in range(N):
        if (x >> c) & 1:
            v |= 1 << x
    vals.append(v)
size, ok_layers = 0, True
for layer in L:
    used = set()
    for i, j in layer:
        if not (0 <= i < j < n) or i in used or j in used:
            ok_layers = False
        used |= {i, j}
        vals[i], vals[j] = vals[i] & vals[j], vals[i] | vals[j]
        size += 1
sorted_ok = all(vals[c] & ~vals[c + 1] == 0 for c in range(n - 1))
print(f"n={n} size={size} (claimed {d['size']}) depth={len(L)} (claimed {d['depth']}) "
      f"layers ok={ok_layers} sorts all 0-1 inputs={sorted_ok}")
