# Result: Representation numbers of rook and knight graphs

Status, claim, checks, and review live in `status.toml` at the repo root, not here. Definitions are in STATEMENT.md.

## Outcome

**Rook graphs.** For 2 ≤ m ≤ n, R(K_m □ K_n) = m if m = n, and m + 1 if m < n (PROOF.md, Theorem 1). This is a written proof for all m, n. It was read line by line by one other agent of the same model family, no error found in it; not read by a person or another model.

- In short: in a representing word all rows are read in one cyclic order of the columns and all columns in one cyclic order of the rows. "Next in the row" and "next in the column" are commuting maps on positions, so the positions form a strip of the
  lattice Z². Two squares in different rows and columns do not alternate only if the word has a certain corner in the class of a square, one for each of the mn squares, and the corners form a chain. A chain through mn classes is too long for a
  k-uniform word if k < m, or k = m < n.
- Shortest words come from a walk on the torus Z_m × Z_n that visits all classes. For m = n = 3: 00 10 20 01 11 21 02 00 01 12 22 02 10 20 00 11 12 10 21 01 11 22 02 12 20 21 22.
- What was known: the upper bound m + 1 (Broere and Zantema, Theorem 10); the cases m = 2 (Broere and Zantema, Theorem 9; again Kitaev and Pyatkin, Theorem 8) and (3, 3); and, for m = 3, a computer search for Rook_{3,4} that Kitaev and Pyatkin report but do not regard as a proof. With Theorem 10 that search
  alone already gives R(Rook_{3,n}) = 4 for all n ≥ 4. So the three-row case is a one-step consequence of known things; the general formula is what is added.
- Bishop graphs: ⌊m/2⌋ + 1 ≤ R(Bishop_{m,n}) ≤ ⌊(m + n)/2⌋ for 4 ≤ m ≤ n (PROOF.md, Corollary 9). The lower bound is a proposition of Kitaev and Pyatkin with the value of Theorem 1 put in; a remark there says which sentence of the printed proof does not hold as
  written (the statement does).

**Knight graphs.** Complete for 4 ≤ m ≤ n ≤ 8 (PROOF.md, Corollary 11):

| m \ n | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- |
| 4 | 3 | 3 | 3 | 3 | 4 |
| 5 | | 3 | 4 | 4 | 4 |
| 6 | | | 4 | 4 | 4 |
| 7 | | | | 4 | 4 |
| 8 | | | | | 4 |

Knight_{4,8} has no 3-uniform word, and neither has Knight_{5,6}, not even after the four corner squares are removed. So for 4 ≤ m ≤ n the value is at least 4 except on the five boards with a 3 in the table, and the value 3, which the source calls conceivable for all n ≥ m ≥ 3, fails on all other boards with m ≥ 4.
A 4-uniform word for the 8 × 8 board (result.json, 256 letters) gives the upper bound 4 in the table, and 3-uniform words for 4 × 7 and 5 × 5 give the 3s; that 3 is needed there is from the source. For n > 8 only R ≥ 4 is known here. Boards with three rows are not treated here. For
boards of size at least 7 × 7 the lower bound is a one-step consequence of a published theorem, since they contain the cube Q_4 (PROOF.md, Remark in Section 5). The boards with 4, 5 or 6 rows need the computation.

Nothing is called new; STATEMENT.md lists what was not searched or read.

## How it was checked

Machine: 4-core cloud VM shared with other jobs, 2026-12-24; times are CPU times.

- `uv run python problems/representation_number_chessboards/verify.py` (1.3 s): tests every pair of letters of the words for Rook_{m,n}, 2 ≤ m ≤ 6, m ≤ n ≤ m + 2, and Knight_{4,7}, Knight_{4,8}, Knight_{5,5}, Knight_{5,6}, Knight_{8,8}. It
  also shows by its own search, with no solver, that Rook_{2,2}, Rook_{2,3}, Rook_{3,4}, Rook_{4,5} have no k-uniform word for k = 1, 2, 3, 4. The splits of that search come from result.json and cannot make it pass wrongly (PROOF.md, Lemma 13). For Rook_{3,4} there are
  46 splits. This gives R(Rook_{3,4}) = 4, R(Rook_{4,5}) = 5 and the other small values without the proof of Theorem 1.
- `uv run python problems/representation_number_chessboards/verify_knight.py` (0.1 s): rebuilds the two CNFs of the knight bounds with its own code, compares SHA-256, and accepts only the two hashes written in the script, whose proofs were accepted outside CI. So a
  satisfiable CNF beside its right hash is rejected. **It does not check unsatisfiability.**
- Knight bound, outside CI: `python gen_cnf.py 5 6 3 14 0 5 24 29 > k.cnf` (2979 variables, 145407 clauses); `cadical -q --no-binary --lrat k.cnf k.lrat` (CaDiCaL 3.1.1, commit 601d873): UNSATISFIABLE in 21 s, proof 88 MB; accepted by `cake_lpr k.cnf k.lrat` (commit
  2f20b1486c, `s VERIFIED UNSAT`) and `lrat-check` (drat-trim commit 2e3b2dc, `c VERIFIED`). SHA-256 in `knight.json`. The proof is not stored in the repository. Glucose 4 (python-sat 1.9.dev27) also answers unsatisfiable, in 13 s. The scouting pass had the same answer for the full 5 × 6 board with two other
  encodings. No solver-free proof: tree.cpp had not finished on this graph after 20 CPU minutes.
- 4 × 8 board, outside CI: `python gen_cnf.py 4 8 3 12 > k48.cnf` (4528 variables, 275327 clauses): UNSATISFIABLE in 99 s, proof 256 MB, accepted by the same two checkers (5 s each). Both proofs were unpacked and checked a second time on the same day, with the same answers. A second CNF for this board, written
  separately by the second reader of the proof, was also refuted with an LRAT proof that both checkers accept.
- The four corners of the 5 × 6 board can be left out, and no fifth square: for each of the other 26 squares, CaDiCaL finds a 3-uniform word after it is removed too (not recorded in a file here).
- `uv run python problems/representation_number_chessboards/search.py` rebuilds result.json; with `--knight` it searches for the knight words again (python-sat's CaDiCaL 1.9.5; the 8 × 8 word was found with CaDiCaL 3.1.1 in 53 s).
- test_problem.py: words of PROOF.md, Section 3, for 2 ≤ m ≤ 7, m ≤ n ≤ 9; Lemmas 2, 3, 5 and the inequality of Proposition 7 on 40 words that come from Proposition 8 with random exchanges; the embeddings and words of Section 4 for bishop boards up to 8 × 8; the two builders of the knight CNFs agree; all controls.
- From the scouting round (scripts not in this repository): SAT runs agree with Theorem 1 for K_m □ K_n with n = m, m + 1 and m ≤ 6, except that the word for 6 × 6 was seen by one pass only; the count of all m-uniform words for K_m □ K_m, m = 2, 3, 4, agrees
  with a formula that follows from the same structure.

## Review

No review by a person or another model yet. The proof of Theorem 1 was found in one session and read line by line in another, both by account B on the same model. A third agent of the same model family read it line by line
(2026-12-24) and found no error in the proof of Theorem 1 or in the knight bound; it found a wrong remark on bishop graphs, a missing attribution and the 4 × 8 board, all of which are now worked in. Section 4 in its present form and Corollary 11 were written after that. That is not a review by a person or another model.

## Dead ends

- Counting, for each letter, how many squares are separated at each of its k occurrences does not give the lower bound: one occurrence can separate up to (m − 1)(n − 1) squares. The global order of the corners is needed.
- Boards larger than 8 × 8 were not tried for the knight. King graphs, and bishop graphs beyond Corollary 9, were not worked on here.
