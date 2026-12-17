# Result: Choice number of K_{7,n}: the 4-choosability threshold t_3(4)

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

t_3(4) <= 91: K_{7,91} is not 4-choosable, so ch(K_{7,n}) = 5 for 91 <= n <= 1450 (the upper
bound 5 for n < 1451 is from arXiv:2612.00371). Previous upper bound 122 (from K_{6,122}).
The lower bound stays at 33 (arXiv:2612.00371, ineq. (11)), so 33 <= t_3(4) <= 91.

The assignment (`result.json`): take K_{3,3} on six small-side vertices, double the edges of
one perfect matching, and give each vertex its 4 incident edges as colours; the seventh
small-side vertex gets 4 new colours. Its minimal hitting sets are a perfect matching plus one
colour of the seventh list (64, size 4, all forced onto the large side) or a 4-edge minimal
edge cover plus one colour of the seventh list (108, size 5). The large side is the 64 forced
sets plus 27 four-colour sets covering the 108 size-5 ones. Each 4-set lies in at most 4 of them, so 27 is the least possible for this family: 91 lists.

## How it was checked

- `uv run python problems/choice_threshold_k7n/verify.py` (exit 0, about 1 s): all 16,384
  colourings of the small side are tried, and each uses every colour of some large-side list.
  It does not use the covering criterion or any code from search.py.
- Controls in `controls/verify/`: the result with colours relabelled (good); one large-side
  list removed (two files), a repeated colour, six small-side lists, a five-colour list (bad).
- `uv run --with highspy python problems/choice_threshold_k7n/search.py` rebuilds result.json
  (HiGHS 1.x integer program, about 2 s, optimal for this family).

## Review

None yet; `partial` needs no receipt.

## Dead ends

- Canonical block family B_3 (4 disjoint blocks, 3 disjoint transversal centres): 60 forced
  sets + 44 = 104.
- `search.py --cores`: all 1,228 isomorphism classes of multigraph cores on 6 lists (degrees
  <= 4, unused slots private) with one private list; the minimum is 91, attained only by the
  core above; next values 96, 96, 96, 97.
- Simulated annealing over general 7-list families (any colour supports, 8 runs of 20,000 to
  40,000 moves, from B_3 and from random graph cores; local scripts, not committed): best 91,
  always a 6-list graph core of the same type.
- Not searched: all graph cores on 7 lists; families with colours shared by 3 or 4 lists
  beyond what the annealing reached. No lower-bound work yet: the exhaustive enumeration of
  admissible families has 568,965,183 labelled support patterns (counted by a C program),
  before symmetry.
