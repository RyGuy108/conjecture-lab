# Session: rook-and-knight (2026-12-24)

Problem: [Representation numbers of rook and knight graphs](../STATEMENT.md). One bounded session.

## Contract

- **Question:** what is R(K_m □ K_n) for 3 ≤ m ≤ n, and can all knight graphs with n ≥ m ≥ 3 have representation number at most 3?
- **Hypotheses:** definitions as in STATEMENT.md; words are uniform; 2 ≤ m ≤ n for rook graphs.
- **Why it matters:** both are printed as open problems in arXiv:2609.22311, Section 3.
- **First experiment:** lower bounds for Rook_{3,4} and Rook_{4,5} by a search without a solver; the CNF for Knight_{5,6} and k = 3 with an LRAT proof.
- **Falsified if:** a small case contradicts the formula m or m + 1, or a proof is rejected by a checker.
- **Stop when:** the proof for all m, n is written and tested on examples, or three hours have passed.
- **Changed since earlier attempts:** first attempt in this repository. The scouting round had SAT answers for m ≤ 6 and a draft of the proof for rook graphs.

## Outcome

- The draft proof was read line by line and written out in PROOF.md with some added steps. No gap was found. Its lemmas hold on 40 random representing words (test_problem.py).
- Small rook values are shown again by verify.py's own search.
- Knight_{5,6} without its corners has no 3-uniform word (LRAT proof accepted by cake_lpr and lrat-check); a 4-uniform word exists for the 8 × 8 board.
- The cube Q_4 is an induced subgraph of the 7 × 7 knight graph, so for m, n ≥ 7 the bound 4 was already a consequence of a published theorem.

## Next question

Is R(Knight_{m,n}) bounded for all m, n, and is it 4 for every board that contains 5 × 6?

## Addendum (same day, after a second reading)

- Another agent of the same model family read PROOF.md and found no error in Theorem 1 or the knight bound. Its corrections are worked in: the remark on bishop graphs was wrong as written, Theorem 9 of Broere and Zantema was not credited.
- New after that reading: Knight_{4,8} has no 3-uniform word (LRAT proof accepted by cake_lpr and lrat-check), a 3-uniform word for 4 × 7, so the knight table is complete for 4 ≤ m ≤ n ≤ 8; the upper bound ⌊(m + n)/2⌋ for bishop graphs.
- verify_knight.py now accepts only the two formulas whose proofs were checked.
