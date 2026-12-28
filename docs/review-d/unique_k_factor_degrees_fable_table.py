"""Reviewer's check for problems/unique_k_factor_degrees, section 3 (account D, claude-fable-5-2): the table of q and (2).

The ten values of q for k = 6, ..., 15 with fractions; for k = 3 and k = 5 a search on a grid for any q with both parts of
(2); for k = 16, ..., 1000 the middle inequality 2^(3(k-1)/4) >= k^2 log k + 1 with whole numbers (log k replaced by the
larger s + 1), and (2) at q = (k/2)^(1/s) with 400 digits. Imports nothing from the repository.

Run: uv run python docs/review-d/unique_k_factor_degrees_fable_table.py
"""
from fractions import Fraction as F
import mpmath as mp

def w(q, r):
    return sum(q**i for i in range(1, r + 1))

table = {6: "1.6", 7: "1.82", 8: "1.7", 9: "1.8", 10: "1.8", 11: "1.9", 12: "1.9", 13: "1.9", 14: "1.95", 15: "1.97"}
bad = 0
for k, qs in table.items():
    q = F(qs); s = k.bit_length() - 1
    if not ((2 / q - 1) * w(q, k - 1) >= k and k * w(q, k - 1 - s) < 2 * w(q, k - 1)):
        bad += 1; print("table fails", k)
print("table k = 6..15, exact fractions: failures", bad)
for k in (3, 5):
    s = k.bit_length() - 1
    ok = [i for i in range(1001, 2000) if (2 / F(i, 1000) - 1) * w(F(i, 1000), k - 1) >= k and k * w(F(i, 1000), k - 1 - s) < 2 * w(F(i, 1000), k - 1)]
    print("k", k, ": q on a grid of 1/1000 with both parts of (2):", len(ok))
mp.mp.dps = 400
bad2 = bad3 = 0
for k in range(16, 1001):
    s = k.bit_length() - 1
    if 2 ** (3 * (k - 1)) < (k * k * (s + 1) + 1) ** 4:   # middle inequality with log k <= s + 1, exact
        bad2 += 1
    q = (mp.mpf(k) / 2) ** (mp.mpf(1) / s)
    wq = lambda r: q * (q**r - 1) / (q - 1)
    if not ((2 / q - 1) * wq(k - 1) >= k and k * wq(k - 1 - s) < 2 * wq(k - 1) and mp.mpf(2) ** 0.75 <= q < 2):
        bad3 += 1
print("k = 16..1000: middle inequality (exact) failures", bad2, "; (2) at q = (k/2)^(1/s) with 400 digits failures", bad3)
raise SystemExit(1 if bad or bad2 or bad3 else 0)
