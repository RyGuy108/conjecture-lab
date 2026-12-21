# Result: OEIS A303933: odd primitive abundant numbers with 6 distinct prime factors

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Partial. a(6) is not settled here. What was established, all by exact integer computation:

- **Reproductions** (known values, not new): with every exponent <= 60 the program finds
  a(3) = 8 and a(4) = 576; with every exponent <= 30 (and again <= 45) it finds 3913172,
  the published a(5) (Diciunas 2017). The cap is part of the class: the program does not
  prove that larger exponents add nothing for k = 5 (see Dead ends). Odd squarefree counts
  87, 14172, 101053625 for omega = 5, 6, 7 equal Table 1 of Amato–Hasler–Melfi–Parton
  (JNT 2019), and the splits by omega of odd PAN with Omega = 5, 6, 7 add up to their
  Table 2 (121, 15772, 102896101):

  | Omega | omega=3 | 4 | 5 | 6 | 7 | total (Table 2) |
  |---|---|---|---|---|---|---|
  | 5 | 3 | 31 | 87 | | | 121 |
  | 6 | 1 | 19 | 1580 | 14172 | | 15772 |
  | 7 | 0 | 50 | 1819 | 1840607 | 101053625 | 102896101 |
  | 8 | 4 | 137 | 6323 | 3928104 | 345648590105 | + 3475496953795289 (omega=8, Table 1) = 3475842606319962 |

  The Omega = 8 row, with the published squarefree omega = 8 count, reproduces Table 2's
  3475842606319962 exactly (the omega = 7 entry needs prime counts up to 1.02e12).
- **New exact counts** (odd PAN with omega = 6 and every exponent <= E):

  | E | count |
  |---|---|
  | 1 | 14172 (squarefree, known) |
  | 2 | 44129480 |
  | 3 | 675601771 |
  | 4 | 4710298166 |
  | 5 | 35174945279 |
  | 6 | 403420620395 |

  The Omega-split entries for omega = 6 with Omega = 7 and 8 (1840607, 3928104) are also
  new as separate numbers (only their sums over omega were published).
- **New lower bound:** a(6) >= 25643213398757. This is the exact number of odd PAN with
  omega = 6, every exponent <= 8, and either last exponent >= 2 or last prime <= 2^34
  (17219705986174 counted from the 2^32 table, plus 8423507412583 from 38170 longer
  intervals cut at 2^34). For exponents <= 7 the same count is 25403293224874.
- **Evidence only (floats, not claimed):** summing li(hi) - li(lo) over the uncounted parts
  estimates the exponent <= 7 and <= 8 classes at about 5.098e13 and 5.137e13, below
  Liddy's unverified 59687996404445; nothing here contradicts that value.

## How it was checked

Programs (this folder): `opan.c` (enumerator), `pcount.c` (segmented sieve + Lucy_Hedgehog
pi), `picount.c` (2^T sieve table + Meissel's formula; `cap` mode for lower bounds).
Built with gcc 13.3.0 `-O2`; opan links the system libgmp.so.10 (no GMP headers on this
box, so the few prototypes are declared in the file).

Method. N = p_1^e_1 ... p_k^e_k (odd primes increasing) is primitive abundant iff
h(N) > 2 and h(N) r_i < 2 for all i, with h = sigma/n and r_i = 1 - (p_i - 1)/(p_i^(e_i+1) - 1)
(every proper divisor divides some N/p_i). A depth-first search fixes the first k-1 prime
powers; intermediate pruning uses long double with a 1e-12 relative margin in the safe
direction only (a prune never drops a solution). At the last level, with exact GMP integers
a = sigma(prefix), b = prefix: exponent 1 gives the primes s in (max_i floor(a u_i/(2 b v_i - a u_i)), floor((a-1)/(2b-a))],
counted from a sieve table or written out as a "big interval"; exponent >= 2 is possible only
for s0 = floor(a/(2b-a)) + 1, whose exponent is then forced, tested exactly (s0 < 2^64
always occurred, primality by table or deterministic Miller–Rabin). Any exact tie h = 2
aborts (none occurred). A sound stop rule for the last prefix prime's exponent loop
(below) only saves time.

Stop rule (level k-2, prime q, exponent E, A_inf = h(prefix without q) q/(q-1) < 2,
x = A_inf/(2 - A_inf), M = ceil(x) - 1, s* = M + 1, W = h(prefix) r_q(E)). For e >= E the
products A_e r_q(e) only grow, and A_e < A_inf. A last prime s >= M + 2 has
s/(s-1) <= 2/A_inf, so N is never abundant; s <= M fails primitivity once W (1 + 1/M) >= 2;
s = s* needs h(s*^f) > 2/A_inf, i.e. f >= f*, and fails once W h(s*^(f*)) >= 2. When all
apply (or M <= q, s* <= q, s* composite) no exponent e >= E of q completes, so the loop
stops. With the rule off (NOSTOP=1) the counts are unchanged (checked for k = 3, 4 at cap 60, k = 5 at cap 20 and k = 6 at cap 3).

Commands and run times (nice -n 10, shared 4-core box, 2026-12-21):

    gcc -O2 -o opan opan.c -lm -l:libgmp.so.10; gcc -O2 -o pcount pcount.c -lm; gcc -O2 -o picount picount.c -lm
    ./opan 3 60 0 28; ./opan 4 60 0 28                    # 8, 576 (< 2 s)
    ./opan 5 30 0 30; ./opan 5 45 0 30                    # 3913172 (26 s; 89 s)
    ./opan 5 8|12|20 0 30                                 # 3478405, 3879421, 3913134
    ./opan 5 1 0 28; ./opan 6 1 0 32; ./opan 7 1 0 32     # 87, 14172, 101053625
    ./opan K m m 30   (m = 5..8, K = 3..6)                # Omega splits (seconds each)
    ./opan 7 8 8 32 B78; ./pcount B78 300000000           # 217693940832 + 127954649273 (26 s + 10 s)
    ./opan 6 E 0 32 B_E                                   # E = 2..8: 19, 21, 25, 46, 74, 171, 299 s
    ./pcount B_E 300000000   (E = 4, 5, 6)                # pi parts; E = 6 also by picount B_6 32 (26 s), same total
    ./picount B_E 34 0 cap   (E = 7, 8)                   # 8354401440790, 8423507412583 (177 s for both)
    python3 problems/a303933_opan_six_primes/search.py --quick   # rebuilds and re-runs the small classes (9 s)
    python3 problems/a303933_opan_six_primes/verify.py           # independent checks (31 s)

Cross-checks of the prime counting: pcount and picount return pi(10^9) = 50847534,
pi(10^12) = 37607912018, pi(10^13) = 346065536839, pi(10^14) = 3204941750802 (known values);
the k = 6, E = 3 count is the same with the table at 2^32 (all intervals in the table) and at
2^26 (26 intervals sent to pcount): 445065734 + 230536037 = 675601771; E = 6 big intervals give
198358358850 by both Lucy and Meissel.

verify.py (independent, Python integers only, no code from this folder) re-counts a(3)
(cap 60), a(4) (cap 20), squarefree omega = 5, 6, and the Omega = 5, 6, 7 entries for
omega <= 5 by testing every candidate N against the definition; checks the record's sums
against the published tables, that the capped counts increase, the lower-bound sums, and
recounts every interval of length <= 300000 in data/pi_counts_*.txt by Miller–Rabin.
Controls: controls/verify/good (the record), controls/verify/bad (10 near misses).

Total compute used: about 35 CPU minutes.

## Review

Not reviewed yet.

## Dead ends

- Screening prototype (long double, pi table to 5e7, no primitivity at intermediate levels,
  no exponent stop) stalled; replaced by the exact program here.
- No proof that the exponent caps are harmless: exponents of the first primes are not
  bounded by the pruning used (Liddy's largest six-prime OPAN has 3^38), and the stop rule
  covers only the last prefix prime. A rigorous full a(5) or a(6) needs a stop rule for
  every level (the generalised window argument leads to recursive existence searches; not
  done) or an explicit bound such as N < 4^(4^k) (Heath-Brown 1994, not opened here),
  which is far too large to enumerate directly.
- Full counts for E = 7, 8 were not finished: 37252 and 38170 intervals beyond 2^32 with
  endpoints up to 1.2e14; picount ran at about 8 intervals/s on them (about 80 min each),
  over this session's budget. A batched sieve sweep to ~1e11 plus a faster pi (LMO) would do it.
- The prefix counts grow with the cap (k = 6: 12.7M prefixes at E = 6, 58.6M at E = 8);
  a(6) itself needs exponents near 40 on the small primes, far beyond this budget.
