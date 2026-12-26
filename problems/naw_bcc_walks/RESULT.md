# Result: Neighbour-avoiding self-avoiding walks on the bcc lattice (OEIS A336906)

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Two terms of OEIS A336906, **a(17) = 5514055728440** and **a(18) = 29605912267400**, with no earlier
source found (searches of 2026-12-17 and 2026-12-24).
Each was counted by two independently written programs that agree on every n they share
and reproduce all published terms a(0..16). The OEIS page was re-read on 2026-12-17: 17
terms, keyword "more", no "Extended by" line. Not submitted to OEIS (that needs Ryan's yes).

One further term (2026-12-24) by two other programs, which also repeat the terms above:

| n | a(n) |
|---|---|
| 19 | 158688978672872 |

From one program only, recorded under `one_program_only` in result.json and not claimed: a(20) = 851192367077384, a(21) = 4559262490817960, a(22) = 24435791659710584, a(23) = 130809791633402744, a(24) = 700617909862198088. a(20) to a(22) were counted
with two different cuts, a(23) twice at the cut 11 + 12 (with and without the mirror symmetry), a(24) once.

## How it was checked

- `uv run python problems/naw_bcc_walks/verify.py` (exit 0; about 7 s before the recount by halves was added): shape, positive ints,
  agreement of the two programs on every n where both ran, a(0..16) equal to OEIS, both
  programs present for each new term, and a(0..8) recounted by a third method (plain Python
  depth-first search in Cartesian coordinates over all 8 first steps, no symmetry).
  Controls: 1 good, 8 bad. A wrong value after a(17) on which the recorded programs agree cannot be
  caught by verify.py.
- Program A, `program_a_symmetric.c` (written by a helper in this session): Cartesian
  coordinates, per-site counters of adjacent walk sites, prefixes of length K expanded only
  when lexicographically minimal under the cubic group (orbit weights). Runs, gcc -O2:
  - N = 18, K = 7, 2 ranks: 1100 s + 1058 s CPU (data/C1_naw_18_r*.log, merged in
    data/C1_naw_18_merged.txt).
  - N = 17, K = 5, unsplit: 432 s CPU (data/C1_naw_17_K5.log), same a(0..17).
- Program B, `program_b_basis.c` (written separately): coordinates in the basis
  u=(1,1,1), v=(1,1,-1), w=(1,-1,1), each candidate's 8 neighbours scanned directly, symmetry
  only for the first two steps (factor 8; second-step weights 1, 3, 3). N = 18 split in 4
  ranks at depth 7: 5455 s + 5437 s + 5406 s + 5426 s CPU (data/B_naw18_*.txt; ranks summed
  for n >= 8). Unsplit, it reproduces a(0..13) in 5 s.
- `uv run python problems/naw_bcc_walks/search.py --record` rebuilds result.json from data/;
  `search.py --run 12` compiles both programs and compares them.

- `verify.py` was extended on 2026-12-24: it now recounts every term to a(17) in full by cutting each walk in the middle, in plain Python (about 1 minute). It
  only compares the recorded values after that. This recount is the same code as program D, so it is not one more independent program; A and B are the
  independent check of the terms it covers.
- Program C, `program_c_halves.cpp` (account B, 2026-12-24, by a helper that saw neither this folder nor the values): a walk of n = p + q steps is a pair of walks from
  its p-th site; for each first half the fitting second halves are counted with bit vectors. Proofs in data/program_c/notes.md. Build: g++ -O3 -march=native, needs AVX-512 VPOPCNTDQ.
- Program D, `program_d_halves.py` (account B, another helper, plain Python integers): the same cut, other data structures, no shared code. `python3 program_d_halves.py bcc N`;
  output in data/program_d.txt (about 10 minutes on one core for the last line). C and D share the idea of the cut and the use of the symmetry group, so they are not as different from each other as A and B are.
- A fifth program (direct search with stabilisers, not kept here) gave a(16), a(17) and a(18) again.

## Review

### Review by account D, 2026-12-25 (a review of correctness, not of novelty)

Reviewer: account D on `claude-fable-5-2`; the author's programs were written on a Claude Opus model, so this is another
model, and no person has reviewed the folder. Commit reviewed: f4f14abc537b1f1513107c464b8a283f301a6dd7.

**Verdict: the three terms hold.** A counting program written by the reviewer from STATEMENT.md gives
a(17) = 5514055728440, a(18) = 29605912267400 and a(19) = 158688978672872, the values recorded here. Whether these
terms appear elsewhere was not looked into in this review.

What was done.

- `docs/review-d/naw_walks_fable_count.c` and `naw_walks_fable_check.py`: a depth-first search over walks, written from
  STATEMENT.md without reading the folder's programs; the first step is fixed and the rest is split into tasks. It
  is a direct search, as programs A and B are, and not a search by halves, as C and D are; so for a(19), which the
  folder had from C and D only, this is a count by a different method.
  - `small` (2 s): a count straight from the definition (all step sequences, the conditions tested pair by pair) for
    n <= 5, the C program without the symmetry for n <= 11, with it and for several ways of splitting; all equal to
    OEIS A336906 as read on 2026-12-25 (still a(0..16)).
  - a(16) = 1027868658200, equal to OEIS (24 s); a(17) (131 s), a(18) (754 s) and a(19) (5,146 s on 4 processes), each
    equal to the recorded value.
- The folder's checks, run again: `verify.py` exit 0 (21 s); controls 1 good accepted, 8 bad rejected; pytest 14 passed.
- Near misses of the reviewer's own for `verify.py` (9): rejected were a(12) raised by 1 in every program's list, a
  last term with one value only, a negative term, terms as strings, a term given twice; a true change of a
  description was accepted, as it must be. **Accepted, though false:** a(19) raised by 8 in every list, a(18) changed
  in every list, and a record without a(19). This is the limit the claim already names: `verify.py` recounts a(0..17)
  and only compares the later values between the programs. For a(18) and a(19) the evidence is the agreement of
  programs written separately, now with this one.

Not checked: programs A, B, C and D were not read or run (their recorded outputs were compared); `search.py` was not
run; `verify.py` was run and not read line by line; Torrie and Whittington 1977 and the other sources were not opened;
the literature search and novelty.toml. Nothing was sent to OEIS.

## Dead ends

None. The fcc analogue is problems/naw_fcc_walks.

## Could this be a paper?

No. These are more terms of a known series; a direct search gets the first of them in under half an hour. The natural use is an OEIS extension, which should also
link A363208 (the same walks up to symmetry and reversal; the OEIS entries do not refer to each other).

## Sources not read

The full text of Torrie-Whittington 1977; the OEIS value search and history; Google Scholar, zbMATH, MathSciNet; the twelve-month arXiv listing in full.
