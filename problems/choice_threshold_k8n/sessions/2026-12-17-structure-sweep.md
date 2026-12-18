# Session: structure-sweep (2026-12-17)

Problem: [Choice number of K_{8,n}: the 6-choosability threshold t_2(6)](../STATEMENT.md).

## Contract

- **Question:** Does Conjecture 8.1 of arXiv:2612.00371 hold at l = 6, i.e. is t_2(6) = 21038?
- **Hypotheses:** The paper's covering criterion (Lemma 2.1), weight bound (Thm 2.2), type S bound (Thm 4.2) and structure theorems (Thms 7.3, 7.6) as published.
- **Why it matters:** The paper settles l <= 5; l = 6 is the first open case.
- **First experiment:** sweep every type C configuration with the closed-form weight (eq. 18) and keep those whose weight bound is below 21038.
- **Falsified if:** some admissible family of eight 6-lists has cov < 21038.
- **Stop when:** all three types are covered, or a family below 21038 is found.
- **Changed since earlier attempts:** The paper's archive at l = 6 only ran restricted searches (best 21840 and 21972 there).

## Outcome

Type C: 13957 configurations, 6 survive the weight bound, and LP-dual integer certificates show each has cov >= 21038.
Type T: 13510 configurations, minimum weight bound 21931.25. Type S: 1,122,945 core vectors, minimum 21972.
So every family has cov >= 21038, and the canonical family gives a non-6-choosable K_{8,21038}: t_2(6) = 21038.
Annealing on the weight found nothing better (Dead ends in RESULT.md).

## Next question

Is the canonical family the unique extremal one? Two non-canonical type C families also have LP bound exactly 21038; an exact cov for them settles it.
