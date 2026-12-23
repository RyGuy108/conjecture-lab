"""Account D review, 2026-12-22: a 507-letter string over 12 symbols containing every 4-subset as a window.

Run from the repo root: uv run python docs/review-d/k_subset_12_4_len507_check.py
The string is the longest whitespace-separated token of k_subset_12_4_len507.txt (hex digits 0..b).
"""
from itertools import combinations
from pathlib import Path

s = max(Path(__file__).with_name("k_subset_12_4_len507.txt").read_text().split(), key=len)
assert len(s) == 507 and set(s) == set("0123456789ab"), (len(s), sorted(set(s)))
windows = {frozenset(s[i:i + 4]) for i in range(len(s) - 3)}
missing = [c for c in combinations("0123456789ab", 4) if frozenset(c) not in windows]
assert not missing, missing[:5]
print("m(12,4) <= 507: all 495 four-subsets of 12 symbols occur as windows of a 507-letter string")
