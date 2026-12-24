# Session: strip-density (2026-12-24)

Problem: [Locating-dominating density of hexagonal strips](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Written up at the end of the session; the question and the first experiment were given by the brief for this problem.

- **Question:** which part of Conjecture 9 of arXiv:2608.01574 can be established: the upper bound for all k = 1, 2 (mod 3), and the lower bound for single k from 7 on?
- **Hypotheses:** S is any locating-dominating set of H_k, periodic or not; density as in the source (inf over centres of a limsup over balls).
- **Why it matters:** k = 7 and 8 are the smallest cases the source leaves open.
- **First experiment:** read a formula for all k off the optimal sets found by a SAT solver for k <= 29, and test it by the definition; then a complete search over edge labels for the lower bound at k = 1, 2, 4, 5, where the value is known.
- **Falsified if:** the formula fails the definition or the density for some k, or the search does not end at the known value for k <= 5, or two programs disagree.
- **Stop when:** two programs agree up to the largest k that takes minutes, and the reduction and the construction are proved in writing.
- **Changed since earlier attempts:** first attempt in this repository.

## Outcome

- One formula gives sets of the conjectured density; tested for k <= 200 (`search.py --upto 200`), proved for all k (PROOF.md, Theorem B).
- The first version of the search failed at k = 4: it did not count vertices outside S with three neighbours in S as defects. With them it ends at the known values for k = 1, 2, 4, 5.
- Starting from floor(s/2) defect-free columns makes the search small: k = 7, 8, 10, 11, 13, 14 in Python in about 3 s together; k <= 23 with two compiled programs.
- A GitHub search then showed that Y. Saito had published the upper bound for all k and the defect identity on 9 December 2026. The record credits this and claims nothing new.
- Another agent of this account, working on the lower bound alone, found an averaging over trapezoids and a certificate of three automata that give the lower bound for all k. Its proof was read, written up again
  (PROOF.md, section 5), and the certificate checked with a program written here (verify_all_k.py). It passes, and the trapezoid lemma was confirmed without the certificate for k <= 8.

- After that, a GitHub search found T. Bakhodirkhodzhaev's repository and, through it, Y. Tsujimura's preprint of 7 December 2026: the whole conjecture had been proved before. The record is a reproduction.

## Next question

Does the proof in PROOF.md, section 5, hold up in a review by another model? And is there a hand proof of Lemma 12?
