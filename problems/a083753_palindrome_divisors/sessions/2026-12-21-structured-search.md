# Session: structured-search (2026-12-21)

Problem: [OEIS A083753: smallest palindrome with exactly n divisors](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** Reproduce the screen's 21 values (exhaustive below 10^12) and settle more open n <= 100 (46, 49, 51, 55, 57, 58, 62, 65, 69, 74, 75, 76, 77, 82, 85, 86, 87, 91, 92, 93, 94, 95, 99) with exact minimality, or bound them below.
- **Hypotheses:** a(n) = least palindrome P >= 1 with tau(P) = n. Shape lemma: if tau(P) = n then the exponent tuple (e_i + 1) of P is a factorisation of n, so P is divisible by q^E for some prime q, where E = min over factorisations of n of (max part - 1); and tau(P) odd iff P is a square.
- **Why it matters:** Each settled value is a new OEIS term; each lower bound records how far the open n are excluded.
- **First experiment:** paltau.c on all palindromes <= 12 digits; then palmod for n = 46 (q^22 for q = 2, 3, 5) up to the first hit.
- **Falsified if:** A palindrome below a claimed term with tau = n found by any other route (for example verify.py's Python scan), or a factorisation disagreement between C and Python.
- **Stop when:** About 50 minutes of compute in total, one heavy process at a time.
- **Changed since earlier attempts:** First attempt in this problem (the screen ran only the exhaustive search below 10^12).

## Outcome

Reproduced the screen's 21 values and OEIS a(1..45) below 10^14 (paltau, 1..14 digits). New:
a(58), a(76), a(92) inside the exhaustive range; a(46), a(62), a(74), a(82), a(86), a(94) by the
forced-shape search (palmod, palindromes divisible by 2^(p-1) and 3^(p-1)); a(75) from the
palindromic-square scan below 10^32 (palsq). verify.py re-checks 30 of the 31 minimalities in
Python; a(75) rests on palsq.c. Commands in RESULT.md. 13 odd n stay open (> 10^32 or 0).

## Next question

Can palindromic squares be listed beyond 10^32 (two-ended root construction, as for A002779) to push the 13 open odd n, and can verify.py re-check a(75) in Python with that method?
