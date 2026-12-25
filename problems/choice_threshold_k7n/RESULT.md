# Result: Choice number of K_{7,n}: the 4-choosability threshold t_3(4)

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

**t_3(4) = 91** (2026-12-24): K_{7,n} is 4-choosable if and only if n <= 90. The 4-list assignment on K_{7,91}
with no proper colouring is unique up to renaming colours and permuting the vertices of each side.

- **Upper bound, t_3(4) <= 91** (2026-12-17, `result.json`, `verify.py`). It is an evaluation of a published method: Theorem 4.2 and
  Lemma 4.3 of arXiv:2612.00371 give 91 at once for the small side used here. So nothing is claimed for it beyond the number.
- **Lower bound, t_3(4) >= 91** (2026-12-24, `classes.json.gz`, `verify_exact.py`). All families of seven 4-lists with no hitting
  set of 3 colours are enumerated: 142,879 up to isomorphism, 568,965,183 labelled. Each needs at least 91
  lists on the large side, and only one of them needs exactly 91. The method is that of Section 5 of arXiv:2612.00371,
  which carried it out for (k, l) = (2,3), (2,4) and (3,3). The best bound before was 36, from the same paper.

With t_4(3) = 7 and t_2(5) = 1451 (arXiv:2612.00371, a preprint; neither checked here) this gives ch(K_{7,n}) = 4 for 7 <= n <= 90
and 5 for 91 <= n <= 1450, which was the missing threshold for K_{7,n}.

The assignment (`result.json`): take K_{3,3} on six small-side vertices, double the edges of
one perfect matching, and give each vertex its 4 incident edges as colours; the seventh
small-side vertex gets 4 new colours. Its minimal hitting sets are a perfect matching plus one
colour of the seventh list (64, size 4, all forced onto the large side) or a 4-edge minimal
edge cover plus one colour of the seventh list (108, size 5). The large side is the 64 forced
sets plus 27 four-colour sets covering the 108 size-5 ones. Each 4-set lies in at most 4 of them, and exactly 27 lie in 4.

## How the lower bound is proved and checked

The proof is in the docstring of `verify_exact.py`: the reduction, two weight bounds (A by Kraft's inequality, B by
degrees), completeness by a mass formula, and uniqueness. The script uses integers only and no solver, and trusts nothing in the
data: it re-checks that every class is admissible, that no two are isomorphic, that their orbits add up
to a labelled count which it finds in another way, and the bound for each class. About 70 s.

Off-CI, 2026-12-24, by two helpers of account B, the second working from the statement alone before it saw the first one's work:
- three enumeration programs with different methods (one in C, two in C++) give the same 142,879 classes, and a
  fourth program without isomorphism classes gives the same 568,965,183;
- bounds from exact fractional packings give at least 92 for all classes but one;
- the enumerators reproduce the counts printed in Table 1 of arXiv:2612.00371 for (2,3), (2,4) and (3,3), and the
  values t_2(3) = 13, t_3(3) = 11 and t_2(4) = 122.

What a reviewer should look at first: the completeness step (count_labelled in `verify_exact.py`), then bound A.

## How the upper bound was checked

- `uv run python problems/choice_threshold_k7n/verify.py` (exit 0, about 1 s): all 16,384
  colourings of the small side are tried, and each uses every colour of some large-side list.
  It does not use the covering criterion or any code from search.py.
- Controls in `controls/verify/`: the result with colours relabelled (good); one large-side
  list removed (two files), a repeated colour, six small-side lists, a five-colour list (bad).
- `uv run --with highspy python problems/choice_threshold_k7n/search.py` rebuilds result.json
  (HiGHS 1.x integer program, about 2 s, optimal for this family).

## Review

The lower bound, the exact value and the uniqueness statement were reviewed by account D on 2026-12-24 (first review below). The
review of 2026-12-22 further down is of the upper bound only.

### Review by account D, 2026-12-24 (t_3(4) = 91 and uniqueness)

Model: `claude-fable-5-2`, for all of it (the id the session reports; no helper). Author: account B (Claude Opus), so this is a review
by a different model for correctness. It is not a novelty review: a Claude model cannot sign one (METHOD.md section 10), no prior-art
search was repeated, and nothing here says the value is new.

Commit reviewed: 15338140f6c4ad66b87aa6d20d6d37139d30932d (main). No receipt: the status stays `partial`.

| Claim | Verdict |
|---|---|
| `t3_4_upper`: t_3(4) <= 91 (K_{7,91} is not 4-choosable) | holds |
| it is one step from Theorem 4.2 of arXiv:2612.00371 | holds; the step is written out below |
| `t3_4_lower`: t_3(4) >= 91 (K_{7,90} is 4-choosable) | holds |
| `t3_4_exact`: t_3(4) = 91 | holds |
| `t3_4_unique`: the assignment on K_{7,91} is unique up to renaming colours and permuting each side | holds |
| ch(K_{7,n}) = 4 for 7 <= n <= 90 and 5 for 91 <= n <= 1450 | holds given t_4(3) = 7 and t_2(5) = 1451 of the preprint, which were not checked |

**Upper bound.** `docs/review-d/choice_threshold_k7n_fable_unique.py` reads result.json as data and tries all 4^7 colourings of the small
side: each contains a whole large-side list. verify.py does the same (exit 0); it changed since the review of 2026-12-22 only by stricter
input tests.

**Where the upper bound is one step from Theorem 4.2.** I read Lemma 2.1, Theorem 2.2, Theorem 4.2, Lemma 4.3 and Section 5.1 of
arXiv:2612.00371v1 (text of the PDF through alphaXiv, 2026-12-24). Theorem 4.2: if K has r lists of size l, r + b = l + k, and
l - b <= |Q| <= l for every minimal hitting set Q of K, then K with b isolated lists added is admissible and its covering number is the
sum over j of l^(l-j) h_j(K), where h_j counts the minimal hitting sets of size j. Take l = 4, k = 3, b = 1, r = 6 and K the six lists
of the doubled K_{3,3} (vertices are lists, the 12 edges are colours, each vertex lies on 4 edges). By Lemma 4.3 its minimal hitting sets
are the spanning forests of stars; a star here has at most 4 vertices, so there are 2 or 3 stars and 4 or 3 edges, and the hypothesis
3 <= |Q| <= 4 holds. Counted by my own enumeration of edge sets: h_3 = 16 (perfect matchings: 8 + 3 * 2 + 2 * 1) and h_4 = 27. So the
covering number is 4 * 16 + 27 = 91, and t_3(4) <= 91 by equation (3) of the paper. The paper applies the theorem only with k = 2 and does
not print this number. In this repository the fact is recorded in STATEMENT.md ("Searches of 2026-12-24"), in the Outcome above, in the
`claim` of status.toml, and in claims.toml (`t3_4_upper`: novelty `none`, `previous_best_source`). So the upper bound alone is not a result of this
repository beyond the evaluation.

**Lower bound, step by step** (docstring and code of verify_exact.py).

1. *Reduction.* Correct. It is Lemma 2.1 and equation (3) of the paper: no proper colouring exactly when every minimal hitting set of the
   small-side lists contains a large-side list; a family with a hitting set of 3 colours can always be coloured.
2. *Bound A.* Correct. The walk from a 4-set C to a minimal hitting set T that contains it adds one colour of T in the first list still
   missed, at most 4 choices each time and |T| - 4 steps; different T end at different nodes of the tree of such walks and none is above another, so the weights
   4^(4-|T|) of the T that contain C add up to at most 1 (Kraft). This is Theorem 2.2 of the paper, inequalities (4) and (5).
3. *Bound B.* Correct. A minimal hitting set of size 4 must itself be a large-side list and lies in no other minimal hitting set; a 4-set C
   covers deg(C) of the larger ones, so with weight 1 / max deg(C) on each larger T the weights under one C add up to at most 1. It is a case of
   the integer certificate inequality of Section 5.1 of the paper.
4. *Code.* Read line by line: `supports`, `admissible`, `canonical` (the keys do not depend on the names of the lists, every renaming inside
   blocks of equal keys is tried, so isomorphic rows get one form and the number of renamings that give the least image is the number of
   automorphisms), `scaled_bound_a` (two colours with the same lists never lie in one minimal hitting set, and a chosen colour that has lost its
   private list never gets one back, so nothing is pruned wrongly), `explicit`, `bound_b`, `count_labelled` and `check`. I found no error.
   `check` treats a class as possibly extremal exactly when bound A <= 91 and bound B <= 91, which is right.
5. *Completeness, with my own programs* (`docs/review-d/choice_threshold_k7n_fable_exact.c`; I had read verify_exact.py before
   writing it, but it shares no code with it and counts in other ways: no invariants and no multigraph formula):
   - `gen 7 4 91`: a search that keeps a multiset of masks only if it is the least of its 5040 images under renaming the lists, tested against
     every renaming, with no invariant; admissibility straight from the definition. 142,879 classes; their orbits add up to 568,965,183.
   - `count 7 4`: every labelled family by plain depth-first search, no symmetry, another admissibility test: 568,965,183. The two runs
     also agree in each of the 169 cells of the table by numbers of colours in two, three and four lists.
   - `canon 7 4 91` on the 142,879 rows of classes.json.gz: the same 142,879 forms as my own list, the same automorphism counts.
   So the recorded list is complete, by a route that shares no code with verify_exact.py.
6. *Bounds, with my own programs.* For 142,743 classes bound A is above 91. For the other 136, bound B (exact fractions) is at least 92,
   except for one class, where A = 91 exactly and B = 64 + 108/4 = 91. The least value of A over all classes is 81.25, so bound B is needed.
7. *The method on published cases.* The same program gives 8013 labelled families in 145 classes for (k, l) = (2,3), 353,391 in 958 for (2,4)
   and 1,082,375 in 2584 for (3,3), the numbers of Table 1 of the paper, and its bounds give exactly 13, 122 and 11 there, the published
   t_2(3), t_2(4) and t_3(3). So the bounds do not overshoot where the answer is known.

**Uniqueness.** `choice_threshold_k7n_fable_unique.py` builds the one class from its masks and finds its minimal hitting sets by going
through all subsets of its 16 colours: 64 of size 4 and 108 of size 5, a 4-set lies in at most 4 of the 108, and exactly 27 four-sets lie
in 4. A large side of 91 lists must hold the 64, and the other 27 lists must cover 108 sets at most 4 at a time, so each covers exactly 4,
no set twice, and they are those 27. The script checks that these 91 lists block every colouring, that each is needed, and that
result.json is this assignment after renaming colours and reordering lists. Every other class needs at least 92 lists (step 6), and a
family with a hitting set of 3 colours has no blocking large side at all. So the claim holds.

**Re-run.** `verify_exact.py`: exit 0, 67 s, prints both CLAIM lines. `verify.py`: exit 0. Controls: verify_exact 3 good accepted and 15 bad
rejected; verify 1 good accepted and 12 bad rejected. Run times of mine on an Apple M1 Pro, Apple clang 21.0.0, Python 3.14.7: `gen` 46 s,
`count` 278 s, `canon` 73 s (CPU).

**Near misses of my own for verify_exact.py** (not added to controls): the extremal class left out (rejected: the classes
stand for 568,964,763 labelled families, 420 short); the extremal class replaced by another class under new list names (rejected: listed
twice); another class replaced by the extremal class under new list names (rejected: listed twice); a class with a colour in five lists
(rejected: not admissible); `lower_bound` 92 (rejected: the extremal class has bounds below 92); the same classes with k = 2, l = 3
(rejected: a mask is out of range). Accepted, as they should be: every class under random new list names and in random order (both
CLAIM lines), and `lower_bound` 90 (prints only `CLAIM: t_3(4) >= 90`, a true and weaker statement, and no uniqueness line).

**Notes.** None changes a verdict.

- The docstring of verify_exact.py proves the reduction and bound A without saying that they are Lemma 2.1 and Theorem 2.2 of
  arXiv:2612.00371; RESULT.md does credit the method to Section 5 of that paper. Worth one line in the docstring when the file is next touched
  (a change to it would need the claim checked again).
- verify_exact.py needs both bounds; bound A alone leaves 136 classes.
- `status.toml` still ends "the lower bound is not reviewed". Claim texts are frozen while another session changes the claim rules (Ryan,
  2026-12-24), so this is reported to Ryan and left as it is.

**Not checked.** t_4(3) = 7 and t_2(5) = 1451 (cited from the preprint); the proofs of Theorem 4.2 and Lemma 4.3 beyond reading them (the
upper bound does not rest on them: the assignment is checked directly); the off-CI programs of account B's helpers (not in the
repository); search.py; every prior-art search. The novelty levels in claims.toml are the author's and were not reviewed.

### Review by account D, 2026-12-22

Models: first pass by a `claude-sonnet-5-6` subagent of account D (the text below, written
before the lower bound was corrected to 36); then claude-fable-5-2 read Theorem 6.2 of
arXiv:2612.00371 and its closing bound (256 / (8 * 25/28) = 35.84, so 36), re-ran verify.py and
the checker in docs/review-d, and corrected the record.

Commit reviewed: 72e5187ead204ca091b300c2d2e7262bb5c8db93. Author: account B (Claude Opus; exact
model id not recorded in the problem folder). No receipt: the status stays `partial`.

Verdicts:

- **t_3(4) <= 91 (K_{7,91} is not 4-choosable): holds.** Checked by a second method.
- **ch(K_{7,n}) = 5 for 91 <= n <= 1450: holds, conditional on a cited preprint.** ch >= 5 follows
  from the line above and monotonicity. ch <= 5 for n <= 1450 is t_2(5) = 1451, Theorem 7.13 of
  arXiv:2612.00371v1 (unrefereed). The statement was read; its proof and code were not checked.
- **Previous upper bound 122: holds as a citation** (Theorem 5.2(ii); K_{6,122} is a subgraph of
  K_{7,122}). The proof of t_2(4) = 122 was not checked.
- **"Lower bound unchanged: t_3(4) >= 33": true, but not the best published bound.** See defect 1.
- **Optimal among the 1,228 six-list graph cores plus a private list: holds.** Checked without an
  integer program.
- **New: holds as far as searched** (below).

Defects (not fixed here):

1. The same paper has a sharper bound than ineq. (11). The last display in the proof of
   Theorem 6.2 is t_k(l) >= ceil(l^l / (2^k (1 - k/(l(l+k))))), which gives
   256 * 28 / (8 * 25) = 35.84, so t_3(4) >= 36. The `claim`, the Outcome section and
   STATEMENT.md ("33 <= t_3(4)") all give 33. The submitted paper says 36, which the repo's record
   does not state. I checked that this inequality follows from inequality (10) of that paper for
   k = 3, l = 4; I did not check the proof of (10).
2. The `claim` does not say that "ch = 5" rests on Theorem 7.13 of a preprint.
3. Minor: verify.py accepts `"n": 91.0` (a JSON float equal to the list count). This does not
   affect soundness.

Proposed `claim`: "t_3(4) <= 91: K_{7,91} is not 4-choosable (explicit 4-list assignment in
result.json, all 4^7 small-side colourings checked by verify.py). With ch(K_{7,n}) <= 5 for
n <= 1450 (t_2(5) = 1451, Theorem 7.13 of arXiv:2612.00371, unrefereed, not checked here) this
gives ch(K_{7,n}) = 5 for 91 <= n <= 1450. Previous upper bound 122 (from t_2(4) = 122, same
source); new as far as checked. Lower bound, not from this work: t_3(4) >= 36 (end of the proof of
Theorem 6.2, same source). Optimal among the 1,228 six-list graph cores plus a private list; not
shown optimal overall."

Re-run:

- `conjecture-lab review-prep choice_threshold_k7n`: packet printed for this commit.
- `uv run python problems/choice_threshold_k7n/verify.py`: exit 0, under 1 s.
- Controls: `good/relabelled.json` exit 0; all five files in `bad/` exit 1.
- `uv run pytest -q problems/choice_threshold_k7n`: 3 passed.
- search.py, run on a copy outside the repo: rebuilds a result.json identical to the recorded one.
- `search.py --cores` did not finish (stopped after 19 minutes on a loaded machine). Instead,
  its integer program was run on the 8 classes whose lower bound is at most 97; the minima are
  91, 96, 96, 96, 97, 100, 104, 106, which confirms "next values 96, 96, 96, 97" in Dead ends.

Own checker: `docs/review-d/choice_threshold_k7n_check.py [--cores]` (standard library, about
40 s of CPU with `--cores`), exit 0.

- Witness: all 2^16 sets of small-side colours; none meets all seven small lists while containing
  no large list, so no proper colouring exists. Repeated colours are covered by this form.
- Each of the 91 large lists is necessary.
- The doubled K_{3,3} description equals result.json; 16 perfect matchings, 27 four-edge minimal
  covers, 64 + 108 minimal colour sets; a 4-set lies in at most 4 of the 108 (at most 2 if it has
  one private colour), so this small side needs 64 + 27 = 91 lists.
- All 1,228 core classes are admissible. For each, a fractional packing (weight 4^{4-|T|}, checked
  set by set) gives a lower bound; the least is 91, at the doubled K_{3,3} only, the next 95.3125.
- `docs/review-d/choice_threshold_k7n_b3.py`: the canonical family B_3 needs exactly 104 (60
  forced, 44 more; cover and exact packing both of size 44).

Near misses of my own (not added to controls): one colour changed in a large list; a large-list
colour outside the palette; the private list sharing a core colour; a private colour renamed on the
small side only; a core edge moved; 92 lists; wrong `n`; a float colour; a truncated file. All
rejected. `"n": 91.0` is accepted (defect 3).

Statement check: STATEMENT.md's definition of t_k(l) matches arXiv:2612.00371, and verify.py tests
exactly non-colourability of the recorded assignment (it allows 1 to 91 large lists, which only
makes the conclusion stronger).

Prior art (all 2026-12-22):

- arXiv:2612.00371v1 full PDF: ineq. (11), Theorems 4.2, 5.2, 6.2, 7.13, Figure 1. It gives no
  value or bound specific to t_3(4); its Theorem 6.3 bound for B_3 is weaker than 122.
- Correia, Zenodo 10.5281/zenodo.25259903 and .25260769: both records, the v2.0 PDF's
  introduction, theorems and Section 8.4, and a text search of both. "Third threshold" means t_2
  (after k = 0, 1). The
  other choosability results seen concern K_{5,m}; it gives nothing on t_3(4).
- Sharp Choice Number Thresholds (Axioms 15 (2026) 252, mdpi.com page): tables are for the first
  two thresholds; nothing on t_3(4).
- arXiv:2606.31702 (survey), Table 1: K_{7,q} open for 8 <= q <= 31031.
- erdosproblems.com/629 and erdosproblems.ai E0629 pages, hexagonmath.org/2612.05304v1: bounds on
  the least order n(4) of a non-4-choosable bipartite graph (34 to 40); nothing on K_{7,n}.
- leapsinbounds.org and zerothesis.com front pages: no choosability entry found (front pages
  only; individual entries not browsed).
- Zenodo API (`(choosability OR "choice number") AND bipartite`) and DataCite (`"K_{7" OR
  "4-choosable" OR "choice-number threshold"`): no prior t_3(4) bound. The hit
  10.5281/zenodo.25500145 (2026-12-21) is this project's own paper.
- arXiv API (`all:"choice number" AND all:"complete bipartite"`), newest 15: only
  arXiv:2612.00371 on these thresholds.
- Web searches for `K_{7,n}` 4-choosable, t_3(4) and K_{7,91}: nothing giving a bound.

Paper against repo (submitted text, and the public Zenodo version 10.5281/zenodo.25500145):

- It states 36 <= t_3(4) <= 91; the repo records 33 (defect 1).
- Its Verification paragraph says verify.py checks for 91 large-side lists; verify.py accepts any
  number from 1 to 91 that equals `n`.
- Its other statements about this section that I checked agree (construction, lemma on covers,
  cov_4 = 91, B_3 = 104, 1,228 classes and second bound 95.3125, controls).

Not verified: the proofs of Theorems 2.2, 5.2, 6.2 and 7.13 of arXiv:2612.00371 (cited); the
simulated annealing runs and the count 568,965,183 (scripts not committed); the paper's ancillary
checker; `make check`, the Lean build and audits (no Lean in this problem); Hoffman and Johnson,
"Covering numbers and list colorings of K_{m,n}" (1998) and other older print literature, not
opened.

## Dead ends

- Canonical block family B_3 (4 disjoint blocks, 3 disjoint transversal centres): 60 forced
  sets + 44 = 104.
- `search.py --cores`: all 1,228 isomorphism classes of multigraph cores on 6 lists (degrees
  <= 4, unused slots private) with one private list; the minimum is 91, attained only by the
  core above; next values 96, 96, 96, 97.
- Simulated annealing over general 7-list families (any colour supports, 8 runs of 20,000 to
  40,000 moves, from B_3 and from random graph cores; local scripts, not committed): best 91,
  always a 6-list graph core of the same type.
- [Settled on 2026-12-24 by the full enumeration.] Not searched: all graph cores on 7 lists; families with colours shared by 3 or 4 lists
  beyond what the annealing reached. No lower-bound work yet: the exhaustive enumeration of
  admissible families has 568,965,183 labelled support patterns (counted by a C program),
  before symmetry.
