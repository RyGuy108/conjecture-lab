# Result: Sorting networks: new depth or size records for 18 to 40 channels

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

<What was established, in one or two sentences, with every bound. It must match `claim` in
status.toml. For a counterexample, give the object itself or the data file that holds it.>

## How it was checked

<Each check and the exact command that reproduces it: verify scripts and their controls,
Lean theorems, solver runs with versions and run times.>

## Review

<Who reviewed the latest status change, with which model, at which commit; what they re-ran
and what they concluded. The receipt in reviews/ is the machine-checked record.>

## Dead ends

- 2026-12-13, account B (sat_search/, our own code; table from Dobbelaere's site repository,
  commit df96b3b of 2026-12-12):
  - Size at fixed depth: no table network for 18 ≤ n ≤ 32 has a redundant comparator; one
    comparator fewer in the last 4 or 5 layers is UNSAT for 17 networks and in the last 6
    layers of 28/159/13 (sessions/2026-12-13-size-at-fixed-depth.md). Solver answers without
    proof certificates, partly under the `--tail2` restriction.
  - Depth 12 for 26 channels from a 16 + 10 block prefix: UNSAT after four greedy layer-6
    choices (restricted search), no answer in 25 minutes for layers 6-12 by SAT
    (sessions/2026-12-13-depth12-n26.md).
  - Depth 12 for 26 channels, second try (sessions/2026-12-13-depth12-n26-long.md): with a
    better 10-channel block (22 outputs), 30 layer-6 choices and four L = 7 runs of up to 2.9
    hours, every completed search was UNSAT (symmetric, mostly under `--tail2`). Odd channel
    counts cannot use `--sym` at all; 25 channels has to come from a 26-channel network.
