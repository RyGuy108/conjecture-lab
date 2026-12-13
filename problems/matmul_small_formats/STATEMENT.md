# Fast matrix multiplication schemes in small formats

- **Field:** math / computer science (algebraic complexity)
- **Source:** A. I. Perminov, arXiv:2603.02398 and arXiv:2606.02480 (open-source flip graph
  framework and scheme catalog); arXiv:2511.10786 (structured matrix products).
- **Added:** 2026-12-13

## Statement

A bilinear scheme of rank r for the format (n, m, p) over a coefficient ring R is a set of r
triples (U_t, V_t, W_t) of matrices with entries in R such that, for all n×m A and m×p B,
AB = Σ_t ⟨U_t, A⟩⟨V_t, B⟩ W_t, equivalently the Brent equations hold. **Target (one format
at a time):** an explicit scheme for some (n, m, p) with n, m, p ≤ 16 that has (a) lower rank
than the best known for that format, or (b) the best known rank with coefficients in
{-1, 0, 1} (or in Z) where only rational coefficients are known.

## Literature check

- **Searches (2026-12-13):**
  - WebSearch "flip graph matrix multiplication schemes new upper bounds arXiv 2025": found
    arXiv:2212.01175, 2502.04514, 2510.19787, 2511.10786, 2603.02398.
  - WebSearch "Sedoglavic fast matrix multiplication catalogue small formats best known rank
    table": found arXiv:2606.02480, 2306.00882, 2606.13408 (not opened).
  - Not yet opened: Sedoglavic's online catalog and Perminov's repositories. Read them
    before any session to pick formats.
- **Sources opened (read 2026-12-13, through a fetch tool's summary):**
  - A. I. Perminov, arXiv:2603.02398v1 (2 Mar 2026): C++ flip graph framework over Z2, Z3 and
    {-1,0,1}; 680 formats from (2,2,2) to (16,16,16); rank improved for 79 schemes; a
    4×4×10 scheme with 115 multiplications.
  - A. I. Perminov, arXiv:2606.02480v2 (5 Jun 2026): meta flip graph plus "serendipitous
    product"; ranks improved for 207 formats; of the 680 formats, 374 have ternary, 18
    integer and 288 only rational coefficients. Future work named: new meta-operators,
    Hensel lifting instability, integer and ternary coefficients, arithmetic complexity,
    numerical stability.
  - arXiv:2511.10786v2: flip graphs for structured products (for example A·Aᵀ, a 4×4 rank-34
    scheme); 1007 core-days in total on 48-core Xeon nodes; about 5×10^6 flips per second per
    thread; the symmetric-times-general format was not improved, put down to "insufficient
    exploration".
- **What is known:** the catalogs above; crowded area (Perminov, Kauers and Moosbauer, Arai et
  al., AlphaEvolve).
- **Verdict:** open per format. New only if it beats the live catalogs.

## Target screen

- **Why this target:** explicit witnesses checked exactly by the Brent equations, a strong
  open-source search tool exists, and 288 formats still lack integer or ternary schemes.
- **Best known and the gap:** per format, the catalog rank versus lower bounds that are far
  below it.
- **What would count:** a lower rank for any format; or a ternary or integer scheme at the
  best known rank where only rational ones exist; or a first improvement for
  symmetric-times-general. Partial: reproductions and recorded negative runs.
- **First attack:** run Perminov's framework over Z3 with {-1,0,1} lifting on a few of the
  288 rational-only formats with small dimensions, a few core-days each.

## Plan

search.py drives the C++ framework and records a scheme as integer (or rational numerator and
denominator) coefficient arrays. verify.py rebuilds the Brent equations and checks every one
exactly with Python ints and Fractions, and checks the rank and coefficient ring.
