# Weak Schur numbers WS(7), WS(8), WS(9): lower bounds from S(6) >= 538

- **Field:** math
- **Source:** weak Schur numbers; constructions of F. Rowley, arXiv:2011.11292, and R. Ageron et al.,
  arXiv:2112.03175; the new base S(6) >= 538 of A. McKenna (Nov 2026, doi:10.5281/zenodo.23937655)
- **Added:** 2026-12-16

## Statement

A set A of positive integers is weakly sum-free if there are no x, y, z in A with x + y = z and
x != y. (Strongly sum-free: no x + y = z in A, x = y allowed.) The weak Schur number WS(k) is the
largest n such that [1, n] = {1, ..., n} can be split into k weakly sum-free sets; S(k) is the same
with strongly sum-free sets. Task: explicit weakly sum-free k-colourings of [1, n] for k = 7, 8, 9
with n as large as possible; each shows WS(k) >= n. No Lean challenge.

## Literature check

- **Searches (2026-12-16):** arXiv abs pages of 2011.11292 and 2112.03175 (opened); arXiv listing
  for "weak Schur" 2025-2026 (found 2607.15034 and 2611.22032, opened: neither states a value of
  WS(7), WS(8) or WS(9)); web search "weak Schur number WS(7) lower bound 2026" and "S(6) 538
  weak Schur" (no claim found); README of the public repo jeffchen006/schur-number-6 (Chen et al.,
  opened), which reports McKenna's S(6) >= 538 and hosts 1021 colourings of [1, 538].
- **Sources:** F. Rowley, "New lower bounds for weak Schur partitions", arXiv:2011.11292 v5 (2021),
  abstract read 2026-12-16. R. Ageron, P. Casteras, T. Pellerin, Y. Portella, A. Rimmel, J. Tomasik,
  "New lower bounds for Schur and weak Schur numbers", arXiv:2112.03175 v2 (2022), abstract and
  template read 2026-12-16. Z. Chen et al., S(6) >= 537, arXiv:2610.31362 (repeating the repo's
  citation). A. McKenna, 6-colouring of [1, 538], doi:10.5281/zenodo.23937655 (repeating the
  citation in the Chen et al. repo; not opened).
- **What is known:** WS(5) = 196 and WS(6) >= 646 (Ageron et al.). Rowley proves WS(r+1) >= 4S(r)+2
  and WS(r+2) >= 13S(r)+8 and states WS(7) >= 2146, WS(8) >= 6976 (from S(6) >= 536, Fredricksen
  and Sweet 2000). Ageron et al. prove WS(r+3) >= 42S(r)+24 and state WS(9) >= 22536 (also from
  536). S(6) >= 537 (Chen et al., Oct 2026) and S(6) >= 538 (McKenna, Nov 2026) raise the base, but
  we found no source that states the resulting WS bounds.
- **Missed source (found 2026-12-18):** Leaps in Bounds already had WS(7) >= 2154, WS(8) >= 7002
  and WS(9) >= 22620 (2026-11-08) and now has larger bounds; see RESULT.md. These bounds are not new.
- **Verdict:** open (exact values far out of reach). This problem adds WS(7) >= 2154, WS(8) >= 7002
  and WS(9) >= 22620 as explicit, checked colourings. They are direct corollaries of the known
  constructions applied to the new S(6) base, so they are an easy variant, not a new method.

## Target screen

- **Why this target:** recorded bounds in a well-known table that a 2026 result (S(6) >= 538)
  makes out of date; an obscure, easy variant, honestly labelled as such.
- **Best known and the gap:** WS(7) >= 2146, WS(8) >= 6976, WS(9) >= 22536 as stated in print.
- **What would count:** explicit colourings beating those numbers; more if a direct search beats
  the constructions (WS(6) >= 646 beats 4S(5)+2 = 642 by direct search).
- **First attack:** apply the three constructions to a 538 colouring and check the outputs
  exactly. Later: local search extending the WS(7) colouring past 2154.

## Plan

search.py builds the three colourings from the base word s6_538.txt (taken from the Chen et al.
repo, file evolve538/evolved_words.txt.gz, first word with n = 538). verify.py does not trust the
base or the constructions: it checks each recorded colouring directly with integer bitsets (for
each x in a class, (class >> x) & class must hold no y != x), and separately checks the base is
strongly sum-free.
