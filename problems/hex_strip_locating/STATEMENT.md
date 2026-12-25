# Locating-dominating density of hexagonal strips

- **Field:** math (graph theory)
- **Source:** Conjecture 9 (p. 16) of A. C. Gomes and Y. Wakabayashi, "Optimal and quasi-optimal
  locating-dominating densities in the infinite hexagonal grid with a finite number of rows",
  arXiv:2608.01574v1 (3 August 2026)
- **Added:** 2026-12-24

## Statement

For k >= 1 the hexagonal strip H_k is the graph with vertices (i, x), 0 <= i < k, x an integer, edges
(i, x)-(i, x+1) for all i and x, and edges (i, x)-(i+1, x) for 0 <= i < k - 1 and i + x odd ("k rows of the brick wall").
Replacing odd by even gives an isomorphic graph. (The source writes the vertex set as [k] x Z and the edges as u - v in {(+-1, 0), (0, (-1)^(i+j-1))} for u = (i, j); read literally, with the bounded coordinate first, that is another graph. We take the edges (+-1, 0) to run along the k rows, as the source's own statements require: its H_1 is the infinite path, with density 2/5.)

A set S of vertices is locating-dominating if for every vertex v outside S the set N(v) cap S is nonempty (N(v) is the open
neighbourhood), and N(u) cap S and N(v) cap S are different for any two distinct vertices u, v outside S.

The density of S is d(S) = inf over vertices w of limsup, as r goes to infinity, of |N_r(w) cap S| / |N_r(w)|, where N_r(w) is the
set of vertices at distance 1, ..., r from w (the source's definition, p. 2). d*(H_k) is the infimum of d(S)
over all locating-dominating sets S of H_k, periodic or not.

**Conjecture 9 of the source.** For every k >= 1,

- d*(H_k) = 1/3 if k = 0 (mod 3);
- d*(H_k) = 1/3 + 1/(3k(k+4)) if k = 1 (mod 3);
- d*(H_k) = 1/3 + 1/(3k(k+2)) if k = 2 (mod 3).

This record is about the cases k = 1 and 2 (mod 3). There is no Lean statement.

## Literature check

- **Searches** (all 2026-12-24, by the account that wrote this record, unless marked):
  - alphaXiv full-text search, four queries: "minimum density of locating-dominating sets in hexagonal strips ... including any proof or disproof of the
    Gomes-Wakabayashi conjecture" (from 2025-01-01, newest first); "exact minimum density of locating-dominating codes in infinite hexagonal (brick wall) strips of height k, transfer matrix or
    discharging, periodic domain wall patterns"; "Proof or partial proof of the conjectured formula 1/3+1/(3k(k+4)) and 1/3+1/(3k(k+2)) ... Saito defect identity" (from 2026-08-01). Found the source, its companion arXiv:2608.02882
    (NP-hardness on periodic graphs), and papers on other grids (2612.23312, 2610.03227, 2610.32192); nothing on Conjecture 9.
  - Web search: "Gomes Wakabayashi conjecture minimum density locating-dominating sets hexagonal strip k rows 1/3 + 1/(3k(k+2)) proof"; "github locating-dominating set density infinite
    hexagonal grid strips "locating-dominating" minimum mean cycle code 26/77 27/80"; "zenodo locating-dominating hexagonal strip density 2026 preprint "hexagonal" "locating-dominating""; ""2608.01574"
    locating-dominating conjecture 9 lower bound proof hexagonal strip Saito"; "site:zenodo.org locating-dominating hexagonal grid strips density conjecture Gomes Wakabayashi"; "leapsinbounds.org locating-dominating density grid strip record". Found only the source and the authors'
    earlier papers; no hit on zenodo.org or leapsinbounds.org.
  - GitHub repository search "locating-dominating", "locating dominating hexagonal strip", "Wakabayashi conjecture", "locating-dominating hexagonal": found
    **retortpasta/hexagonal-strip-locating-dominating-conj-9** (below), which web search had not shown. GitHub code search "2608.01574", "locating-dominating hexagonal", "locating-dominating hexagonal strip", "locating-dominating brick wall", "Conjecture 9
    locating-dominating", ""locating-dominating" 26/77", "Gomes Wakabayashi": only arXiv feed copies.
  - Later on 2026-12-24, by another agent of the account: GitHub repository search "hexagonal strip": found **TimurAutomation/hexagonal-strip-locating-domination** (below), which leads to Tsujimura's two Zenodo records. The searches above had missed all three.
    One more web search, for the title of Tsujimura's December preprint, does not show it.
  - Two scouts of the same account searched before (2026-12-24; alphaXiv, web search, Procedia abstract) and did not find the GitHub repository.
  - Not searched, because the hosts cannot be reached from the working machine: Zenodo's own search, DataCite, OEIS, Google Scholar, House of Graphs, zerothesis.com, Leaps in Bounds
    itself, MathSciNet, zbMATH. Not walked: the arXiv listings of the last twelve months in full. Citations of the source were not looked up.
- **Sources:**
  - Y. Tsujimura, "Equality in the one-third bound for locating domination: Exact densities on hexagonal strips and counting on subcubic planar graphs", preprint v1.0, 7 December 2026,
    doi:10.5281/zenodo.24927841, unrefereed. **Not opened** (zenodo.org is blocked from the working machine); known here through the next item, which calls the density formulas a theorem published there, names its Lemma 2.3 (a window inequality for k + 4 or k + 2
    columns), its Appendix A (contraction of the strip width by six) and its Appendix B (sets that attain the values).
  - T. Bakhodirkhodzhaev, "A Joint-State Potential Proof for Locating Domination on Hexagonal Strips", 13 December 2026, doi:10.5281/zenodo.25166098 (v1.0.1; v1.0.0 is doi:10.5281/zenodo.25118745), unrefereed,
    https://github.com/TimurAutomation/hexagonal-strip-locating-domination, commit 7c45db3. README and the statement, the section on infinite sets and the discussion of the article read (2026-12-24); the proof was not checked and its programs were not run. Theorem 1: the exact density for k = 3n + 1 and
    k = 3n + 2 with n >= 4, so k >= 13, over all sets, periodic or not. It calls itself an alternative proof, credits the formulas and the attaining sets to Tsujimura, and says that "the small widths and the zero residue class are not new claims".
  - Y. Tsujimura, "Locating-dominating sets in hexagonal strips: minimum density 1/3 exactly at widths divisible by 3", v1.1.0, 11 November 2026, doi:10.5281/zenodo.24136393, unrefereed. **Not opened** (same reason); cited by the previous item for earlier attaining sets.
  - A. C. Gomes, Y. Wakabayashi, arXiv:2608.01574v1, 3 August 2026. Read in full text (2026-12-24).
  - Y. Saito, "Exact Global Defect Identity and Universal Closed-Form Upper Bound Matching Conjecture 9 for Hexagonal Strip Locating-Dominating Sets",
    https://github.com/retortpasta/hexagonal-strip-locating-dominating-conj-9, commit c50749a, 9 December 2026; unrefereed, "produced with AI assistance". README, STATEMENTS, SOURCES and PROOF.md read (2026-12-24); its verifier was not run.
  - A. C. Gomes, Y. Wakabayashi, "Minimum-density locating-dominating sets on infinite hexagonal grids with bounded height", Procedia Computer Science 273 (2025) 421-428 (LAGOS 2025). Seen
    only through an automatic summary of the USP repository copy (2026-12-24).
  - R. M. Sampaio, G. A. G. Sobral, Y. Wakabayashi, RAIRO Oper. Res. 58 (2024) 1633-1651 (identifying codes in H_k, k <= 5). Seen only through an automatic summary (2026-12-24).
  - V. Salo, I. Torma, arXiv:2303.00557v4 (minimum mean cycles for codes on grids). Pages 1-9 and 14-19 read (2026-12-24); no strips of the hexagonal grid.
  - N. Bertrand, I. Charon, O. Hudry, A. Lobstein, Eur. J. Combin. 25 (2004) 969-987, for d*(H_1) = 2/5, and I. Honkala, T. Laihonen, Eur. J. Combin. 27 (2006) 218-227, for density 1/3 of the whole
    hexagonal grid: cited by the source, not opened.
- **What is known:**
  - d*(H_k) >= 1/3 for all k, with equality for k = 0 (mod 3) (source, Corollary 7).
  - d*(H_1) = 2/5, d*(H_2) = 3/8, d*(H_4) = 11/32, d*(H_5) = 12/35 (source, Theorem 8; k = 2, 4, 5 by computer, k = 1 cited).
  - d*(H_7) <= 26/77 and d*(H_8) <= 27/80 (source, Theorem 8), and a set of density 47/140 for k = 10 (source, p. 16). "For k < 10, an optimality proof is missing only when k = 7 and k = 8" (source, p. 16).
  - **The exact value for every k not divisible by 3** (Tsujimura, 7 December 2026, as credited by Bakhodirkhodzhaev), and again for k >= 13 (Bakhodirkhodzhaev, 13 December 2026, for periodic and nonperiodic sets). That Tsujimura's theorem also covers
    k = 7, 8, 10 and 11 is taken from this second-hand account and from the title; it was not seen in the text.
  - d*(H_k) <= the conjectured value for every k >= 1, by explicit periodic sets, and the defect identity for periodic sets (Saito, Theorems 1 and 2). Saito leaves the matching lower bound open.
    His text says that the source proves optimality for k <= 10; the source does not say this for k = 7, 8 and 10.
- **Verdict:** settled elsewhere, before this record; **this record is a reproduction, not new**. Conjecture 9 was proved by Tsujimura (7 December 2026), with a second proof by Bakhodirkhodzhaev for k >= 13 (13 December 2026); explicit sets for the upper
  bound are also in Tsujimura's earlier preprint and in Saito's repository. All of these are unrefereed. What is here is an independent proof with its own finite certificate, and a separate search for single k up to 23. It was written before
  those two proofs were known to its authors. It was reviewed for correctness by account D on another model on 2026-12-25 (RESULT.md, Review) and by no person.

## Target screen

- **Why this target:** a named conjecture with an exact formula, four months old, whose smallest open cases (k = 7 and 8) the source could not settle with a digraph of 4^(2k) states.
- **Best known and the gap:** as seen when the work began: upper bound for all k (Saito); lower bound equal to it for k <= 5 and 1/3 otherwise. This was wrong: there was no gap any more (literature check).
- **What would count:** a full proof of the lower bound for all k; short of that, exact values for single k, each with a search that a second program repeats.
- **First attack:** count defects (deviations from density 1/3), which are nonnegative, so that a search for a cheap stretch can be cut off early; look at the best sets for small k and read off a pattern.

## Plan

`search.py` writes the explicit sets. `verify.py` checks them by the definition and proves the lower bound for each recorded k by a complete search over states that start
with a long defect-free window (PROOF.md, section 3). Two compiled programs with different states repeat the search for larger k.
`verify_all_k.py` checks the certificate behind the lower bound for all k (PROOF.md, section 5).
