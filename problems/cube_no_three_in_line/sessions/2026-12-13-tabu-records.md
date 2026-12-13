# Session: tabu-records (2026-12-13)

Problem: [Cube no-three-in-line: large point sets in the n×n×n grid](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** Is there an explicit set S in {0..n-1}^3 with no three collinear and |S| larger than the best published lower bound for some n in 7..11 (a(7) >= 74 [Nishida 2026 / Zhuang, per OEIS and MathWorld], a(8) >= 94, a(9) >= 116, a(10) >= 138, a(11) >= 164 [arXiv:2609.25133 Table 2])?
- **Hypotheses:** Collinear means collinear in R^3; S has no three distinct points on a line. Equivalent: every grid line with >= 3 cells holds at most 2 points of S. A witness for a(n) >= k is any such S with |S| = k.
- **Why it matters:** A larger explicit witness is a new lower bound a(n) >= k (partial result). Failing that, matching a published bound with our own search is a reproduction.
- **First experiment:** c3l_ls.c: one-flip tabu on E = WN*sum_L max(0,cnt_L-2) - WD*|S| over H-orbits of cells; first sanity runs at n = 5, 6 (exact a = 40, 64), then n = 8..11 without symmetry and with small groups (central inversion, cyclic axis rotation), then n = 7.
- **Falsified if:** The search does not reach a(5) = 40 / a(6) = 64 quickly, or plateaus well below the published bounds at n >= 8 for every group and weight tried.
- **Stop when:** A verified witness beating a published bound for at least one n, or about 90 minutes of one-core search without matching the records.
- **Changed since earlier attempts:** First record attempt (the earlier session only built the p^2 quadric sets).

## Outcome

No published lower bound was beaten. `c3l_ls.c` (one-flip tabu over H-orbits, see RESULT.md for
commands) reproduces a(5) = 40 and a(6) = 64 in under 0.1 s and, with our own search and no
published seed, reproduces the published bounds a(8) >= 94 (no symmetry), a(9) >= 116,
a(10) >= 138 and a(11) >= 164 (S3 x central inversion, order 12) within 60 s each. Every
run at n = 8..11, over about a dozen groups, stopped exactly at the published bound; breaking
the symmetry of the n = 11 set (six 90 s runs) found nothing above 164. At n = 7 the best is
73, one below the record 74. Witnesses in found/ (renamed data/tabu_n*_k*.txt when merged with account A's round) and result.json, checked by verify.py.
Falsifier partly met: the search plateaus at (not below) the published bounds.

## Next question

Do groups not tried here (the remaining conjugacy classes of subgroups of the order-48 cube
group, or groups of order 2 with long runs of an hour or more), or a different move set
(fixed-size swaps with a (1,2)-swap neighbourhood), reach a(7) >= 75 or a(n) above the
Table 2 bounds for n = 8..11?
