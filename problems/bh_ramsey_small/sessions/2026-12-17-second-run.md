# Session: second-run (2026-12-17)

Problem: [Small B_h-Ramsey numbers BR_3(k) and BR_4(k)](../STATEMENT.md). One bounded session.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** does a second, independent search confirm BR_3(6) = 28, and how far do SAT and
  local search push the k = 7..10 lower bounds?
- **Hypotheses:** as in the first session (STATEMENT.md definitions; classes unlabelled).
- **Why it matters:** BR_3(6) rested on one program; the k >= 7 bounds were DFS search limits.
- **First experiment:** `./search_ordered 3 28 6` (C port of verify.py's method, shares no code with
  search_dfs.c); in parallel, simulated annealing and kissat on `gen_cnf.py` instances, raising n.
- **Falsified if:** search_ordered finds a partition of [1, 28] into 6 B_3 sets, or a new partition
  fails verify.py.
- **Stop when:** search_ordered finishes, and each lower-bound ladder hits a 900 to 1500 s timeout.
- **Changed since earlier attempts:** second program for k = 6; SAT and annealing instead of DFS for
  the lower bounds.

## Outcome

- `./search_ordered 3 28 6`: `NO_SPLIT h=3 n=28 k=6 nodes=13122249961` (74 min, 4-core cloud VM).
  BR_3(6) = 28 now rests on two different search programs, like BR_4(6) = 25. Still no certificate.
- New partitions: [1, 34] into 7 B_3 sets (simulated annealing), [1, 40], [1, 45], [1, 51] into
  8, 9, 10 B_3 sets (kissat). So BR_3(7..10) >= 35, 41, 46, 52 (was 33, 39, 44, 50). All pass verify.py.
- No gain for h = 4 at k = 7, 8 within 1200 to 1500 s per instance.

## Next question

- A certificate for k = 6 (cube-and-conquer with LRAT per cube), or an upper bound at k = 7.
