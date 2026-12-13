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
