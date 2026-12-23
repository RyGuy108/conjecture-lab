# Fractran busy beaver BBf(24): deciding holdouts

- **Field:** math (computability; busy beaver for Fractran)
- **Source:** bbchallenge wiki, https://wiki.bbchallenge.org/wiki/BBf and
  https://wiki.bbchallenge.org/wiki/Fractran; holdout lists in int-y1/BBFractran (`holdout/`)
- **Added:** 2026-12-12

## Statement

Definitions (as on the wiki pages above, read 2026-12-12). A Fractran program is a list of
reduced positive fractions `[q0, ..., q(k-1)]`. A state is a positive integer `s`. Rule `qi`
applies to `s` if `s*qi` is an integer; one step replaces `s` by `s*q_i` for the least such
`i`. The program halts on `s` if no rule applies. Runtime from `s` is the number of steps
taken before reaching a state where it halts. Size of `a/b` is `Omega(a) + Omega(b)`
(prime factors with multiplicity); size of a program is `k + sum of rule sizes`. BBf(n) is
the largest runtime from start state `2` over all halting programs of size n.

Equivalently, in vector form: state = exponent vector `v in N^d` over the primes used; rule
`i` has vector `r_i = v(a_i) - v(b_i)` and applies iff `v + r_i >= 0` componentwise, i.e.
`v >= v(b_i)` (the denominator divides the state, since fractions are reduced).

**Target (decide holdouts).** For a program P on the official size-24 holdout list
`sz24_2117.txt` (int-y1/BBFractran, dated 6 Nov 2026), *decide* P: either

- (halting) give N and the halting state t with `2 ->N t` and no rule applying to t, or
- (non-halting) give a certificate that the run from 2 never reaches a state where no rule
  applies, checkable by exact finite reasoning.

The claim of this problem is about the specific programs listed in `result.json` only.
Deciding all 2117 would not by itself settle BBf(24) (one also needs the halting ones'
runtimes and the soundness of the enumeration).

Secondary: note whether any of the 13 BBf(23) holdouts (`sz23_13.txt`) is tractable.

## Literature check

- **Searches:** (2026-12-12) Fetched the wiki pages BBf and Fractran (WebFetch, the first
  100k of 120k characters of each); `wiki.bbchallenge.org` is not reachable by curl from this
  session. Downloaded via raw.githubusercontent.com from int-y1/BBFractran: `README.md`,
  `holdout/README.md`, `holdout/sz22_3.txt`, `holdout/sz23_13.txt`, `holdout/sz24_2117.txt`,
  `holdout/sz24_1096_eqv_2117_unofficial.txt`, `holdout/sz24_2002_hydra_unofficial.txt`,
  `holdout/champions.txt` into `~/dl-fractran_bbf24/` (sha256 recorded in
  RESULT.md). `holdout/sz23_13_unofficial.txt` (linked from the wiki) now returns 404; the
  holdout README says it was renamed to `sz23_13.txt` on 16 Oct 2026. GitHub API access to
  the repo is not enabled in this session, so commit dates were not checked.
  Refresh (2026-12-13, before the status change): re-downloaded `holdout/README.md` and
  `holdout/sz24_2117.txt` (raw.githubusercontent.com) to
  `~/dl-fractran_bbf24/refresh-2026-12-13/`. The list sha256 is unchanged
  (9c001dec...), it still has 2117 lines, and P is line 328. The README's newest size-24
  entry is still Nov 6, 2026. Web search `Fractran "14/15, 1/66, 9/2, 121/3, 5/7, 10/11"`
  returned only general Fractran pages (wiki Fractran and Fenrir pages, Wikipedia,
  MathWorld, esolangs, arXiv 0903.4366), none treating this program.
- **Sources (opened 2026-12-12):** bbchallenge wiki, "BBf" and "Fractran"; int-y1 (Jason
  Yuen), BBFractran repository, `holdout/README.md` and the list files above.
- **What is known:** BBf(21) = 31,957,632 (all holdouts proved, Lean, Mar 2026). BBf(22)
  has 3 holdouts (Fenrir family). BBf(23): 13 holdouts in `sz23_13.txt` (after Lean proofs
  from AI prompting; Aug 2026). BBf(24): champion bound > 1.714e(210914744116),
  `[2/15, 1/6, 441/2, 11/3, 25/7, 6/11]` (Jason Yuen, 30 Oct 2026); 2117 holdouts as of 6 Nov
  2026 after deciders ISV, PDLM, BP, simulation (shift-sim), 1DPC, NDPC, NDRPC and
  "Size 24 Progress Certificates" (all certificates Lean-checked per the README). The
  unofficial file `sz24_1096_eqv_2117_unofficial.txt` groups the 2117 into 1096 classes
  with equal halting status; `sz24_2002_hydra_unofficial.txt` flags 2002 of them as
  Hydra-like (warned possibly inaccurate). The README's TODO calls the BBf(24) champion line
  (BMO #12) "should halt" and names `[14/15, 1/66, 9/2, 121/3, 5/7, 10/11]` as a hard holdout.
- **Verdict:** open. Every listed size-24 holdout is undecided in the sources read. This
  problem adds decisions (with re-checkable certificates) for whichever listed programs it
  can settle; anything decided here is new relative to the 6 Nov 2026 list but has not been
  compared with any Discord discussion after that date (not readable from here).

### Recheck by account D, 2026-12-23

Opened by the reviewer (raw page text and page history, 2026-12-23): bbchallenge wiki, "Fractran",
https://wiki.bbchallenge.org/wiki/Fractran, section "Size 24: Time Vampire". Added in revision
10695 (2026-11-14, user Sligocki, "Add Time Vampire [14/15, 1/66, 9/2, 121/3, 5/7, 10/11]"),
changed in 10834 (2026-11-15) and 11296 (2026-11-20, "fix error in time vampire"). It gives the macro
rules in the form S(d, e) = [0, 0, 0, d, e] and reports a simulation to
S(328 049 602 068 474, 354 891 313 199 578) by Jacob Mandelson. Its references are Discord messages,
not readable here. The statement above that searches "returned only general Fractran pages ... none
treating this program" was wrong: the section was on the page on those dates. Opened by the helper:
int-y1/BBFractran `holdout/README.md` ("TODO: Investigate ... more"; no macro rule).

Verdict: the macro rules and the open status are known (wiki); this record adds a proof that a
script checks, step counts and a modular invariant, none of which was found elsewhere.

## Target screen

- **Why this target:** a live open finite case of a community busy beaver effort; deciding
  even one holdout is a concrete partial result.
- **Best known and the gap:** 2117 undecided programs at size 24, which already survived a
  strong stack of Lean-checked certificate deciders; 2002 are flagged Hydra-like (Collatz-like
  random walks, likely beyond reach). The other 115 (62 equivalence classes) are the gap
  targeted here.
- **What would count:** full: a decision for every program on the list. Partial (worth
  recording): an exact list of programs decided, each with a certificate verify.py
  re-checks. Also worth recording: a behaviour classification of the 115 non-Hydra holdouts.
- **First attack:** simulate the 115 non-Hydra holdouts with a fast simulator, look at their
  macro behaviour (rule-cycle structure, register growth), and look for a non-halting
  invariant shape (finite union of linear/modular constraint sets closed under the step) or
  a halting run within simulation reach.

## Plan

- `search.py`: C helper (`sim.c`) for fast simulation and clustering; Python search for
  invariant certificates.
- `verify.py`: independent exact re-check. Halting: plain big-int simulation from 2.
  Non-halting: check the certificate set contains 2 (vector `e_0`), contains no halting
  state, and is closed under the step (each constraint set mapped by the first applicable
  rule lands inside the set), by exact case reasoning over integers.
