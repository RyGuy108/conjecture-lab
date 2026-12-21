# Session: squares-beyond-1e32 (2026-12-21)

Problem: [OEIS A083753: smallest palindrome with exactly n divisors](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** List every palindromic square beyond 10^32 as far as about 50 minutes of one core allows, factor each root, and so either find a(n) or prove "no palindrome below 10^L has n divisors" for the open odd n = 49, 51, 55, 57, 65, 69, 77, 85, 87, 91, 93, 95, 99. Side question: do the forced shapes (root divisible by p^a, e.g. p^8 for n = 51) give a cheaper targeted search that reaches further for some n?
- **Hypotheses:** tau(P) odd iff P is a square; tau(x^2) = prod(2e_i + 1) over x = prod p_i^e_i. For P = x^2 with L digits, the last j digits of x fix the last j digits of P, hence (P a palindrome) its first j digits, hence an interval of x of relative width about 10^-j; x lies in that interval and in its residue class mod 10^j. Pruning a residue class whose interval holds no such x loses no square.
- **Why it matters:** Each new length L raises the proven lower bound for the 13 open odd n from 10^32 to 10^L (or settles one); the OEIS remark on a(21), a(33), a(35), a(39) (>= 10^31 if positive) is pushed too.
- **First experiment:** palsq2.c (depth-first search on the low digits of the root, interval pruning) for 1..32 digits; it must reproduce palsq.c's 485 squares exactly before any longer run.
- **Falsified if:** Any disagreement with palsq.c below 10^32, with a plain root scan at small lengths, or with the OEIS A002779 b-file (palindromic squares to 45 digits, Havermann via Feng Yuan) on the lengths both cover.
- **Stop when:** About 50 minutes of compute in total, one heavy process at a time under nice and timeout.
- **Changed since earlier attempts:** Round 5 (palsq.c) fixed the 7-digit prefix of P and stepped the root by 10^7; cost grows as 10^(L/2 - 7) and stopped at 32 digits. The new search balances both ends (prefix length about L/4), cost about 10^(L/4), and uses multi-limb arithmetic for squares above 2^128.

## Outcome

palsq2.c (new) reproduced palsq.c's 485 squares below 10^32 exactly, then listed every
palindromic square with 33..40 digits (`palsq2 33 40`, 1514 s wall, about 20 CPU minutes;
596 squares). Their per-length counts match the OEIS A002779 b-file's positions at 32..38
digits and its 39-digit terms exactly (40 digits: none in both). Factoring the roots
(`search.py collect`): no square below 10^40 has an open odd divisor count, so a(n) = 0 or
a(n) > 10^40 for n = 49, 51, 55, 57, 65, 69, 77, 85, 87, 91, 93, 95, 99. The b-file's 990 terms
with 39..45 digits (transcribed to data/) have none either: 10^45 if that list is complete.
palpow.c (new, k-th powers) found no palindromic 6th power > 1 below 10^96 (`palpow 6 1 96`,
244 s), so a(49), a(91) = 0 or > 10^96. verify.py now checks the 28 bounds (80 s in all).
No new term. The shape-targeted search (goal 2) was costed but not run (RESULT.md, Dead ends).

## Next question

Run the shape-targeted square search (root divisible by p^a, a >= 8, residue classes at the leaves): can it reach about 47 digits for n = 51, 85 and 54 for n = 93, and can palsq2 itself reach 41..42 digits for all open n?
