# Session: phase-a-skeleton (2026-12-17)

Problem: [A013927: sorting pairs in bins, new terms at Winkler's bound](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

- **Question:** Do solutions at the bound exist for n = 24 or 26, and, failing that, for new n of the form P + core + reverse(P) with Strehler's phase A?
- **Hypotheses:** Corollary 5 of arXiv:2612.11309: for n not 1 mod 3 a solution meets the bound iff every move is a standard move. Lemma 9: time reversal with relabelling v -> n+1-v maps solutions to solutions.
- **Why it matters:** a(24) and a(26) are stated open; a(n) for n >= 28 (except 33) is unreported.
- **First experiment:** Fix phase A as prefix and reversed suffix, search the core wave by wave with the pair invariant, on known n = 21, 23, 27 first.
- **Falsified if:** The skeleton fails on the known odd cases.
- **Stop when:** A solution for 24 or 26, new odd terms, or about 90 core-minutes.
- **Changed since earlier attempts:** An earlier round tried plain move and wave DFS from the start (no hit for 24, 26); this one fixes both ends.

## Outcome

The skeleton re-finds n = 21, 23, 27 and finds n = 29 (551 moves) and n = 35 (805 moves), both
checked by verify.py. It fails exhaustively for even n. n = 24, 26 still open.

## Next question

What shape do Strehler's even solutions (n = 20, 22) have, and does it extend to 24 and 26?
