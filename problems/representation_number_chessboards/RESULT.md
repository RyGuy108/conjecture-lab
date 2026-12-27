# Result: Representation numbers of rook and knight graphs

Status, claim, checks, and review live in `status.toml` at the repo root, not here. Definitions are in STATEMENT.md.

## Outcome

**Rook graphs.** For 2 ≤ m ≤ n, R(K_m □ K_n) = m if m = n, and m + 1 if m < n (PROOF.md, Theorem 1). This is a written proof for all m, n. It was read line by line by one other agent of the same model family, no error found in it, and reviewed by account D on another model on 2026-12-25 with no error found (Review below).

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

### Review by account D, 2026-12-25 (PROOF.md, every section; both programs of Section 6)

Model: `claude-fable-5-2`, for all of it (no helper). Author: account B (Claude Opus), so this is a review by a different model
for correctness. It is not a novelty review: no source was opened, no prior-art search was repeated, and nothing here is called new.

Commit read: 4feec1858002a36269b311a6644786d04eab68d5 (the folder was last changed in 444d8f5dcc761794da5849c4facb7a872c46d586).
`reviewed_commit`: a6b5647670e7ab439ca2f33c8e01a05f764c5d57, which adds check_lemmas.py, its test and the wording of this review and changes no step of the
proof. No receipt: the status stays `partial`.

| Part | Verdict |
|---|---|
| Theorem 1, lower bound (Lemmas 0 to 6, (1), (2), Proposition 7) | holds; every step reworked by hand, and tested from the definitions |
| Theorem 1, upper bound (Proposition 8, the two walks) | holds; reworked by hand, and tested |
| Corollary 9 (bishop graphs) and the remark on the induced subgraph | holds; the printed proof that the remark is about was not opened |
| Proposition 10 (knight graphs), from the two unsatisfiable formulas | holds; both formulas rebuilt and refuted again, proofs accepted by my own checker |
| Corollary 11 | holds, given the cited fact that Knight_{4,4} has no 2-uniform word (source not opened) |
| Lemma 12 (gen_cnf.py) and Lemma 13 (the search in verify.py) | hold; proofs read against the code line by line, and tested |
| The remark on Q_4 in the 7 x 7 board | the 16 squares induce Q_4; the cited theorem and the networkx statement on boards without Q_4 were not checked |

**By hand.** Lemma 0; (1); Lemma 1 (the sum of the two brackets is the top of a set of three consecutive values of N_x - N_y, taken
in two ways); Lemma 2 (both cases of the bracket identity); Lemma 3; Lemma 4 (a) to (c); Lemma 5 (the gap without y); Lemma 6;
Proposition 7 (that the corners of one period meet all classes, the moves by multiples of tau, l = 0 and l = k excluded); the lower
bound from it (k >= m, and k = m forces n = m; no monotonicity in k is needed there, since every k-uniform word is covered);
Proposition 8 (the counts of the blocks, the pointers, the two classes (r, c) and (r + 1, c + 1) that give two values of N_x - N_y
which differ by 2); both walks; Corollary 9 (both embeddings and the count of sums and differences); the step from "no 3-uniform
word" to R >= 4 by the word pi v; Lemma 12 in both directions (a tournament with a cycle has one of length 3; the case of two equal
letters); Lemma 13 (the branch that agrees with a word is never closed, so the search cannot end; the tree only chooses the splits).
No error found.

Two remarks on wording, neither an error. In the proof of Proposition 8, "takes two values that differ by 2" is what is used: a
function that moves by steps of 1 then has at least three values (Lemma 0). In Lemma 12 the word "tournament" needs the comparisons
x_i < x_j for i < j, which the proof adds.

**By program, from the definitions** (`check_lemmas.py` in this folder, written for this review; `uv run python
problems/representation_number_chessboards/check_lemmas.py`: 54 statements, 1,018,739 cases, 0 failures, 23 s; `--self-test`: 17
statements replaced by wrong ones, 0 not noticed, 12 s). Its representing words come from a search over all words that uses only
the definition, so they are words of every kind: all 4, 36 and 360 that begin with the square 0 for Rook_{2,2} (k = 2, 3) and
Rook_{2,3} (k = 3), 250 of the 2,124 for Rook_{2,4} (k = 3), and shifted and exchanged words of Section 3 for the boards 3 x 3,
3 x 4, 4 x 4, 2 x 5 and 3 x 5. Recomputed on them: Lemma 0, (1), Lemmas 1 to 6, (2), and the whole chain of Proposition 7 with its
l. Recomputed apart from them: the same search finds no k-uniform word below the value of Theorem 1 for Rook_{2,2}, Rook_{2,3},
Rook_{2,4} and for Rook_{3,3} with k <= 2; Proposition 8 with its pointers on all walks of nine types (m, n, l, h); the two walks
for 2 <= m <= 6, m <= n <= 7 and the printed example; the remark after Theorem 1; Corollary 9 for 4 <= m <= n <= 7; its remark by
a search for an induced copy on five boards; the list of five boards of Proposition 10; the word pi v on 2,524 words; the recorded
knight words and their restrictions; the 16 squares of Q_4; Lemma 12 on 42 formulas of gen_cnf.py (21 satisfiable), where
satisfiability agrees with the search and each model gives a representing word that begins with the given square; Lemma 13 on the
entries for Rook_{2,2} and Rook_{2,3} and on boards that have a word. Only read, not reached by a program: all of the above for
general m and n; Proposition 10's two formulas are too large for the search.

**The two knight formulas again** (off CI, 2026-12-25, Apple M1 Pro, CaDiCaL 3.1.1 from Homebrew). `gen_cnf.py 5 6 3 14 0 5 24 29`:
2,979 variables, 145,407 clauses, SHA-256 a6dfc637...7be333 as pinned; UNSATISFIABLE after 19 s; text LRAT proof of 100,128,420
bytes accepted by my own checker (257,823 additions, 101,953 deletion lines). `gen_cnf.py 4 8 3 12`: 4,528 variables, 275,327 clauses,
SHA-256 a49f687b...9a52b2 as pinned; UNSATISFIABLE after 79 s; proof of 261,488,053 bytes accepted (577,149 additions, 185,559
deletion lines). My checker is a plain C program written for these reviews; it is not a verified checker like cake_lpr, which is
not installed here. The proofs differ in size and hash from the ones named in knight.json (I did not find out why), so the
`lrat_sha256` values there name files that only the author's side has.

**Repository checks at the reviewed commit.** verify.py exit 0 (1 s), verify_knight.py exit 0; eleven near misses of my own all
rejected (a 3 x 3 word with two neighbours exchanged; the 3 x 4 tree without its last split; that entry with k = 4; a bound raised
by one; k as a float; the 2 x 3 tree on the 2 x 2 board; the 5 x 6 board with one corner kept; k = 2 for 4 x 8; bounds for the
5 x 5 and 4 x 7 boards; another first letter beside the old hash). `uv run pytest -q problems/representation_number_chessboards`:
40 passed in 36 s. `uv run conjecture-lab check`: exit 0.

**Not checked.** Every source (Kitaev and Pyatkin; Broere and Zantema; Pyatkin and Safarova; the three GitHub repositories named in
the claim) and every statement about what was known or public before; the literature search; that Knight_{4,4} has no 2-uniform
word; the statement that no board 5 x n (n <= 12), 4 x 8, 6 x 6, 6 x 7 or 6 x 8 contains Q_4; search.py and tree.cpp; the scouting
runs. The value of this review for novelty is none.

### Earlier reading by the author's side

Before 2026-12-25 there was no review by another model. The proof of Theorem 1 was found in one session and read line by line in another, both by account B on the same model. A third agent of the same model family read it line by line
(2026-12-24) and found no error in the proof of Theorem 1 or in the knight bound; it found a wrong remark on bishop graphs, a missing attribution and the 4 × 8 board, all of which are now worked in. Section 4 in its present form and Corollary 11 were written after that. That is not a review by another model.

### Second reading by account D, 2026-12-27 (PROOF.md after a deleted remark)

Model: `claude-fable-5-2`, no helper. Since the commit reviewed before, a6b5647670e7ab439ca2f33c8e01a05f764c5d57, PROOF.md has changed in one place only: a remark on who had read the proof was deleted (`git diff a6b5647670e7 80a991488363 -- problems/representation_number_chessboards/PROOF.md`). No statement, formula or step of the proof changed, and no status or value. Commit reviewed: 80a991488363bd3228aba5a35cf9f2f3c6a73ee3. `reviewed_commit`: the same.

## Dead ends

- Counting, for each letter, how many squares are separated at each of its k occurrences does not give the lower bound: one occurrence can separate up to (m − 1)(n − 1) squares. The global order of the corners is needed.
- Boards larger than 8 × 8 were not tried for the knight. King graphs, and bishop graphs beyond Corollary 9, were not worked on here.
