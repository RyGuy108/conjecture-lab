# Van der Waerden numbers: new lower bounds

- **Field:** math (Ramsey theory)
- **Source:** Y. Mouhib, "More lower bounds for Hales–Jewett and van der Waerden numbers",
  arXiv:2611.22205 (Nov 2026).
- **Added:** 2026-12-13

## Statement

W(r, k) is the least N such that every colouring of {1, ..., N} with r colours has a
monochromatic arithmetic progression of length k. W(r, k) > N is witnessed by an r-colouring
of {1, ..., N} with no monochromatic k-term progression. **Target (one number at a time):** an
explicit colouring that proves W(8,3) > 523, W(11,3) > 1194, W(17,3) > 3621 or W(4,4) > 1049,
or any other small W(r, k) above its best published lower bound.

## Literature check

- **Searches (2026-12-13):**
  - WebSearch "van der Waerden numbers new lower bounds 2026 arXiv cyclic colourings": found
    arXiv:2611.22205, arXiv:2608.20824 (asymptotic two-colour bound), arXiv:2610.32000
    (polychromatic blocks) and arXiv:2611.41715 (not opened).
  - WebSearch "van der Waerden W(4,4) lower bound 1048 new 2026": nothing later than
    arXiv:2611.22205; arXiv:2606.22155 is about Hales–Jewett numbers only.
- **Sources opened (read 2026-12-13, through a fetch tool's summary):**
  - Mouhib, arXiv:2611.22205 (17 Nov 2026): W(8,3) > 522, W(11,3) > 1193, W(17,3) > 3620 by
    tabu search started from cyclic colourings of Heule's expansions; reports the next
    lengths 523, 1194 and 3621 as UNKNOWN, and no length-1049 colouring for W(4,4), so
    W(4,4) > 1048 stands. Notes Baur's W(10,3) > 938 is stronger than its ten-colour result.
    CryptoMiniSat 5.18.0 on one thread; certificates checked by enumerating every 3-term
    progression.
  - M. Campos, J. Fox, C. Schildkraut, arXiv:2608.20824 (Aug 2026): w(k) ≥ (1 − o(1)) k 2^(k−1)
    for two colours, an asymptotic result that does not move the small table entries.
- **What is known:** the bounds above; several 2026 papers work this table.
- **Verdict:** open. Check Rabung–Lotts style tables and any later paper before each run.

## Target screen

- **Why this target:** named next lengths that one paper could not reach, and a check that
  is a plain enumeration of progressions.
- **Best known and the gap:** W(8,3) > 522, W(11,3) > 1193, W(17,3) > 3620, W(4,4) > 1048;
  upper bounds are far away.
- **What would count:** any of these raised by one or more. Partial: reproduced colourings,
  and recorded failed lengths with search settings.
- **First attack:** tabu search seeded from the paper's cyclic colourings at the UNKNOWN
  lengths, one agent per number, on 4 cores.

## Plan

search.py writes a colouring to result.json as r, k and a list of colours for 1..N.
verify.py checks every arithmetic progression of length k in 1..N with integers (a few
million at most here) and confirms none is monochromatic.
