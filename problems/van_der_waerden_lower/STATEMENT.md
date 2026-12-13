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
- **Refresh (2026-12-13, account B, this branch):**
  - WebSearch "Mouhib More lower bounds for Hales-Jewett and van der Waerden numbers arXiv":
    re-found arXiv:2611.22205; opened it (below).
  - WebSearch "van der Waerden numbers lower bounds table W(4,4) W(8,3) 2025 2026": found
    arXiv:2610.32000, arXiv:2611.41715, arXiv:2606.02541, Wikipedia; opened all four.
  - WebSearch "van der Waerden W(r,3) new lower bounds December 2026 arXiv local search
    certificate": found two Zenodo preprints by J. B. Horton (opened, below).
  - DataCite API, query "van der Waerden" sorted newest first, pages 1 and 2 (records created
    2026-12-07 to 2026-12-13), and query "W(10,3)" OR "W(9,3)" OR "W(4,4)" OR "W(12,3)": read
    the metadata and abstracts only (listed below). Nothing on W(4,4), W(5,4), W(6,4) or
    W(9,3) beyond the older values.
  - WebSearch "Komkov van der Waerden numbers W(8,3) lower bound" and "Komkov 2026 arXiv ...
    W(9,3) W(11,3) 1187": did not find Komkov's paper (cited by Mouhib for 515 and 1187);
    not opened.
  - The Zenodo page of L. Amaru's preprint could not be fetched (the fetch service's rate
    limit); its DataCite metadata (abstract) was read instead.
- **Sources opened on 2026-12-13 (all through a fetch tool's summary, so details may be
  imperfect):**
  - M. J. H. Heule, "Avoiding triples in arithmetic progression", J. Combinatorics 8(3)
    (2017) 391-422 (author's PDF at cs.utexas.edu): W(5,3) > 170, W(6,3) > 223,
    W(7,3) > 342, W(8,3) > 511, W(9,3) > 763, W(10,3) > 889, W(11,3) > 1183,
    W(12,3) > 2329, all of the form 2m+1 with a base modulus m (e.g. m = 381 = 3*127 for
    nine colours), found by SAT with reflection symmetry and pre-partitioning by a
    multiplicative subgroup; Conjecture W(r,3) >= r^3.
  - D. Monroe, "New lower bounds for van der Waerden numbers using distributed computing",
    arXiv:1603.03301 (2018): table gives W(3,4) > 293 (p = 97), W(4,4) > 1048 (p = 349),
    W(5,4) > 2254 (p = 751), W(6,4) > 9778 (p = 3259), all from Rabung's power-residue
    method (Rabung 1979; Rabung and Lotts, Electron. J. Combin. 19(2) P35, 2012, not
    opened).
  - Wikipedia "Van der Waerden number" (stored copy 2026-11-02): same k = 4 row
    (W(4,4) > 1048, W(5,4) > 2254, W(6,4) > 9778), attributed to Rabung and Lotts.
  - Y. Mouhib, arXiv:2611.22205 (17 Nov 2026): as above; certificates in the arXiv anc/
    directory and github.com/ysmouhib/hj-vdw-reproducibility (not downloaded).
  - S. Kim, arXiv:2610.32000 (2026): explicit bounds for r = 3..6 and k = 9..28 only.
  - E. Roldán-Pensado, M. Raggi, T. Garibay, arXiv:2611.41715 (Nov 2026): W(13,3) > 2389,
    W(14,3) > 2461, W(15,3) > 2776, W(16,3) > 3237, W(17,3) > 3602; nothing for k = 4.
  - J. Fox, Z. Hunter, arXiv:2606.02541 (Jun 2026): asymptotic only.
  - J. B. Horton, Zenodo doi:10.5281/zenodo.24853405 (5 Dec 2026) and
    doi:10.5281/zenodo.24899244 (6 Dec 2026), unreviewed: W(8,3) > 533 (the record page
    says this is not a record because of Amaru's 534), W(11,3) > 1207, W(13,3) > 2392,
    W(14,3) > 2539, W(17,3) > 3654 by "paired twin move" local search from Heule's
    colourings; reports negative results for extending Heule's W(12,3) colouring.
  - L. Amaru, Zenodo doi:10.5281/zenodo.24538011 (25 Nov 2026), DataCite abstract only,
    unreviewed: W(7,3) > 345, W(8,3) > 534, W(10,3) > 940, W(7,4) > 10844,
    W(6,5) > 115261; says the earlier best were 343, 522, 938, 9980, 99554.
  - DataCite abstracts only (not opened; unreviewed preprints, values as stated there):
    A. Lodha (Zenodo, 10-11 Dec 2026): W(11,3) > 1298, W(13,3) > 2396, W(15,3) > 4090,
    W(16,3) > 4137, W(17,3) > 4271; R. Ding (Zenodo, 10-13 Dec 2026): W(11,3) > 1217,
    W(14,3) > 2717, W(15,3) > 4091, W(16,3) > 4113, W(17,3) > 4222; S. Schubr (Zenodo,
    10-11 Dec 2026): W(14,3) > 2717, W(7,4) > 10874, W(23,3) > 12275; J. Baur (Zenodo,
    1 Nov 2026): W(10,3) > 938.
- **What is known (best stated values as of 2026-12-13, most from unreviewed preprints):**
  W(7,3) > 345, W(8,3) > 534, W(9,3) > 763 (Heule 2017; no later value found),
  W(10,3) > 940, W(11,3) > 1298, W(12,3) > 2329 (Heule 2017), W(13,3) > 2396,
  W(14,3) > 2717, W(15,3) > 4091, W(16,3) > 4137, W(17,3) > 4271; W(4,4) > 1048,
  W(5,4) > 2254, W(6,4) > 9778 (Rabung's method, no later value found), W(7,4) > 10874.
  For four-term progressions with two and three colours, Rabung's construction is exact:
  W(2,4) = 35 and W(3,4) = 293 (Kouril), which warns that W(4,4) > 1048 may also be tight.
  The three-colour-progression rows for r >= 11 change daily in December 2026.
- **Verdict:** open. The originally listed targets W(8,3) > 522, W(11,3) > 1193 and
  W(17,3) > 3620 have all been passed by later preprints; W(4,4) > 1048 still stands.

## Target screen

- **Why this target:** named next lengths that one paper could not reach, and a check that
  is a plain enumeration of progressions.
- **Best known and the gap:** see "What is known" above; upper bounds are far away.
- **Choice (2026-12-13, account B):** W(4,4) > 1048. Reasons: it is the one listed number
  not moved by the December 2026 preprint wave (the r >= 11 rows of W(r,3) move daily and a
  result there could be stale before it is pushed); it is small (1049 points, about 183,000
  four-term progressions), so SAT and local search are cheap; the record is a bare
  power-residue colouring (p = 349) and Heule's 2017 relaxations (colourings constant on
  cosets of a smaller multiplicative subgroup, reflection symmetry) beat Rabung's method for
  three-term progressions but were not reported for four-term progressions. Risk: Rabung's
  method is exact for W(2,4) and W(3,4).
- **What would count:** an explicit 4-colouring of {1..N}, N >= 1049, with no monochromatic
  4-term progression. Partial: the reproduced 1048 colouring with exact checks, and recorded
  failed lengths and settings.
- **First attack:** periodic colourings: a 4-colouring of Z_m (m prime, 350 <= m <= ~450),
  constant on the cosets of a multiplicative subgroup H, with no monochromatic nondegenerate
  4-term progression mod m, gives a colouring of {1..3m} (W(4,4) > 3m); SAT (CaDiCaL)
  over subgroup indices 8..~120. Second: local search extending the 1048 colouring.

## Plan

search.py writes a colouring to result.json as r, k and a list of colours for 1..N.
verify.py checks every arithmetic progression of length k in 1..N with integers (a few
million at most here) and confirms none is monochromatic.
