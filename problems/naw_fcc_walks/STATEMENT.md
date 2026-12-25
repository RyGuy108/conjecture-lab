# Neighbour-avoiding self-avoiding walks on the fcc lattice (OEIS A336907)

- **Field:** math (enumerative combinatorics, lattice statistics)
- **Source:** OEIS A336907 (S. A. Irvine, Aug 2020), keyword "more"
- **Added:** 2026-12-17

## Statement

The face-centred cubic lattice is {(x, y, z) in Z^3 : x + y + z even} with nearest
neighbours at the 12 vectors obtained by permuting (±1, ±1, 0). An n-step neighbour-avoiding
walk is a sequence w_0 = 0, w_1, ..., w_n of lattice points with w_i, w_(i+1) nearest
neighbours, all w_i distinct, and w_i, w_j not nearest neighbours whenever |i - j| > 1
("no non-contiguous adjacencies"). Because the fcc lattice has triangles, this already
forbids w_(i+1) - w_(i-1) being a nearest-neighbour vector. a(n) is the number of such walks
(OEIS A336907, offset 0). The task is to extend the table beyond a(15). No Lean challenge.

## Literature check

- **Searches (2026-12-17):** OEIS A336907 page (opened: data a(0..15), S. A. Irvine 2020,
  keyword "more", no "Extended by" line, no references; cross-references A001336, A174319,
  A336906); web search '"neighbour-avoiding" OR "neighbor-avoiding" self-avoiding walks
  face-centred cubic lattice enumeration series' (found only ordinary SAW enumerations on
  bcc/fcc: Schram–Barkema–Bisseling arXiv:1703.09340, opened and confirmed to count ordinary
  SAWs only, and older fcc SAW series); GitHub code search for "A336907" (only Irvine's
  joeis implementation, archmageirvine/joeis, plus unrelated hits) and for "3786953782764"
  (a(15), no hits); extended web search for interacting-SAW enumerations resolved by number
  of contacts on bcc/fcc (a neighbour-avoiding walk is a walk with zero contacts): found only
  ordinary SAW enumerations. (Contrast: on the honeycomb lattice, contact-resolved ISAW
  series to 75 steps exist with arXiv:1911.05852, so the honeycomb analogue A336758 is not
  open.) The bcc companion A336906 was extended in this lab by
  problems/naw_bcc_walks.
  - Literature recheck 2026-12-17 (prompted by a second independent check): OpenAlex
    abstracts of Torrie–Whittington 1977 and Ishinabe 1990, the two earlier series papers
    this search missed.
- **Sources:** OEIS A336907 (read 2026-12-17); arXiv:1703.09340 (read 2026-12-17).
  G. Torrie, S. G. Whittington, J. Phys. A 10 (1977) 1345–1352,
  doi:10.1088/0305-4470/10/8/013 (abstract read 2026-12-17: 12 fcc terms, 13 bcc terms).
  T. Ishinabe, "Corrections to scaling for neighbor-avoiding walks", Phys. Rev. A 41 (1990)
  2919–2923, doi:10.1103/PhysRevA.41.2919 (full text read 2026-12-17, a copy obtained by Ryan
  through the UT library). Table I gives C_N/12 for the fcc lattice for N = 1..14:
  1, 11, 47, 317, 2109, 13983, 92371, 608761, 4003587, 26288907, 172383669, 1129095937,
  7388225207, 48304147983. Times 12, these equal a(1) and a(3..14) here. At N = 2 the
  printed 11 (12 * 11 = 132, every 2-step self-avoiding walk) differs from a(2) = 84 =
  12 * 7, which excludes the 4 triangle walks whose ends are neighbours; the R_N column
  there is consistent with 11, so the table counts N = 2 differently or carries a misprint.
  N = 3..14 agree exactly, so the definitions match from there on. The paper's other series
  is for the triangular lattice; it has no bcc series.
- **What is known:** a(0..15) on OEIS; Ishinabe 1990 is the longest earlier fcc series
  (14 steps); Torrie–Whittington 1977 had 12.
- **Verdict:** open as a table extension. This problem adds a(16) and (2026-12-24) a(17), each counted by at least
  two separately written programs; no earlier source found (searches of 2026-12-17 and 2026-12-24).

## Target screen

- **Why this target:** OEIS sequence marked "more", untouched since 2020, cheap exact
  counting (hours of CPU), easy to cross-check; same method as the bcc case.
- **Best known and the gap:** a(0..15) known; a(16) onward unknown.
- **What would count:** new terms confirmed by two independent programs that both
  reproduce all published terms.
- **First attack:** depth-first enumeration with symmetry reduction, split over cores.

## Plan

Two programs with different coordinates, adjacency bookkeeping and symmetry reduction (see
search.py). verify.py checks agreement and the OEIS terms and recounts a(0..7) by a third,
plain Python search over all 12 first steps with no symmetry. Since 2026-12-24 it also recounts every term to
a(16) by cutting walks in the middle, and programs C and D, which cut in the same way, give one more term.
