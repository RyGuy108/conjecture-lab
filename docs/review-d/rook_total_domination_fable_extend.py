"""Referee: exact gamma_kt on more boards by the margins+flow method of rook_total_domination_fable_check.py (own code), against f."""
import sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rook_total_domination_fable_check import gamma_margins, f_all, brute_all_k

t0 = time.time()
# exhaustive over all subsets on four boards with 27-28 cells, compared with the margins method and f
for n, m in [(3, 9), (4, 7), (2, 14)]:
    vals = brute_all_k(n, m)
    for k in range(1, n + m - 1):
        g2 = gamma_margins(n, m, k, time.time() + 60)
        assert g2 == vals[k], (n, m, k, vals[k], g2)
        assert vals[k] is None or vals[k] >= f_all(n, m, k)[0]
    print(f"exhaustive {n}x{m}: all k agree with margins method, gamma >= f  [{time.time()-t0:.1f}s]", flush=True)

cases = []
for k, nmax, mextra in [(2, 16, 14), (3, 14, 12), (4, 13, 8), (5, 13, 5), (6, 14, 3)]:
    for n in range(2, nmax + 1):
        for m in range(n, n + mextra + 1):
            cases.append((n, m, k))
cases.sort(key=lambda t: (t[0] * t[1], t[2]))
end = time.time() + 200
done = inrange = 0; viol = []; above = []; timeouts = 0
for n, m, k in cases:
    if time.time() > end: timeouts += 1; continue
    g = gamma_margins(n, m, k, min(end, time.time() + 20))
    if g == "timeout": timeouts += 1; continue
    if g is None: continue
    fv = f_all(n, m, k)[0]; done += 1
    if g < fv: viol.append((n, m, k, fv, g))
    if g > fv: above.append((n, m, k, fv, g))
    if m >= n >= 2 * k + 2: inrange += 1
print(f"exact gamma on {done} (n,m,k); timeouts/skipped {timeouts}; gamma < f: {viol}")
print(f"in the range m >= n >= 2k+2: {inrange} cases; of these gamma != f:", [t for t in above if t[1] >= t[0] >= 2 * t[2] + 2])
print("gamma > f at (n,m,k,f,gamma):", above)
print("largest n with gamma > f, per k:", {k: max((t[0] for t in above if t[2] == k), default=None) for k in range(2, 7)})
print(f"time {time.time()-t0:.1f}s")
