# Session: sat-reproduce-and-forcing-sets (2026-12-12)

Problem: [Three-colour Rado number of ax + 11y = 11z](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Written down after the first experiment (the a = 17 SAT run) rather than before it.

- **Question:** does every 3-colouring of {1, ..., N(a)}, N(a) = a³ + a² + 23a + 1, have a
  monochromatic solution of ax + 11y = 11z for the a the paper computed, and is there a finite
  set of polynomials in a (one set per residue class of a mod 11) that already forces one?
- **Hypotheses:** a ≥ 17, gcd(a, 11) = 1; x, y, z in {1, ..., N(a)}, not necessarily distinct.
- **Why it matters:** a finite polynomial forcing set, checked by SAT on its identities, would
  prove the upper bound for a whole residue class (as in Khamseh–Safareh, arXiv:2611.01714).
- **First experiment:** CaDiCaL on the full instance at a = 17, n = 5593 and n = 5594.
- **Falsified if:** the instance at N(17) is satisfiable, or every polynomial pool is.
- **Stop when:** a polynomial set is found, or the pools stay 3-colourable after a few
  hundred thousand polynomials; about an hour either way.
- **Changed since earlier attempts:** first attempt.

## Outcome

- **SAT reproduces the upper bound.** At a = 17 the instance is satisfiable at n = 5593 and
  unsatisfiable at n = 5594 (CaDiCaL 1.7.3, 4 s). `sat_upper.py` repeats the unsatisfiable run at
  N(a) for every a in the domain up to 32 (a = 34 ran out of memory at 15 GB). Every LRAT
  proof was verified by drat-trim's `lrat-check` and by our `check_lrat.py`, so the status
  moved to `partial` for these a (sat_upper.json, RESULT.md).
- **The refutations do not shrink to a fixed size.** The integers used by the refutation
  (`sat_upper.py --core`) number 711 at a = 17 and 2,124 at a = 28, close to the a² growth of
  N(a)/a. Repeating the core extraction on the a = 17 core brought it to 407 before I stopped.
  Most of each core sits in a few residue classes mod a: at a = 17, 320 of 711 integers are
  ≡ 4; at a = 28, 594 are ≡ 16, 442 ≡ 13 and 238 ≡ 18. With a = 11m + 6, the classes 4 → 16
  and 4 → 13 fit y ≡ m − 14 and y ≡ −2m − 11 (mod a), but that is a guess from two values of a.
- **Polynomial pools were 3-colourable (dead end for now).** `forcing_pool.py` grew pools of
  polynomials for a ≡ 6 (mod 11) from the breakpoints of the Theorem 1.3 colouring and closed
  them under y → y ± a·x/11. Pools of 7,827, 77,651 and 24,858 polynomials (the last with the
  seeds (αa + β)/11, |β| ≤ 200) all had a 3-colouring of their identity hypergraph. Together
  with the core growth, this suggests a finite polynomial set of this kind may not exist for
  b = 11, and an argument that runs along whole progressions y + a·k·j is needed. A summary of
  Uyar's unreviewed preprint says it used per-residue "symbolic propagation certificates" for
  b ≤ 10, which would fit; we have not read the preprint and use nothing from it.

## Next question

Can the a = 17 and a = 28 refutations be rewritten as a few propagation steps along the
progressions ≡ m − 14 and ≡ −2m − 11 (mod a), so that the same steps work for every a ≡ 6
(mod 11)? Separately: a smaller encoding (or more memory) to reach a = 34 and beyond.
