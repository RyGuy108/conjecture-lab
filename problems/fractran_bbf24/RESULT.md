# Result: Fractran busy beaver BBf(24): deciding holdouts

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

No size-24 holdout was decided; `result.json` has `"decided": []`. Status `partial` for one
lemma (session 2026-12-13, awaiting review), below. The status.toml claim still says
coverage is prose; since the backward-closure session verify.py checks it (the claim text
was left unchanged here because changing it needs a regenerated README table).

### Macro lemma for P = `[14/15, 1/66, 9/2, 121/3, 5/7, 10/11]` (2026-12-13)

Registers are exponents of (2, 3, 5, 7, 11); S(n,e) = 2·5^n·11^e = (1,0,n,0,e).

**Lemma.** For every n, e >= 0 the run from S(n,e) either halts after T(n,e) steps, exactly
when n ≡ 1 (mod 3) and 3e = n+2, or first fires 10/11 after T(n,e) steps, landing in
S(n+1, f(n,e)), where f = `verify.next_ne` and T = `search.slow_steps`. Concretely, in
`result.json["macro_lemma"]` there are 15 cases (E1-E7 for n even, O0-O7 for n odd). Each writes
n and e as affine forms in fresh nonnegative parameters (R, c, s, t, m), gives the exact
rule trace as blocks with affine repeat counts (phase A `(9/2,14/15,14/15)^m`; for odd n
then `9/2, 14/15` and `1/66` if e >= 1; rounds `(9/2,1/66,1/66)^R`; a tail by case;
`(5/7)^n`; `10/11`), and the end state and step count as affine forms.

**What verify.py proves for all parameter values:** for each case, `check_case` runs the
trace on symbolic states and proves that at every step the named rule applies and every
earlier rule does not. For a repeated block, it checks this at iteration indices j = 0 and
j = K-1 with the same witness registers, which covers every j in between because each
guard is affine in j. It also proves the case's end state (or that no rule applies) and its
step count as identities of affine forms. **Coverage** (checked since 2026-12-13,
`check_cover`): a split tree of N^2 (splits p -> kp+r; p < k or p >= k; p >= q or q > p,
each exhaustive) has 29 leaves, and verify finds for each leaf a substitution with
nonnegative coefficients that puts it inside one case. So every (n, e) lies in a checked
case. `check_halt_line` checks that the halting cases are exactly the line 3e = n+2. Only
the loop induction step is still prose: if the block fires at v + j·D for every
0 <= j < K, then K repeats take v to v + K·D.

**Finite cross-checks (verify.py):** direct integer simulation of every case for all
parameters in 0..4; in the box n, e < 120, each point lies in exactly one case, which
agrees with `next_ne`; the halting cases there are exactly the line. Also `search.slow_steps`
matches simulation for n, e < 40.

**Consequence.** From 2 the run reaches S(1,3) at step 4. So P halts iff the f-orbit of (1,3)
meets {n ≡ 1 mod 3, 3e = n+2}. That reduces P to an explicit integer map but does not
decide it. verify.py iterates the case map exactly (unique case at every point, no halting
case) for 20,000 macro steps. It ends at S(20001, 28813) at step 628,669,494, so **P does not
halt within its first 628,669,494 steps** (given the loop induction step). The earlier
C run of the same map (`macro257.c`, int64, not re-checked) gives no halt in 10^11 macro
steps. With the lemma that becomes more than 10^22 steps, because each macro step from S(n,e) takes
at least 3⌊n/2⌋ + n + 1 steps. That bound rests on the C run.

### Invariant and the Collatz-like form of f (2026-12-13, session backward-closure)

All three facts below are checked by `verify.py` for all (n, e), from the case forms.

- **Mod-7 invariant** (`check_invariant`): every non-halting case maps e ≡ n(n+2) (mod 7)
  to e' ≡ (n+1)(n+3) (mod 7), and (1,3) satisfies it. So on the orbit of (1,3) a halt needs
  n ≡ 5 (mod 7); with n ≡ 1 (mod 3) that is n ≡ 19 (mod 21).
- **Form in d = 3e - n** (`check_d_form`): each non-halting case is either
  d' = d - n + k with a constant k in {-6, 1, 8, 22} (cases b <= 2, where d >= -2), or
  d' = -6d - n + 8 (cases b >= 3 and O0, where d <= -1). Halting is d = 2 exactly.
- **No residue-class certificate for M <= 1000** (`check_obstruction`): for every
  2 <= M <= 1000 one of the first 20,000 orbit points has 3e - n ≡ 2 (mod M); its class mod M
  contains a halting point, so no union of classes mod M contains the orbit and misses
  the halting line. (Exploratory, not committed: with 2·10^5 orbit points this holds for
  every M <= 20,000 except 13 moduli above 15,000, which look like sampling gaps.)

**Verdict on this holdout: Collatz-like, hard.** With u = d/n, f is close to u -> u - 1
(u >= 0) and u -> -6u - 1 (u < 0), i.e. an expanding circle map of slope -6 in v = -u
mod 1, while halting needs the exact hit d = 2 (a window of width about 1/n in u). That
is the shape of a Collatz-like orbit question: the hit is a pseudo-random event of chance
about c/n per macro step, whose sum diverges (so it "probviously" halts, at unknown and
possibly enormous n), and no finite invariant is visible. The mod-7 invariant only thins
the target. A closed set built from congruences and inequalities would have to separate
the orbit from the backward tree of the line, whose preimage lines have slopes d/n dense
in [-1, 5); I found none and stopped, as the brief asks for a Collatz-like map.
Exploratory orbit count: 47 points with |d - 2| <= 6 in the first 2·10^6 macro steps.

### Earlier findings (2026-12-12)

What was found (evidence, not a decision):

- Of the 2117 programs in `sz24_2117.txt` (copied here as `holdouts_sz24_2117.txt`,
  same sha256 as below), 2002 are flagged Hydra-like by the unofficial file
  `sz24_2002_hydra_unofficial.txt`; the other 115 fall in 62 of the 1096 classes of
  `sz24_1096_eqv_2117_unofficial.txt`. I did not sample the 2002 Hydra-like ones.
- Cycle-accelerated simulation (3 s each, big ints): 110 of the 115 grow exponentially
  (registers of 4,000 to 13,000 bits) with no halt. The other 5 grow only polynomially:
  `[14/15, 1/66, 9/2, 121/3, 5/7, 10/11]`, `[2/15, 11/42, 99/2, 49/3, 5/11, 2/7]`,
  `[7/15, 11/42, 99/7, 4/3, 5/11, 7/2]`, `[77/15, 1/42, 9/7, 4/3, 5/11, 15/2]`,
  `[77/15, 1/42, 9/7, 4/3, 5/11, 77/2]` (identical rule-use counts; they look like one
  machine relabelled, not proved).
- For P = `[14/15, 1/66, 9/2, 121/3, 5/7, 10/11]` (the README's "investigate more" holdout)
  I derived by hand a macro map on S(n,e) = 2·5^n·11^e, the state right after rule 10/11
  fires: S(n,e) -> S(n+1, f(n,e)) (`search.slow_macro`, restated as `verify.next_ne`). P halts
  in the iteration from S(n,e) iff n ≡ 1 (mod 3) and 3e = n + 2 (checked over n < 400,
  e < 900). The run reaches S(1,3) at step 4. verify.py re-checks the map against direct
  integer simulation for the first 300 iterations (141,978 steps); search.py checked 4,367
  iterations (3·10^7 steps) the same way.
- Iterating the macro map (`macro257.c`, int64, no overflow: max e < 2·10^11) from (1,3)
  for 10^11 iterations: no halt. If the map is right for all n, P does not halt before
  n = 10^11 + 1, i.e. not within roughly 7·10^21 steps. This rests on the hand derivation,
  which is checked only for the first 4,367 iterations, so it is not a claim.
- Heuristic: in x = e/n the map is close to x -> 2 - 6x (x < 1/3) or x -> x - 1/3, so the
  halting target (e within O(1) of n/3) has chance about 1/n per step: "probviously" halting
  eventually, with no visible invariant. Near misses |e - (n+2)/3| <= 12 occur (about 5 per
  offset per 2·10^9 iterations), with no visible modular obstruction.
- BBf(23): all 13 programs in `sz23_13.txt` grow exponentially (3,800 to 11,800 bits within
  3 s each); none looked tractable in this session.

## How it was checked

- `python3 problems/fractran_bbf24/verify.py` (1.8 s): holdout list hash; no decided entries;
  macro-map agreement for 300 iterations by plain integer Fractran; the macro lemma (symbolic
  check of 15 cases, coverage tree, halting line, mod-7 invariant, d-form, finite
  cross-checks, 20,000-step exact orbit, residue obstruction for M <= 1000). Controls:
  3 good, 18 bad (2026-12-13 adds a merged coverage leaf, a non-exhaustive split, a wrong
  invariant polynomial, wrong halting residues, an overclaimed obstruction modulus); all
  are run by test_problem.py.
- `PYTHONPATH=src python3 -m pytest -q problems/fractran_bbf24` (11 tests, 10 s; new: sample points of every coverage
  leaf lie in a case, mod-7 invariant by brute force on n < 150, e < 450). The tests
  include one that adds one extra iteration to the first loop of every case and checks
  that the symbolic check rejects each one. A 4,000-mutation fuzz of the cases (run by hand,
  not committed) found no mutant that the symbolic check accepted and simulation refuted.
- `python3 problems/fractran_bbf24/search.py record` rewrites `result.json` (0.3 s).
- `python3 problems/fractran_bbf24/search.py sample 30000000` runs `sim.c` on every holdout.
- `gcc -O2 -o m macro257.c && ./m 100000000000`: 8 min, prints `RUN n=100000000001`.
- Sanity check of the C simulator: BBf(21) champion `[7/15, 4/3, 27/14, 5/2, 9/5]` halts
  after 31,957,632 steps, matching the wiki.
- Python 3.13, gcc (system), 2026-12-12. Downloads (kept outside the repo), sha256:
  `sz24_2117.txt` 9c001decbdc94ebfa6f260a37569874989e9bcb5948875ae0ee2eea8996175f8;
  `sz24_1096_eqv_2117_unofficial.txt` b8772ca77420532b108eb21d3afade57035b827ce201c8169d0348173e57221a;
  `sz24_2002_hydra_unofficial.txt` 9addb26d111521f98779 (prefix);
  `sz23_13.txt` 25c189b1fb211d1d5ef5bed325b351813e1281b24d46b2361f773329c0ba91f2.

## Review

### Review by account D, 2026-12-23

Reviewer: account D, model `claude-fable-5-2`. Commit reviewed: 78ab5cb43e4c464701bc0bb4132a22dbff047638
(this folder is the same on main at c75a3d3). Written by another account; the author's model is not
recorded in this folder. No receipt: the status stays `partial`.

Who did what. A helper session of the same model re-ran the repository's checks, wrote the separate
checker in `docs/review-d/` and drafted findings. The lead reviewer re-derived every lemma below by
hand, ran short programs of their own (not in the repository), fed the verify script near misses of
their own, opened the sources marked "read by the reviewer", and decided the verdict. Runs are marked
"helper" or "reviewer".

**Verdict: HOLDS WITH CORRECTIONS.** The macro lemma holds for all (n, e). The correction: the macro
rules were already on the bbchallenge wiki, which the literature record missed.

Re-derived (reviewer), on exponent vectors (a, b, c, d, e) of (2, 3, 5, 7, 11).
- Loop induction (the step left in prose): if at every iteration j < K and every position i the
  guard of the i-th rule holds and the guards of all earlier rules fail, the run repeats the block K
  times and ends at v + K D. Two nested inductions on j and i; nothing hidden.
- One end is enough: every register is affine in j, so a bound that holds at j = 0 and j = K - 1
  holds between. This is what `run_trace` relies on when it checks both ends.
- The two blocks, by hand: (9/2, 14/15, 14/15) at (a, 0, c, d, e) with a >= 1, c >= 2 gives
  (a+1, 0, c-2, d+2, e); (9/2, 1/66, 1/66) at (a, 0, 0, d, e) with a >= 3, e >= 2 gives
  (a-3, 0, 0, d, e-2). Then the odd step, the case e = 0, the tails and the last phase
  (5/7 n times, then 10/11 once, or a halt at 5^n).
- Coverage: R = min(floor(A0/3), floor(E0/2)) is the unique number of rounds, which splits all
  (A0, E0) into seven shapes; with parity of n and the case "n odd, e = 0" that is the 15 cases.
- Halting exactly on 3e = n + 2, and e = n(n+2) mod 7 along the orbit of S(1, 3).

Runs.
- Helper: `verify.py` exit 0; controls 3 good accepted, 18 bad rejected; pytest 11 passed.
- Helper, separate code: `docs/review-d/fractran_bbf24_check.py` (own closed form and case
  generator, a different proof of "non-negative for all parameters", the record's split tree
  re-walked: 29 leaves) exit 0; `docs/review-d/fractran_bbf24_direct.c`: plain rule-by-rule
  simulation, no lemma, 2*10^11 steps with no halt, every one of 356,751 macro steps equal to the
  closed form; the map iterated 10^11 times with no halt (1.57*10^22 steps), same final state as the
  record's `macro257.c`. Both off-CI, one run each.
- Reviewer, own program: plain simulation from S(n, e) for all 0 <= n, e < 130 equals the reviewer's
  own closed form (state and step count) at all 16,900 points, and halts exactly on 3e = n + 2
  (43 points). Orbit from 2: the 20,001st firing of 10/11 is step 628,669,494 in state
  S(20001, 28813); e = n(n+2) mod 7 at every point; no halt.

Near misses (reviewer): case E3 with one 5/7 firing too many; case E5 with the end state off by one;
case O0 with the run of 121/3 placed before the run of 9/2: exit 1 each ("macro_lemma failed"). The
15 cases in reverse order (true): exit 0. The helper's (same net effect with the rule order
violated; a boundary case widened; each of the 12 comparison splits with the equality moved) are all
rejected.

Prior art (fetched by the reviewer on 2026-12-23).
- bbchallenge wiki, page "Fractran", section "Size 24: Time Vampire", added 2026-11-14 by S. Ligocki
  (revision 10695; "fix error in time vampire" 2026-11-20): the program [14/15, 1/66, 9/2, 121/3,
  5/7, 10/11], "discovered by Jason Yuen ... analyzed by Shawn Ligocki", with S(d, e) = [0, 0, 0, d,
  e]: S(d, 0) halts; S(d, e) -> S(d+1, 2d - 6e + 12) if 1 <= e <= d/3 + 1; S(3k, e) -> S(3k+1,
  e-k-2), S(3k+1, e) -> S(3k+2, e-k), S(3k+2, e) -> S(3k+3, e-k+2) if e >= k + 2. And: "Jacob
  Mandelson has simulated this out to config S(328 049 602 068 474, 354 891 313 199 578)".
- The reviewer's program confirms that these rules are this record's map under
  S_wiki(d, e) = S(d+1, e-1), on 0 <= d, e < 200 (no mismatch); the helper's checker proves it per
  case for all parameters.
- So the macro map, the halting condition and a far longer run with no halt were public a month
  before this record. STATEMENT.md says a search for the program "returned only general Fractran
  pages ... none treating this program"; that was wrong.
- What the wiki section does not give: a proof, step counts, the mod 7 invariant, the residue
  statement. Its sources are Discord messages, which could not be read; these parts are "not found
  elsewhere", not "new".

Claim changed: it now names the wiki as the source of the rules and the wiki's simulation, and
describes the lemma as a re-derivation with a machine check. Stale sentence in "Outcome" above ("The
status.toml claim still says coverage is prose") is the author's text and is left.

Stronger than recorded (helper, re-checked by hand by the reviewer for the four wiki rules):
e - n(n+2) mod 7 is conserved by every macro step, not only preserved at 0.

Least sure: the symbolic engine of `verify.py` (sound by reading: a form with non-negative
coefficients and constant >= c is >= c) is the only thing between the finite checks and "for all
parameters"; the reviewer did not write a second symbolic engine, the helper did.

What could become `proved`: nothing as the problem stands (no holdout decided, no Lean statement).
The macro lemma could be its own problem with a frozen statement; missing: that statement, a Lean
proof or an accepted certificate (the symbolic check plus the two prose lemmas), and a literature
record naming the wiki. Needs a review by a different model: both programs in `docs/review-d/`, the
reworded claim, the conserved-quantity statement.

## Dead ends

- Plain C simulation, 3·10^7 steps, one program per class of the 115: nothing halted.
- Cycle acceleration (periods up to 24), 3 s per program, all 115 non-Hydra and the 13
  BBf(23) holdouts: nothing halted, no translated cycler found.
- Macro map of P to 10^11 iterations: no halt. Pushing further only adds log-scale evidence.
- 2026-12-13: proving the macro map did not decide P. The lemma only reduces P to the orbit
  of (1,3) under f.
- 2026-12-13 (backward-closure): residue-class invariants are ruled out for M <= 1000
  (checked). The orbit mod 9 misses 11 of 81 classes, but that set is not closed under f
  on a box, so it depends on the inequality region; I did not build a mixed
  congruence-and-inequality set. f is Collatz-like (slope -6 branch in d), so I stopped.
- No non-halting certificate shape was found or tried in code; the 110 exponential growers
  have Collatz-like phase maps (e.g. `[1/15, 2401/3, 27/77, 10/49, 33/2]`: phases
  (a, 1, c, 0/1, 1) with a - c doing a drifting random walk), like the Hydra family.
