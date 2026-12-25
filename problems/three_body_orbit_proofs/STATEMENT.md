# Existence proofs for numerically found three-body periodic orbits

- **Field:** physics / math (celestial mechanics, validated numerics)
- **Source (retargeted 2026-12-18):** I. Hristov, R. Hristova, V. Dmitrašinović, K. Tanikawa,
  "Three-body periodic collisionless equal-mass free-fall orbits revisited", Celest. Mech.
  Dyn. Astron. 136 (2024) 7, arXiv:2308.16159; database db2.fmi.uni-sofia.bg/3bodyfree
  (24,582 initial conditions in sol_80.txt, 236 self-dual ones in sd_80.txt). The original
  source, X. Li and S. Liao, arXiv:2508.08568 (three-dimensional orbits), is kept below.
- **Added:** 2026-12-13

## Statement

Planar Newtonian three-body problem, G = 1, three unit masses. Free fall in Agekyan-Anosova
coordinates: body 1 starts at rest at (x, y), bodies 2 and 3 at rest at (-1/2, 0) and
(1/2, 0). The source lists numerically found (x, y, T) for which the motion is periodic with
period T (35 significant digits in the paper's Tables 1 and 2).

**Target (one orbit at a time):** for a listed (x0, y0, T0), prove that there are (x, y, T)
with |x - x0|, |y - y0| <= rho and |T/2 - T0/2| <= rho_T (or |T/4 - T0/4| <= rho_T for
orbits proved through the reflection lemma of RESULT.md), rho and rho_T explicit, such that
the free fall from (x, y) is collision-free for all time, not an equilibrium, and periodic
with period T. The proof is computer-assisted (validated integration plus a fixed-point
test); verify.py re-runs all of it in exact integer arithmetic.

Not targeted by verify.py: uniqueness in the box, the least period (proved by second_proof/, off CI), linear stability, and the
three-dimensional orbits of Li and Liao.

## Literature check

- **Searches (2026-12-13, for the original Li-Liao target):**
  - WebSearch "computer-assisted proof existence periodic orbits three-body problem interval
    arithmetic CAPD Li Liao new orbits rigorous": found arXiv:2508.08568, arXiv:2407.19159,
    arXiv:2105.07204, arXiv:2205.03922 and older papers; no rigorous proof of Li-Liao orbits.
  - WebSearch "rigorous computer-assisted proof periodic orbits planar three-body problem Li
    Liao orbits validated 2024 2025": same; nothing for Li-Liao orbits.
- **Searches (2026-12-18; topics recorded, exact query strings not kept):**
  - alphaXiv paper search on computer-assisted and interval proofs of three-body periodic
    orbits, free-fall and brake orbits, and the Hristov-Dmitrašinović-Tanikawa catalogues:
    found arXiv:2308.16159, arXiv:2503.00432 (periodic orbits from Euler configurations),
    Kapela-Zgliczyński math/0304404, Kapela-Simó 1105.3235, and Takimoto's paper below.
  - Web searches on certified, interval and Arb/CAPD proofs of three-body periodic orbits,
    and on the free-fall catalogue: found the Zenodo records below.
  - DataCite API queries on three-body periodic orbit certification: the same Zenodo records.
  - GitHub repository search on certified three-body orbits: Foundation-0/certified-orbits
    (a plan only, nothing certified as of 2026-10-25; it targets Li-Liao 3D and HHT stable
    orbits).
  - db2.fmi.uni-sofia.bg/3bodyfree: read through a fetch tool's summary only; the raw
    sol_80.txt and sd_80.txt could not be downloaded from this machine (HTTP 403), so the
    seeds used here come from the paper's Tables 1 and 2 (35 digits).
- **Sources opened (2026-12-18):**
  - Hristov et al., arXiv:2308.16159: free-fall search with T* = T|E|^(3/2) < 80, Newton
    refinement to high precision, 24,582 orbits, 236 self-dual. Numerical only; no existence
    proof claimed.
  - Takimoto, "Interval certification of selected equal-mass three-body periodic brake
    orbits" (alphaXiv 2612.interval-certification-three-body-brake-orbits; Zenodo
    10.5281/zenodo.23830273, v1.0.0, 2026-10-25): certifies rows 1-6 and 10-16 of the
    Euler-configuration list euler_100_4860.txt of arXiv:2503.00432 with Arb (MPFR and CAPD
    as second routes for 10 rows); rows 7-9 and 17-20 not certified, rows 21-4860 not tried.
    It notes that Euler rows 1, 2, 3, 5, 6, 13, 14 are the free-fall self-dual orbits 1, 2,
    3, 8, 9, 27, 28 of sd_80.txt, so those seven free-fall orbits are already certified.
  - Zenodo record pages, read through a fetch tool's summary: 10.5281/zenodo.24593127
    (Arb certification of 34 planar orbits: moth, butterfly, yin-yang, figure-eight
    satellites and others), 10.5281/zenodo.24634223 (KAM for 9 orbits),
    10.5281/zenodo.24399058 (figure-eight satellite 88 of the HHT list, CAPD),
    10.5281/zenodo.25329603 (KAM certificates for 91 orbits of the HHT catalogue),
    10.5281/zenodo.25242800 (32 orbits), 10.5281/zenodo.25184396 (HHT orbit no. 6). As far
    as those summaries show, none covers the free-fall Table 1 orbits or the
    reflection-type self-dual orbits 4-7. The full orbit lists inside the record files were
    not all read.
  - Zenodo 10.5281/zenodo.24693035 (unequal-mass free-fall orbits) and
    10.5281/zenodo.25058110 (24 new orbits): numerical only.
  - Kapela and Zgliczyński, math/0304404 (figure-eight existence by CAPD); Kapela and Simó,
    1105.3235 (choreographies): methods, not these orbits.
  - Li and Liao, arXiv:2508.08568 (numerical 3D orbits, no proofs) and Joung-van Koert,
    arXiv:2407.19159 (restricted-problem proofs with CAPD): read on 2026-12-13.
- **Searches (2026-12-20):**
  - WebSearch "certified free-fall three-body periodic orbits self-dual interval arithmetic
    proof December 2026": found the OpenRSI physics-commons issue #866 (opened 2026-12-13;
    a checker certifying 33 planar orbits: figure-eight, butterflies I-IV, bumblebee, moths
    I-III, goggles, dragonfly, yarn, yin-yang I-II and 19 "S" orbits from the Šuvakov-
    Dmitrašinović and Li-Liao lists), the threebodyorbits.com "certified satellite" page
    (one moth satellite M13, unequal masses), a Zenodo record of G. Maissouradze (2026-10-26:
    seven linearly stable unequal-mass free-fall orbits, high-precision numerics, no
    existence proof claimed), and the HHT row 6 KAM repository already known. Each read
    through a fetch tool's summary; none mentions the free-fall catalogue arXiv:2308.16159.
  - WebSearch "Hristov Dmitrašinović Tanikawa free-fall orbits rigorous verification CAPD
    Arb self-dual syzygy": the paper itself, its journal version (Celest. Mech. Dyn. Astron.
    136 (2024) 7, doi 10.1007/s10569-023-10177-w), arXiv:2407.19159, and arXiv:2510.22802
    (a numerical search for stable equal-mass zero-angular-momentum orbits; not opened).
  - alphaXiv search (keywords free-fall, three-body, computer-assisted proof; recency):
    Takimoto's paper (above), arXiv 2611.41774 (brake orbits from rest: moment of inertia and
    side ordering, not periodic-orbit existence), 2612.22767 (computational hardness), and
    restricted-problem papers. Nothing new certifies orbits of arXiv:2308.16159.
- **Searches (2026-12-21):**
  - WebSearch `"2308.16159" "Table 1" "Table 2" Hristov free-fall orbits initial conditions`, `"arXiv:2308.16159" OR "2308.16159" certified OR "computer-assisted proof" OR "interval arithmetic" 2024 2025 2026`, and `"Takimoto" "euler_100_4860" OR "sd_80.txt" "Interval certification" three-body brake orbits`: confirmed Table 1 has only 4 i.c.s (2 distinct asymmetric orbits) and Table 2 has only 8 self-dual orbits; no new certification of arXiv:2308.16159 orbits appeared.
  - Keenable web search `rigorous interval arithmetic computer-assisted proof equal-mass three-body free-fall brake periodic orbits Hristov 2308.16159 Takimoto` and `"sol_80.txt" OR "sd_80.txt" OR "3bodyfree" certified OR "interval arithmetic" OR "existence proof" OR "CAPD" OR "Arb"` and `site:zenodo.org "2308.16159" OR "sd_80.txt" OR "sol_80.txt" OR "free-fall" certified interval arithmetic three-body`: found arXiv:2612.31057 (Hristov, Hristova, Montgomery, Trettel, 2026-12-18: numerical survey of brake orbits, no rigorous proofs), arXiv:2612.12537 (uniqueness of figure-eight action minimiser), arXiv:2612.29181 (figure-eight Morse index), and gocheckyourself.org report gcy-p75-3body-dual-kam-v1 (2026-11-28: KAM certification for the 35-orbit / HHT 971 catalogue, not free-fall). No source found certifies any asymmetric orbit from `sol_80.txt` or any reflection-type self-dual orbit from `sd_80.txt`.
  - Keenable fetch of `https://arxiv.org/html/2308.16159v1`, `https://db2.fmi.uni-sofia.bg/3bodyfree/`, `https://db2.fmi.uni-sofia.bg/3bodyfree/sd_80.txt`, `https://db2.fmi.uni-sofia.bg/3bodyfree/sol_80.txt`, `https://db2.fmi.uni-sofia.bg/3bodyfree/table/data10.txt`..`data31.txt`, and `https://www.alphaxiv.org/abs/2612.interval-certification-three-body-brake-orbits`: obtained verbatim 80-digit initial conditions from `sol_80.txt` (rows 1-29) and `sd_80.txt` (rows 1-31) plus the self-dual symmetry/permutation table, and re-confirmed Takimoto (2026) only certifies rows 1-6 and 10-16 of the centrally symmetric Euler catalogue `euler_100_4860.txt` (disjoint from asymmetric orbits and reflection-type self-dual orbits).
- **Searches (2026-12-24, account B; queries and results in novelty.toml):** a search from the statement alone, and Zenodo's search page in a
  browser. No proof of any of the sixteen orbits was found. The last open comparison with Takimoto's certified rows (11, 15, 16) is
  settled: T|E|^(3/2) differs. Not settled: Yi Yu, Zenodo 25450358 (20 Dec 2026), restricted files on orbits 350, 366, 475 and 574 of
  an unnamed catalogue of planar orbits.
- **What is known:** existence proofs for the figure-eight and several choreographies
  (Kapela, Zgliczyński, Simó), for 13 orbits from Euler configurations including seven
  free-fall self-dual orbits (Takimoto 2026), and for dozens of orbits of the HHT and related
  catalogues (Zenodo records above). The other free-fall orbits of arXiv:2308.16159—in
  particular all asymmetric orbits in `sol_80.txt` and all reflection-type self-dual orbits
  in `sd_80.txt`—have numerical evidence only, as far as these searches go.
- **Not searched:** MathSciNet, zbMATH, citation lists of arXiv:2308.16159, and a full
  cross-match of sol_80.txt against every orbit inside the certified records' files.
- **Verdict:** proofs for asymmetric free-fall orbits in `sol_80.txt` and reflection-type
  self-dual orbits in `sd_80.txt` (as well as centrally symmetric ones outside Takimoto's
  13 Euler rows) look open, as far as checked on 2026-12-18, 2026-12-20, and 2026-12-21.

## Target screen

- **Why this target:** a published catalogue with 35-digit seeds, short periods and a brake
  (time-reversal) symmetry that reduces each proof to three equations in three unknowns;
  most of it is uncertified while neighbouring catalogues are being certified.
- **Best known and the gap:** seven free-fall orbits certified; the rest numerical only.
- **What would count:** a verify.py-checked existence proof for named orbits outside the
  certified lists, with radii. Partial: the pipeline re-proving an already certified orbit
  (self-dual 1) as a control.
- **First attack:** an exact-integer interval Taylor integrator with Lohner's QR method and a
  Brouwer (interval Newton style) test on the brake conditions; control self-dual 1, then the
  asymmetric Table 1 orbits and the reflection-type self-dual orbits 4-7.

## Plan

verify.py does everything, the flow enclosure included, in fixed-point interval arithmetic
on Python integers, so the lab's exact-arithmetic rule covers the whole proof. search.py
picks run parameters and records them in result.json.
