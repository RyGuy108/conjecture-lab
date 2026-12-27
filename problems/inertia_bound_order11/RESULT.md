# Result: Least order of a graph whose inertia bound is attained by no real symmetric weight matrix

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

"Attains" means alpha(G) = n0(W) + min(n+(W), n-(W)) for some weight matrix W of G (STATEMENT.md).

1. **Real symmetric matrices.** 11 is the least order of a graph that does not attain the inertia bound with
   any real symmetric weight matrix. Checked in CI, together with the written proof in PROOF.md.
2. **Real symmetric matrices, order 11.** Exactly three graphs of order 11 do not attain it: the complement of
   the Groetzsch graph (35 edges, alpha = 2), the graph B = `JA]E`IqrAm?` (23 edges, alpha = 3) and
   C = `JA]E`iqrAm?`, which is B plus the edge 37 (24 edges, alpha = 3). That these three do not is checked in CI;
   that there is no fourth rests on a list of 573 graphs made outside CI.
3. **Hermitian matrices.** Every graph of order at most 11 attains the bound with a complex Hermitian weight
   matrix, the three graphs included. For order 11 this rests on the same list.
4. **Real symmetric matrices, larger orders.** For every n >= 11 there is a connected graph of order n that
   does not attain the bound (PROOF.md, Corollary 4.3; written proof only).

The word "real" cannot be dropped: by 3, statements 1 and 2 and the case n = 11 of 4 are false over Hermitian matrices.
For n >= 12 nothing is claimed over them. Many papers since 2018 define the bound with Hermitian matrices.

Statement 1 has a part that is in the literature: Elzinga (thesis, 2007, p. 88) and Elzinga and Gregory (2010) state that all graphs of order at
most 10 attain the bound over the reals, from their own computer search and without certificates. What this
record adds to that part is the certificates. The method for showing that a graph does not attain the bound is
Sinkovic's (arXiv:1609.02826). F. Ihringer's blog remark (27 July 2019) that the smallest such graph "has 16
vertices" is, read literally, contradicted by 1; it was probably meant as the smallest example then known.

## Before any claim of novelty

Nothing here is claimed as unknown before; all claims have novelty level `none`. Missing:

- **J. Sinkovic has to be asked.** His talk at the CMS Winter Meeting of December 2017 announced results of an
  undergraduate project with Zach Dockstader on finding graphs whose inertia bound is not tight. The abstract gives
  no graph and no order, and no paper was found. They may have had the examples of order 11. Only Ryan can send this
  question; nothing has been sent.
- Godsil's lecture notes (2004) and the published version of Sinkovic's paper were not read.
- OEIS search, DataCite and the trackers of machine-found results were not searched; the arXiv listing of the last twelve months was searched by keyword only
  (novelty.toml). Google Scholar, MathSciNet, zbMATH, Zenodo and House of Graphs were searched in part by Ryan's browser agent on 2026-12-25: nothing on order 11.

Settled on 2026-12-26 (STATEMENT.md, Sources): Elzinga's thesis, p. 88, has the statement for order at most 10 already in 2007. **B. L. Small's thesis (2015), Table 4.1, confirms the
number 573:** its 867 alpha-critical graphs of order 11, connected or not, are what the connected ones listed here give. So the count is not new either.

## How it was checked

Python 3.13.18, gcc 13.3.0, nauty 2.8.8, on a shared 4-core machine (Xeon, 2.1 GHz); CPU times.

- **In CI, from the definitions, integers only:** `python3 problems/inertia_bound_order11/verify.py`, about 16 s.
  Its docstring lists the five parts. For orders 1 to 10 it generates all connected alpha-critical graphs itself:
  1, 1, 1, 1, 2, 2, 5, 10, 31, 113. For order 11 it checks each listed graph and matrix and that there are 573 of them, but not that 573 is
  the right number. Controls: `controls/verify/`. The good one proves the Groetzsch case by eight other minors and other labels.
- **Completeness for order 11, outside CI, three programs with three methods:**
  - `sh problems/inertia_bound_order11/run_order11.sh DIR` runs both C programs and compares the lists.
    critical_cover.c reads every connected graph of order 11 from `nauty-geng -cq 11 r/40`, r = 0..39:
    1,006,700,565 graphs, the known number, of which 573 are alpha-critical (8.6 min).
    critical_extend.c reads all 12,005,168 graphs of order 10 and adds a vertex: the same 573 after dropping
    disconnected ones and repeats (7 s). By alpha = 1, 2, 3, 4, 5 they are 1, 56, 432, 83, 1.
  - `python3 problems/inertia_bound_order11/verify.py --order-11` generates them in plain Python by a third
    method (PROOF.md, section 7), with no nauty, and finds exactly the listed 573 (6.7 min).
  - An earlier filter by another helper of this account (one alpha computation per edge deleted) gave the same 573.
  - A second agent (Review below) ran two more programs of its own, one over all 1,006,700,565 connected graphs of order
    11 and one by extension of all graphs of order 10 with all 1023 neighbourhoods: again the same 573.
  - Published counts: C. E. Larson's blog post of 21 September 2014 lists the connected alpha-critical graphs of order 6 to
    9 other than complete graphs and odd cycles: 1, 3, 9, 29. With these added back our 2, 5, 10, 31 agree. For orders
    10 and 11 the tables of Small's thesis were not seen, so 113 and 573 have not been compared. With alpha = 2,
    connected or not, they are the complements of the maximal triangle-free graphs, and the generator gives
    1, 2, 3, 4, 6, 10, 16, 31, 61 of them for n = 3..11, as OEIS A216783 has.
- **Matrices:** `uv run python problems/inertia_bound_order11/search.py` rebuilds result.json (80 s, seed 20261224).
  It uses floating point only to propose integer matrices. The largest entry for a critical graph is 20.
- **Tests:** `uv run pytest problems/inertia_bound_order11`: 24 changed records rejected with the expected
  message; the generator against the definition on all graphs of order at most 7 (networkx atlas); the isomorphism
  code on the same atlas; eigenvalue counts and minors against sympy; the graphs of Corollary 4.3 for n = 12, 13;
  none of the three graphs is an induced subgraph of Paley 17 (so, given 2, all induced subgraphs of Paley 17 on
  11 or fewer vertices attain the bound over the reals; this concerns Sinkovic's Question 25).

**Weakest points.** (a) What was known to Sinkovic and Dockstader. (b) PROOF.md has been read by its author, by a
second agent of the same model family and by a reviewer on another model (Review below); the steps no program checks are listed in its section 8. (c) The completeness of the list for order 11 is not
checked in CI.

## Review

### Review by account D, 2026-12-25 (PROOF.md and the lists)

Model: `claude-fable-5-2`, for all of it. The first pass (the reading, three programs and their runs) was made by a helper session of
account D on that model; account D then read sections 1 to 4 of PROOF.md and the helper's report against the text, ran the
helper's programs again and wrote the last paragraph. "I" below is the helper unless it says otherwise. Author: account A or B
(Claude Opus), so this is a review by a different model for correctness. It is not a novelty review: no source was opened, the
literature record was not reviewed, and nothing here says what was known before.

Commit read: 268695881aff357888d49f2e36af4ea067091501 (problem folder as on main 1533814 except novelty.toml). No receipt: the
status stays `partial`.

| Claim | Verdict |
|---|---|
| `least_order` = 11 | holds: lists for orders 1 to 10 made again by testing every graph; all matrices checked; the proof for the Groetzsch complement holds step by step |
| `exceptions_of_order_11` = 3 | holds: the 573 connected alpha-critical graphs of order 11 found again by a program of the reviewer; 571 matrices checked; the proofs for B and C hold |
| `hermitian_order_at_most_11` | holds: the three Gaussian-integer matrices have inertia (2, 0, 9), (3, 0, 8), (3, 0, 8) |
| `connected_exceptions_every_order` | no error found in the proof; by program only for n = 11 to 16 |

**Reading.** PROOF.md was read line by line and no error was found in its mathematics. One definition was printed wrongly (below).

**Recomputed from the definitions, and only read** (METHOD.md section 7; programs `docs/review-d/inertia_bound_order11_fable_enum.c`,
`_fable_check.py`, `_fable_nearmiss.py`: integers and exact rationals, nothing loaded from this folder). Recomputed: Facts A, B and
C on 4,000 random integer weight matrices of order at most 8; Lemmas 2.1 to 2.3 and Theorem 6.1 end to end, by building a matrix
with nn(W) = alpha for every graph of order at most 7 and for 1,500 random graphs of order 8; Lemma 2.4 on 1,855 critical edges
of recorded matrices; the determinant formula of Lemma 3.1 on 2,700 configurations, and its statement on 23,404 matrices found by
the script and on the 767 recorded real matrices (1,494 and 19,574 cycles in position, none with the wrong sign); the graphs,
alpha and critical edges of sections 4 and 5; every condition of the table of Theorem 5.1 for B and for C, each minor expanded
with sympy; Corollary 4.2; Theorem 4.1 and Corollary 4.3 for orders 11 to 16; Lemma 7.1 on all graphs of order at most 7; the
three conditions of critical_extend.c on all 11,290 pairs with at most 6 vertices; the three Hermitian matrices by Hermitian
congruence over Q(i). Only read: the remark after Lemma 3.1, Theorem 4.1 for a general H*, Corollary 4.3 for n >= 17, and the
remark that det = 2 Re(P) for Hermitian W.

**The lists again, without nauty and without Lemma 7.1.** The C program generates all 12,005,168 graphs of order at most 10 with
its own canonical form (its counts of all graphs and of connected graphs of each order are the known ones), tests every one, and
for order 11 adds a vertex with each of the 1,023 non-empty neighbourhoods to every graph of order 10. It finds 1, 1, 1, 1, 2, 2,
5, 10, 31, 113 and 573 connected alpha-critical graphs of order 1 to 11, the same graphs as the record up to isomorphism, with
1, 56, 432, 83, 1 of order 11 by alpha. All 738 real matrices of the critical graphs and the 29 of `one_edge_more` have
nn(W) = alpha, by rational congruence and by Descartes' rule. Above the Groetzsch complement, B and C there are 20, 32 and 31
graphs with one edge more and the same alpha; each has a recorded matrix except the one that is C.

**Repository checks.** verify.py: exit 0 on the record and on the good control, exit 1 on all 13 bad controls; pytest 33 passed
and 1 skipped (it needs nauty); `verify.py --order-11` exit 0 after 10.6 minutes; critical_extend.c, fed the reviewer's graphs of
order 10, gives the same 573, and critical_cover.c the same lists for orders 2 to 10. Twenty-one changed records of the
reviewer's own were all rejected.

**Defects.**

1. The definition of class(a, m) in section 7, copied in the docstring of `critical_graphs` in verify.py, read "a + 1 - m <=
   alpha(P) <= a, and alpha(P) = a if m = 0". For m = 0 that asks a + 1 <= alpha(P) <= a, so as printed class(a, 0) was empty
   and Lemma 7.1 (i) false. The code always used what was meant. **Corrected on 2026-12-25** in both places: alpha(P) = a if
   m = 0, and a + 1 - m <= alpha(P) <= a if m >= 1. No result changes.
2. verify.py accepts a repeated entry under `one_edge_more` or `hermitian`, and a record with a repeated JSON key whose last
   value is right. Neither lets a false statement pass. Left for the authors.

**Checked again by account D, and the lemma check.** I (account D) read sections 1 to 4 against the definitions: Facts A to C,
the two signs compared in Lemma 3.1 (det W[S] = (-1)^t w_1^2 ... w_t^2 * 2P against n-(W[S]) = k + t + 1), and in Theorem 4.1
that each w(z u_j) occurs for i = j - 1 and i = j + 1 and that the pairs u_(i-1) u_(i+1) are the five edges of P. Run again on
2026-12-25: the enumeration (135 s; 573, by alpha 1, 56, 432, 83, 1), the 67 checks of `_fable_check.py` (all pass), verify.py
(15 s, exit 0), the 13 bad controls (all rejected) and the good one. The folder had `lemma_check = "pending"`; the helper wrote
`check_lemmas.py` (77 statements, 46,763 cases, 0 failures, 1.3 s; `--self-test` plants 10 wrong statements, all caught), I read
it, corrected one test in it (a missing bracket made "two copies of z have v_0 as a common neighbour" fail for n = 12 to 14;
the statement is true), and `test_problem.py` now runs it. PROOF.md changed since the commit read in three places only: its
status line, the definition of defect 1, and the list in section 8 of what a program tests. `reviewed_commit` names the commit
that holds these changes, 7748e59fa90fc4d92293e803a933f1ed576ffe24. The words "unreviewed" in the `claim` of status.toml and in claims.toml were replaced.

**Not checked.** critical_cover.c on all connected graphs of order 11 and run_order11.sh (no nauty on the review machine);
search.py; novelty.toml and the literature record; `make check` for the whole repository. Theorem 4.1 in general and Corollary
4.3 for n >= 17 rest on the written proof.

### Earlier reading by the author's side

A second agent of the same model family as the author went through the record on 2026-12-24 and re-derived the lemmas
with its own programs. This is not a review by another model. It found no error in the mathematics. It made the lists for orders 3
to 11 again (above); checked all 738 real matrices and the 29 "one edge more" by exact rational congruence; closed upward from the two
critical exceptions (22 graphs with one edge more and 276 with two edges more and equal alpha; only C without a matrix); checked the Hermitian matrices by
complex elimination; and tested Lemma 3.1 on 19,574 cycles in the attaining matrices. It asked for the changes of the same day: the fixed number 573 in
verify.py (before, a record without some graphs of order 11 was accepted), the case t = 0 in Lemma 3.1, and the sources on counts.

### Second reading by account D, 2026-12-27 (PROOF.md after a deleted remark)

Model: `claude-fable-5-2`, no helper. Since the commit reviewed before, 7748e59fa90fc4d92293e803a933f1ed576ffe24, PROOF.md has changed in one place only: a remark on who had read the proof was deleted (`git diff 7748e59fa90f 80a991488363 -- problems/inertia_bound_order11/PROOF.md`). No statement, formula or step of the proof changed, and no status or value. Commit reviewed: 80a991488363bd3228aba5a35cf9f2f3c6a73ee3. `reviewed_commit`: the same.

## Dead ends

- The proofs of sections 4 and 5 do not extend to Hermitian matrices: the graphs do attain the bound there.
- Known lower bounds for the number of nonnegative eigenvalues that hold for Hermitian matrices (complement
  expanders, orthogonal and projective rank, quantum independence number) cannot show these graphs to be exceptions,
  for the same reason.
- Being an exception is not inherited from alpha-critical subgraphs: `JiGXOmBbHf_` (24 edges, alpha = 3) attains the
  bound, although each of its alpha-critical spanning subgraphs with alpha = 3 is an exception (computed by hand calls
  to the functions of verify.py; no claim rests on it). So the graphs above B had to be treated one by one.
- 40 random starts found no real weight matrix for the Groetzsch complement or for B; the same number was enough for
  558 of the other 571 alpha-critical graphs of order 11, and more starts for the remaining 13.
