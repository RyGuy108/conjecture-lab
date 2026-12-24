# Session: five-and-six-cube (2026-12-24)

Problem: [Representation numbers of the cubes Q_4, Q_5 and Q_6](../STATEMENT.md). One bounded session.

## Contract

- **Question:** what is the least n with R(Q_n) < n, and how far does R(Q_n) stay below n?
- **Hypotheses:** definitions as in STATEMENT.md; words are uniform; adjacency in Q_n is "differ in exactly one digit".
- **Why it matters:** the question is printed as open in 2024 and 2026. A 4-uniform word for Q_5 and a proof that Q_4 has no 3-uniform word answer it.
- **First experiment:** test the word for Q_5 of the scouting pass from the definition; then search for words u s(u) s²(u) ... with an automorphism s, for Q_4, Q_5, Q_6, Q_7.
- **Falsified if:** the word fails a pair, or the encoding does not reproduce the published counts 36 and 82944 for Q_2 and Q_3 (k = 3).
- **Stop when:** Q_6 is settled or six hours have passed.
- **Changed since earlier attempts:** first attempt in this repository. The scouting pass had a word for Q_5 and no answer for Q_6 with k = 4 after 290 s.

## Outcome

- R(Q_5) = 4 and R(Q_6) = 4 with words of cyclic symmetry of order 8 (search.py, seconds). The symmetric encoding made Q_6 easy.
- Q_4 has no 3-uniform word: a tree of 9267 splits (tree.cpp, 0.7 s), replayed by verify.py; and an LRAT proof accepted by cake_lpr and lrat-check.
- The encoding of gen_cnf.py reproduces both published counts.
- Q_7 with k = 4: seven of the eight symmetry classes tried have no word of this shape, one gave no answer (RESULT.md, Dead ends).

## Next question

Is R(Q_7) = 4 or 5? The open symmetry class is the one with cycles −4 −2 −1 in the notation of search.py.
