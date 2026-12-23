# 2026-12-23, account B: cycle types 7^4 1^2 and 5^5 1^5

## Question

Two prime-order cycle types left UNKNOWN by the 2026-12-22 screen (7^4 1^2 after 900 s,
5^5 1^5 after 120 s): does K_30 have a K_{2,2,2}-free colouring invariant under them?

## Done

- CNFs written by verify_unsat.py's own builder (`build_prime(7, 4, 30)`, `build_prime(5, 5, 30)`,
  no colour-swap unit): 63 vars, 2,393,734 clauses and 95 vars, 3,327,380 clauses. The same
  instances from c/gen.c with the colour-swap unit (one extra clause) were refuted first in a
  screen without proofs.
- CaDiCaL 1.7.3, `cadical -q --lrat=true --binary=false`: both UNSAT, in 1018 s and 897 s.
  Text LRAT proofs of 258,132,924 and 351,495,735 bytes, kept outside the repo
  (/home/claude/work/oct/), SHA-256 in unsat.json.
- Both proofs accepted by lrat_check.c (gcc -O2; 6 s each) and check_lrat.py (90 s, 68 s), both
  from problems/ordered_ramsey_five_vertex. drat-trim not run.
- With 7^1 to 7^3 already refuted, no K_{2,2,2}-free colouring of K_30 has an automorphism of
  order 7, so none has one whose order has a prime factor >= 7.
- Literature (2026-12-23): alphaXiv search and a web search for recent work on R(K_{2,2,2},
  K_{2,2,2}), GitHub code and repository search: nothing newer than the existing record.
- verify_unsat.py: TYPES and EXTERNAL extended; two bad controls added for the new entries;
  existing controls carry the new entries so each still fails for its own reason.

## Outcome

Two more cycle types refuted (unreviewed). R(K_{2,2,2}, K_{2,2,2}) is still 30 or 31.

## Next question

5^6 (87 vars): a CaDiCaL screen started 2026-12-23 was still running after an hour. Then
5^k 1^(30-5k) for k = 1..4, after which only 2^a 3^b symmetries would remain.
