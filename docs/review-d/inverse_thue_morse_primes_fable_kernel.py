"""p = 2 and 3: the kernel of (c_m) straight from the sequence (prefixes of the subsequences), no polynomial model."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import inverse_thue_morse_primes_fable_check as rc

for p, K, L in ((2, 11, 24), (3, 8, 12)):
    N = 1200
    c = rc.inverse_by_definition(p, N)
    M = p**K * (L + 1) + 2
    sl = rc.long_S(p, M)
    s = np.zeros(N, dtype=np.int64); s[1] = 1; s[2:] = (-c[1:N - 1]) % p
    assert (sl[:N] == s).all()
    cl = np.zeros(M - 1, dtype=np.int64); cl[1:] = (-sl[2:M]) % p
    cls, first_depth, trans = {}, {}, {}
    for k in range(K + 1):
        for j in range(p**k):
            pre = tuple(cl[j::p**k][:L].tolist())
            assert len(pre) == L
            if pre not in cls:
                cls[pre] = len(cls); first_depth[cls[pre]] = k
            if k:
                r, jj = j // p**(k - 1), j % p**(k - 1)       # last letter read is the top digit
                parent = cls[tuple(cl[jj::p**(k - 1)][:L].tolist())]
                old = trans.setdefault((parent, r), cls[pre])
                assert old == cls[pre], "prefix classes are not consistent"
    n = len(cls)
    print(f"p = {p}: {n} classes among words of length <= {K}; deepest first appearance at length {max(first_depth.values())}")
    assert all((q, r) in trans for q in range(n) for r in range(p))
    name = {cls[tuple(cl[::1][:L].tolist())]: "start"}
    zero = cls[tuple([0] * L)]
    assert all(trans[(zero, r)] == zero for r in range(p))
    low = [cls[tuple(cl[0::p**k][:L].tolist())] for k in range(1, p + 2)]
    high = [cls[tuple(cl[p**k - 1::p**k][:L].tolist())] for k in range(1, p + 2)]
    print("   low cycle:", low, " high cycle:", high, " zero:", zero)
    assert low[p] == low[0] and high[p] == high[0] and len(set(low[:p])) == p and len(set(high[:p])) == p
    special = {0, zero, *low, *high}
    rest = [q for q in range(n) if q not in special]
    def reach(a):
        seen, st = {a}, [a]
        while st:
            x = st.pop()
            for r in range(p):
                y = trans[(x, r)]
                if y not in seen: seen.add(y); st.append(y)
        return seen
    strongly = all(set(rest) <= reach(q) for q in rest)
    print(f"   other states: {len(rest)}; each reaches each: {strongly}; disjoint parts: {len(special) == 2 * p + 2}")
    words2 = [(a, b) for a in range(p) for b in range(p) if all(trans[(trans[(q, a)], b)] == zero for q in range(n))]
    words3 = [(a, b, d) for a in range(p) for b in range(p) for d in range(p) if all(trans[(trans[(trans[(q, a)], b)], d)] == zero for q in range(n))]
    print("   reset words of length 2:", words2, " of length 3:", words3 if p == 2 else len(words3))
