# Result: Cages n(6,9) and n(6,10)

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

**n(6,9) <= 3960 and n(6,10) <= 6480 (verified exactly), but not records.** They come from two
explicit 6-regular Cayley graphs (result.json):

| g | n | group | lower bound | House of Graphs record (2026-12-17) |
|---|---|---|---|---|
| 9 | 3960 | SL(2,11) x Z_3 | 938 | 3420 (Saint, Nov 2026) |
| 10 | 6480 | PSL(2,9) x Z_18 (bipartite) | 1563 | 4896 (Saint, Nov 2026) |

Table 2 of arXiv:2511.07247 (v3, 2026-11-30) lists "?" for both cells and DS16 v3 Table 6 leaves both
blank, which is what the first literature check relied on. The House of Graphs cage meta-directory,
read 2026-12-17, already had n(6,9) <= 3420 and n(6,10) <= 4896 from Saint, and 3422 and 6250 from
Taghiyev, both posted in Nov 2026. We missed it because House of Graphs was not checked. The graphs
here stay as checked examples; Saint's graphs were not re-checked here.

## How it was checked

- `python3 problems/cage_degree6_girth9_10/verify.py` (exit 0, about 10 s): rebuilds each graph from the
  group description and three generators using plain integers only (field arithmetic over GF(p^e)
  with a checked irreducible monic modulus), checks det = 1, six distinct non-identity generators,
  closure size = n, simple, symmetric, 6-regular, and computes the girth exactly by BFS from every
  vertex (cut off once a shorter cycle than the current best is impossible).
- Controls: 1 good, 10 bad (wrong girth, wrong n, det != 1, duplicate or missing generator, float
  entry, SL in place of PSL, reducible modulus, wrong cyclic factor, one z changed).
- `python3 problems/cage_degree6_girth9_10/search.py` compiles `cayley_search.c` and `cayley_gf.c`
  (gcc -O2) and reruns the two seeded searches, each under 2 s:
  `cayley_search 0 11 0 2000000 5 9 3` (SL(2,11) x Z_3, girth 9) and
  `cayley_gf 1 9 0 1000000 31 10 18 1 3 2 10` (PSL(2,9) x Z_18, odd z, girth 10).
  The search tests girth >= 9 by checking that all 937 reduced words of length <= 4 in the
  generators give distinct elements (and, for girth 10, that no reduced word of length 5 lands in
  that ball), then BFSes the generated subgroup for its order.

## Review

None yet.

**Second check, 2026-12-23 (account D, `claude-opus-5-6`).** The claims were checked again by
separately written code, `docs/review-d/second_checks.py`. It builds each Cayley graph from the
identity and finds the girth from that one vertex, which is enough because the group moves it to
every other. It also refuses a damaged copy of each. This is not a review of the statement or of the
literature check.

## Dead ends

- Girth 9 below 3960: random generating triples (600k trials each) over about 300 groups SL, PSL, GL
  over Z_N times Z_m; 20 to 30M trials each on SL(2,11) x Z_2, SL(2,7) x Z_{9,10,11}, SL(2,13),
  PSL(2,13) x Z_3, PSL(2,19), SL(2,9) x Z_5, SL(2,8) x Z_{6,7}, SL(2,5) x Z_{30,32}; PGL(2,13),
  PGL(2,17), PSL(2,19) with 0 to 6 involution generators; A7, S7, A5 x A5, S6 x Z5, AGL(1,p).
- Girth 10 below 6480: the same matrix families times Z_m up to order 7920 at 300k trials, with and
  without the bipartite (odd z) condition; SL(2,16) at 22M trials; PSL(2,9) x Z_m bipartite for
  m = 10..17 at 6M trials.
- Other graphs found on the way: girth 9 from SL(2,13) x Z_2 (4368), SL(2,17) (4896); girth 10 from
  SL(2,11) x Z_6 (7920).
- Observation: SL(2,q) with an extra cyclic factor did far better than PSL, PGL or S_n of the same
  order, and random Cayley search seems to bottom out near 4 times the Moore bound. Next: voltage
  lifts of small girth-6 or girth-8 graphs, or excision from the (6,12) generalized hexagon graph
  on 7812 vertices for g = 10.
