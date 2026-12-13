# Session: b-lp-ascent (2026-12-13, account B)

(Saved as 2026-12-13-lp-ascent.md on account B's branch; renamed when merged with account A's
session of the same name.)

Problem: [Schrijver–Seymour–Winkler ring loading constant: lower bound by finite certificate](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** Is there a rational instance (u, v), m in 15..20, with alpha(u, v) > 9/8 (k in {1..m}) within reach of a local LP / cutting-plane ascent on the continuous (u, v), started from the 9/8 instances (Maks23 m = 14, Nguyen m = 15) with one or two free extra pairs at every insertion position, or from perturbed/scaled copies?
- **Hypotheses:** u_i, v_i ≥ 0, u_i + v_i ≤ 1; alpha = min over all 2^m z in prod {v_i, -u_i} of max_{k=1..m} |2 P_k - S|. LP results are heuristics; only the exact enumeration over all 2^m choices (C evaluator, then verify.py) decides.
- **Why it matters:** An instance above 9/8 is a new lower bound on C_95; a recorded failure says the 9/8 instances are local maxima of the LP-linearised problem even with spare pairs at m ≤ 20.
- **First experiment:** Cutting-plane LP at the Maks23 m = 14 instance with no extra pair (must report no ascent direction, reproducing Maks23's local-optimality note), then with one free pair inserted at each of the 15 positions (m = 15), witness fixed at the current point, trust region 0.05, iterated until the LP step stops increasing exact alpha.
- **Falsified if:** Every start converges back to exactly 9/8 (LP optimum at the start point with every witness choice tried by the MILP over the active set), at every insertion position, for one and two extra pairs.
- **Stop when:** A verified instance above 9/8, or about 75 minutes of search on one core.
- **Changed since earlier attempts:** The previous session annealed integer numerators with steps ≤ 2/N and never left 9/8; this one moves all coordinates at once along LP directions over continuous (u, v), with witness choice by MILP over the active set, and gives the extra pairs free (not zero) initial values.

## Outcome

No instance above 9/8. The MILP-over-witnesses step confirms the 9/8 certificates are strict
local maxima (no ascent at any radius 0.02 .. 3e-7). With one free extra pair at every position
(372 ascents, m = 15, 16), two free extra pairs (300 ascents, m = 16, 17), scaled copies with 1-3
extra pairs (240 ascents, m = 15..18) and basin hopping (about 500 hops from the two certificates,
m up to 20, plus a random-start run), the best end point is exactly 9/8 every time; many runs
stop at other local maxima (1, 10/9, 11/10, 29/26). Commands and counts: RESULT.md, "How it was
checked" and Dead ends. The hypothesis "spare pairs let an LP direction escape 9/8" is falsified
for m ≤ 20 within these starts.

## Next question

Does a global cutting-plane MILP (all 2m witnesses per choice, choices added as they become
minimal) at fixed m = 12..14 certify an upper bound on alpha over all instances of that size,
showing whether 9/8 is the true maximum for small m?
