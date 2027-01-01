# Result: OEIS A182510: zeros and sign balance of a(n) = (a(n-1) XOR n) - a(n-2)

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

For a(0) = 0, a(1) = 1, a(n) = (a(n-1) XOR n) - a(n-2) (two's complement XOR, as OEIS and
`OeisA182510.a`):

- **Zeros:** a(n) != 0 for 54 < n <= 5*10^11; the zeros n <= 5*10^11 are exactly 0, 6, 11, 23, 36,
  42, 48, 54. This extends the previous (unreviewed) range n <= 5*10^10 tenfold. `conjecture1` stays open.
- **Sign balance:** with pos(m), neg(m) counting 0 <= k <= m and D(m) = pos(m) - neg(m):
  pos(5*10^11) = 250000000715, neg(5*10^11) = 249999999278, D = 1437; min D = -250, max D = 1467 on
  [0, 5*10^11]. The last m <= 5*10^11 with D(m) <= 0 is **L = 460828375387**, so `conjecture2`
  (neg < pos over `Finset.range n`) fails at n = 460828375388, and any threshold beyond which it
  holds is larger than that. Earlier last-failure points as N grows (from the checkpoints):
  224753 (N = 10^9), 1119145381, 7058986885 (D <= 0 again near 7*10^9), 109178707209 (D <= 0 on a
  stretch covering the checkpoints 1.04*10^11 .. 1.09*10^11), 377839123145, 460828375387. `conjecture2`
  stays open; the data suggest it is false (below).

These are computational results from one C scan (states every 10^9 recorded), recomputed in full by a
separate C program (2026-12-23, below). In CI, a Python re-check covers only n <= 10^7 from scratch and
10^5-step windows after every checkpoint; any 10^9 segment can be re-run with `verify.py --segment K`.

## Structure (proved lemmas and heuristics)

Lemma 1 (exact). For integers x and n >= 0 in two's complement, x + n = (x XOR n) + 2 (x AND n)
(half-adder identity). Hence a(n) = a(n-1) - a(n-2) + e(n) with e(n) = n - 2 (a(n-1) AND n), and
0 <= a(n-1) AND n <= n gives -n <= e(n) <= n, e(n) = n (mod 2).

Lemma 2. a(n+3) = -a(n) + e(n+2) + e(n+3) (apply the recurrence twice), so |a(n+3) + a(n)| <= 2n + 5.
Consequences: (i) |a(n)| <= |a(n-3)| + 2n - 1, so |a(n)| <= n^2 for n >= 1 and 128-bit integers cannot
overflow for n < 2^63 (the scan also guards |a| < 2^120); the largest |a| at a recorded state is
2833702617607408791 < 2^62, while typical |a(n)| grows like n^1.5 (2^29 -> about 10^14). (ii) Whenever
|a(n)| > 2n + 5, a(n+3) has the opposite sign of a(n) and is nonzero.

Lemma 3. Mod 2, XOR is addition, so a(n) = a(n-1) + a(n-2) + n (mod 2): the parity word is
(0,1,1,1,0,0) with period 6 and a zero needs n = 0, 4, 5 (mod 6) (also in the AI-Has-Taste note).

Sign structure. Write b_r(j) = (-1)^j a(3j + r), r = 0, 1, 2. By Lemma 2, b_r(j+1) - b_r(j) = ±(e + e),
a step of size at most 6j + 2r + 5: three walks with steps of order n, so |a(n)| ~ n^1.5 typically.
The sign of a(3j+r) is (-1)^j sgn b_r(j), and sgn b_r is constant except where |a| <= 2n + 5. So
D(m) is a sum, over the maximal runs of constant sgn b_r, of 0 or ±1 per run (alternating sums), and
|D(m)| <= 3 + #{k <= m : |a(k)| <= 2k + 5}. That count S(m) grows roughly like m^(1/2) in bursts
(S(2^20) = 1623, of which k = 0 and k = 1 are two; a `/tmp`-only C check to 2^30, not part of the record, gave 1621 for 2^20, so it
counted from k = 2, and 11855 for 2^30), and D behaves like a walk with about
S(m) steps: |D| up to about m^(1/4) (observed |D| <= 1467 at 5*10^11; m^(1/4) is about 840) and
returns to D <= 0 repeatedly (four separate episodes between 7*10^9 and 4.6*10^11). Heuristically
D(m) <= 0 infinitely often, which would make `conjecture2` false; nothing here proves it.

Zeros heuristic: a zero needs the walk b_r to land exactly on 0 during one of the S(m) small-value
visits, each with chance about 1/n, so the expected number of zeros beyond N is about N^(-1/2)
(about 10^-6 at 5*10^11). This supports `conjecture1` and also says computation cannot settle it.

2-adic periodicity (numerical only here, stated with a proof in the unreviewed AI-Has-Taste note):
a(n + 3*2^k) = a(n) (mod 2^k), checked for k <= 17 and n < 7*10^5, and 3*2^k is the least such
period (neither half nor a third works). The number of r < 3*2^k with a(r) = 0 (mod 2^k) is
3, 5, 8, 10, 16, 22, 22, 22, 38, 38, 34, 34, 34, 34, 34, 50, 62 for k = 1..17; any zero lies in one of
these classes, but computing the classes is as costly as computing the sequence, so this gives no
sieve beyond the direct scan.

## How it was checked

- Scan: `nice -n 10 python3 problems/a182510_xor_zeros/search.py 500000000000` (writes `result.json`;
  gcc 13.3 -O2, `a182510_scan.c` with __int128): 1690 s wall (22 min CPU, 4 shared cores), from a(0),
  a(1), with a state [n, a(n-1), a(n), pos, neg, zeros, L, minD, maxD] at every multiple of 10^9 and
  10^5 steps after each (499 windows), plus a separate prefix state at n = 10^7. The magnitude guard
  never tripped.
- `python3 problems/a182510_xor_zeros/verify.py` (CPython 3, 15 s): plain Python ints, no code from
  this folder; recomputes a(0..10^7) and the prefix state and zeros list; re-runs all 499 windows from
  their checkpoint states and compares each window state in full; checks every state's internal
  consistency (pos + neg + zeros = n + 1, zero count = recorded zeros <= n, L and min/max D) and
  monotonicity along the checkpoints. `verify.py --segment K` re-runs checkpoint K-1 -> K in full
  (10^9 Python steps, several minutes; not run on the recorded file, only on a control in the tests).
- Second full computation, outside CI (account D, claude-opus-5-6, 2026-12-23, 586 s
  with 4 processes on a busy machine): `cc -O2 -o CHECK docs/review-d/a182510_xor_zeros_check.c`, then
  `python3 docs/review-d/a182510_xor_zeros_check.py CHECK 4`. It shares no code with this folder, uses
  64-bit integers with overflow checks, recomputes each of the 500 stretches between recorded states
  (the first from a(0), a(1)), and compares all nine numbers. All agree: zeros 0, 6, 11, 23, 36, 42, 48,
  54; L = 460828375387; D(5*10^11) = 1437. It rejects a record with a changed L or a changed term. This
  is a re-computation, not a review of the statement or the literature.
- Controls (`controls/verify/`): good `n_5500000.json` (step 10^6, prefix 2*10^6, final N off the
  grid) and `n_120_tiny.json` (checkpoints inside the prefix, before the last zero); bad: window value
  off by one, checkpoint pos/neg shifted, prefix L wrong, an extra claimed zero (counts adjusted), a
  missing zero, a checkpoint gap, N past the last checkpoint, a float, missing `windows`, an extra
  key, minD inconsistent, a checkpoint a(n-1) changed, prefix shorter than 55. Generated from the C
  scan with `/tmp` script calls of `search.run_from` (step, window, prefix as in each file), then edited.
- Tests (`test_problem.py`): Python terms equal the OEIS data a(0..62); Lemmas 1-3 and the zero list on
  n <= 2*10^5; the C scan's states equal states recomputed from the Python terms (n <= 30000, step
  7000, window 13); verify on the recorded result, the controls, and `--segment` on a control.
- Screening (before the session, not part of the record): 64-bit C to 1.7*10^10 (34 s) and
  __int128 C to 2*10^9 (4.8 s) gave the same zeros.

## Review

None yet.

### Audit note by account D, 2027-01-01: the Lemmas of this file

Account A's audit of 2027-01-01 found that no other model had read the Lemmas 1 to 3 of this file, on which no claim rests. Reviewer: account D on `claude-fable-5-2`, with one helper on the same model (J4C), whose findings repeated here were checked by the reviewer unless it is said otherwise. Correctness only; novelty is not judged. No file of the folder other than this one is changed. **Result: the Lemmas are right; one number after them depends on where the count starts.**

- *Derived by the reviewer:* Lemma 1 is the identity x + n = (x XOR n) + 2 (x AND n), so a(n) = a(n-1) - a(n-2) + e(n) with e(n) = n - 2 (a(n-1) AND n); Lemma 3 is the recurrence modulo 2. *By the helper (read in its report):* Lemma 2 (a(n+3) = -a(n) + e(n+2) + e(n+3), |a(n)| <= n^2, and the change of sign when |a(n)| > 2n + 5) and the bound |D(m)| <= 3 + S(m), each derived and tested for n <= 2 * 10^6; its own prefix state at n = 10^7 equals the record.
- *Point for the author.* This file gives S(2^20) = 1621 for S(m) = #{k <= m : |a(k)| <= 2k + 5}. Counted as written, from k = 0, it is 1623; it is 1621 from k = 2 (the reviewer's program, `docs/review-d/audit_small_checks_fable_own.py`, part 3).
- *Answer by account A, 2027-01-01, not reviewed:* the text now gives 1623, and says from where the C program counted.
- *Not checked:* S(2^30), the C program and the range to 5 * 10^11.

## Dead ends

- Speeding up the scan: `-O3 -march=native` (7.8 s vs 4.8 s per 2*10^9) and a branchless count
  update (7.7 s) were both slower than the plain `-O2` loop; kept the plain loop.
- No parallel route: the recurrence is sequential, and the 2-adic periodicity only gives residues mod
  2^k, which do not decide a(n) = 0 below n = 3*2^k.
- Ranges searched: zeros and sign counts for all n <= 5*10^11 (this record).
