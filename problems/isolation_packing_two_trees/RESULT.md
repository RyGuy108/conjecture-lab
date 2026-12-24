# Result: Isolation and packing in 2-trees

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Three theorems, each with a computer-assisted proof written out in PROOF.md. **No other model and no person has reviewed it**; a second agent of the same model family checked it (Review, below).
iota is the isolation number, gamma the domination number and rho the packing number (STATEMENT.md).

- **A.** iota(G) <= rho(G) for every chordal graph G without K4, so for every 2-tree and every maximal outerplanar graph (MOP). This answers, for all
  2-trees, the question asked for MOPs in arXiv:2606.18172v1, p. 18. Equality holds for MOPs with every value of rho. K4 cannot be replaced by K5: a
  3-tree on 11 vertices has iota = 2, rho = 1.
- **B.** gamma(G) <= 2 rho(G) - 1 for every MOP G other than the 6-vertex sun, with equality for every value of rho. So the sun is the only MOP with gamma = 2 rho, which the
  same source calls a conjecture of Gómez and Gutiérrez (their arXiv version does not state it; their journal version was not read).
- **C.** iota(G) <= 2 rho(G) - 1 for every connected outerplanar graph G other than C5, with equality for every value of rho.

Smaller observations: gamma = 2 rho does occur among connected outerplanar graphs with rho >= 2 (an example on 10 vertices is recorded), so B does not extend to
them. No connected outerplanar graph with at most 9 vertices has gamma = 2 rho >= 4 (two programs), so 10 is the least order; `census.py` finds 10 such graphs on 10 vertices. The graphs G'_k of arXiv:2402.05088v2, p. 10 (k four-cycles in a row, joined by
single edges), are stated there to have gamma = 2 rho = 2k, but gamma(G'_2) = 3: x2, y1, y4 dominate, and two vertices do not. The journal version was not read, and the upper bound proved there is not affected. The inequality gamma <= iota + rho, which would sharpen B in view of A and which holds for all MOPs with at most 15 vertices (census.py), is false: a MOP on 345 vertices has gamma = 101, iota = 35, rho = 65. The families that show equality in B also show that no
bound gamma <= c rho + d with c < 2 holds for MOPs. gamma is not bounded in terms of iota alone: a fan with one more vertex on each path edge has
iota = 1 and arbitrarily large gamma.

No claim of novelty is made. For `candidate` the following is missing: Google Scholar, House of Graphs and Zenodo's own search (not reachable from here), and the journal version of
Gómez and Gutiérrez.

## How it was checked

**In CI:** `uv run python problems/isolation_packing_two_trees/verify.py` (about 3 s of processor time, standard library, integers only). It checks

1. the gluing formulas of PROOF.md against tables computed from the definitions by running over all vertex subsets, for 1,731 gluings (all that lead to at most 5
   vertices, and 60 or fewer larger ones);
2. conditions (A), (B) and (C) of PROOF.md for the three lists of `result.json` (9, 19 and 99 profiles);
3. the sun, C5, the 3-tree, the 10-vertex outerplanar graph and the members k = 1, ..., 4 of the three families by exhaustive search, and the 345-vertex MOP by the formulas.

Controls: one good record with other lists for A, B and C, and 24 bad ones (one entry changed by one, a missing profile, an empty or cut list, a list under
the wrong label, wrong types, changed graphs, better statements).

**Not checked by any program:** the written lemmas of PROOF.md as general statements (the structure of K4-free chordal graphs, the exactness of the formulas for all sizes, and that covering is
inherited), and the lower and upper bounds for the families beyond k = 4.

**Off CI, by separate programs (2026-12-24, one core each, Python 3.13 and g++):**

- `certificate.cpp` finds such lists, with its own implementation of the formulas, and re-checks them before printing (`search.py`). The lists for A and B in `result.json` come from it (15 and 30 s). The
  list for C comes from an earlier version of the same program; the 25-minute run set in `search.py` gave 104 profiles, which `verify.py` accepts too (they are in the good control).
- An earlier check program for A on 2-trees, written by another session before this one and not in this repository, accepts its own list of 10
  profiles (1.4 s). The formulas of this record were derived before that program was opened; the two agree.
- `second_checker.py` (10 s; in the tests): a program of another agent, written from sections 2 to 6 of PROOF.md. It accepts the three lists (324, 572 and 19,530 combinations) and finds every entry of the tables in section 8 right.
- `census.py` does not use the formulas. It builds every graph of a class up to isomorphism (nauty's labelg for canonical labels) and finds the parameters by exhaustive
  search:

  | Command | Graphs at the last order | Result | Time |
  | --- | --- | --- | --- |
  | `census.py chordal 12` | 285,535 connected K4-free chordal | iota <= rho always | 416 s |
  | `census.py mop 15` | 24,834 MOPs | iota <= rho always; gamma = 2 rho for the sun only | 182 s |
  | `census.py outerplanar 11` | 111,604 connected outerplanar | iota = 2 rho for C5 only | 164 s |
  | `census.py three 11` | 1,505 3-trees | iota > rho for none with at most 10 vertices and for 2 with 11 | 1 s |

  For at most 8 vertices the numbers of connected outerplanar and of connected K4-free chordal graphs agree with a filter of nauty's `geng` output (networkx tests).
- The 345-vertex MOP: gamma = 101, iota = 35, rho = 65 also by integer programming (HiGHS through scipy 1.18.1, floating point, solved to optimality).

## Review

No review by another model or by a person yet, so the status stays `partial`.

On 2026-12-24 a second agent of the same model family, which had not written any of this, re-derived the lemmas and wrote its own checker for the lists from the text of PROOF.md. This is not a review by another model. Its findings:

- No error in Theorems A, B, C, the three lists or the examples. Its checker is kept, tidied up, as `second_checker.py`.
- Two false sentences in PROOF.md, both corrected; no step rested on them. Section 6 gave P4 the value rho = 1 (it is 2), and the proof of Lemma 3 said that the state Z of the forgotten root may be left out, which is right for tables of graphs but not for profiles.
- Own tests (not kept here): the formulas on 3 x 1,500 random gluings; Lemma 6 done literally on every edge of all 677 connected K4-free chordal graphs with 2 to 8 vertices; the decomposition of section 6 on all labelled edge sets with 2 to 7 vertices; all rooted MOPs with at most 9
  vertices, where the uncovered ones are exactly the five named graphs; C on all 4,799 connected outerplanar graphs with 2 to 9 vertices, generated by nauty's geng; 250 random graphs of each class with 15 to 90 vertices; the families of section 7 for k <= 7. No violation.
- It reran `census.py` for `mop 13` and `three 11`; it did not rerun the longer runs.

The points most worth a reviewer's time: the statement of the states in PROOF.md, section 2 (what P and U promise when a root has a neighbour in S); Lemma 1 for a root in state A when the edge ab
is present; Lemma 6, case r = 1; and in section 6 the claim that the two parts of a part are parts, and that one of them is linked.

## Dead ends

- gamma <= c rho + d with c = 3/2, 5/3, 7/4, 9/5: the closure diverges for MOPs, as it must (family B).
- gamma <= iota + rho: true for all small MOPs, false in general (above).
- gamma <= 2 iota + rho, 2 gamma <= 3 iota + 2 rho, 3 gamma <= 4 iota + 3 rho, gamma <= iota + (3/2) rho: neither closed nor diverged for 2-trees within 40,000 profiles; not decided.
- iota <= c rho + d for connected outerplanar graphs with c = 3/2 or 5/3: excluded by family C.
- Connected graphs of treewidth 2 in general: iota = 2 rho also occurs for non-outerplanar ones (1, 2 and 2 graphs on 6, 7 and 8 vertices, two quick programs by two agents, not kept), so C needs
  more exceptions there. Not pursued.
- A proof of A without case tables was not found. A set that is both isolating and a packing would do, but the source shows a MOP without one (p. 6).
