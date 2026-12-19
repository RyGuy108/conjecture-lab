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

Two non-canonical type C families also have LP bound exactly 363671: (0,1,0),(1,1,0)^6 and
(0,0,0),(1,1,0)^6 (the same two shapes as at l = 6). Their exact covering numbers are not
computed, so uniqueness of the extremal family is not settled.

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
- Controls in `controls/verify/`: the assignment with colours relabelled and the canonical
  certificate (good); a large-side list removed, a 5-colour list, a certificate with capacity
  one below its worst load, a certificate with half its weights dropped, a certificate with the
  wrong configuration (bad). In `controls/verify_types/`: the minimising type T configuration
  with its value (good); the same with a wrong value, and a non-configuration (bad).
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
