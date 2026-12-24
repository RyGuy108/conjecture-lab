# Sorting networks: depth and size for 18 to 40 channels

- **Field:** computer science (sorting networks, SAT)
- **Source:** B. Dobbelaere, "Smallest and fastest sorting networks for a given number of
  inputs", https://bertdobbelaere.github.io/sorting_networks_extended.html (live table);
  C. Wang, "Depth-13 Sorting Networks for 28 Channels", arXiv:2511.04107.
- **Added:** 2026-12-13

## Statement

A comparator network on n channels is a sequence of layers; each layer is a set of disjoint
pairs (i, j) with 0 ≤ i < j < n, and the comparator (i, j) puts the smaller value on channel i
and the larger on channel j. Its depth is the number of layers and its size the number of
comparators. It is a sorting network if it sorts every input in {0,1}^n (by the 0-1 principle
this is equivalent to sorting every input of reals).

For n = 18..40, let D(n) be the least depth and S(n, d) the least size at depth ≤ d of an
n-channel sorting network. **Target (one bound at a time):** an explicit n-channel sorting
network that beats a current upper bound in Dobbelaere's table, that is, depth below the
listed best depth for that n, or size below the listed best size at some listed depth.

## Literature check

- **Searches (2026-12-13):**
  - WebSearch "optimal size sorting networks n=13 open problem SAT 2025 arXiv": found
    arXiv:2511.04107 (Wang, depth 13 for 27 and 28 channels) and the older optimal-network
    papers (arXiv:1310.6271, 1501.06946, 1707.08725).
  - WebSearch "sorting network depth 18 channels 11 layers improved 2026": only the same
    papers plus arXiv:1410.2736 and 1806.00305; no 2026 improvement found.
  - WebSearch "Bert Dobbelaere SorterHunter smallest and fastest sorting networks list":
    found the live table (above).
- **Searches (2026-12-21, live refresh before experiments):**
  - Keenable `fetch_page_content` (`max_age_hours: 0`) on
    `https://bertdobbelaere.github.io/sorting_networks_extended.html` and
    `https://bertdobbelaere.github.io/sorting_networks.html`: confirmed live page update
    timestamp `Sat Dec 19 12:57:40 2026`; all listed `(size, depth)` upper-bound pairs
    for `n = 18..40` are unchanged from 2026-12-13.
  - Keenable `fetch_page_content` (`max_age_hours: 0`) on
    `https://arxiv.org/abs/2511.04107` and `https://arxiv.org/html/2511.04107v2`:
    confirmed C. Wang (2025-11-06) reflection-symmetric 5-layer prefix (16-channel Van
    Voorhis + 12-channel pruned prefix) + greedy layer 6 (beam width 64) + MiniSat
    layers 7..13, yielding depth-13 networks for `n = 28` (159 comparators) and `n = 27`
    (152 comparators).
  - Keenable `search_web_pages` (`published_after: 2025-01-01`) `"new sorting network depth or size upper bound record 2025 2026 channels SAT SorterHunter"` and `"sorting network" "bertdobbelaere" OR "SorterHunter" OR "leapsinbounds" OR "zerothesis" 2025 2026 record depth size`:
    - Checked `https://leapsinbounds.org/constants/sorting-network-depth-27` and
      `sorting-network-depth-28` (both list `<= 13`, Wang25, matching Dobbelaere's table).
    - Checked `https://zerothesis.com/challenges/sorting-network-depth` (lists best-known
      depths for `n = 18..24` from Dobbelaere's table, no newer depth records).
    - Found T. S. Tomar (2026-12-04, Zenodo `https://zenodo.org/records/24845910`),
      "Sorting networks on 13 to 20 inputs need 45, 50, 55, 60, 66, 71, 76 and 81
      comparators": improves *size lower bounds* (`S(13)=45`, `S(16)=60`, `S(18) >= 71`,
      `S(19) >= 76`, `S(20) >= 81`), no upper-bound change for `n = 18..40`.
    - Found asymptotic `O(N log N)` papers (`hexagonmath.org/2612.03801v1`, `2612.03792v1`,
      `2612.02561v1`, Dec 2026) improving large-`N` bounds (`N = 256`, `2^20`, etc.), no
      change for `n = 18..40`.
- **Sources opened (read 2026-12-13 and re-verified live 2026-12-21):**
  - C. Wang, "Depth-13 Sorting Networks for 28 Channels", arXiv:2511.04107v2 (2025-11-06;
    read 2026-12-21). Reflection-symmetric search: a 16-channel and a 12-channel 5-layer
    prefix, greedy layer 6 (top 64), MiniSat for layers 7 to 13. Under 20 minutes on a
    Mac mini M2 with 16 GB. Reports no improvement for `n = 18`, and says the bounds for
    18, 27 and 28 "might not be tight".
  - B. Dobbelaere, "Smallest and fastest sorting networks for a given number of inputs",
    `https://bertdobbelaere.github.io/sorting_networks_extended.html` and
    `sorting_networks.html` (page updated `Sat Dec 19 12:57:40 2026`; read live
    2026-12-21). Depth proven optimal for `n <= 17` (`n = 13..16` depth 9 [BZ14], `n = 17`
    depth 10 [CCEMS16]); for `18 <= n <= 40` only the depth lower bound 10 is proven.
    Size optimality proven for `n <= 12` in Dobbelaere's table (and `n = 13, 16` in
    Tomar 2026 preprint above). The author invites improvements.
  - T. S. Tomar, "Sorting networks on 13 to 20 inputs need 45, 50, 55, 60, 66, 71, 76 and
    81 comparators", Zenodo record 24845910 (2026-12-04; abstract/snippet read 2026-12-21).
  - T. Akiba, "Shallower sorting networks for 35, 36, 45, and 49 inputs",
    https://hexagonmath.org/2612.05752v1 (posted 2026-12-22, unrefereed; read in full
    2026-12-23). Theorem 1.1: D(35) <= 15 (234 comparators), D(36) <= 15 (243), D(45) <= 17 (343)
    and D(49) <= 18 (387). Dobbelaere's page, read again 2026-12-23, does not list them yet. The
    n = 35 network passes `verify.py`; both were checked by the separate checker
    `docs/review-d/sorting_network_depth_check.py` (RESULT.md, review).
- **What is known (Dobbelaere's live table, updated 2026-12-19, read 2026-12-21 and unchanged on
  2026-12-23, with Akiba's two networks added; best `(size, depth)` Pareto pairs):**
  n = 18: (77, 12), (78, 11); 19: (85, 12), (87, 11);
  20: (91, 12), (93, 11); 21: (99, 15), (100, 12); 22: (106, 13), (107, 12);
  23: (114, 14), (115, 13), (116, 12); 24: (120, 13), (122, 12);
  25: (130, 15), (131, 13); 26: (138, 15), (139, 14), (141, 13);
  27: (147, 16), (148, 14), (152, 13); 28: (155, 14), (159, 13);
  29: (164, 15), (165, 14); 30: (172, 14); 31: (180, 14); 32: (185, 14);
  33: (199, 15); 34: (209, 16), (213, 15); 35: (220, 16), (234, 15);
  36: (227, 18), (228, 16), (243, 15); 37: (240, 17), (243, 16); 38: (249, 18), (250, 17), (251, 16);
  39: (259, 17), (262, 16); 40: (265, 17), (269, 16). Depth lower bound 10 for all of
  these.
- **Verdict:** open. Any network beating a listed `(size, depth)` Pareto pair (strictly
  smaller depth than best listed, or strictly smaller size at or below a listed depth)
  would beat what we found; recheck the live table and new preprints before claiming, since both
  change.

## Target screen

- **Why this target:** finite, explicit witnesses checked exactly by the 0-1 principle, and a
  recent record (n = 27, 28) fell to 20 minutes of commodity compute, so other entries may be
  loose. Hardware sorters and SIMD sort kernels use these networks.
- **Best known and the gap:** depth: 10 versus 11..16 for n = 18..40; size: wide gaps (at
  n = 18, 71..77 if Tomar's preprint is right, whose bound we have not checked; 65..77 before it).
- **What would count:** a network with fewer layers than the listed best for some n, or fewer
  comparators at a listed depth. Partial: an exact reproduction of a listed network, and a
  recorded negative search (prefixes, symmetry, SAT budget per (n, d)).
- **First attack:** Wang's method moved to other n: reflection-symmetric prefixes from known
  small networks, greedy middle layers keeping the prefixes with the fewest distinct
  outputs, then a SAT solver for the last layers. Start with n = 25, 26 at depth 12 and
  n = 29..32 at depth 13. Each (n, d) is one agent's session.

## Plan

search.py builds prefixes, computes their output sets and calls a SAT solver; a found network
goes to result.json as a list of layers. verify.py re-reads it, checks the layers are disjoint
pairs and counts depth and size, and checks the 0-1 principle with bit-parallel Python ints
(one 2^n-bit int per channel, chunked by fixing top input bits for n > 28). A depth lower
bound (UNSAT) would need a checked DRAT/LRAT proof and is out of scope at first.
