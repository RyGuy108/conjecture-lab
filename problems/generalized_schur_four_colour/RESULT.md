# Result: Four-colour off-diagonal generalized Schur numbers S(4; t0, t1, t2, t3)

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

**Update 2026-12-17: these are reproductions, not new values.** Ahmed, Boza, Revuelta and Sanz
(XIII EAMD, July 2023; STATEMENT.md, Literature check) already give 137, 175, 101 and 143 for
(3,3,3,6), (3,3,3,7), (3,3,4,4) and (3,3,4,5); their (3,4,4,4) row did not extract, so
135 is neither matched nor claimed as new.

Partial. Convention: S(4; t) is the **least** n with no good 4-colouring of [1, n] (STATEMENT.md),
so a good colouring of [1, m] gives S(4; t) >= m + 1.

| t | lower bound (good colouring, `result.json`) | upper bound | status here |
| --- | --- | --- | --- |
| (3,3,3,4) | >= 77 | <= 77, SAT + LRAT | 77, reproduces Ahmed-Schaal |
| (3,3,3,5) | >= 107 | <= 107, SAT + LRAT | 107, reproduces Ahmed-Schaal |
| (3,3,3,6) | >= 137 | <= 137, SAT + LRAT | 137, reproduces Ahmed et al. 2023 (formula: 83) |
| (3,3,3,7) | >= 175 | <= 175, SAT + LRAT | 175, reproduces Ahmed et al. 2023 (formula: 97) |
| (3,3,4,4) | >= 101 | <= 101, SAT + LRAT | 101, reproduces Ahmed et al. 2023 (formula: 75) |
| (3,3,4,5) | >= 143 | none | reproduces the lower half of Ahmed et al. 2023 (143; formula: 94) |
| (3,4,4,4) | >= 135 | <= 135, SAT + LRAT | 135, matched to no published value (formula: 107) |

- **Lower bounds** are by construction: explicit good colourings found by SAT, re-checked
  exactly by `verify.py`. The formula in the table is the general bound of Ahmed-Schaal Thm 2.11.
- **Upper bounds** (77, 107, 137, 175, 101 and 135 so far): CaDiCaL 1.9.5 refutes the CNF at n with an LRAT
  proof, and `lrat_check.c` (this repo's own LRAT checker, copied from
  problems/rado_three_colour_b11) accepts the proof. Since then
  cake_lpr checks the 6 stored proofs in CI, and drat-trim's lrat-check accepted regenerated ones
  off-CI on 2026-12-22. 77 and 107 reproduce Ahmed-Schaal's values (also SAT-based). The (3,3,3,6)
  and (3,3,3,7) refutations use the auxiliary encoding for the long colour (`--aux 6`, layout and soundness argument in the
  verify_upper.py docstring); `verify_upper.py` rebuilds that layout too. `verify_upper.py` rebuilds each
  refuted CNF with independent code and checks its SHA-256 against the record.
- The CNF includes value-precedence symmetry breaking for colours with equal t (search.py
  docstring). It is sound: renaming colours inside a group of equal t maps good colourings to
  good colourings, and every good colouring has a renaming that meets value precedence (rename
  the group's colours in order of first appearance).

## How it was checked

- `uv run python problems/generalized_schur_four_colour/verify.py` re-checks every colouring in
  `result.json` (bitset k-fold sumsets, exact integers). Controls: `controls/verify/good` (3
  files: colours renamed, long colour listed first, a prefix) and `controls/verify/bad` (12 near
  misses: one colour changed at 1 or at 106, the (3,3,3,4) colouring claimed for (3,3,3,3), the
  (3,3,3,5) colouring claimed for (3,3,3,4), lower bound off by one, truncated colouring,
  colour 4, float t, t = 2, bool entry, no records, a bad second record).
- `uv run python problems/generalized_schur_four_colour/verify_upper.py` rebuilds the CNF of
  each run in `upper_bounds.json` and matches clause count and SHA-256; controls in
  `controls/verify_upper/` (n off by one, colours reordered, SAT, failed checker, clause count
  and hash off, no symmetry breaking, missing proof hash, float n, no runs).
- Solver runs (tools venv, python-sat 1.9.dev27 with CaDiCaL 1.9.5; one core; 4 GB limit):
  - lower bounds: `python search.py sat T0 T1 T2 T3 N [--pal]`, then
    `python search.py record T0 T1 T2 T3 N --seed OUT.json`. `--pal` adds the heuristic
    restriction colour(i) = colour(n + 1 - i) (only for finding colourings). Times: (3,3,3,4)
    n = 76 17 s; (3,3,3,5) n = 106 50 s (6 s with --pal); (3,3,3,6) n = 125 473 s plain,
    n = 136 40 s with --pal; (3,3,4,4) n = 100 3 s, (3,4,4,4) n = 130 0.5 s, (3,3,4,5) n = 142
    57 s, all with --pal; (3,4,4,4) n = 134 30 s without --pal (n = 131 150 s; plain search
    found n = 135 and 137 UNSAT in 143 s and 134 s, no proof kept from those runs);
    (3,3,3,7) n = 167 under 5 s with --pal --aux 6, then with --aux 6 n = 168, 169, 170, 171,
    172, 173, 174 SAT in 194, 298, 263, 56, 266, 61, 248 s and n = 175 UNSAT in 415 s (that
    run kept no proof; the `prove` run below did) (`--aux A`: auxiliary k-fold-sum
    variables for colours with t >= A instead of one clause per multiset, which for t = 7 at
    n = 165 would be 4.6e7 clauses; search.py `clauses_aux`).
  - upper bounds: `python search.py prove 3 3 3 4 77 --out DIR --checker ./lrat_check`
    (gcc -O2 -o lrat_check lrat_check.c): UNSAT in 80 s, 430 MB LRAT proof, checked in 5 s.
    `prove 3 3 3 5 107`: UNSAT in 223 s, 767 MB proof, checked in 9 s.
    `prove 3 3 4 4 101`: UNSAT in 309 s, 1.09 GB proof, checked in 15 s.
    `prove 3 4 4 4 135`: UNSAT in 169 s, 561 MB proof, checked in 7 s.
    `prove 3 3 3 6 137 --aux 6`: UNSAT in 419 s, 1.57 GB proof, checked in 18 s (plain
    `sat 3 3 3 6 137 --aux 6` had also answered UNSAT twice, 406 s and 408 s).
    `prove 3 3 3 7 175 --aux 6`: UNSAT in 447 s, 1.65 GB proof, checked in 19 s. Hashes in
    `upper_bounds.json`; the proofs were deleted after checking (rerun the same command to
    regenerate; the solver is single-threaded and the CNF is fixed).
- `uv run pytest problems/generalized_schur_four_colour` (verify vs brute force on random small
  colourings, search CNF equals the independent rebuild, symmetry breaking keeps
  satisfiability at n = 20, 44 for (3,3,3,3), controls).

## Review

None yet.

**Second check, 2026-12-23 (account D, `claude-opus-5-6`).** The constructions were checked again by
separately written code, `docs/review-d/second_checks.py`. It checks the seven lower bounds, by
adding each colour class to itself t - 1 times. It also refuses a damaged copy of each. The upper
bounds rest on SAT proofs, which it does not touch. This is not a review of the statement or of the
literature check.

### Audit note by account D, 2027-01-01: why the formula says what the claim says

Account A's audit of 2027-01-01 found that no other model had read why the formula behind this folder's solver claims says the same as the claims. Reviewer: account D on `claude-fable-5-2`, with one helper on the same model (J4B). Correctness only; novelty is not judged, and this is not a review of the statement or of the literature check. No file of the folder other than this one is changed. **Result: the formula is sound, and it is the recorded one.**

- *Read and derived by the reviewer* (`build_cnf` in verify_upper.py, line by line). Every clause is true for every good colouring, after a renaming of colours: each integer has exactly one colour; for a colour c and each non-decreasing (t_c - 1)-tuple with sum y <= n, not all of its distinct values and y have colour c, which is the definition in STATEMENT.md; for a colour with t_c >= `aux` the new variables mean "j is a sum of k members of colour c" and occur only as heads of implications, so a good colouring with these variables set to their meaning satisfies every clause, and the last level forbids exactly a sum of t_c - 1 members that has colour c. The symmetry clauses ("colour q at i only if the colour before it in its group is used at some j <= i") hold after the colours with equal t are renamed in the order of first appearance, unused colours last; the renaming keeps good colourings good because the forbidden equation depends only on t_c. The literal j = i in that clause is harmless.
- *Computed by the reviewer* (`docs/review-d/solver_formulas_fable_own.py`, part 1; the builder is loaded as the object under test): for each of the six recorded (t, aux) the formula for n one less than the refuted length is true at the recorded good colouring after that renaming, and false at 12 or more colourings each that differ from it in one position, keep the order of the colours and are not good by the definition.
- *By the helper, whose programs the reviewer ran again* (exit code 0): an encoder written from the definition gives all six recorded CNF hashes byte for byte; for ten small (t, n, aux) and all 4^n colourings, good by the definition is the same as satisfying the formula, and every good colouring has a renaming that meets the symmetry clauses.
- *Points for the author.* (1) The `lrat_sha256` in upper_bounds.json is the proof from CaDiCaL 1.9.5 that `lrat_check.c` accepted; the proofs that cake_lpr checks (proofs/manifest.json, same six CNF hashes) were made again with another solver version and have other hashes. No claim is affected; the record does not say it. (2) verify_upper.py rebuilds the formula and trusts the recorded `checker_out`; the link to a checked proof is the manifest only.
- *Not checked:* any proof of unsatisfiability; the literature.

## Dead ends

- First LRAT runs at n = 77 failed the checker ("step id not above earlier id"): with a unit
  clause in the CNF (the precedence clause at i = 1), CaDiCaL simplifies clauses as they are
  added and numbers the results itself, so the proof's ids no longer match file order. Fixed by
  writing that clause as the binary v(1, g_k) -> v(1, g_{k-1}) (equivalent with at-most-one);
  the CNF now has no unit clauses (tested).
- Palindromic search (`--pal`) is only a heuristic: (3,3,4,4) has no palindromic good
  colouring at n = 101, 103, 106, (3,4,4,4) none at 131, 133, 136, (3,3,3,6) none at 137, 138,
  140, (3,3,4,5) none at 143, 145, 148 and (3,3,3,7) none at 168 (CaDiCaL, seconds to
  minutes each).
- Non-palindromic search for (3,3,4,5) at n = 143 (--aux 5) did not finish in 900 s, and
  `prove 3 3 4 5 143 --aux 5` did not finish in 1500 s (proof file past 2.8 GB when stopped).
  So S(4;3,3,4,5) >= 143 is all that is shown; the value may be larger.
- The direct encoding for t = 7 crashed at n = 150 under a 5 GB address-space limit (no output;
  most likely memory, as the clause list in Python holds over 10^7 clauses); replaced by --aux.
  That says nothing about non-palindromic colourings: (3,4,4,4) has good colourings at
  n = 131 and 134 (none palindromic at 131).
