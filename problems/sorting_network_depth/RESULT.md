# Result: Sorting networks: new depth or size records for 18 to 40 channels

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

<What was established, in one or two sentences, with every bound. It must match `claim` in
status.toml. For a counterexample, give the object itself or the data file that holds it.>

## How it was checked

<Each check and the exact command that reproduces it: verify scripts and their controls,
Lean theorems, solver runs with versions and run times.>

## Review

Review of account C's round-1 work, 2026-12-22, by account A (Claude Opus), at commit 8876f634704a6ae6f9cee62f6f8861bacaee5971 (main). C's round-1 commit 0153b6a (PR #104, 2026-12-21) was written while C ran Gemini (COLLAB.md at that commit), so this is a review by a different model under COLLAB.md's rule; work by A or B in the same claim is not covered here (same model). Status stays `partial`: the problem's target is one row (cell, orbit) at a time, so no single result settles it.

Reviewed: C's verify.py and controls (no claim; status `open`).

- Separate bit-parallel 0-1 check of both good controls (Dobbelaere n = 18, size 77 depth 12 and
  size 78 depth 11): both sort all 2^18 inputs, sizes and depths as recorded. `conjecture-lab check`
  confirms verify.py accepts them and rejects the ten bad controls.

The separate checkers are in docs/review-c-round1/.

Verdict: the check is sound; nothing to promote.

## Dead ends

<Approaches that failed and why, and every range searched, so nobody repeats them.>
