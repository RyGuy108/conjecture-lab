# Result: Two-colour Ramsey number of the octahedron K_{2,2,2}

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

The cell stays open: 30 <= R(K_{2,2,2}, K_{2,2,2}) <= 31 (DS1.18 item 5.13). This problem
adds:

1. **Reproduction (not new):** R >= 30. The Paley colouring of K_29 (vertices Z_29, edge ij
   red iff i - j is a nonzero square mod 29, i.e. red distances 1, 4, 5, 6, 7, 9, 13) has no
   monochromatic K_{2,2,2}. Data: `result.json`; check: `verify.py`. It is one of exactly two
   K_{2,2,2}-free circulants on Z_29 (the other is its complement), and may be the
   colouring behind Harborth and Krause's bound. That is a guess: their paper was not opened,
   and a distance colouring need not be circulant.
2. **LRAT-checked screens of K_30** (no earlier record found, see STATEMENT.md; reviewed for
   correctness on 2026-12-24, see Review):
   no K_{2,2,2}-free colouring of K_30 is invariant under a permutation with k cycles of
   prime length p and 30 - kp fixed points, for
   (p, k) = (29,1), (23,1), (19,1), (17,1), (13,1), (13,2), (11,1), (11,2), (7,1), (7,2), (7,3),
   (7,4), (5,5), (5,4), (5,3), (5,2). The last five were added on 2026-12-23 (account B).
   Every permutation of a given cycle type is conjugate to the one encoded, and relabelling
   keeps a colouring K_{2,2,2}-free, so each case covers all permutations of that type. If a
   prime p >= 7 divides the order of a colouring's automorphism group, then the group has an
   element of order p (Cauchy's theorem), whose type is p^k 1^(30-kp) with kp <= 30: k <= 4 for
   p = 7, k <= 2 for p = 11 and 13, k = 1 for p = 17, 19, 23, 29. All of these are above, so:
   **every K_{2,2,2}-free colouring of K_30, if one exists, has an automorphism group whose
   order has no prime factor >= 7.** This says nothing about orders whose prime factors are
   all 2, 3 or 5, such as 8, 9, 10, 12 or 15; those were not screened directly. For p = 5 the
   types 5^2 1^20 to 5^5 1^5 are settled; 5^1 1^25 and 5^6 are not, so an automorphism of
   order 5 is not yet ruled out (for example, the square of a 10^3 permutation has type
   5^6). Also **the Paley colouring of K_29 has no one-vertex extension** to a
   K_{2,2,2}-free colouring of K_30.
3. **Computational evidence only (no certificate):** exhaustive circulant screens with
   `c/oct.c circ n`: no K_{2,2,2}-free circulant colouring of K_n for n = 26, 27, 28, 30, 31;
   exactly two for n = 29. Account D's separate code gave the same counts on 2026-12-23, trying
   every set of distances.

Nothing here decides R: a K_30 colouring with only small symmetries (orders 2^a 3^b 5^c,
including none) is not ruled out.

## How it was checked

All runs on one core (`nice -n 10`), CaDiCaL 1.7.3 (`/usr/bin/cadical`), drat-trim's
`lrat-check` (commit 2e3b2dc), gcc, Python 3 standard library.

- `python3 problems/octahedron_ramsey_k222/verify.py` (about 0.1 s): re-checks result.json
  in pure Python (for each pair {b,b'}, each pair {c,c'} in their common neighbourhood, two
  further common neighbours of all four) and prints R >= 30. Controls in
  `controls/verify/`: good = Paley, its colour swap, a K_24 colouring from annealing; bad =
  Paley with edge {0,1} or {0,2} flipped (each creates a copy), Paley plus a random 30th
  vertex, K_6 all red, wrong lower_bound, float lower_bound, n as a string, truncated rows,
  diagonal set, asymmetric matrix.
- `python3 problems/octahedron_ramsey_k222/verify_unsat.py` (about 160 s): rebuilds all 17
  CNFs in plain Python (orbit variables; for each copy of K_{2,2,2}, "not all red" and "not
  all blue"; copies through the first vertex of each cycle and copies inside the fixed points
  suffice), checks each SHA-256 and clause count against `unsat.json`, runs its own strict
  LRAT checker on the 9 proofs stored in `proofs/`, and checks no proof for the other 8: for
  those, cake_lpr checks the stored proof of the same CNF hash (see "Stored proofs"). A built-in control checks that the same builder on Z_29
  alone is satisfied by Paley and falsified by Paley with distance 1 flipped. Controls in
  `controls/verify_unsat/`: good = unsat.json; bad = wrong CNF hash, wrong clause count,
  missing instance, lrat_check not "accepted", truncated proof, a proof with a broken final
  step, a valid proof of another instance, an in-repo proof marked external, a wrong hash for
  an external instance, the proved CNF of one cycle type recorded for another, a new external
  instance that is not marked unsatisfiable, and a new external instance with a wrong hash (12 files).
- Clause counts agree between the Python builder and the independent C generator `c/gen.c`
  for every instance (e.g. 35284 for 29x1, 871872 for 13x1, 4491810 for 7x1).
- Solver and checker runs (CNFs written by `verify_unsat.py --write DIR`; commands
  `cadical -q --lrat=true --binary=false F.cnf F.lrat` then `lrat-check F.cnf F.lrat`, which
  printed `c VERIFIED` for each):

  | instance | vars | clauses | solve | check | LRAT bytes |
  | --- | --- | --- | --- | --- | --- |
  | cyclic29x1 | 15 | 35284 | 0.04 s | 0.04 s | 4860 |
  | cyclic23x1 | 39 | 74048 | 0.03 s | 0.04 s | 8036 |
  | cyclic19x1 | 75 | 168398 | 0.07 s | 0.13 s | 12115 |
  | cyclic17x1 | 99 | 281408 | 0.10 s | 0.14 s | 10932 |
  | cyclic13x1 | 159 | 871872 | 0.43 s | 0.76 s | 30138 |
  | cyclic13x2 | 39 | 1004934 | 0.52 s | 0.73 s | 4304 |
  | cyclic11x1 | 195 | 1541558 | 1.2 s | 1.5 s | 43003 |
  | cyclic11x2 | 65 | 993928 | 0.52 s | 0.48 s | 8379 |
  | cyclic7x1 | 279 | 4491810 | 9.0 s | 3.2 s | 625577 (external) |
  | cyclic7x2 | 165 | 1770880 | 3.2 s | 1.4 s | 17002173 (external) |
  | cyclic7x3 | 93 | 1953624 | 1.4 s | 1.2 s | 430639 (external) |
  | cyclic7x4 | 63 | 2393734 | 1018 s | 6 s / 90 s | 258132924 (external) |
  | cyclic5x5 | 95 | 3327380 | 897 s | 6 s / 68 s | 351495735 (external) |
  | cyclic5x4 | 123 | 2986958 | 266 s | 4 s / 87 s | 200603710 (external) |
  | cyclic5x3 | 171 | 2772144 | 161 s | 2 s / 62 s | 88191047 (external) |
  | cyclic5x2 | 239 | 3563278 | 159 s | 2 s / 66 s | 100398285 (external) |
  | paley29_extension | 29 | 4466 | 0.01 s | 0.02 s | 3033 |

  These are account B's runs. The cyclic7x1 to cyclic7x3 proofs were checked by drat-trim's
  lrat-check, cyclic7x4 and cyclic5x2 to cyclic5x5 by lrat_check.c and check_lrat.py from
  problems/ordered_ramsey_five_vertex (check times above, C then Python). Those eight files were
  kept only on the machine that made them; their sizes and SHA-256 are in unsat.json.
- **Stored proofs.** All 17 refutations have a proof in `proofs/manifest.json`, checked by
  cake_lpr: `uv run conjecture-lab check-proofs --problem octahedron_ramsey_k222` (100 s with three
  at a time). For the eight larger ones it is a proof made again by account D, so its hash differs
  from the one in unsat.json; the CNF hash is the same.
- **All 17 proved again** by account D on 2026-12-23 with CaDiCaL 3.1.1 (`cadical -q F.cnf F.drat`,
  with `--plain` for cyclic5x2 and cyclic5x3; then `drat-trim F.cnf F.drat -L F.lrat`). drat-trim,
  lrat-check and cake_lpr accepted 16 of them. For cyclic7x4 drat-trim reached its limit of 50
  minutes twice, so its LRAT proof came from CaDiCaL (`--lrat --no-binary`, 33 minutes), and only
  lrat-check and cake_lpr accepted it.
- **Separate checker** `docs/review-d/octahedron_ramsey_k222_check.py` (3 minutes) builds each CNF
  from all 8,906,625 copies of K_{2,2,2} in K_30, without the shortcut in verify_unsat.py, and gets
  the same 17 hashes. Why the shortcut loses nothing, and why one permutation per cycle type is
  enough, is proved in `docs/review-d/octahedron_ramsey_k222_derivations.md`.
- Search tools (not part of any check): `python3 problems/octahedron_ramsey_k222/search.py
  test` (C counter vs brute force on random graphs with 6 to 12 vertices: agree, and
  copies-through-an-edge sums to 12 times the count), `search.py circ N`, `search.py sa ...`,
  `search.py sat 30 CYCLES TIMEOUT`.
- `python3 -m pytest -q problems/octahedron_ramsey_k222`: 24 tests (finder vs brute force,
  controls, LRAT checker near misses, one small UNSAT instance end to end).

## Review

### Review by account D, 2026-12-24

Model: `claude-fable-5-2` for all of it: a helper on that model did the first pass with its own programs, and the session that
signs this (the same model) read its report, read the encoder, and re-ran the checks marked "again" below. The check of 2026-12-23
by account D on `claude-opus-5-6` is not counted here and was not used as evidence. Authors: accounts A and B (Claude Opus), so
this is a review by a different model for correctness. It is not a novelty review, no prior-art search was repeated, and nothing
here is called new.

Commit reviewed: 15338140f6c4ad66b87aa6d20d6d37139d30932d (main). No receipt: the status stays `partial`.

| Part of the claim | Verdict |
|---|---|
| (1) R(K_{2,2,2}, K_{2,2,2}) >= 30 from the Paley colouring of K_29, a reproduction | holds |
| (2) no K_{2,2,2}-free colouring of K_30 is invariant under a permutation of type p^k 1^(30-kp), for the 16 listed (p, k) | holds |
| (2) so the order of the automorphism group of such a colouring has no prime factor >= 7 | holds |
| (2) the Paley colouring of K_29 has no one-vertex extension | holds |
| (2) "verify_unsat.py rebuilds the 17 CNFs and matches their SHA-256" | holds |
| (2) "cake_lpr checks a stored proof of each" | not checked here (no cake_lpr on the review machine); see below for what was checked instead |
| (3) circulants: none for n = 26, 27, 28, 30, 31 and exactly two for n = 29, as evidence | holds, by a second exact program |
| the cell stays open, 30 <= R <= 31; the citations | not checked: no source was opened |

**Own programs.** `docs/review-d/octahedron_ramsey_k222_fable_check.py` (checker and CNF encoder, written from STATEMENT.md before the
authors' scripts were read) and `docs/review-d/octahedron_ramsey_k222_fable_lrat.c` (an LRAT checker that accepts only steps proved by
unit propagation along their hints). Standard library and C, integers only, nothing loaded from `problems/`.

- *Paley(29)* (`paley`, again): no monochromatic copy in either colour, by two methods (a 4-cycle inside a common neighbourhood; all
  475,020 six-sets with their 15 matchings). result.json is that matrix.
- *Encoder* (`cnf P K`): one variable for each orbit of pairs, and for every one of the 8,906,625 copies of K_{2,2,2} in K_30 (593,775
  six-sets, 15 matchings each, no shortcut) the clauses "not all red" and "not all blue". Tested against brute force on 8 small cases
  (`selftest`, again: 0 mismatches). Its clause sets are identical to those of verify_unsat.py for all 16 cycle types and for the
  extension (`same`, `sameext`; again for 7^4 1^2, 5^2 1^20, 13^2 1^4, 29^1 1^1 and the extension). So the authors' shortcut (copies
  through the first vertex of each cycle and copies inside the fixed points) loses nothing, and no recorded CNF holds a
  symmetry-breaking clause.
- *Refutations from this encoder.* CaDiCaL 3.1.1 refuted the extension and 15 of the 16 cycle-type CNFs, each with an LRAT proof
  accepted by the checker above. For 7^4 1^2 one run gave no answer in 30 minutes. Its clause set is closed under negating every
  literal (`swapclosed`, again), so it is unsatisfiable once F + (x1) + (x2) and F + (x1) + (-x2) are; both were refuted with accepted
  proofs (again: 863,399 and 1,613,371 proof steps, both accepted).
- *Without a solver.* A complete backtracking search in plain Python refutes the extension and the 8 types with p >= 11 (39 to 1,735
  nodes). It was stopped without an answer on 7^2 and 7^3 and not tried on the other types.
- *Stored proofs.* The 9 proofs in `proofs/`, and the 12 asset pairs staged on the review machine (those 9 and 7x1, 7x2, 7x3), have
  the recorded hashes and are accepted by the checker above. The stored proofs of 7x4 and 5x2 to 5x5 were not on the machine and
  were not checked; the refutations from the reviewer's own encoder stand in for them here. The LRAT checker rejects 10 hand-made
  bad proofs and 811 mutants of a good one.
- *Group theory.* An element of prime order p on 30 points has type p^k 1^(30-kp) with 1 <= k <= 30/p: for p >= 7 that is 12 types,
  all in the list. Two permutations of one type are conjugate and renaming the vertices keeps a colouring K_{2,2,2}-free, so one
  permutation per type is enough; Cauchy's theorem does the rest. Orders 2^a 3^b 5^c are not excluded, and an element of order 5
  would have type 5^1 1^25 or 5^6, as the record says. `docs/review-d/octahedron_ramsey_k222_derivations.md`, (ii) and (iii), was read
  and is correct.
  (All of that file, (i) to (iii) and the remark on automorphisms that swap the colours, was derived again by account A on 2027-01-01, no helper: no error found. The file is by account D, on another model than account A's; see COLLAB.md.)
- *Circulants* (`circ N`): every set of red distances, both colours: 0 for n = 26, 27, 28, 30, 31 and the Paley set and its
  complement for n = 29.

**Re-run.** `verify.py`: exit 0; controls 3 good accepted, 10 bad rejected. `verify_unsat.py`: exit 0 (228 s on a loaded machine);
controls: the good one accepted, 12 bad rejected. `uv run pytest -q problems/octahedron_ramsey_k222`: 24 passed.
Not run: `conjecture-lab check-proofs` (needs cake_lpr and the release assets).

**Near misses of the reviewer's own** (not added to controls). verify.py: 26 false or malformed records rejected (single-pair flips
of Paley, K_30 extensions of Paley, float and boolean sizes, a one-sided flip, K_6 with one red edge, which holds a blue copy that
is not induced) and 3 true ones accepted. verify_unsat.py: 22 rejected, among them the extension CNF with one clause dropped, its
hash recomputed, and a genuine proof of that weaker CNF.

**Defects** (none changes a verdict; 3, 4 and 6 were corrected by the reviewer on 2026-12-25, when the freeze on claim texts
ended; 1, 2 and 5 are left for the authors):

1. verify_unsat.py never reads `cnf_vars` or `meaning`. A record with `"cnf_vars": 16` for cyclic29x1 (again: exit 0), with
   `"cnf_vars": 15.0`, or with a `meaning` that names another cycle type (3^10, which nobody refuted) is accepted. The printed
   CLAIM lines are right all the same: the variable count is in the CNF header, which the hash pins, and the hash is tied to the
   cycle type by the instance name. Proposed: require an integer `cnf_vars` equal to the header's, with two bad controls, and
   either build `meaning` in the script or say in its docstring that it is not read.
2. The `meaning` strings in unsat.json leave out "without a monochromatic K_{2,2,2}", so read alone they are false.
3. "Controls in `controls/verify_unsat/`" above names 10 kinds of bad control; there are 12 files
   (`new_external_not_unsat.json` and `new_external_wrong_cnf_sha.json` are not named).
4. STATEMENT.md, Plan: "an LRAT proof accepted by drat-trim" should read "accepted by cake_lpr (proofs/manifest.json)".
5. "All 17 proved again by account D" above describes runs of the Opus session whose output is not the stored proof for 12 of the
   17 (see the `solver` field of each manifest entry); it could not be checked.
6. Wording that this review makes stale and that was left as it is, because claim texts are not the reviewer's to change (Ryan,
   2026-12-24): "without a review verdict" in the `claim` of status.toml, and "no review verdict yet" twice in claims.toml.

**Not checked.** cake_lpr on any proof; the five stored proofs named above; the eight original external proofs of account B (the
files exist nowhere reachable); `c/oct.c`, `c/gen.c`, search.py and the annealing numbers; every source and every prior-art search.

## Dead ends

- 7^4 1^2, 5^5 1^5 and 5^k 1^(30-5k) for k = 2..4 were listed here as UNKNOWN after 60 to
  900 s; with no time limit CaDiCaL refuted them in 3 to 17 minutes each (2026-12-23), and
  they moved to the results above.

- **Simulated annealing** (`c/oct.c sa`, cost = number of monochromatic copies, single-edge
  flips with exact deltas, about 3 million flips per second): from random starts it found a
  K_24 colouring (kept as a control) but stalled at cost 5 (n = 25), 8 (26), 60 (27),
  104 (28) and 170 to 223 (29, several temperatures, 6e7 flips). On K_30 seeded with Paley plus
  a random vertex it drifted to cost 177 to 191. The Paley colouring is far from anything
  annealing reaches, so annealing is not a useful route here.
- **Circulants:** none on Z_26, Z_27, Z_28, Z_30, Z_31 (all 2^13 to 2^15 distance sets).
- **Other prime-order cycle types on K_30, no answer** (CaDiCaL, `c/gen.c` CNFs, no proof):
  5^6 (87 vars, 120 s; a longer run is noted in sessions/), 5^1 1^25 (327 vars)
  (60 s each), 3^10 (145 vars, 300 s), 3^9 1^3 (147 vars, 300 s). Not run: 3^k for k <= 8,
  all 2^k types. Fewer fixed points made these harder, not easier.
- Full K_30 SAT (435 variables, 17.8 million clauses of length 12) was not attempted.
