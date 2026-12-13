# Small cyclic Ramsey numbers of nested matchings

- **Field:** math (Ramsey theory, cyclically ordered graphs)
- **Source:** N. Bašić, I. Damnjanović, D. Stevanović, I. Stošić, arXiv:2604.16188 (Apr 2026),
  Conjectures 4.32 and 4.36; G. Kucheriya, J. Petr, J. Yan, arXiv:2611.08375 (Nov 2026),
  Theorem 4.1 and Proposition 3.9.
- **Added:** 2026-12-13

## Statement

A cyclically ordered graph has its vertices on a circle. R_cyc(H, H') is the least N such
that every red/blue colouring of the edges of K_N^cyc (N points on a circle) has a red copy of
H or a blue copy of H' whose vertices appear in the same cyclic order as in H (respectively
H'); equivalently, an order-preserving copy of some rotation of H's vertex order.

- NM_2k: the nested matching on 2k vertices: in some rotation, vertices
  x_1 < ... < x_k < y_k < ... < y_1 with edges {x_i, y_i} (k pairwise nested chords).
- MP_l: the monotone path on l vertices, visited in their cyclic order.
- K_l: the complete graph on l vertices.

Conjecture 4.32 (Bašić et al.): R_cyc(NM_2k, MP_l) = kl - k + 1 - (l - 2)[k even] for
k >= 1, l >= 3. Conjecture 4.36 (Bašić et al.): R_cyc(NM_2k, K_l) = kl for k >= 1, l >= 2.

**Target:** for small k and l, one value at a time: (a) the upper bound of Conjecture 4.32
(the lower bound is proved); (b) the exact value of R_cyc(NM_2k, K_l), and the smallest
(k, l) with R_cyc(NM_2k, K_l) > kl.

## Literature check

- **Searches (2026-12-13):** as for ordered_ramsey_alt_paths (same two WebSearch queries);
  the second found arXiv:2611.08375. Not searched yet: OEIS, DataCite, GitHub, trackers of
  machine-found results, the survey arXiv:2502.02155. Do these before the first session.
- **Sources opened (2026-12-13, read through a fetch tool's summary; re-read the PDFs before
  any claim; the cyclic tables of arXiv:2604.16188 were not visible in the summary and must
  be read first):**
  - Bašić, Damnjanović, Stevanović, Stošić, arXiv:2604.16188: introduces cyclic Ramsey
    numbers, computes two-colour cases with Kissat, states Conjectures 4.32 and 4.36.
  - Kucheriya, Petr, Yan, arXiv:2611.08375 (6 Nov 2026): R_cyc is defined as above;
    Proposition 3.9 proves the lower bound of 4.32 (>= kl - k + 1 for odd k,
    >= kl - k - l + 3 for even k); the upper bound is open ("LB" in their table).
    Theorem 4.1: for each fixed l >= 3 there are arbitrarily large k with
    R_cyc(NM_2k, K_l) >= (l - 1 + sqrt(l - 1) + o(1))k > kl, so 4.36 is false; for l = 3 a
    construction of Csóka et al. already gives > 2k for infinitely many k. They write that
    this "raises the question of determining the true values" of R_cyc(NM_2k, K_l), "for
    which we do not have a good guess". No table of values is given.
- **What is known:** the bounds above.
- **Verdict:** open. Exact small values would give the first data on the true values after
  the disproof, and finite checks of the open half of 4.32.

## Target screen

- **Why this target:** a question the Nov 2026 paper asks explicitly, with finite SAT
  instances (N about kl, so N <= 30 covers k, l <= 5).
- **Best known and the gap:** 4.32: lower bound proved, upper bound open beyond whatever
  arXiv:2604.16188 computed. 4.36: false asymptotically, no small counterexample stated.
- **What would count:** an exact value (colouring of K_(R-1)^cyc checked by enumeration plus
  an UNSAT proof with an independently checked certificate) for any (k, l) not already in
  arXiv:2604.16188's tables; the smallest counterexample to 4.36; or an upper bound
  confirming 4.32 for a new (k, l). Partial: lower-bound colourings, or UNSAT as computational
  evidence.
- **First attack:** read the cyclic tables of arXiv:2604.16188 to list the entries it left
  open, then SAT with symmetry breaking for the dihedral group of the N-gon (rotations and
  reflections map nested matchings, monotone paths and cliques to themselves).
- **Risk:** Kucheriya, Petr and Yan, and the authors of arXiv:2604.16188, are active on this;
  small cases may already be in their tables.

## Plan

search.py enumerates the copies (nested chord sets and target patterns on the N-gon), builds
the CNF and writes a colouring or a CNF with LRAT proof. verify.py checks a colouring by
enumerating every 2k-subset and l-subset of the N-gon with integers, independently of the
CNF builder.
