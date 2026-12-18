# Result: Choice number of K_{8,n}: the 6-choosability threshold t_2(6)

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

t_2(6) = 21038: K_{8,n} is 6-choosable exactly when n < 21038, so ch(K_{8,n}) >= 7 if and
only if n >= 21038. This is Conjecture 8.1 of arXiv:2612.00371 at l = 6 (canonical
optimality, t_2(6) = U_2(6)). The upper bound is the paper's canonical family (Theorem 3.2);
the lower bound is new here and uses the paper's Theorems 2.2, 4.2, 7.3 and 7.6 as published
and cited, together with the three finite sweeps below. The claim is `partial` until a review
receipt exists (METHOD.md, section 6).

**Upper bound** (`result.json`): the small side is the canonical family F_0 (six disjoint
blocks of 6 colours and two disjoint transversals of them); the large side is its 19,502 forced
6-sets (block transversals meeting both transversals) plus 1,536 further 6-sets from an
integer program: 21,038 lists.

**Lower bound.** By Theorems 7.3 and 7.6 a family attaining t_2(6) has one non-trivial
intersection component, of type C, T or S, and cov >= 6^6 W always (Theorem 2.2).

- Type C (two lists A, D over six pairwise disjoint lists): 13,957 configurations (multisets
  of six triples (|A∩B_i|, |D∩B_i|, |A∩D∩B_i|), common outside multiplicity j, with
  sum|A∩B_i| <= sum|D∩B_i|). All but 6 have 6^6 W >= 21038 by eq. (18). The 6 (5 up to swapping
  A and D) have integer dual certificates in `certificates.json.gz`:

  | configuration (u,v,g) of the six lists, j = 0 | 6^6 W | h_6 | certified cov >= |
  | --- | ---: | ---: | ---: |
  | (1,1,0)^6 (the canonical F_0) | 20526 | 19502 | 21038 |
  | (0,1,0), (1,1,0)^5 | 20739.33 | 17401 | 21038 |
  | (0,1,0), (1,0,0), (1,1,0)^4 | 20917.11 | 15556 | 21294 |
  | (0,1,0), (1,1,0)^4, (2,1,0) | 20937.67 | 19871 | 21151 |
  | (0,0,0), (1,1,0)^5 | 20952.67 | 15300 | 21038 |

- Type T (a centre over a triangle and four disjoint lists): 13,510 configurations; minimum
  6^6 W = 87725/4 = 21931.25 by identity (25), so cov >= 21932.
- Type S (component on at most 5 lists, at least 3 isolated lists; cov = 6^6 W of the
  component by Theorem 4.2): 1,122,945 support vectors; minimum 6^6 W = 21972 (the complete
  graph K_5 with one shared colour per pair and two private colours per list). This matches the
  count and minimum in the paper's archive log ("best cov 21972 (1122945 admissible core
  vectors)").

So every admissible 8-list family has cov >= 21038, and t_2(6) = 21038.

Two non-canonical type C families also have LP bound exactly 21038: (0,1,0),(1,1,0)^5 and
(0,0,0),(1,1,0)^5. Their exact covering numbers are not computed (integer programs stopped
with incumbents 21087 and above), so uniqueness of the extremal family is not settled.

## How it was checked

- `uv run python problems/choice_threshold_k8n/verify.py` (exit 0, a few minutes). Own code
  throughout, no solver:
  - all 6^8 colourings of the small side, each containing a large-side list (upper bound,
    from the data alone);
  - the type C sweep with eq. (18) re-derived, checked against direct minimal-hitting-set
    counts on 20 configurations including every survivor, and the survivor set compared with
    the certified set;
  - each certificate: the family's configuration, its minimal hitting sets recomputed, weights
    only on minimal hitting sets of size > 6, every 6-set's load at most the capacity, and
    h_6 + ceil(total / capacity) >= 21038;
  - the type T sweep with w and v from direct counts and identity (25) checked against direct
    counts on every 487th configuration (28 configurations);
  - the type S sweep from scratch (supports, minimal covers, numpy evaluation).
- Controls in `controls/verify/`: the assignment with colours relabelled and one certificate
  (good); a large-side list removed, a 5-colour list, a certificate weight raised past the
  capacity, a certificate family with the wrong configuration (bad).
- `uv run --with highspy python problems/choice_threshold_k8n/search.py` rebuilds both data
  files (HiGHS 1.x; about 10 minutes, mostly the type C LPs).

## Review

None yet. `proved` needs a review receipt from a different reviewer on a different model, or a
person. A reviewer should in particular re-check that Theorems 7.3 and 7.6 of arXiv:2612.00371
apply at l = 6 as used (Table 3, row l = 6) and that the type C and T parametrisations cover
every family of those types.

## Dead ends

- Simulated annealing on the weight bound over general 8-list families (colours in any number
  of lists, 4 runs of 60,000 to 80,000 moves; local scripts, not committed): the lowest weight
  found is the canonical 20526, and every family found with 6^6 W < 21038 is one of the type C
  survivors above.
