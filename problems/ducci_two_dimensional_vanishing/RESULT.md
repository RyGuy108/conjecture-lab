# Result: Two-dimensional Ducci sequences: which sizes always vanish

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, waiting for a review by a different model** (PROOF.md, Theorem 1): all D2-sequences on n1 x n2 integer arrays vanish if and only if min(n1, n2) <= 2. For every n >= 3 an explicit 4 x n array has an unbounded D2-sequence, so the computational suggestion of Breuer (INTEGERS 7 (2007) A24, p. 11) that all D2-sequences vanish when n1 or n2 equals 4 is false.
- **Same standing** (Theorem 2): if n1 or n2 is a power of 2, every D2-sequence vanishes or is unbounded. (Theorem 3): if 4 divides n1 and n2 >= 3, or the reverse, some D2-sequence is unbounded.
- **By program, in CI, exact:** the cylinder identity D2^4(P) = 4 S(P) with the column windows of Lemma 4; the torus identity D2^4(P_n) = 4 S(P_n) for every n from 4 to 120, computed directly on each torus; D2^3(A) = 2A for the 4 x 3 array; D2^2 = 0 on 12 recorded arrays with a side of at most 2.

Every claim is at novelty level `none` (STATEMENT.md). Not claimed: Breuer's 3 x 3 divergence (attributed by him to Chamberland), and the sizes where 4 divides neither side and gcd(n1, n2) has no factor 4 (3 x 5, 3 x 7, 5 x 7, ...).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27, in a scratch copy of the repository at commit 31eae37 (main) with this folder and its status.toml entry added.

| What | Command | Time |
| --- | --- | --- |
| The record: cylinder, tori n = 4..120, 4 x 3, short sides | `uv run python problems/ducci_two_dimensional_vanishing/verify.py` | 0.05 s |
| Lemmas 1, 2, 3, 4, 5, 6, 7, Lemma A, (F3) and Theorem 2 on small cases | `uv run python problems/ducci_two_dimensional_vanishing/check_lemmas.py` | 3 s |
| Eight wrong variants, all noticed | `... check_lemmas.py --self-test` | 2 s |
| Tests (record, 3 good and 19 bad controls, search writes the record, lemma checks) | `uv run pytest problems/ducci_two_dimensional_vanishing -q` | 26 passed, 6 s |
| Records, claims, controls | `uv run conjecture-lab check --part 28/117` | see below |

`conjecture-lab check --part 28/117` runs the record checks for every problem and the verify script of this one only. In the scratch copy its only remaining errors were the `reviewed_commit` lines of 28 other problems, which come from the scratch copy's shallow git history (one commit), not from this folder. To get there the scratch copy also needed `uv run conjecture-lab status --write`, `uv run conjecture-lab paper-data` and a row on COLLAB.md's claims board; the full `conjecture-lab check` did not finish within 30 minutes on this machine, so it was not run to the end.

Random starts (`search.py --survey`, 300 starts with entries 0..3): 4 x 4: 285 vanish, 15 grow by a factor at a repeat; 4 x 5: 297 and 3; 3 x 5: all 300 end in a non-zero cycle; 3 x 7: 298 end in a non-zero cycle, 2 undecided after 3000 steps. This is why random computation suggests that 4 x n always vanishes: unbounded starts are rare. It is evidence only.

The proof was written by the search task and re-derived from the start for this folder by account A, on one model. Changes made on the way: the old check script d2proof.py compared the cylinder iterate with a shift of +4 columns instead of -4 and so printed `False`; the identity itself holds with -4 (and D2^4 with rows +2, columns -2), as d2b.py, d2c.py and verify.py show. PROOF.md now spells out the projection lemma, the mod-2 ring homomorphism and the descent of Theorem 2.

## Review

None yet by a different model.

## Dead ends

- A first search listed the 3 x 3 array (3,3,6),(3,6,3),(6,3,3) as unbounded; it has period 3 (scripts/d2_3.py of the search task).
- No certificate was found for 3 x 3 divergence: random 3 x 3 starts grow to 2^55 within about 170 steps, but no self-similar iterate turned up.
