# Session: anneal-above-9-8 (2026-12-12)

Problem: [Schrijver–Seymour–Winkler ring loading constant: lower bound by finite certificate](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** Is there an instance (m ≤ 22, entries in (1/N)Z, N in {16,20,24,32,48}) with alpha(u, v) > 9/8 under the k in {1..m} convention of STATEMENT.md?
- **Hypotheses:** u_i, v_i ≥ 0, u_i + v_i ≤ 1, alpha = min over all 2^m sign choices of max over k = 1..m; only the sup over instances matters.
- **Why it matters:** any such instance is a new lower bound on C_95 (record 9/8); a negative search documents where 9/8 holds up.
- **First experiment:** exact C evaluation of the Maks23 m = 14 certificate (must give 9/8), then annealing from random starts for m = 12..22, N = 24, about 1 min per (m, N), scoring alpha then fewer minimizing z.
- **Falsified if:** the annealer cannot even reach 9/8 from random starts (then the search is too weak to say anything), or every run tops out at 9/8.
- **Stop when:** a verified instance > 9/8, or about 40 minutes of total search (one core, each run ≤ 20 min).
- **Changed since earlier attempts:** first attempt here; prior public searches (Maks23, Nguyen) used N = 16 or 48 and m ≤ 16; this one also tries N = 20, 24, 32 and m up to 22.

## Outcome

No instance above 9/8. Exact reproduction of 9/8 (Maks23 m = 14; also Nguyen m = 15):
`python3 problems/ring_loading_beta/verify.py`. Full search
(`python3 problems/ring_loading_beta/search.py`, 631 s, one core): 40 random-start runs
(N in {16,20,24,32}, m in {12..20}) all stalled at exactly alpha = 1; 48 warm-start runs from the
two 9/8 instances (N = 32, 48, up to 4 extra pairs) stayed at 9/8 or drifted lower. The idea
"finer denominators and spare pairs let local search pass 9/8" is falsified for single-pair
moves of size ≤ 2/N. Details in RESULT.md, Dead ends.

## Next question

Does an exact LP ascent over the continuous (u, v) at m = 16..20, started from the 9/8 instance
with one or two free extra pairs (not zero-initialised), find any direction that raises alpha?
