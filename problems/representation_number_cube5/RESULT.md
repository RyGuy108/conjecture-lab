# Result: Representation numbers of the cubes Q_4, Q_5 and Q_6

Status, claim, checks, and review live in `status.toml` at the repo root, not here. Definitions are in STATEMENT.md.

## Outcome

| n | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| R(Q_n) | 1 | 2 | 3 | 4 | **4** | **4** | 4 or 5 |

- **The least n with R(Q_n) < n is 5.** With "much smaller than n" read as "less than n", as Pyatkin and Safarova do, this is the
  question of Hefty, Horn, Muir and Owens (2024, Remark 29), stated as open again by Pyatkin and
  Safarova (2026, p. 106).
- **R(Q_5) = 4.** A 4-uniform word for Q_5, of length 128, is made of eight images of a block of 16 letters:
  u = 0 3 8 6 2 30 27 26 20 17 16 5 4 23 21 15, w = u s(u) s²(u) ... s⁷(u), where s rotates the binary digits 0, 1, 2, 3 of a vertex by one place
  (0 → 1 → 2 → 3 → 0) and then changes digit 0.
- **R(Q_6) = 4.** The same with u = 0 55 37 13 5 52 36 49 48 53 22 33 19 31 23 18 28 25 29 24 62 47 17 59 63 42 57 51 11 43 14 10 and s followed by a change
  of the digits 4 and 5. The word has length 256. Deleting the vertices 32, ..., 63 from it gives another word for Q_5.
- **R(Q_7) ≤ 5** by the product construction of Broere and Zantema from the word for Q_6, and R(Q_n) ≤ n − 2 for all n ≥ 6 (PROOF.md, Corollary).
- **Q_4 has no 3-uniform word.** This is the theorem of Pyatkin and Safarova (2026) and not new here. Their search took about 300 hours; the
  search tree in result.json has 9267 splits and is replayed in a few seconds.

The upper bounds are witnesses. The lower bound rests on verify.py's search and on PROOF.md, Lemmas 1 to 6, which say why that search covers all words.
PROOF.md was read line by line by one other agent of the same model family and reviewed by account D on another model (Review), no error in the mathematics found; not read by a person. Not new: the values for n = 4, 5, 6 and the bound for n = 7 were announced by Halldorsson and Kitaev on 11 Oct 2026 (Zenodo, doi:10.5281/zenodo.23296522); see STATEMENT.md.

## How it was checked

Machine: 4-core cloud VM shared with other jobs, 2026-12-24; times are CPU times.

- `uv run python problems/representation_number_cube5/verify.py` (about 5 s): tests every pair of letters of the seven words, and replays the case trees
  for Q_2 (k = 1), Q_3 (k = 1, 2) and Q_4 (k = 1, 2, 3). Plain Python, integers only, no solver, no code from this folder.
- `uv run python problems/representation_number_cube5/search.py` (about 3 s, python-sat 1.9.dev27 with its CaDiCaL 1.9.5, g++): rebuilds result.json. The words
  come from a SAT encoding of words with a cyclic symmetry, the trees from `tree.cpp`, which uses no solver. (Another solver version may find other words.)
- Second route to "Q_4 has no 3-uniform word", with other code: `python gen_cnf.py 4 3 > q.cnf; cadical -q --no-binary --lrat q.cnf q.lrat`, then `cake_lpr q.cnf q.lrat` and
  `lrat-check q.cnf q.lrat`. CaDiCaL 3.1.1 answers UNSATISFIABLE in 0.1 s, the proof has 2 MB; both checkers accept it, and drat-trim accepts the DRAT proof. The same for `gen_cnf.py 4 3 plain`,
  which fixes only the first letter: 1.4 s, 12 MB. Versions and SHA-256 in `sat_runs.json`. The proofs are not stored. verify.py does not read this file.
- Checks of the encoding: `gen_cnf.py` in its plain form has 36 solutions for Q_2 and 82944 for Q_3 (k = 3, counted by listing all of them, 19 s), the
  numbers of 3-uniform words with a fixed first letter that Pyatkin and Safarova give (their Statements 2 and 3). For Q_2 with k = 2 and 3 a plain enumeration of words gives the same counts
  (test_problem.py).
- Other programs: a word for Q_5 found by the scouting pass with a third program, `controls/verify/good/other_word_for_q5.json`, is accepted, and that pass got UNSAT for Q_4 with
  two further encodings (CaDiCaL and Glucose, no proofs kept).
- Bad controls: 21 files in `controls/verify/bad/`, among them two neighbouring letters exchanged, two vertices renamed, a word for Q_5 called one for Q_6 or called 3-uniform, a bound one better,
  a tree cut by one split, a tree with one changed split, an empty tree, and a tree for the false statement that Q_3 has no 3-uniform word.

## Review

### Review by account D, 2026-12-25 (a review of correctness, not of novelty)

Reviewer: account D on `claude-fable-5-2`; the author is account B on a Claude Opus model, so this is another model, and no person
has read the proof. Commit reviewed: b96bfb02d79c473313541809c64df5114fd93fe2.

**Verdict: no error found. R(Q_n) = 1, 2, 3, 4, 4, 4 for n = 1, ..., 6 and R(Q_7) <= 5 hold on every check made.** None of this
is presented as a discovery: STATEMENT.md names the earlier announcement of the same values and the earlier proof for Q_4.

What was done.

- PROOF.md was read line by line and every step reworked by hand: Lemmas 1 to 7, the theorem and the corollary. No false step.
  `gen_cnf.py` was read against Lemma 7: the clauses are the ones the proof uses.
- arXiv:1808.01800 was opened: Theorem 7 is as cited (for k > 1, with the words f(w)g(w)), and the paper leaves open whether
  R(Q_k) = k.
- A lemma check was added, `check_lemmas.py` (21 statements, 6,027 cases, 0 failures, 1 s; `--long` adds a count that takes a
  minute or two), and `lemma_check` now names it. Alternation is always computed from the definition. It tests: Lemma 1
  against the definition on 400 random uniform words; Lemma 2 on the same words and on shifts of the recorded words; Lemmas
  3, 4 and 5 on the recorded words; the seven recorded words, every pair; the block form of the words and the
  automorphism s; the construction of the cited Theorem 7 applied to the recorded words for Q_2, ..., Q_6, which gives words
  for Q_3, ..., Q_7 (so R(Q_7) <= 5 does not rest on the recorded word alone); by a plain search through all words, with no
  lemma used, that Q_2 has no 1-uniform word and Q_3 none with k <= 2, and that Q_2 has 36 and Q_3 has 82944 3-uniform
  words with first letter 0 (the two numbers quoted above from Pyatkin and Safarova; the second only with `--long`);
  and Lemma 7, by counting the satisfying assignments of the formula of `gen_cnf.py` with a small solver of its own
  against the number of words, for ten (n, k, form) with n <= 3. Eight wrong versions of statements are all noticed.
- **Q_4 has no 3-uniform word**, with a formula of the reviewer's own
  (`docs/review-d/representation_number_cube5_fable_check.py`: a variable for every two occurrences, transitivity on all
  triples, no edge variables, only the first letter fixed): 1,128 variables, 35,071 clauses, CaDiCaL 3.1.1 answers
  UNSATISFIABLE in 1.5 s, and the LRAT proof (11 MB) is accepted by the LRAT checker written for these reviews. That
  checker is not an established one, so this is a second formula with a locally checked proof, not a certificate in the
  sense of the rules. The same formula is satisfiable for Q_4 with k = 4 and for Q_3 with k = 3, unsatisfiable for Q_4
  with k = 2 and Q_3 with k = 2, and on Q_1, Q_2, Q_3 its satisfying assignments are exactly the words (all of them
  listed and decoded, up to 400 for Q_3 with k = 3).
- The folder's checks, run again: `verify.py` exit 0 (6 s); controls 2 good and 21 bad, as they must; pytest 29 passed with
  the new test. Near misses of our own for `verify.py`: twelve false or malformed records (two neighbouring letters
  exchanged in the words for Q_6 and Q_7, one letter changed, a lower bound of 5 for Q_5, least n 4 or 6, the tree for Q_4
  cut, changed in one entry, called a tree for k = 4, or missing, a float, no word for Q_5) all rejected; a cyclic shift of
  the word for Q_6 accepted, as it must be.

Not checked: `verify.py` was run and its replay of the search tree was not read line by line (Lemma 6 was read as a proof
about the search as PROOF.md describes it; the second formula above does not depend on it); `search.py` and `tree.cpp`
(not read, not run); the proofs named in `sat_runs.json` and their checks by cake_lpr, lrat-check and drat-trim (those
checkers are not installed here); Hefty, Horn, Muir and Owens 2024, Pyatkin and Safarova 2026 and the Zenodo record of
Halldorsson and Kitaev (not opened: the reading of Remark 29, the counts 36 and 82944 as theirs, and the statement that
the values were announced before, are the author's); the literature search and novelty.toml; the answers under Dead ends.

### Before this review

PROOF.md was read line by line by one other agent of the same model family, no error in the mathematics found; not read by a person or another model (2026-12-24).
That reader also confirmed with programs of their own, not in this repository, that the seven words are right and that Q_4 has no 3-uniform word: an exhaustive search with only the first letter fixed
(1892943 nodes, no solver), and another CNF whose LRAT proof lrat-check and cake_lpr accept.

## Dead ends

- **Q_7 with k = 4: not decided.** Words u s(u) ... s⁷(u) with s of order 8 and no repeated letter in u, u beginning with 0, were tried for all eight conjugacy classes of s that contain a 4-cycle with a flip and have order 8:
  CaDiCaL 3.1.1 says that seven classes have none (up to 144 s each). The class with cycles −4 −2 −1 (notation of search.py) had no answer after 1500 s, nor after 3600 s with another seed and `--sat`. These answers have no certificates and say nothing about words without such a symmetry.
- **Q_8:** no word of this shape for k = 4 or k = 5 with s a flipped 8-cycle (order 16), nor for k = 5 with s of order 20 (cycles ±5 −2 ±1). Only R(Q_8) ≤ 6 is known here.
- **Symmetric words that read backwards as an image of themselves** (block length as above, reflection between two blocks) do not exist for n = 4, 5, 6 and k = 4 in the classes tried.
- **The poset route of Hefty et al. does not give R(Q_5) ≤ 4.** Their Theorem 28 bounds R(Q_n) by the dimension of the poset of height two in which each even vertex lies below its odd neighbours. A SAT computation
  (no certificate) says that this dimension is greater than 4 for n = 5 and n = 6, and at most 5 for n = 5.
- **The product construction alone** gives R(Q_n) ≤ n, never less.
- A search without look-ahead for the lower bound needs about 110000 nodes. Looking one step ahead when choosing a split brings it to 2149 nodes (9267 splits, counting those with an immediate contradiction on one side).
