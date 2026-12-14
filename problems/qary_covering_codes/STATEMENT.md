# q-ary covering codes K_q(n,R) for 6 <= q <= 21

- **Field:** math (coding theory)
- **Source:** M. Marosi, "New upper and lower bounds on covering codes K_q(n,R) for alphabets
  of size 5 <= q <= 21", arXiv:2608.19872 (Sep 2026); G. Kéri, "Tables for bounds on
  covering codes" (old.sztaki.hu, last updated Nov 2011, cited by Marosi; not opened here).
- **Added:** 2026-12-13

## Statement

For an alphabet Z_q, length n and radius R, K_q(n,R) is the fewest words C ⊂ Z_q^n such that
every word of Z_q^n is within Hamming distance R of some word of C. **Target (one cell at a
time, 6 ≤ q ≤ 21):** an explicit code with fewer words than the best upper bound in Marosi's
merged table (GitHub Mapika/coldcase) on the day checked, or a certified lower bound above
its lower bound.

## Literature check

- **Searches (2026-12-13):**
  - WebSearch "binary covering codes K(n,R) new upper bounds 2025 2026 table Kéri": found
    arXiv:2608.19872 and binary linear covering code papers (arXiv:2511.02542,
    arXiv:2609.16078).
  - WebSearch "q-ary covering codes K_q(n,R) improvements Marosi coldcase github table update
    November December 2026": found arXiv:2606.09600 (Lean certificates for q-ary covering
    codes); no later table update.
  - WebSearch "covering code K_8(4,2) 22 OR K_8(4,2) result 2026": found arXiv:2606.16688.
- **Sources opened (read 2026-12-13, through a fetch tool's summary):**
  - Marosi, arXiv:2608.19872 (Sep 2026): improves 84 cases (83 cells) for 5 ≤ q ≤ 21; 26
    upper bounds by WalkSAT-style local search and large neighbourhood search with exact
    coverage counts, 58 lower bounds from an exact-rational rounding of the Gijswijt–Polak
    SDP. One 64-core machine; per-cell runs from seconds to a few core-days. Says
    K_8(10,6) ≤ 324 and K_10(10,6) ≤ 802 were still improving, and lists K_8(4,2) as 22
    or 23. Kéri's table had no published improvements for q ≥ 6 since 2011; the merged table
    is on GitHub (Mapika/coldcase).
  - A. Florath, "A Lean-Certified Proof of K_8(4,2) = 23", arXiv:2606.16688 (2026): settles
    K_8(4,2) = 23 with an explicit 23-word code and a lower bound using two LRAT-certified SAT
    refutations checked in Lean. Marosi's paper does not cite it, so K_8(4,2) is not a
    target.
- **What is known:** the merged table; K_8(4,2) = 23.
- **Refresh (2026-12-14, account B, fm/b-qary):**
  - WebSearch "Mapika coldcase covering codes github table K_q(n,R)": found
    arXiv:2608.19872 again and older covering-sequence and Lean papers; no newer table.
  - WebSearch "q-ary covering codes new upper bounds K_7(7,3) OR covering radius
    nonbinary codes table 2026": found arXiv:2504.01932 (Gijswijt–Polak, q <= 5 only,
    per the coldcase notes), arXiv:2605.19094 and older linear-code papers; nothing
    on the cells below.
  - WebSearch "arXiv 2026 covering codes K_q(n,R) improved upper bound local search
    table October November December": found arXiv:2605.19094, arXiv:2606.29236 and a
    preprints.org covering-designs paper (202610.2905); none gives K_q(n,R) table values.
  - Opened (2026-12-14): arXiv:2608.19872 (PDF, through a fetch tool's summary: Table 1
    of the 26 improved upper bounds, e.g. K_7(8,4) <= 316, K_8(6,4) <= 19); the GitHub
    repository Mapika/coldcase, cloned read-only at commit 56a8cce (2026-08-24, the
    latest), whose cov/bounds.json is Kéri's 2011 table parsed cell by cell and whose
    cov/results/ holds the verified improved codes; arXiv:2605.19094 (abstract: an
    asymptotic density bound, no table values); arXiv:2606.29236 (abstract: covering
    sequences, asymptotic, no table values); preprints.org 202610.2905 (covering designs
    and lottery coverings, not covering codes).
  - What the coldcase records say about the cells targeted here (read in
    results/cov_sweep_state.json, cov/NOTES.md, cov/engine/NOTES.md and the paper
    source): K_7(7,3) <= 343, K_7(8,5) <= 49, K_6(7,2) <= 1296 and K_7(7,2) <= 2401 are
    not among their attacked cells (the sweep state has no q = 6 or 7 entries; the notes
    mention K_7(7,3) only as the source of Kéri's K_7(8,4) <= 343). Their notes record
    failures at K_6(6,3) <= 40, K_7(7,4) at 49 from scratch, and K_8(7,3) at 512.
- **Verdict:** open cells. New only if better than the live merged table and any later
  paper.

## Target screen

- **Why this target:** a reference table that sat unmaintained for 15 years, one recent
  paper, and a trivial exact check for upper bounds.
- **Best known and the gap:** per cell in the merged table.
- **What would count:** any cell improved. Partial: reproduced table values, recorded
  negative searches by cell.
- **First attack:** list cells with at most about 10^7 words (q^n) and the widest gaps, then
  run local search with exact coverage counts on 4 cores, smallest cells first. Check the
  merged table's commit history before each run, since its author may still be improving
  cells.

## Plan

search.py runs local search and writes a code to result.json as a list of integer tuples
with q, n and R. verify.py enumerates all q^n words and checks each is within distance R of
some codeword with integers, then counts the codewords. A lower bound needs a rational SDP
certificate re-checked exactly, or a SAT certificate.
