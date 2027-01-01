# Result: Even-shift Rado numbers: R^e_0(a,b) = a(a+b)(a+b-1) + b for every 2 <= a <= b with a + b even

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, waiting for a review by a different model** (PROOF.md): for every 2 <= a <= b with a + b even,
  R^e_0(a, b) = a(a+b)(a+b-1) + b, the case Hopkins (INTEGERS 21A (2021) A16, p. 12) left open. In the stronger form
  proved there: no colouring of [1, N], N = a(a+b)(a+b-1) + b, with chi(1) = 0 and its first 1 at an odd position
  avoids monochromatic solutions of a x + b y = z; the even shift is used only through the parity of the first run.
- **By program, in CI:** R^e_0(a, b) = N for all 78 pairs with a + b <= 26, from the definitions (the colouring of
  [1, N-1] triple by triple, a complete search of [1, N]); the colouring for every pair with a + b <= 40.
  For example R^e_0(2,2) = 26, R^e_0(3,3) = 93, R^e_0(4,4) = 228, R^e_0(3,5) = 173, R^e_0(8,8) = 1928,
  R^e_0(13,13) = 8463.
- **Slip in the source:** Hopkins's Theorem 4 lists R^e_0(1,1) = 1; from the definitions it is 2 (PROOF.md,
  section 1). Found by the second reader.

Every claim is at novelty level `none`: Google Scholar, MathSciNet, zbMATH and Zenodo were not searched
(STATEMENT.md). The only work citing the source, P. Graham (Hexagon 2611.00866), treats the golden shift; GitHub
blakestone-x/math treats Conjecture 2 (golden shift), not this question.

**Credit.** The question is Hopkins's, and so is the case a = 1 (Theorem 4). In this round (31 Dec 2026 to
1 Jan 2027): the formula was found from SAT data, with the lower-bound colouring and the stronger form (first 1 at an
odd position); cases A, B and C (c > a, sections 4 and 5 of PROOF.md) were proved on 31 Dec and case D
(3 <= c <= a), using Guo and Sun's Claim 2.1 and the chain of their Section 2 (JCTA 115 (2008) 345-353,
arXiv:math/0601409), with a new argument (dichotomy D1 and the Coverage Lemma) in place of their Section 4, on 1 Jan 2027. A second reader
on the same model checked the whole proof line by line and with its own C and SAT programs (exact value for
a + b <= 26, stronger form for a + b <= 40) and found three slips in the notes, corrected in PROOF.md. All worked on
the same model as this folder's author, so none of this is a review.

## How it was checked

Python 3.13 with python-sat and numpy (search.py only) on a cloud machine, 2027-01-01, in a scratch copy of the
repository (commit 9c6b791 of main with this folder added).

| What | Command | Time |
| --- | --- | --- |
| R^e_0(a,b) = N for a + b <= 26: the recorded colouring of [1, N-1], a complete search of [1, N]; the colouring for a + b <= 40 | `uv run python problems/even_shift_rado_numbers/verify.py` | 9 s |
| Lower colouring (a + b <= 24), case tree (b <= 20, 116193 branches), Coverage Lemma (a <= 60, b <= 240), stronger form by search (a + b <= 14) | `uv run python problems/even_shift_rado_numbers/check_lemmas.py` | 14 s |
| The case tree for b <= 30 (982281 branches) | `... check_lemmas.py --wide` | 160 s |
| Nine wrong variants, all noticed | `... check_lemmas.py --self-test` | 4 s |
| Tests: record, 2 good and 21 bad controls, search.py (a + b <= 12) writes the start of the record, the three searches agree at N and N - 1 for a + b <= 10 | `uv run pytest problems/even_shift_rado_numbers -q` | 24 s |
| The record from scratch (SAT solver, one call per odd first 1) | `uv run python problems/even_shift_rado_numbers/search.py` | 6 s |

verify.py, search.py and check_lemmas.py share no code: verify.py's search branches on the least open position with
unit propagation over the triples and forces the parity of the first run; search.py asks CaDiCaL (python-sat) once for
each odd first 1; check_lemmas.py's search propagates from a fixed prefix 0^(c-1) 1 with its own stack. The SAT
answers are evidence only; the claims rest on verify.py's search.

Outside this folder (scripts in the round's working files, not repeated here): an earlier session replayed the case-D tree for
a <= 20, b <= 50 (1680 triples (a, b, c), 2.07 million branches, with negative controls); an earlier session replayed cases A-C
for a <= 20, b <= 50 (6043 chains); the second reader's DPLL program in C gave R^e_0(a,b) = N for all 78 pairs with
a + b <= 26 (its output file lists 78 pairs; its note says 77) and the stronger form for every odd c for a + b <= 40,
and a second SAT encoding agreed for a + b <= 16.

## Scratch-copy run

In /home/claude/scratch6-R, a detached copy of main at 9c6b791, with this folder in problems/ and its entry in
status.toml, on 2027-01-01:

- `uv run pytest problems/even_shift_rado_numbers -q`: 28 passed in 25 s.
- `uv run python problems/even_shift_rado_numbers/check_lemmas.py --self-test`: all 9 wrong variants noticed.
- `uv run conjecture-lab status --write` (README tables, docs/results.md, COLLAB.md board) and
  `uv run conjecture-lab time-checks even_shift_rado_numbers` (verify.py: 9.0 s).
- `uv run conjecture-lab check --part 32/146` (all structural, claim-file and control checks for every problem,
  with the claim probes; the verify scripts of this problem only): exit 0, "checked 146 problem(s), 0 settled: ok".
  The full `check` without `--part` was not run.

## Review

None yet by a different model.

## Dead ends

- Guo and Sun's Section 4 (case delta = 1, a not dividing b(b-1)) needs n >= a s^2 + b, larger than N here; an earlier session
  replaced it by the dichotomy D1 and the Coverage Lemma.
- Symbolic propagation from the colours of a and b alone (this repository's first attempt) does not close the case
  a, b in O; the argument needs the least O element c.
- For c <= a the longest colouring with first 1 at c is not a s c + b - 1 (as it is for c > a): e.g. (5,19), c = 3:
  2094 (this repository's data); so no single chain of the case-A kind works there.
- The stronger form fails without the parity of c: at c = s the classical colouring of [1, a s^2 + b - 1] exists
  (check_lemmas.py, self-test).
