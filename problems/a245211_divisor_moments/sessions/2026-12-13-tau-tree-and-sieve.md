# Session: tau-tree-and-sieve (2026-12-13)

Problem: [Fixed points of sums of d*tau(d) over proper divisors (A245211, A245212), finite check](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** (A) Does any n <= N (N >= 10^9) satisfy Q1, Q2 (other than powers of 2) or Q3?
  (B) Q1: is 21 the only n with tau(n) <= X (X as large as the exact tree allows, aim >= 64)?
- **Hypotheses:** n ranges over positive integers; Q1-Q3 exactly as STATEMENT.md. Lemma to use (proved
  in RESULT.md): for a Q1 solution with omega(n) >= 2, every p^e || n has p > e*tau(n)/(e+1).
- **Why it matters:** (A) extends the checked ranges (10^4, 10^7) by 5 orders; (B) is a theorem-level
  statement: with all primes > tau/2 it forces any further Q1 solution above (X/2)^(log2 X).
- **First experiment:** Python prototype of the Q1 tree for tau(n) <= 64, counting nodes per tau.
- **Falsified if:** the tree finds another solution (a counterexample to Q1), or node counts explode
  already at small tau (then the lemma route gives nothing beyond the sieve).
- **Stop when:** sieve done to 10^9+ and tree done to the largest X that fits ~20 min, or 60 minutes.
- **Changed since earlier attempts:** first attempt.

## Outcome

(A) C sieve to 10^10 (35 s + 5 min 21 s): Q1 only 21, Q2 only powers of 2, Q3 none. (B) Lemma 1
(odd, prime to 3, p > e*tau(n/p^e)) and Lemma 2 (two primes: b <= a, b = 1 only 21) proved by hand;
exact tree gives only 21 for tau(n) <= 31 (tau = 32 did not finish in ~9 min: falsifier "node counts
explode" partly hit at 5 primes) and for omega = 2, tau <= 3000 (verify.py redoes 1000). Status
partial. Commands in RESULT.md.

## Next question

Does the divisor-enumeration identity (2Mp - D)(2Mq - D) = DN for the last two exponent-1 primes
push the exact tree past tau(n) = 64, and can the omega = 2 case a >= b >= 2 be closed exactly
(the t = 1, s ~ ab(T+1) corner)?
