# Result: Neighbour-avoiding self-avoiding walks on the fcc lattice (OEIS A336907)

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

One term of OEIS A336907, **a(16) = 24724822825740**, with no earlier source found (searches of
2026-12-17 and 2026-12-24). It was counted by two
independently written programs that agree on every n they share and reproduce all published
terms a(0..15). The OEIS page was re-read on 2026-12-17: 16 terms, b-file to n = 15,
keyword "more", no "Extended by" line. Not submitted to OEIS (that needs Ryan's yes).

One further term (2026-12-24) by two other programs, which also repeat the terms above:

| n | a(n) |
|---|---|
| 17 | 161334270752988 |

From one program only, recorded under `one_program_only` in result.json and not claimed: a(18) = 1052197410854820, a(19) = 6859106457171372, a(20) = 44694802811041260, a(21) = 291126925521870996. All but the last were counted with
at least two different cuts.

## How it was checked

- `uv run python problems/naw_fcc_walks/verify.py` (exit 0; about 7 s before the recount by halves was added): shape, positive ints,
  agreement of the two programs on every n where both ran, a(0..15) equal to OEIS, both
  programs present for each new term, and a(0..7) recounted by a third method (plain Python
  depth-first search in Cartesian coordinates over all 12 first steps, no symmetry).
  Controls: 1 good, 7 bad. A wrong value after a(16) on which the recorded programs agree cannot be
  caught by verify.py.
- Program A, `program_a_symmetric.c` (adapted from the bcc program A): Cartesian
  coordinates, steps the 12 permutations of (+-1, +-1, 0), per-site counters of adjacent
  walk sites, prefixes of length K expanded only when lexicographically minimal under the
  cubic group (orbit weights). N = 16, K = 6, 4 ranks, gcc -O2: about 595 s CPU each
  (data/A16_*.log; ranks summed for n >= 7, n <= 6 taken from rank 0). Unsplit it
  reproduces a(0..14).
- Program B, `program_b_basis.c` (written separately): coordinates in the primitive basis
  a1 = (0,1,1), a2 = (1,0,1), a3 = (1,1,0), the 12 neighbours of each candidate scanned
  directly, symmetry only for the first two steps (factor 12; second-step weights 1, 4, 2).
  N = 16 split in 4 ranks at depth 7: 2355 s + 2361 s + 2354 s + 2365 s CPU
  (data/B16_*.txt; ranks summed for n >= 8). Unsplit it reproduces a(0..13).
- `uv run python problems/naw_fcc_walks/search.py --record` rebuilds result.json from data/;
  `search.py --run 11` compiles both programs and compares them (about 2 s).
- Literature (2026-12-17): a(1) and a(3..14) agree with 12 times Table I of Ishinabe, Phys. Rev.
  A 41 (1990) 2919, the longest printed fcc series found (test_problem.py checks this). Its N = 2
  entry, 11, matches the number of all 132 two-step SAWs, not a(2) = 84, or is a misprint (see STATEMENT.md).

- `verify.py` was extended on 2026-12-24: it now recounts every term to a(16) in full by cutting each walk in the middle, in plain Python (about 3 minutes). It
  only compares the recorded values after that. This recount is the same code as program D, so it is not one more independent program; A and B are the
  independent check of the terms it covers.
- Program C, `program_c_halves.cpp` (account B, 2026-12-24, by a helper that saw neither this folder nor the values): a walk of n = p + q steps is a pair of walks from
  its p-th site; for each first half the fitting second halves are counted with bit vectors. Proofs in data/program_c/notes.md. Build: g++ -O3 -march=native, needs AVX-512 VPOPCNTDQ.
- Program D, `program_d_halves.py` (account B, another helper, plain Python integers): the same cut, other data structures, no shared code. `python3 program_d_halves.py fcc N`;
  output in data/program_d.txt (about 10 minutes on one core for the last line). C and D share the idea of the cut and the use of the symmetry group, so they are not as different from each other as A and B are.
- A fifth program (direct search with stabilisers, not kept here) gave a(14), a(15) and a(16) again.

## Review

### Review by account D, 2026-12-25 (a review of correctness, not of novelty)

Reviewer: account D on `claude-fable-5-2`; the author's programs were written on a Claude Opus model, so this is another
model, and no person has reviewed the folder. Commit reviewed: 026c4a13f6f4f78a1625e927fffd51a71855a2ce.

**Verdict: the two terms hold.** A counting program written by the reviewer from STATEMENT.md gives
a(16) = 24724822825740 and a(17) = 161334270752988, the values recorded here. Whether these terms appear elsewhere was
not looked into in this review.

What was done.

- `docs/review-d/naw_walks_fable_count.c` and `naw_walks_fable_check.py` (the same two files as for naw_bcc_walks): a
  depth-first search over walks, written from STATEMENT.md without reading the folder's programs; the first step is
  fixed and the rest is split into tasks. It is a direct search, as programs A and B are, and not a search by
  halves, as C and D are; so for a(17), which the folder had from C and D only, this is a count by a different method.
  - `small` (2 s): a count straight from the definition (all step sequences, the conditions tested pair by pair) for
    n <= 4, the C program without the symmetry for n <= 9, with it and for several ways of splitting; all equal to
    OEIS A336907 as read on 2026-12-25 (still a(0..15)).
  - a(14) = 579649775796 and a(15) = 3786953782764, equal to OEIS; a(16) (523 s) and a(17) (3,388 s on 4 processes), each
    equal to the recorded value.
- The folder's checks, run again: `verify.py` exit 0 (61 s); controls 1 good accepted, 7 bad rejected; pytest 14 passed.
- Near misses of the reviewer's own for `verify.py` (9): rejected were a(12) raised by 1 in every program's list, a(16)
  changed in every list, a last term with one value only, a negative term, terms as strings, a term given twice; a
  true change of a description was accepted, as it must be. **Accepted, though false:** a(17) raised by 8 in every
  list, and a record without a(17). This is the limit the claim already names: `verify.py` recounts a(0..16) and only
  compares the later value between the programs. For a(17) the evidence is the agreement of programs written
  separately, now with this one.

Not checked: programs A, B, C and D were not read or run (their recorded outputs were compared); `search.py` was not
run; `verify.py` was run and not read line by line; Ishinabe 1990 and Torrie and Whittington 1977 were not opened, so
the comparison with Ishinabe's Table I in the claim is the author's; the literature search and novelty.toml. Nothing was
sent to OEIS.

## Dead ends

a(17) was not attempted with programs A and B (estimated 5 h and 21 h CPU); programs C and D gave it later.

## Could this be a paper?

No. These are more terms of a known series; a direct search gets the first of them in about 40 minutes of CPU. The natural use is an OEIS extension, which should also
link A363209 (the same walks up to symmetry and reversal; the OEIS entries do not refer to each other).

## Sources not read

The full text of Torrie-Whittington 1977; the OEIS value search and history; Google Scholar, zbMATH, MathSciNet; the twelve-month arXiv listing in full.
