# Sorting networks: new depth or size records for 18 to 40 channels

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
- **Sources opened (read 2026-12-13, through a fetch tool's summary):**
  - C. Wang, "Depth-13 Sorting Networks for 28 Channels", arXiv:2511.04107v2. Reflection-
    symmetric search: a 16-channel and a 12-channel 5-layer prefix, greedy layer 6, MiniSat
    for layers 7 to 13. Under 20 minutes on a Mac mini M2 with 16 GB. Reports no improvement
    for n = 18, and says the bounds for 18, 27 and 28 "might not be tight".
  - B. Dobbelaere, table above (no update date shown). Depth proven optimal for n ≤ 17
    (n = 13..16 depth 9 [BZ14], n = 17 depth 10 [CCEMS16]); for 18 ≤ n ≤ 40 only the lower
    bound 10. No size proven optimal for n ≥ 13. The author invites improvements.
- **What is known (from Dobbelaere's table, best (size, depth) pairs):** n = 18: (77, 12),
  (78, 11); 19: (85, 12), (87, 11); 20: (91, 12), (93, 11); 21: (99, 15), (100, 12);
  22: (106, 13), (107, 12); 23: (114, 14), (115, 13), (116, 12); 24: (120, 13), (122, 12);
  25: (130, 15), (131, 13); 26: (138, 15), (139, 14), (141, 13); 27: (147, 16), (148, 14),
  (152, 13); 28: (155, 14), (159, 13); 29: (164, 15), (165, 14); 30: (172, 14);
  31: (180, 14); 32: (185, 14); 33: (199, 15); 34: (209, 16), (213, 15); 35: (220, 16);
  36: (227, 18), (228, 16); 37: (240, 17), (243, 16); 38: (249, 18), (250, 17), (251, 16);
  39: (259, 17), (262, 16); 40: (265, 17), (269, 16). Depth lower bound 10 for all of these.
- **Verdict:** open. Any network beating a listed pair would be new; recheck the live table
  before claiming, since it changes.

## Target screen

- **Why this target:** finite, explicit witnesses checked exactly by the 0-1 principle, and a
  recent record (n = 27, 28) fell to 20 minutes of commodity compute, so other entries may be
  loose. Hardware sorters and SIMD sort kernels use these networks.
- **Best known and the gap:** depth: 10 versus 11..17 for n = 18..40; size: wide gaps (for
  example 65..77 at n = 18).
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
