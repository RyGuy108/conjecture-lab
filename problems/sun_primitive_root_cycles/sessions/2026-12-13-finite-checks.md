# Session: finite-checks (2026-12-13)

Problem: [Sun's primitive-root cycles in finite fields, finite check](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** (a) For which prime powers q does the Luo–She inequality phi(q-1) >= 3W(q-1)sqrt(q)+2 fail (set E), and is E within computational reach? (b) Do Conj 3.10 (all a_0) and Conj 3.8 (sums, differences) hold on explicit finite ranges, and which small cases fail?
- **Hypotheses:** 3.10: for every prime power q in [8, Q] and every a_0 in F_q there is a Hamilton cycle of G_{q,a_0}. 3.8: for every prime p in (19, P] (sums), (13, P] (differences), a cycle on the quadratic residues exists.
- **Why it matters:** A finite check of E would complete the Luo–She theorem; otherwise new verified ranges and the sharpness of Sun's bounds q > 7, p > 19, p > 13.
- **First experiment:** Sieve phi and omega up to 18,888,870 and list prime powers q in E; then run cycle insertion over small q, all a_0.
- **Falsified if:** A (q, a_0) or p in range with no cycle (exhaustive search proves none), or E containing many q near 10^7 (completion unreachable).
- **Stop when:** About 60 minutes, or any run above 20 minutes.
- **Changed since earlier attempts:** first attempt

## Outcome

(a) Luo–She inequality fails for 2,693 prime powers up to 18,888,871 (max 18,888,871), so completion by computation is out of reach (search.py). (b) Exhaustive search found q = 11, a_0 = 2 has no cycle: a counterexample to Conj 3.10 as stated (N(2) = N(9) = {3, 8}). Otherwise every instance has a cycle: F for q <= 5000 (C), q <= 500 (verify.py); 3.8 sums and differences p <= 2 * 10^5 (C), 10^4 (verify.py); 3.7(ii) p <= 10^5 (C). Thresholds of 3.8 are sharp. See RESULT.md.

## Next question

Is (11, 2) the only exception to Conj 3.10 for all q <= 18,888,871 (i.e. over the Luo–She exceptional set)? A cheaper sufficient condition per (q, a_0), e.g. Dirac/Ore degree bounds or a structured cycle, would be needed for q near 10^7.
