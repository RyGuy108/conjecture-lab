# Constant-weight codes: new lower bounds in Brouwer's table

- **Field:** math (coding theory)
- **Source:** A. E. Brouwer's tables of lower bounds for constant-weight codes (cited by the
  paper below; not opened here); C. Dzoba, "New lower bounds for binary constant-weight codes
  from prescribed-automorphism search, and two quantum codes meeting their upper bounds",
  arXiv:2610.24025.
- **Added:** 2026-12-13

## Statement

A(n, d, w) is the largest number of words in {0,1}^n, each of Hamming weight exactly w, with
pairwise Hamming distance at least d (d even). **Target (one cell at a time):** an explicit
code C of length n, weight w and minimum distance ≥ d with |C| larger than the lower bound
for A(n, d, w) in Brouwer's table at the time of the check.

## Literature check

- **Searches (2026-12-13):**
  - WebSearch "codetables.de quantum codes qubit n up to 128 gaps lower upper bound new
    stabilizer codes found 2026 arXiv": found arXiv:2610.24025 (constant-weight codes) and
    arXiv:2611.08744 (qubit tables, supercomputer).
- **Searches (2026-12-21, before any search here):**
  - Brouwer's live table https://www.win.tue.nl/~aeb/codes/Andw.html (redirects to
    https://aeb.win.tue.nl/codes/Andw.html). Direct download is blocked from this machine;
    read through a fetch tool's stored copy retrieved 2026-12-20 21:41 UTC. The page shows
    no "last changed" date; its newest dated contribution is an email of 2026-12-16. The tool
    could read only the first 120,000 characters, so the A(n,8,w) table was read in full for
    n <= 28 but the A(n,10,w) table only up to n = 18; d = 10 cells were therefore not
    targeted. Values read for d = 8 (lower-upper, source label):
    A(25,8,6) = 100 (g); A(26,8,6) = 130 (g, exact); A(27,8,6) 130-135; A(28,8,6) 132 (E)-149;
    A(25,8,7) 255 (R)-328; A(26,8,7) 264 (E)-371; A(27,8,7) 303 (sd, Cha)-499;
    A(28,8,7) 321 (E)-540; A(25,8,8) 759-850; A(26,8,8) 763 (R)-1066; A(27,8,8) 780 (Mea)-1252;
    A(28,8,8) 1057-1746. Many cells were raised in Nov-Dec 2026 by people working with AI
    tools (labels Mea, Fra, Piv, Sma, Sta, Ha, Pl, Šim and others on the page).
  - WebSearch "constant weight codes new lower bounds A(n,8,7) 2026 arXiv": found
    arXiv:2603.00174 (Rosin), arXiv:2608.13906 (Echols), arXiv:2610.24025 (Dzoba),
    arXiv:2611.24958 (Iskandar), arXiv:2607.19550 (A(23,6,10), A(24,6,10)).
  - DataCite https://api.datacite.org/dois?query="constant weight" codes, newest first
    (30 records, 2026-12-14 to 2026-12-20): many Zenodo records on d = 10, 12, 14 cells and
    A(n,4,w); none on d = 8 with n in 25..28.
  - GitHub `gh search repos "constant weight codes"` (30 repos, updated to 2026-12-19): many
    record repositories (Musab-Banat, DenysPiven, RafaTyro, warrensmith-omega "two length-28
    codes", ShrishPremkrishna, HeywoodGeblomi, a Brouwer-table mirror by TheBenMeadows,
    AK-Khan02 "A(26,8,11), A(27,8,10), A(28,8,10)", QH-Lin "new A(n,8,8)" for kissing
    numbers). Their contents could not be opened from this session (GitHub access limited to
    this repo); they are prior art to check before any claim.
- **Sources opened:**
  - C. Dzoba, arXiv:2610.24025 (read 2026-12-13, fetch-tool summary): prescribed-automorphism
    search (orbit conflict graph, MWIS); d = 6 cells for n = 27..29.
  - C. D. Rosin, "Automated discovery of improved constant weight binary codes",
    arXiv:2603.00174 (v1, 26 Feb 2026; abstract read 2026-12-21): 24 cells, 6 <= d <= 18,
    18 <= n <= 35, by bit-swap tabu search and a randomized greedy.
  - W. Echols, "New lower bounds for constant-weight codes via seeded bit-swap tabu search",
    arXiv:2608.13906 (read 2026-12-21, fetch-tool summary): 124 improvements, including
    A(28,8,6) 131 -> 132, A(26,8,7) 259 -> 264, A(28,8,7) 318 -> 321, A(27,8,8) 769 -> 775.
  - P. R. A. Iskandar, arXiv:2611.24958 (read 2026-12-21): 13 cells, cyclic-orbit codes, all
    d = 4 except A(29,6,5); no d = 8 cells.
- **What is known:** the d = 8, n <= 28 values above are the table's on 2026-12-20; the cells
  with w = 7 were last raised by tabu search (Rosin, Echols) and by shortening (A(27,8,7) from
  an A(28,8,8) code). Exact values: A(24,8,8) = 759 (Steiner system S(5,8,24)),
  A(26,8,6) = 130 (S(3,6,26)), A(23,8,7) = 253.
- **Verdict:** open table cells; a code here is new only if larger than the live table value
  on the day checked and not in the sources above.

## Target screen

- **Why this target:** explicit finite witnesses with a trivial exact check. Cells with
  d = 8 and w = 6..8, n = 25..28 sit far below their upper bounds (for example 321 vs 540 for
  A(28,8,7)) and were last raised by unstructured tabu search, so codes with a prescribed
  automorphism group are a different route.
- **Best known and the gap:** A(25..28,8,7) >= 255, 264, 303, 321 (upper 328, 371, 499, 540);
  A(27,8,6) >= 130, A(28,8,6) >= 132; A(25..28,8,8) >= 759, 763, 780, 1057.
- **What would count:** any of these cells raised. Partial: reproductions of known values by
  the group method (A(24,8,8) = 759, A(26,8,6) = 130 are reproduced as tests) and recorded
  negative searches (groups and cells tried).
- **First attack:** groups of order about 20 to 300 (affine maps x -> ax + b on one or more
  copies of Z_p or GF(q), with fixed points; PSL(2,q) and PGL(2,q) subgroups), orbit conflict
  graph, simulated annealing for maximum-weight independent sets (orbit_mwis.c). Large groups
  (PSL(2,27), AGL(1,23)) leave no orbit with internal distance >= 8 at w = 7, so smaller
  groups are needed.

## Plan

search.py builds orbits and the conflict graph and runs a MWIS solver (C helper if needed);
a code goes to result.json as a list of integer bitmasks with n, d and w. verify.py checks
every word has weight w and every pair has distance ≥ d with int popcounts, and counts the
words.
