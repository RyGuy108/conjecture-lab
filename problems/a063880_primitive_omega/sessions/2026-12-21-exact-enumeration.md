# Session: exact-enumeration (2026-12-21)

Problem: [OEIS A063880: no other primitive term with few distinct primes](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** Is there a powerful n with exactly k distinct primes (k = 3, 4), v_2(n) = 0 or 2 <= v_2(n) <= A, and F(n) = prod sigma(p^e)/(p^e+1) = 2, other than 108?
- **Hypotheses:** All exponents >= 2; primes arbitrary; exponents of odd primes unbounded; exponent a of 2 in {2..A} (A as large as the compute budget allows) or 2 absent. No outside result is assumed.
- **Why it matters:** A complete enumeration settles Claim(k, class) for those classes; for even k = 4 this is the first unclaimed case.
- **First experiment:** Exact interval DFS (search.py) on k = 2 and k = 3 (must find exactly 108 for k = 2), then odd k = 4, then even k = 4 for a = 2, 3, ... with node counts and timings.
- **Falsified if:** A closure node (P_sup = 2 with primes left) other than 2^infinity, or node counts growing too fast to finish a = 2 within the budget; a solution other than 108 would disprove the conjecture.
- **Stop when:** About 50 minutes of single-core compute, or all classes done up to the largest A reached.
- **Changed since earlier attempts:** First attempt in this repo.

## Outcome

No closure met in any run. No powerful n with F(n) = 2 other than 108 for k = 2 (odd, v_2 <= 60),
k = 3 (odd, v_2 <= 22), k = 4 (odd, v_2 <= 14), k = 5 (odd, v_2 <= 6); every odd exponent
unbounded. Commands and node counts in RESULT.md; records in data/ and result.json; verify.py
re-runs the smaller classes with separate code. The 2^infinity closure (L(2) = 2) forces one run
per exponent of 2, with cost growing 2-7x per step, so v_2 = 15 for k = 4 was not run. Odd
k = 6 did not finish in 7 minutes.

## Next question

For k = 4 and a = v_2 >= 15, can an arithmetic argument on the odd part 1 + 3/(2^(a+1)-1) (all odd primes > (2^(a+1)-1)/3 - 1) bound a, so that the even four-prime case closes?
