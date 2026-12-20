# Result: Choice number of K_{9,n}: the 7-choosability threshold t_2(7)

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

**Literature recheck 2026-12-19:** see STATEMENT.md and the claim in status.toml, which
supersede the novelty statements below.

t_2(7) = 363671: K_{9,n} is 7-choosable exactly when n < 363671, so ch(K_{9,n}) >= 8 if and
only if n >= 363671. This is Conjecture 8.1 of arXiv:2612.00371 at l = 7 (canonical
optimality, t_2(7) = U_2(7) = N(7,2) + 7 * 5^5 = 341796 + 21875). The upper bound is the
paper's canonical family (Theorem 3.2) with an explicit completion; the lower bound is new here
and uses the paper's Theorems 2.2, 4.2, 7.3 and 7.6 as published and cited (all stated for
every l >= 3; Table 3 has a row for l = 7), together with the three finite sweeps below. The
paper itself only reached 7^7 / 4 <= t_2(7) <= 363671 at l = 7. The claim is `partial` until a
review receipt exists (METHOD.md, section 6). The pipeline is the one used for t_2(6) in
`choice_threshold_k8n`.

**Upper bound** (`assignment.json.gz`): the small side is the canonical family F_0 (seven
disjoint blocks of 7 colours and two disjoint transversals A = {a_i}, D = {d_i} of them); the
large side is its 341,796 forced 7-sets (block transversals meeting both A and D) plus, for each
block i, the 5^5 = 3,125 sets {a_i, d_i} together with one non-centre colour from each block
other than i and i+1 (mod 7): 21,875 further 7-sets, 363,671 lists in all. No integer program
is needed: every minimal hitting set of size 8 is {a_i, d_i} plus one non-centre colour from
each other block, and so contains one of these sets.

**Lower bound.** By Theorems 7.3 and 7.6 a family attaining t_2(7) has one non-trivial
intersection component, of type C, T or S, and cov >= 7^7 W always (Theorem 2.2).

- Type C (two lists A, D over seven pairwise disjoint lists): 56,720 configurations (multisets
  of seven triples (|A∩B_i|, |D∩B_i|, |A∩D∩B_i|), common outside multiplicity j, with
  sum|A∩B_i| <= sum|D∩B_i|). All but 6 have 7^7 W >= 363671 by eq. (18). The 6 (5 up to
  swapping A and D) have integer dual certificates in `certificates.json.gz`:

  | configuration (u,v,g) of the seven lists, j = 0 | 7^7 W | h_7 | certified cov >= |
  | --- | ---: | ---: | ---: |
  | (1,1,0)^7 (the canonical F_0) | 357421 | 341796 | 363671 |
  | (0,1,0), (1,1,0)^6 | 360099.57 | 310765 | 363671 |
  | (0,1,0), (1,0,0), (1,1,0)^5 | 362395.49 | 282859 | 366796 |
  | (0,1,0), (1,1,0)^5, (2,1,0) and its swap | 362518.43 | 346447 | 365197 |
  | (0,0,0), (1,1,0)^6 | 362778.14 | 279734 | 363671 |

  The surviving shapes are exactly those at l = 6, one block longer.
- Type T (a centre over a triangle and five disjoint lists): 43,834 configurations; minimum
  7^7 W = 18668253/49 = 380984.76 by identity (25).
- Type S (component on at most 5 lists, at least 4 isolated lists; cov = 7^7 W of the
  component by Theorem 4.2): 3,829,325 support vectors; minimum 7^7 W = 388423.

So every admissible 9-list family has cov >= 363671, and t_2(7) = 363671.

**Extremal families (added 2026-12-20): exactly three, up to isomorphism.** No type C
configuration has 7^7 W exactly 363671 (the next value above it is 365197; verify_dp.py), types T
and S stay above 380984, and the certificates put (0,1,0),(1,0,0),(1,1,0)^5 at >= 366796 and
(0,1,0),(1,1,0)^5,(2,1,0) at >= 365197. A type C family is fixed up to isomorphism by its
configuration, so the only candidates are the three with certified bound exactly 363671, and all
three attain it (`extremal.json.gz` holds a 363671-list assignment with no proper colouring for
each of the two new ones; F_0 is in `assignment.json.gz`). So the extremal family is not unique
at l = 7, with the same three shapes as at l = 6 (choice_threshold_k8n):

1. F_0: seven disjoint blocks and two disjoint transversals.
2. (0,1,0),(1,1,0)^6: A misses block 0 and takes an outside colour x instead (h_7 = 310765,
   50 colours). Its 345,342 MHS of size 8 are (I) {a_i, d_i} (i = 1..6) plus a non-centre colour
   of every other block, 112,500 sets, covered by dropping the block-0 colour: 6 * 5^5 = 18750
   sets, each in 6; and (II) x plus a transversal with no A-colour and at least one D-colour,
   232,842 sets, covered by dropping the block-0 colour when blocks 1..6 already hold a
   D-colour (6^6 - 5^6 = 31031 sets, each in 7) and otherwise, when the transversal is d_0 plus
   non-centre colours, by dropping the block-1 colour (5^5 = 3125 sets, each in 5). Total
   310765 + 18750 + 31031 + 3125 = 363671. (At l = 6 the LP happened to give a 0/1 optimum; at
   l = 7 this direct construction replaces it.)
3. (0,0,0),(1,1,0)^6: both transversals leave the same block, which becomes isolated
   (h_7 = 279734). Every MHS is T + {b}, b in the isolated block, T an MHS of the other eight
   lists: 39962 sets T of size 6 (forced, 279734), 80812 of size 7 (take T itself) and 15625 of
   size 8, a 5^6 grid covered by 3125 lines of 5. Total 279734 + 80812 + 3125 = 363671, as the
   general identity recorded in choice_threshold_k8n predicts.

Novelty: Correia's Zenodo record (see STATEMENT.md) says its abstract includes "a
classification of left families" for Problem 8.4 of arXiv:2612.00371; its PDF was not read here
(the record page was rate-limited on 2026-12-20), so this count may reproduce that
classification at l = 7. arXiv:2612.00371 proves uniqueness at l = 3, 4, 5 only.

## How it was checked

Two verify scripts, both own code with exact integer and Fraction arithmetic and no solver; the
lower bound needs both. Run times on a 4-core cloud machine.

- `uv run python problems/choice_threshold_k9n/verify.py` (exit 0, about 4 minutes):
  - every inclusion-minimal hitting set of the small side listed and checked to contain a
    large-side list (upper bound, from the data alone);
  - the type C sweep with eq. (18) re-derived, checked against direct minimal-hitting-set
    counts on a fixed sample of 5 configurations and on all 6 certified families, and the
    survivor set compared with the certified set;
  - each certificate: the family's configuration, its minimal hitting sets recomputed, weights
    only on minimal hitting sets of size > 7, every 7-set's load computed and at most the
    capacity, and h_7 + ceil(total / capacity) >= 363671.
- `uv run python problems/choice_threshold_k9n/verify_types.py` (exit 0, about 2 minutes): the
  type T sweep with w and v from direct counts and identity (25) checked against direct counts
  on every 8191st configuration (6 configurations), and the type S sweep from scratch.
- While building these, eq. (18) was also checked against direct counts on 11 further
  configurations spread through the list, including j = 1 and j = 2 cases (local runs, not part
  of the scripts).
- `uv run python problems/choice_threshold_k9n/verify_dp.py` (exit 0, about 35 s): a second,
  separately written check of the type C sweep. It computes 7^7 W for all 56,720
  configurations by a dynamic programme over the seven blocks (state: how many T-colours lie in
  A and in D, capped at 2, and which colours still need to be the only one in A or D), never
  using eq. (18); checks the DP against colour-level and class-level brute-force MHS counts on
  18 configurations (including j = 1, 2 and g >= 1) and the 6 certified families; checks that
  the survivors of 7^7 W < 363671 are exactly the certified set, that no configuration has 7^7 W
  exactly 363671, and that the minimum is 357421, only at F_0. In a local run (not committed)
  the DP agreed with eq. (18) on all 56,720 configurations.
- `uv run python problems/choice_threshold_k9n/verify_extremal.py` (exit 0, about 40 s): the
  three tied configurations and, for the two in `extremal.json.gz`, every MHS of the small side
  contains a large-side list (MHS code repeated so the script stands alone).
- `independent/allcolourings.c` (local run, not in CI): a brute force with no minimal hitting
  sets. For each of the 7^9 = 40,353,607 choices of one colour from each small-side list it
  checks that the chosen colours contain a large-side list. It passes on `assignment.json.gz`
  and on both families of `extremal.json.gz` (about 6 s each on a 4-core cloud machine:
  `gcc -O2 -o /tmp/ac problems/choice_threshold_k9n/independent/allcolourings.c && /tmp/ac
  FILE ...`, with each extremal family written out as its own assignment file), and fails with
  a printed colouring when one large-side list is removed.
- Controls in `controls/verify/`: the assignment with colours relabelled and the canonical
  certificate (good); a large-side list removed, a 5-colour list, a certificate with capacity
  one below its worst load, a certificate with half its weights dropped, a certificate with the
  wrong configuration (bad). In `controls/verify_types/`: the minimising type T configuration
  with its value (good); the same with a wrong value, and a non-configuration (bad). In
  `controls/verify_dp/`: four configurations with their exact 7^7 W, one in the swapped A/D
  orientation and one with j = 2 (good); F_0 off by 1/7, a float value, j too large, and
  sum u = 8 (bad). In `controls/verify_extremal/`: the isolated-block family's assignment (good);
  the one-off family's assignment with one list removed, once from the middle and once one of
  the 3125 lists through x and d_0 (bad).
- `uv run python problems/choice_threshold_k9n/search.py extremal` rebuilds `extremal.json.gz`
  (about 20 s, no solver).
- `uv run --with highspy python problems/choice_threshold_k9n/search.py` rebuilds all three
  data files (HiGHS 1.16.1; about 3 minutes, mostly the type C LPs over colour-class
  signatures).

## Review

None yet. `proved` needs a review receipt from a different reviewer on a different model, or a
person. A reviewer should in particular re-check that Theorems 7.3 and 7.6 of arXiv:2612.00371
apply at l = 7 as used (Table 3, row l = 7), that the type C and T parametrisations cover every
family of those types, and that the signature reduction in the certificates is sound (within a
colour class every permutation is an automorphism of the family, so constant weights on
signatures lose nothing; the verify script in any case checks every 7-set's load directly).

## Dead ends

- None at l = 7 beyond those recorded for l = 6 in `choice_threshold_k8n`. The paper's own
  restricted graph-core search at l = 7 gave 383131, well above the bound needed for types T
  and S, which agrees with the sweeps here.
