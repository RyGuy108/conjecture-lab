# Session: cycle types 7^4 and 5^k (2026-12-23)

Problem: [Two-colour Ramsey number of the octahedron K_{2,2,2}](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** Does K_30 have a K_{2,2,2}-free 2-colouring invariant under a permutation of
  cycle type 7^4 1^2, 5^6 or 5^k 1^(30-5k) (k = 1..5)? These types were left UNKNOWN by the
  2026-12-21 session after 60 to 900 s.
- **Hypotheses:** as in the 2026-12-21 session: copies are subgraphs, colourings are of all
  edges of K_30, and the permutation rotates consecutive blocks of p vertices and fixes the
  rest (every permutation of the type is conjugate to it).
- **Why it matters:** a satisfying colouring gives R(K_{2,2,2}, K_{2,2,2}) = 31; refuting all
  types with p = 7 shows that no K_{2,2,2}-free colouring of K_30 has an automorphism of order
  7, and the same for p = 5 once all six 5-types are refuted.
- **First experiment:** CaDiCaL 1.7.3 with no time limit on the c/gen.c CNFs for 7^4 1^2, 5^6
  and 5^5 1^5 (colour-swap unit added), three runs at once.
- **Falsified if:** a run returns SAT (then check the colouring with verify.py), or a proof is
  rejected by a checker.
- **Stop when:** every type has an answer with a checked proof, or about 3 hours per run have
  passed.
- **Changed since earlier attempts:** no time limit (the earlier runs stopped at 60 to 900 s),
  and proofs made on the CNFs from verify_unsat.py's own builder.

## Outcome

- Screens (c/gen.c CNFs with the colour-swap unit, no proofs): 7^4 1^2, 5^5 1^5, 5^4 1^10 and
  5^3 1^15 UNSAT within 10 to 20 minutes each.
- Certified (verify_unsat.py's `build_prime(p, k, 30)`, no colour-swap unit; `cadical -q
  --lrat=true --binary=false`): 7^4 1^2 in 1018 s, 5^5 1^5 in 897 s, 5^4 1^10 in 266 s,
  5^3 1^15 in 161 s, 5^2 1^20 in 159 s, all UNSAT. Text LRAT proofs of 88 MB to 351 MB kept
  outside the repo (/home/claude/work/oct/), sizes and SHA-256 in unsat.json, each accepted by
  lrat_check.c (gcc -O2) and check_lrat.py from problems/ordered_ramsey_five_vertex. drat-trim
  not run. Re-create with `python3 problems/octahedron_ramsey_k222/verify_unsat.py --write DIR`
  and the CaDiCaL command above.
- With 7^1 to 7^3 refuted earlier, no K_{2,2,2}-free colouring of K_30 has an automorphism of
  order 7, so none has one whose order has a prime factor >= 7.
- 5^6 (87 vars) and 5^1 1^25 (327 vars) had no answer when this was written; both were still
  running.
- Literature (2026-12-23): alphaXiv search and a web search for recent work on
  R(K_{2,2,2}, K_{2,2,2}), and GitHub code and repository search: nothing newer than this
  record.
- verify_unsat.py: TYPES and EXTERNAL extended; two bad controls for the new entries; the
  existing controls carry the new entries so each still fails for its own reason.

## Next question

Do 5^6 and 5^1 1^25 also have no K_{2,2,2}-free invariant colouring of K_30? If so, no such
colouring has an automorphism of order 5 either, and the 3^k types come next.
