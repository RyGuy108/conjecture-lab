# Session: exact-values (2026-12-13)

Problem: [Four-colour quadratic polynomial van der Waerden numbers W(x^2 + jx; 4)](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** for each j in {2, 3, 4, 5, 6, 8}, what is the least N such that the graph on
  [N] joining u, v when |u - v| is in D(x^2 + jx) = {|d^2 + jd| : d in Z, d^2 + jd != 0} has no
  proper 4-colouring (that N is W(x^2 + jx; 4), Definition 1.3 of arXiv:2611.14913)?
- **Hypotheses:** the definition above, with d over all integers (so D contains m(j - m) for
  0 < m < j); W is monotone in N (a proper colouring of [N] restricts to [N - 1]), so W = N
  follows from a proper colouring of [N - 1] and a proof that [N] has none.
- **Why it matters:** arXiv:2611.14913 Lemma 4.2 gives only W <= 97 for these six j; matching
  bounds would be new exact values.
- **First experiment:** reproduce the nine Table 1 values with a CaDiCaL 4-colouring encoding
  (vertex 1 fixed to colour 0), then the six target values; time an exact pure-Python
  backtracking search (colours in first-use order, most-constrained vertex first) on each
  UNSAT instance to see whether verify.py can re-prove the upper bounds within 600 s.
- **Falsified if:** the encoding fails to reproduce any Table 1 value, or the independent
  backtracking disagrees with the SAT answer on any instance.
- **Stop when:** the six values are recorded with lower-bound colourings and upper bounds
  either re-proved in verify.py or backed by checked LRAT proofs; or about 2 hours.
- **Changed since earlier attempts:** first session; the screening probe on fm/b-litsweep was
  evidence only (no proof, no recorded colouring).

## Outcome

The encoding reproduced all nine Table 1 values of arXiv:2611.14913 and gave
W(x^2 + jx; 4) = 82, 81, 75, 89, 73, 53 for j = 2, 3, 4, 5, 6, 8
(`uv run python problems/quadratic_vdw_four_colour/search.py`, about 1.5 s). A pure-Python
DSatur backtracking search re-proves every upper bound in about 2 s in total (at most 130,169
nodes, for j = 2), so verify.py carries the upper bounds itself
(`uv run python problems/quadratic_vdw_four_colour/verify.py`). Backtracking and SAT never
disagreed. CaDiCaL 1.9.5 LRAT proofs for all 15 UNSAT instances were checked by the repo's
own check_lrat.py as a cross-check (kept under /home/claude/runs/qvdw/lrat/, not committed).
Unchecked prior art: github.com/zaprice/polyvdw (2020) could not be opened.

## Next question

Open github.com/zaprice/polyvdw and check whether it already lists any of these six values;
then, for small e >= 2 and f not in Table 1, which (e, f) give the largest (W - 1)/(e + |f|)?
