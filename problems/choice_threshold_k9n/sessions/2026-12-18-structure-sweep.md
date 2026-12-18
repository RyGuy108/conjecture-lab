# Session: structure-sweep (2026-12-18)

Problem: [Choice number of K_{9,n}: the 7-choosability threshold t_2(7)](../STATEMENT.md).

## Contract

- **Question:** Does Conjecture 8.1 of arXiv:2612.00371 hold at l = 7, i.e. is t_2(7) = 363671?
- **Hypotheses:** The paper's covering criterion (Lemma 2.1), weight bound (Thm 2.2), type S bound (Thm 4.2) and structure theorems (Thms 7.3, 7.6, stated for every l >= 3) as published.
- **Why it matters:** l = 6 is now done in the lab (choice_threshold_k8n); l = 7 is the next case of the conjecture.
- **First experiment:** sweep every type C configuration with the closed-form weight (eq. 18) at l = 7 and keep those whose weight bound is below 363671.
- **Falsified if:** some admissible family of nine 7-lists has cov < 363671.
- **Stop when:** all three types are covered, or a family below 363671 is found.
- **Changed since earlier attempts:** At l = 7 the full covering LP of a type C family has about 10^5 rows; the certificate LP is reduced to colour-class signatures (one weight per orbit of the within-class colour permutations), which is exact for the LP and gives integer certificates checked on every 7-set.

## Outcome

Type C: 56,720 configurations, 6 survive the weight bound, the same six patterns as at l = 6; signature-LP integer certificates give cov >= 363671 for each (three of them exactly 363671).
Type T: 43,834 configurations, minimum 7^7 W = 380984.76 > 363671. Type S: 3,829,325 core vectors, minimum 388423.
So every family has cov >= 363671, and the canonical family with an explicit completion gives a non-7-choosable K_{9,363671}: t_2(7) = 363671.

## Next question

Is the canonical family the unique extremal one at l = 7? As at l = 6, the families (0,1,0),(1,1,0)^6 and (0,0,0),(1,1,0)^6 also have LP bound exactly 363671.
