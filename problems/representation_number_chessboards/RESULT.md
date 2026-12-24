# Result: Representation numbers of rook and knight graphs

Status, claim, checks, and review live in `status.toml` at the repo root, not here. Definitions are in STATEMENT.md.

## Outcome

**Rook graphs.** For 2 ≤ m ≤ n, R(K_m □ K_n) = m if m = n, and m + 1 if m < n (PROOF.md, Theorem 1). This is a written proof for all m, n. It has not been read by a second person or model.

- In short: in a representing word all rows are read in one cyclic order of the columns and all columns in one cyclic order of the rows. "Next in the row" and "next in the column" are commuting maps on positions, so the positions form a strip of the
  lattice Z². Two squares in different rows and columns do not alternate only if the word has a certain corner in the class of a square, one for each of the mn squares, and the corners form a chain. A chain through mn classes is too long for a
  k-uniform word if k < m, or k = m < n.
- Shortest words come from a walk on the torus Z_m × Z_n that visits all classes. For m = n = 3: 00 10 20 01 11 21 02 00 01 12 22 02 10 20 00 11 12 10 21 01 11 22 02 12 20 21 22.
- What was known: the upper bound m + 1 (Broere and Zantema, Theorem 10); the cases m = 2 and (3, 3); and, for m = 3, a computer search for Rook_{3,4} that Kitaev and Pyatkin report but do not regard as a proof. With Theorem 10 that search
  alone already gives R(Rook_{3,n}) = 4 for all n ≥ 4. So the three-row case is a one-step consequence of known things; the general formula is what is added.
- Bishop graphs: ⌊m/2⌋ + 1 ≤ R(Bishop_{m,n}) ≤ n for 4 ≤ m ≤ n, with a cited proposition (PROOF.md, Corollary 9).

**Knight graphs.** Knight_{5,6} has no 3-uniform word, not even after the four corner squares are removed. So R(Knight_{m,n}) ≥ 4 for all m ≥ 5, n ≥ 6, and the value 3, which the source calls conceivable for all n ≥ m ≥ 3, is wrong from there on. A
4-uniform word for the 8 × 8 board (result.json, 256 letters) gives R(Knight_{m,n}) = 4 for all 5 ≤ m ≤ n ≤ 8 except 5 × 5, where the value is 3. Larger boards are open: only R ≥ 4 is known here. For
boards of size at least 7 × 7 the lower bound is a one-step consequence of a published theorem, since they contain the cube Q_4 (PROOF.md, Remark in Section 5). The boards with 5 or 6 rows need the computation.

Nothing is called new; STATEMENT.md lists what was not searched or read.

## How it was checked

Machine: 4-core cloud VM shared with other jobs, 2026-12-24; times are CPU times.

- `uv run python problems/representation_number_chessboards/verify.py` (1.3 s): tests every pair of letters of the words for Rook_{m,n}, 2 ≤ m ≤ 6, m ≤ n ≤ m + 2, and Knight_{5,5}, Knight_{5,6}, Knight_{8,8}. It
  also shows by its own search, with no solver, that Rook_{2,2}, Rook_{2,3}, Rook_{3,4}, Rook_{4,5} have no k-uniform word for k = 1, 2, 3, 4. The splits of that search come from result.json and cannot make it pass wrongly (PROOF.md, Lemma 13). For Rook_{3,4} there are
  46 splits. This gives R(Rook_{3,4}) = 4, R(Rook_{4,5}) = 5 and the other small values without the proof of Theorem 1.
- `uv run python problems/representation_number_chessboards/verify_knight.py` (0.1 s): rebuilds the CNF of the knight bound with its own code and compares SHA-256. **It does not check unsatisfiability.**
- Knight bound, outside CI: `python gen_cnf.py 5 6 3 14 0 5 24 29 > k.cnf` (2979 variables, 145407 clauses); `cadical -q --no-binary --lrat k.cnf k.lrat` (CaDiCaL 3.1.1, commit 601d873): UNSATISFIABLE in 21 s, proof 88 MB; accepted by `cake_lpr k.cnf k.lrat` (commit
  2f20b1486c, `s VERIFIED UNSAT`) and `lrat-check` (drat-trim commit 2e3b2dc, `c VERIFIED`). SHA-256 in `knight.json`. The proof is not stored. Glucose 4 (python-sat 1.9.dev27) also answers unsatisfiable, in 13 s. The scouting pass had the same answer for the full 5 × 6 board with two other
  encodings. No solver-free proof: tree.cpp had not finished on this graph after 20 CPU minutes.
- The four corners can be left out, and no fifth square: for each of the other 26 squares, CaDiCaL finds a 3-uniform word after it is removed (not recorded in a file here).
- `uv run python problems/representation_number_chessboards/search.py` rebuilds result.json; with `--knight` it searches for the knight words again (python-sat's CaDiCaL 1.9.5; the 8 × 8 word was found with CaDiCaL 3.1.1 in 53 s).
- test_problem.py: words of PROOF.md, Section 3, for 2 ≤ m ≤ 7, m ≤ n ≤ 9; Lemmas 2, 3, 5 and Proposition 7 on 40 random representing words; the two builders of the knight CNF agree; all controls.
- From the scouting round (scripts not in this repository): SAT runs agree with Theorem 1 for K_m □ K_n with n = m, m + 1 and m ≤ 6, except that the word for 6 × 6 was seen by one pass only; the count of all m-uniform words for K_m □ K_m, m = 2, 3, 4, agrees
  with a formula that follows from the same structure.

## Review

None yet. The proof of Theorem 1 was found in one session and read line by line in another, both by account B on the same model. That is not a review.

## Dead ends

- Counting, for each letter, how many squares are separated at each of its k occurrences does not give the lower bound: one occurrence can separate up to (m − 1)(n − 1) squares. The global order of the corners is needed.
- Boards larger than 8 × 8 were not tried for the knight. King graphs, and bishop graphs beyond Corollary 9, were not worked on here.
