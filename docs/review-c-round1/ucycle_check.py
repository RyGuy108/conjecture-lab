import json, sys
from math import comb
d = json.load(open(sys.argv[1]))
alpha = "0123456789abcdefghijklmnopqrstuvwxyz"
def covers(s, n, k):
    if not set(s) <= set(alpha[:n]): return "bad alphabet"
    seen = {frozenset(s[p:p+k]) for p in range(len(s)-k+1) if len(set(s[p:p+k])) == k}
    return len(seen) == comb(n, k)
for e in d["entries"]:
    n, k = e["n"], e["k"]
    out = [f"({n},{k})"]
    if "cover" in e:
        out.append(f"cover len {len(e['cover'])} (recorded {e.get('length')}) ok={covers(e['cover'], n, k)}")
    if "cycle" in e:
        c = e["cycle"]
        out.append(f"cycle len {len(c)}=C(n,k)? {len(c)==comb(n,k)} cyclic ok={covers(c + c[:k-1], n, k)}")
    print("  ".join(out))
