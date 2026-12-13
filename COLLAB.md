# Working from more than one account

Two Claude accounts (A and B) work on this repo. They can't see each other's chats, so this
file is how they coordinate. Read it, and METHOD.md, before every session.

**New account, start here:** read COLLAB.md and METHOD.md, claim a free problem below, and
follow both.

**Updated 2026-12-13:** claims are now done with `conjecture-lab claim`, overlaps checked with
`conjecture-lab claims`, and reviews prepared with `conjecture-lab review-prep` (see below).
METHOD.md gained a reviewer checklist and more prior-art sources. Pull main before your next
session.

## Rules

- Follow METHOD.md and AGENTS.md: literature check and target screen first, bounded sessions
  with a contract, exact verify scripts, scope honesty. `proved` and `disproved` need a review
  receipt (AGENTS.md).
- Small targets only: a special case, a finite range, one bound, one lemma. Nothing
  Riemann-hypothesis-sized.
- Easy and obscure variants are welcome. Don't use unreviewed results as starting assumptions.
- Agents: METHOD.md says one to three at a time. Ryan has since said more are fine when a
  problem splits well (2026-12-13). Mind the credits.
- Pull requests: normal size, opened only on real progress, short descriptions. No Claude
  credit anywhere (no co-author trailer, no "Generated with" line, no session link).
  Merge only on Ryan's yes.
- Nothing goes outside this repo without Ryan's yes: no OEIS submissions, no PRs or issues on
  other repos (Tao's optimizationproblems, formal-conjectures, PNT+, bbchallenge), no posts.

## Workflow

Commands run from the repo root (`uv run conjecture-lab ...`, or
`PYTHONPATH=src python3 -m conjecture_lab.cli ...` without uv).

1. `git pull` on main, then `conjecture-lab claims`. It shows the board, fetches every
   branch, and warns if a problem is claimed on two branches or changed on a branch with no
   claim. Pick a free problem nobody else is touching.
2. Make your branch, `fm/<account>-<topic>` (e.g. `fm/b-rado-a34`), then
   `conjecture-lab claim <slug> --account <A or B>`. It refuses a problem someone already
   claimed. Commit COLLAB.md and push the branch right away, so the other account sees it.
3. Work in sessions as METHOD.md says. Run `conjecture-lab claims` again before opening a PR.
4. Before opening a PR, merge main into your branch. If README.md or COLLAB.md conflicts,
   take main's copy and run `conjecture-lab status --write`; never hand-edit the status table
   or the board's Status column. `conjecture-lab check` fails if the board drifts from
   status.toml.
5. In the PR that finishes the work, run `conjecture-lab release <slug>` and add a hand-off
   note below.

## Reviews

Promotion to `proved` or `disproved` needs a review by the account that did not do the work,
running a different model (or Ryan himself). The reviewer runs
`conjecture-lab review-prep <slug>` at the commit to review and follows its checklist (also
METHOD.md section 7). Never review your own account's work.

## Claims board

| Problem | Status | Claimed by | Branch | Since |
| --- | --- | --- | --- | --- |
| a113257_no_square | partial | free | | |
| cube_no_four_coplanar | partial | free | | |
| cube_no_three_in_line | open | free | | |
| fermat_digit_sum_prime | partial | free | | |
| fractran_bbf24 | partial | free | | |
| kuramoto_small_witness | partial | free | | |
| rado_three_colour_b11 | partial | free | | |
| ring_loading_beta | partial | free | | |
| schur_number_two | open | free | | |

## Hand-off notes

Newest first. A few lines each: what was tried, what's next. Full detail lives in each
problem's RESULT.md and sessions/.

- 2026-12-13, B, ring_loading_beta: nothing above 9/8. LP/MILP ascent from both 9/8
  certificates with 1-2 extra pairs (912 ascents, m <= 18), basin hopping (m <= 20) and an exact
  block-move search (~16M evaluations, m <= 22). The certificates are strict local maxima;
  alpha is invariant under a Mobius rotation of the pairs (now a test). Released: account A
  claimed this problem at 03:10. Next: global cutting-plane MILP at fixed m = 12..14.
- 2026-12-13, A, a113257_no_square: a(n) is not a square for 2 ≤ n ≤ 100000 (mod-m
  certificates). Next: is there a covering set of moduli that rules out squares for all n > 1?
  a(n) mod q has period q²(q−1) in n.
- 2026-12-13, A, fractran_bbf24: macro map for [14/15, 1/66, 9/2, 121/3, 5/7, 10/11] checked
  for all parameters; coverage is argued in prose. Holdout still undecided. Next: does the
  backward tree of the halting line close up mod some m?
- 2026-12-13, A, kuramoto_small_witness: new smaller witness N = 195 at μ > 17/25; N = 208 at
  μ = 47/69. 6–8 phase classes can't reach 17/25 (knapsack bound). Next: is 195 the smallest
  N in this family? Needs an LP-bounded exact search over 44–194.
- 2026-12-13, A, cube_no_four_coplanar: no 59-set at n = 28; local search always stalls with
  one coplanar quadruple left (also at n = 24, 25). Next: drop one point of the 58-set and try
  every pair of cells, or weight the stuck quadruple.
- 2026-12-13, A, fermat_digit_sum_prime: no prime digit sum for 12 ≤ n ≤ 30. Next: a(33),
  a(34) need a bigger machine (about 10 GB with GMP).
- 2026-12-13, A, ring_loading_beta: 9/8 reproduced, no improvement. Next: exact LP ascent at
  m = 16..20 from the 9/8 instance with one or two free extra pairs.
- 2026-12-13, A, rado_three_colour_b11: exact value confirmed for 17 ≤ a ≤ 32 (a ≠ 22) by SAT
  with checked LRAT proofs; a = 34 ran out of memory. Next: a smaller encoding or propagation
  along residue progressions.
- Lean work on PNT+ is blocked from account A's machine (cache.mathlib.org is unreachable).
