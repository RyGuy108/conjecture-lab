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

The word "real" cannot be dropped from 1, 2 and 4: by 3 it is false over Hermitian matrices for 1 and 2, and for 4
nothing is claimed over them. Many papers since 2018 define the bound with Hermitian matrices.

Statement 1 has a part that is in the literature: Elzinga and Gregory (2010) state that all graphs of order at
most 10 attain the bound over the reals, from their own computer search and without certificates. What this
record adds to that part is the certificates. The method for showing that a graph does not attain the bound is
Sinkovic's (arXiv:1609.02826). F. Ihringer's blog remark (27 July 2019) that the smallest such graph "has 16
vertices" does not agree with 1.

## Before any claim of novelty

Nothing here is claimed as unknown before; all claims have novelty level `none`. Missing:

- **J. Sinkovic has to be asked.** His talk at the CMS Winter Meeting of December 2017 announced results of an
  undergraduate project with Zach Dockstader on finding graphs whose inertia bound is not tight. The abstract gives
  no graph and no order, and no paper was found. They may have had the examples of order 11. Only Ryan can send this
  question; nothing has been sent.
- Elzinga's thesis (Queen's University, 2007), Godsil's lecture notes (2004) and the published version of Sinkovic's
  paper were not read.
- OEIS search, Zenodo, DataCite and Google Scholar could not be searched from here; the arXiv listing of the last
  twelve months was searched by keyword only (novelty.toml).

## How it was checked

Python 3.13.18, gcc 13.3.0, nauty 2.8.8, on a shared 4-core machine (Xeon, 2.1 GHz); CPU times.

- **In CI, from the definitions, integers only:** `python3 problems/inertia_bound_order11/verify.py`, about 16 s.
  Its docstring lists the five parts. For orders 1 to 10 it generates all connected alpha-critical graphs itself:
  1, 1, 1, 1, 2, 2, 5, 10, 31, 113. For order 11 it checks each listed graph and matrix but not that the list is
  complete. Controls: `controls/verify/`. The good one proves the Groetzsch case by eight other minors and other labels.
- **Completeness for order 11, outside CI, three programs with three methods:**
  - `sh problems/inertia_bound_order11/run_order11.sh DIR` runs both C programs and compares the lists.
    critical_cover.c reads every connected graph of order 11 from `nauty-geng -cq 11 r/40`, r = 0..39:
    1,006,700,565 graphs, the known number, of which 573 are alpha-critical (8.6 min).
    critical_extend.c reads all 12,005,168 graphs of order 10 and adds a vertex: the same 573 after dropping
    disconnected ones and repeats (7 s). By alpha = 1, 2, 3, 4, 5 they are 1, 56, 432, 83, 1.
  - `python3 problems/inertia_bound_order11/verify.py --order-11` generates them in plain Python by a third
    method (PROOF.md, section 7), with no nauty, and finds exactly the listed 573 (6.7 min).
  - An earlier filter by another helper of this account (one alpha computation per edge deleted) gave the same 573.
  - No published count of alpha-critical graphs was found to compare with. One part can be compared: with alpha = 2,
    connected or not, they are the complements of the maximal triangle-free graphs, and the generator gives
    1, 2, 3, 4, 6, 10, 16, 31, 61 of them for n = 3..11, as OEIS A216783 has.
- **Matrices:** `uv run python problems/inertia_bound_order11/search.py` rebuilds result.json (80 s, seed 20261224).
  It uses floating point only to propose integer matrices. The largest entry for a critical graph is 20.
- **Tests:** `uv run pytest problems/inertia_bound_order11`: 22 changed records rejected with the expected
  message; the generator against the definition on all graphs of order at most 7 (networkx atlas); the isomorphism
  code on the same atlas; eigenvalue counts and minors against sympy; the graphs of Corollary 4.3 for n = 12, 13;
  none of the three graphs is an induced subgraph of Paley 17 (so, given 2, all induced subgraphs of Paley 17 on
  11 or fewer vertices attain the bound over the reals; this concerns Sinkovic's Question 25).

**Weakest points.** (a) What was known to Sinkovic and Dockstader. (b) PROOF.md has not been read by anyone but its
author; the steps no program checks are listed in its section 8. (c) The completeness of the list for order 11 is not
checked in CI.

## Review

None yet.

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
