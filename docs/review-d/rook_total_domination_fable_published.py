"""Referee: f(n,m,3) against Theorem 5.1 and Theorem 6.1 of arXiv:1807.08104v1 as printed, and f(n,m,2) vs source Thm 3.12."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rook_total_domination_fable_check import f_all, gamma_margins
import time

def thm61(n, m):
    if m >= (7 * n - 1) // 3 - 1:
        return 3 * n
    k = (2 * n - 3 * m) % 10
    return -(-(8 * n + 3 * m) // 5) + (1 if k in (5, 6) else 0)

def thm51(n):
    r = n % 10
    return 2 * n + 2 * (n // 10) + (2 if r >= 4 else -(-r // 3))

diff = [(n, m, f_all(n, m, 3)[0], thm61(n, m)) for n in range(4, 60) for m in range(n, 170) if f_all(n, m, 3)[0] != thm61(n, m)]
print("boards 4<=n<60, n<=m<170 where f(n,m,3) != Thm 6.1 as printed:", len(diff))
print(diff)
print("squares 4<=n<400 where f(n,n,3) != Thm 5.1:", [n for n in range(4, 400) if f_all(n, n, 3)[0] != thm51(n)])
# exact value on the small disagreeing boards
for n, m, fv, pub in diff:
    if n * m <= 120:
        g = gamma_margins(n, m, 3, time.time() + 30)
        print(f"  {n}x{m}: f={fv}, Thm 6.1 printed={pub}, exact gamma (referee)={g}")

# k = 2: source Theorem 3.12 recursion, all 2 <= n <= m
from functools import lru_cache
def g2sq(n):  # Thm 3.9
    return 3 * n // 2 if n % 4 == 0 else (3 * n + 1) // 2 if n % 2 else (3 * n + 2) // 2
def g2sq1(n):  # Thm 3.11
    return (3 * n + 2) // 2 if n % 2 == 0 else (3 * n + 3) // 2
def thm312(n, m):
    h = (m - n) // 2; par = (m - n) % 2; a = n - h
    if a <= 0: return 2 * n
    inner = g2sq1(a) if par else g2sq(a)
    if a == 1: inner = 10**9  # K_1 [] K_x has no total 2-dominating set of use; the 2n branch applies
    return min(inner + 3 * h, 2 * n)
d2 = [(n, m, f_all(n, m, 2)[0], thm312(n, m)) for n in range(6, 80) for m in range(n, 200) if f_all(n, m, 2)[0] != thm312(n, m)]
print("k=2, 6<=n<80, n<=m<200: boards where f != source Thm 3.12:", len(d2), d2[:10])
