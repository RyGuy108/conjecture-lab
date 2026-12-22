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

### Review by account D, 2026-12-22

Models: first pass by a `claude-sonnet-5-6` subagent of account D (the text below); then claude-fable-5-2 re-ran the checker on both controls (exit 0); the hexagonmath preprint was not opened by it. Neither is the authors' model.

Commit reviewed: 349484c22784202192c005b74be4779e941fcaca. Author: account C (Gemini for round 1 per COLLAB.md; later Claude). This review was run by claude-sonnet-5-6 as reported by its own system prompt, not the Fable model named for account D, so it is cross-model only with respect to the Gemini work or a non-Sonnet Claude. Status `open`, no `claim`, no `verify` list, no receipt.

**Verdicts**

- Status `open` with no claim: holds. The folder records no search result; `search.py` is still the template and there is no `result.json`.
- The two good controls (Dobbelaere n = 18, (77, 12) and (78, 11)) are sorting networks with the stated size and depth: holds. Reproductions, not new.
- `verify.py` structure and 0-1 check: holds (tests below). Its `NEW RECORD` label: not enough. It compares only with a table copy, which is now behind the literature for n = 35 and 36.
- STATEMENT.md and `verify.py` tables: match Dobbelaere's extended page (stamped 2026-12-19, fetched 2026-12-22) on all pairs for n = 18..40. As "best known": partial (see Prior art).

**Commands**

- `uv run conjecture-lab review-prep sorting_network_depth`: exits with "has no claim in status.toml to review".
- `uv run python problems/sorting_network_depth/verify.py <control>`: 2 good exit 0 (0.06 s each), 10 bad exit 1.
- Same without an argument: exit 1 (no `result.json`, expected for `open`).
- `uv run pytest -q problems/sorting_network_depth`: 13 passed.

**Own checker:** `docs/review-d/sorting_network_depth_check.py` (reachable 0/1 states kept as independent components; no bit-parallel columns). Both good controls pass, n = 18, all 2^18 inputs. It agrees with brute force and with `verify_zero_one_principle`, with `CHUNK_BITS` lowered at random, on about 19,900 random networks with n <= 8. No control or test in the folder reaches the chunked path (n > 20), so I also ran `verify.py` on the page's networks (19,87,11), (21,100,12), (24,122,12), (27,152,13), (28,159,13): all accepted, and my checker agrees.

**Near-misses** (kept outside the repo), all rejected by `verify.py`: last or middle comparator removed with size adjusted; one comparator endpoint moved; `false` as a channel; negative channel; extra empty layer; first and last layers swapped; size off by one; `reproduction: false` on a listed network; a redundant comparator added as a new layer; `reproduction: "yes"`; `NaN` size (rejected by an uncaught exception, not a clean message); last comparator removed from the n = 27 and n = 28 networks. Every single-comparator deletion of either good control (77 and 78 cases) stops it sorting.

**Statement check**

- "Best known and the gap: depth: 10 versus 11..17": the largest listed best depth for n = 18..40 is 16, so it is 11..16 (11..16 also after the new networks).
- "65..77 at n = 18" matches the table's lower-bound column; the Tomar preprint cited in the same file claims S(18) >= 71 (not checked here).
- `verify.py` accepts `reproduction: true` for a network that beats the table, and would label it a reproduction. Harmless while nothing is claimed.
- The template Outcome, How it was checked and Dead ends sections of this file are unfilled; the session file records that the search did not finish and tried nothing that can be reused.

**Prior art (all 2026-12-22)**

- Takuya Akiba, "Shallower sorting networks for 35, 36, 45, and 49 inputs", https://hexagonmath.org/2612.05752v1 (unrefereed, posted 2026-12-22): D(35) <= 15 and D(36) <= 15, against 16 in the table. I fetched `35-15.net` and `36-15.net` from the linked repository (iwiwi/algorithm-proofs at 4c01183) and checked both with my checker: size 234 and 243, depth 15, sorting all inputs. So (234, 15) at n = 35 and (243, 15) at n = 36 are already known. `verify.py` on the n = 35 file prints `VERIFIED NEW RECORD` (67 s). Any later session must treat these two rows as beaten.
- Dobbelaere's page, and SorterHunter commits and issues since 2026-12-01 (GitHub API): last table update 2026-12-19; no pending submission seen for n <= 40 beyond what the page has.
- leapsinbounds.org `sorting-network-depth-27` and `-28`: <= 13 (Wang). Pages `-35` and `-36`: 404.
- zerothesis.com `sorting-network-depth`: covers n = 18..24, cites Dobbelaere; no newer bound stated in the brief.
- Zenodo API and records search for "sorting network(s)": 24845910 (Tomar, lower bounds), 24868884 (Baig, n = 39 (262, 16), already in the table), 25367968 (reports no new records), 24982901 (fixed-prefix lower bounds at n = 18), 25173420 (n >= 49). Nothing else seen that changes n = 18..40.
- DataCite title query, OEIS A067782 (ends at n = 17), sortforge records README (n >= 48 networks and merge kernels), hexagonmath 2612.05751 (widths >= 100), web searches "new sorting network depth or size record 18 to 40 channels December 2026" and "sorting network improved upper bound 18..40 inputs Zenodo 2026 ...": no further change for n = 18..40.

**Not verified**

- Lower bounds and optimality statements (depth 10 lower bound, Tomar's size bounds, proofs for n <= 17).
- The other table entries as networks: only the ones listed above were run. The table comparison is of numbers.
- The repo-wide `conjecture-lab check` (started, then stopped to limit load on the shared machine).
- arXiv and Google Scholar beyond the web searches above.

## Dead ends

<Approaches that failed and why, and every range searched, so nobody repeats them.>
