# Neighbour-avoiding self-avoiding walks on the bcc lattice (OEIS A336906)

- **Field:** math (enumerative combinatorics, lattice statistics)
- **Source:** OEIS A336906 (S. A. Irvine, Aug 2020), keyword "more"
- **Added:** 2026-12-17

## Statement

The body-centred cubic lattice is {(x, y, z) in Z^3 : x ≡ y ≡ z (mod 2)} with nearest
neighbours at the 8 vectors (±1, ±1, ±1). An n-step neighbour-avoiding walk is a sequence
w_0 = 0, w_1, ..., w_n of lattice points with w_i, w_(i+1) nearest neighbours, all w_i
distinct, and w_i, w_j not nearest neighbours whenever |i - j| > 1 ("no non-contiguous
adjacencies"). a(n) is the number of such walks (OEIS A336906, offset 0). The task is to
extend the table beyond a(16). No Lean challenge.

## Literature check

- **Searches (2026-12-17):** OEIS A336906 page (opened: data a(0..16), S. A. Irvine 2020,
  keyword "more", no "Extended by" line, no references); web search "neighbour-avoiding
  self-avoiding walks body-centred cubic lattice series enumeration A336906" (found only
  ordinary SAW enumerations on bcc/fcc, Schram–Barkema–Bisseling arXiv:1703.09340 and
  Clisby–Liang–Slade; not neighbour-avoiding); web search '"neighbour-avoiding walks" OR
  "neighbor-avoiding walks" b.c.c. lattice series coefficients' (found square- and
  simple-cubic-lattice work and semiregular lattices; nothing for bcc); GitHub code search
  for "A336906" (only Irvine's joeis implementation, archmageirvine/joeis), for
  "1027868658200" (a(16), no hits) and "5514055728440" (no hits).
  - Literature recheck 2026-12-17 (prompted by a second independent check): OpenAlex
    abstracts of Torrie–Whittington 1977 and Ishinabe 1990, the two earlier series papers
    this search missed.
- **Sources:** OEIS A336906 (read 2026-12-17). joeis A336906.java (listed by the search,
  not opened). G. Torrie, S. G. Whittington, J. Phys. A 10 (1977) 1345–1352,
  doi:10.1088/0305-4470/10/8/013 (abstract read 2026-12-17: series for fcc, bcc and
  tetrahedral lattices, 12 terms for fcc and 13 for bcc). Ishinabe 1990 (see the fcc
  problem) gives a newer fcc series only.
- **What is known:** a(0..16) on OEIS; Torrie–Whittington 1977 had 13 bcc terms. No larger
  terms found anywhere.
- **Verdict:** open as a table extension. This problem adds a(17), a(18) and (2026-12-24)
  a(19), each counted by at least two separately written programs.

## Target screen

- **Why this target:** OEIS sequence marked "more", untouched since 2020, cheap exact
  counting (hours of CPU), easy to cross-check.
- **Best known and the gap:** a(0..16) known; a(17) onward unknown.
- **What would count:** new terms confirmed by two independent programs that both
  reproduce all published terms.
- **First attack:** depth-first enumeration with symmetry reduction, split over cores.

## Plan

Two programs with different coordinates, adjacency bookkeeping and symmetry reduction (see
search.py). verify.py checks agreement and the OEIS terms and recounts a(0..8) by a third,
plain Python search over all 8 first steps with no symmetry. Since 2026-12-24 it also recounts every term to
a(17) by cutting walks in the middle, and programs C and D, which cut in the same way, give one more term.
