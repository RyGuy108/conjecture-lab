# Result: OEIS A303933: odd primitive abundant numbers with 6 distinct prime factors

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Partial. a(6) is still not settled. Round 10 (session `2026-12-21-v3-10-capped`) adds:

- **New exact counts with a large exponent of 3** (omega(N) = 6, 3^e exactly divides N, every
  other exponent <= 40; this class is finite, so its count needs no stop rule; the round-6
  rule stays on and only saves time):

  | e | table part (s <= 2^32) | pi part (s > 2^32) | count | intervals > 2^32 | unsure stop tests |
  |---|---|---|---|---|---|
  | 10 | 21941048204 | 44845501358 | 66786549562 | 615 | 111 |
  | 11 | 24908874481 | 56399919613 | 81308794094 | 833 | 416 |
  | 12 | 32879081975 | 78748571405 | 111627653380 | 479 | 85 |
  | 13 | 40562759652 | 77382229017 | 117944988669 | 496 | 150 |
  | 14 | 38383691156 | 100840420504 | 139224111660 | 1406 | 125 |
  | 15 | 37151681583 | 89320574734 | 126472256317 | 1972 | 159 |
  | 16 | 30699495243 | 119849327405 | 150548822648 | 520 | 151 |
  | 17 | 27232776018 | 127729930042 | 154962706060 | 714 | 149 |
  | 18 | 17225012158 | 221569793993 | 238794806151 | 654 | 131 |
  | 19 | 14384519443 | 207849264823 | 222233784266 | 683 | 233 |
  | 20 | 8986946568 | 304913913209 | 313900859777 | 748 | 172 |
  | 21 | 4087896868 | 183794269644 | 187882166512 | 1154 | 352 |
  | 22 | 1713301918 | 112906338519 | 114619640437 | 1036 | 255 |
  | 23 | 787916961 | 188920228271 | 189708145232 | 1044 | 257 |
  | 24 | 344137377 | 33024128059 | 33368265436 | 1084 | 274 |
  | 10..24 | 301289139605 | 1948094410596 | **2249383550201** | 13438 | 3020 |

  caphit = 0 and s0_big = 0 in every run; 983568897 five-prime prefixes in all. These
  classes are disjoint from the uncapped slices e = 1..9.
- **New lower bound a(6) >= 59580612918660** = 57331229367038 (slices e = 1..9) +
  2249383550201 (capped slices e = 10..24) + 1421 (round-8 witnesses in neither: e > 24).
  The 5760 witnesses with e <= 24 all have every other exponent <= 23, so they lie
  inside the capped slices and are counted once. (Round 8: 57331229374219.)
- **Comparison with Liddy:** the new bound is 107383485785 below Liddy's unverified
  59687996404445, so still no contradiction. Of the 2356767037407 that Liddy's value needs
  from 3^10 | N, the capped slices e = 10..24 supply 2249383550201 (95.4%). The slices
  are far from monotone (e = 20: 313900859777; e = 21: 187882166512, e = 22: 114619640437, e = 23: 189708145232, e = 24: 33368265436),
  so whether the rest (e > 24, and exponents above 40 on the other primes) fits in the
  remaining 107383485785 is open; no extrapolation is claimed.
- **Cap check:** at e = 10 the table parts for caps 10, 14, 18, 40 are 18451663933,
  21864249871, 21940849501, 21941048204 (exploration runs), so the cap 40 cuts little there;
  how much it cuts at larger e is not measured.
- **Stop rule on/off at e = 10, cap 10:** the same table part 18451663933; without the rule
  the run makes 14 more intervals beyond 2^32 (126 against 112), and pisweep finds 0 primes
  in all 14, so the counts agree (falsification check of the rule, passed).

### Round 8 results (kept)

Round 8 (session `2026-12-21-v3-slices-10-up`) added:

- **The exponent of 3 goes well past 38, so the slices do not end near e = 43.** An explicit
  six-prime odd PAN with 3^51 exactly dividing it:

      N = 3^51 * 5^5 * 17^7 * 251 * 570407 * 3235871116301

  (h(N) > 2, h(N/p) < 2 for each of its six primes, and 3^50 * 5^5 * ... is deficient; all
  six bases prime by deterministic Miller-Rabin with bases 2..41, valid below 3.3e24). With
  `witnesses.py`, 7181 such N with 3^e || N, e >= 10, are recorded in
  `data/witnesses_v3_ge10.txt.gz`; they cover every e = 10..43 and also e = 45 and 51
  (counts per e in result.json). Construction: if R is a product of five prime powers
  (primes >= 5) with h(R) > 4/3 and h(R/t) < 4/3 for every prime t | R, then 3^e R with e the
  least exponent making h(3^e) h(R) > 2 is primitive abundant (h(N/3) < 2 by minimality and
  h(N/t) < (3/2)(4/3) = 2); R is built greedily so that h(R) lands just above 4/3, and every
  N is then re-tested against the definition.
- **Consequence for the stop rule.** By Lemma 1 (below), the five prime powers R of that N
  are a witness of the window problem for the prime 3 at every E <= 51, so no stop test
  based on Lemma 1 can end the loop over the exponent of 3 below E = 52. Round 6's "the test
  gives up for e >= 43" is therefore not only a precision limit: up to E = 51 the correct
  answer is "exists". Making the prime loops multi-precision would not, by itself, end the
  slice sequence near 43, and the true end is unknown (at least 51).
- **Lower bound** (round 8; superseded by round 10) a(6) >= 57331229367038 + 7181 = **57331229374219** (the e = 1..9 slices of
  round 6 plus the explicit N with e >= 10, which no counted slice contains). verify.py
  re-checks every witness with its own code. This is a small step; its point is the
  existence of large e, not the size of the bound.
- **No new slice.** The slice e = 10 did not finish (see Dead ends): under 3^10 the loop
  over the exponent of 5 runs past 5^43 without a stop (the test answers "exists" or gives
  up), while the running count has not changed since 5^28. Each slice from e = 10 on costs
  more than 20 CPU minutes here, and there are at least 42 of them.
- **Comparison with Liddy:** still neither confirmed nor contradicted. Liddy's unverified
  59687996404445 needs the N with 3^10 | N to contribute 2356767037407; what is shown here is
  that this part is at least 7181 and spread over at least the exponents 10..43, 45, 51.
  No estimate of the e >= 10 part is offered: the slices are far from monotone (e = 7 is 30
  times e = 6), so extrapolating from e = 8, 9 would mean nothing. Liddy–Riedl list
  3^38 5^28 17^16 257^8 65537^4 4294967291^2 as the largest six-prime OPAN (largest N);
  the N above are smaller numbers (3^51 ... is about 10^57), so this is no contradiction
  either.

### Round 6 results (kept)

Round 6 (session `2026-12-21-general-stop-rule`) added:

- **A proved stop rule for every exponent loop** (`opan2.c`, proof below). The enumerator
  now runs with no exponent cap: every loop ends by a proved stop or because the prefix is
  abundant, and the run reports `caphit` (loops cut by the safety cap of 3000) and
  `exist_unknown` (stop tests that gave up and answered "exists", which only lets a loop
  run on). `caphit` is 0 in every run quoted here, so no count rests on a cap;
  `exist_unknown` is 0 for k <= 5 and small but nonzero for k = 6 (per slice below).
- **Proved reproductions** (known values, not new): with no cap at all, a(3) = 8,
  a(4) = 576 and a(5) = 3913172 (5.4 s for a(5); 259892 stop tests, none unsure). The
  a(5) value of Diciunas (2017, per OEIS) is now reproduced without any assumption on
  exponents. verify.py re-derives a(3) and a(4) uncapped with its own Python version of
  the rule. By-product: the stop test alone shows that no five-prime odd PAN has 3^25 | N
  (`STOPSCAN`, below).
- **New exact counts by the exponent of 3** (omega(N) = 6, 3^e exactly divides N, no cap on
  any other exponent):

  | e | table part (s <= 2^32) | pi part (s > 2^32) | count | intervals > 2^32 |
  |---|---|---|---|---|
  | 1 | 22110180 | 0 | 22110180 | 0 |
  | 2 | 2619729404 | 2019405152 | 4639134556 | 45 |
  | 3 | 12638936312 | 11792498209 | 24431434521 | 343 |
  | 4 | 3313849581 | 715208430 | 4029058011 | 3 |
  | 5 | 26417893388 | 58478775275 | 84896668663 | 509 |
  | 6 | 196160016044 | 266938120562 | 463098136606 | 1385 |
  | 7 | 16835701274459 | 33732904694883 | 50568605969342 | 36377 |
  | 8 | 431146785879 | 5262315625398 | 5693462411277 | 6279 |
  | 9 | 158011462724 | 330032981158 | 488044443882 | 1542 |
  | 1..9 | 17666032057971 | 39665197309067 | **57331229367038** | 46483 |

  Run statistics for the slices (recorded run): caphit = 0 in every slice; stop tests
  that gave up (answered "exists", so the loop just ran on): 0, 8, 142, 0, 152, 294, 1132,
  2682, 613 for e = 1..9, out of 220773594 stop tests; 219569868 five-prime prefixes;
  largest exponents reached at prefix positions 2..5: 31, 22, 16, 10; 1402 CPU s.

  Every six-prime odd PAN has 3 as its least prime (5/4 · 7/6 · ... · 19/18 < 2), so the
  last row is the exact number of six-prime odd PAN with 3^10 not dividing N, and a new
  lower bound **a(6) >= 57331229367038** (round 5: 25643213398757).
- **Comparison with Liddy:** Liddy's unverified a(6) = 59687996404445 would need the
  numbers with 3^10 | N to contribute exactly 2356767037407. The slices for e = 8, 9 are
  5.7e12 and 4.9e11, but the slices are far from monotone (e = 4 is below e = 3, e = 7 is
  30 times e = 6), so nothing here confirms or contradicts the value. Our partial count
  does not exceed it (57331229367038 < 59687996404445), so there is no contradiction.
- **Batched prime counting** (`pisweep.c`): all interval endpoints are sorted; pi at an
  endpoint is Meissel's formula (with an extra exact leaf phi(y, b) = pi(y) - b + 1 + P2(y, b)
  when p_(b+1)^3 > y) or, when the previous endpoint is close (gap <= x/5000), the previous
  value plus a sieve count of the gap. The 46483 intervals above (46467 distinct endpoints,
  4987 Meissel evaluations, 41480 sieved gaps, largest endpoint about 2.9e14) took 216 s,
  against about 8 intervals/s for round 5's picount.
- **What blocks the full a(6) here:** (i) time: the slices for e = 5..9 took 200-280 CPU s
  each and the enumeration would have to run to e near 40 (Liddy lists 3^38 5^28 17^16
  257^8 65537^4 4294967291^2); (ii) the stop test for 3 itself: run alone (`STOPSCAN`) it
  proves nothing for e >= 43 because the windows then need primes beyond 2^62 inside the
  test, which this version does not handle (it answers "unsure", which is safe but never
  stops). See Dead ends.

### Round 5 results (kept)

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

### Round 10: capped slices e = 10..24

Commands and run times (nice -n 10, one process at a time, 2026-12-21/22; scratch outside the
repo, interval files merged into data/pi_counts_k6_v3_capped.txt.gz, 13438 lines "e lo hi count"):

    gcc -O2 -o opan2 opan2.c -lm -l:libgmp.so.10; gcc -O2 -o pisweep pisweep.c -lm
    E1MIN=e E1MAX=e ./opan2 6 40 0 32 B_e.txt      # e = 10..24, one run each, 282-361 CPU s each (about 81 CPU min)
    ./pisweep B_e.txt 32                           # e = 10..24, 19-34 CPU s each (about 6 CPU min); largest endpoint about 5.0e12
    ./pisweep --check 32                           # pi(10^k) up to 10^14 and the sieve checks: all ok (30 s)
    E1MIN=10 E1MAX=10 ./opan2 6 C 0 32 B.txt       # C = 10, 14, 18: exploration of the cap (50, 91, 125 s)
    NOSTOP=1 E1MIN=10 E1MAX=10 ./opan2 6 10 0 32   # stop rule off: same table part, 14 extra intervals, 0 primes in them (480 s)
    python3 problems/a303933_opan_six_primes/verify.py   # 30 s

The cap applies to every exponent (ECAP), so with e <= 40 it is the class "3^e || N, every
other exponent <= 40". Each run's own statistics (count, caphit = 0, s0_big = 0, prefixes,
stop calls, unsure stop tests) are in result.json; the interval list of each run was matched
line by line against pisweep's output before merging. verify.py checks that the capped
slices follow e = 9 without gaps, that parts add up to slices and slices to the recorded
total, that the data file's intervals add up to each pi part (every interval of length
<= 1000 recounted by Miller-Rabin), that each slice holds at least its witnesses, how many
witnesses lie inside a capped slice (5760) or outside every counted class (1421), and that
a6_lower_bound is the sum and its difference from Liddy's value is recorded correctly. New
bad controls: a capped slice off by one, a capped pi part not matching the data, a capped
slice with caphit = 1, a wrong capped total, a wrong sign of the comparison with Liddy, and
the witnesses inside the capped slices counted a second time. A new test runs opan2 in the
same mode (E1MIN = E1MAX = e, cap) for k = 4 (cap 8, e = 1..8) and k = 5 (cap 2, e = 1..2)
and compares every slice with verify.py's brute-force count restricted to 3^e || N.
The capped counts themselves rest on the recorded runs (they cannot be re-run inside
verify's time limit), as the round-6 slices do.

Total compute this round: about 100 CPU minutes (81 for the slices, 8 for the stop-off
check, 6 for pisweep, the rest cap exploration and tests), above the 75 planned.

### Round 8: explicit large-e witnesses and the e = 10 attempt

Commands and run times (nice -n 10, shared 4-core box, 2026-12-21):

    python3 problems/a303933_opan_six_primes/witnesses.py OUT.txt   # 7181 N with e >= 10, largest e = 51 (21 s)
    gzip -9 OUT.txt  ->  data/witnesses_v3_ge10.txt.gz              # 48 KB; witnesses.py reproduces it byte for byte
    python3 problems/a303933_opan_six_primes/verify.py               # all checks, now with the witnesses (48 s)
    E1MIN=10 E1MAX=10 PROGRESS=2 ./opan2 6 0 0 32 B_e10.txt          # stopped by hand after 5^43 (428 CPU s), see Dead ends

verify.py checks each witness line independently: six distinct primes in increasing order
starting with 3, exponent of 3 at least 10, every base prime by deterministic Miller-Rabin
(bases 2..41, and every base must be below 3.3e24), sigma(N) > 2N and p sigma(N/p) < 2N for
each prime p (a perfect value would stop the check), no repeated line, and the counts per e,
the largest e and the number beyond the counted slices equal the record; then
a6_lower_bound = slice total + that number. New bad controls: the witnesses counted twice,
a wrong largest e, an extra claimed witness. The test `test_greedy_witness_with_3_to_the_51`
rebuilds the e = 51 example and checks that 3^50 with the same R is deficient.

Total compute this round: about 60 CPU minutes, most of it the unfinished e = 10, 11 runs.

### Round 6: the stop rule and the uncapped runs

Notation: h(n) = sigma(n)/n is multiplicative, h(p^e) = sigma(p^e)/p^e increases with e
towards p/(p-1) =: h(p^inf), and for R = prod t^(f_t), R/t lowers the exponent of t by one.
N is primitive abundant iff h(N) > 2 and h(N/t) < 2 for every prime t | N (STATEMENT.md).

*Lemma 1 (window).* Let P be a product of prime powers, q a prime above all primes of P,
E >= 2, and N = P q^e R primitive abundant with e >= E, where R has m distinct primes, all
> q. Put L = 2/h(P q^inf), U = 2/h(P q^(E-1)), V = 2/h(P q^E). Then L < h(R) < U and
h(R/t) < V for every prime t | R.
Proof. h(N) > 2 and h(P q^e) < h(P q^inf) give h(R) > L. h(N/q) < 2 gives
h(R) < 2/h(P q^(e-1)) <= U since e - 1 >= E - 1. For t | R, h(N/t) = h(P q^e) h(R/t) < 2 gives
h(R/t) < 2/h(P q^e) <= V. QED.

*Lemma 2 (the test).* `exist(m, qmin; L, U, V)` in opan2.c answers "none" only if there is
no R with m distinct primes, all > qmin, L < h(R) < U and h(R/t) < V for all t | R.
Proof, by induction on m; every step either returns "exists" (always safe) or discards
candidates that cannot be witnesses:
1. U <= 1 or V <= 1: impossible, since h(R) > 1 and h(R/t) >= 1. (If L <= 1 it answers
   "exists": m huge primes work.)
2. m = 1, R = s^f. The three conditions are monotone in f, so only the least f with
   h(s^f) > L matters. For s < x = 1/(L-1) that f is 1 and the condition is
   1/(U-1) < s < x: a prime in an integer interval, decided by Bertrand's postulate, the
   sieve table, a deterministic Miller–Rabin scan (< 2^64) or the next probable prime
   (GMP's probable-prime test never rejects a prime). For s >= x + 1, s/(s-1) <= L and no f
   works. The only other candidate is s0 = ceil(x), tested exactly.
3. m >= 2, s the least prime of R with exponent f, R2 = R/s^f (m-1 primes, all > s).
   Then h(s) <= h(s^f) < h(R) < U and h(s^f) <= h(R/t) < V for t | R2, so s > 1/(min(U,V)-1)
   and the f-loop may stop once h(s^f) >= min(U, V). h(R) < prod of p/(p-1) over the m
   consecutive primes from s (or (s/(s-1))^m beyond the table), and this bound decreases
   in s, so the s-loop stops once it is <= L. R2 satisfies the same problem with
   (L/h(s^f), min(U/h(s^f), V/h(s^(f-1))), V/h(s^f)) and qmin = s. For every f >= F it also
   satisfies the problem with (L (s-1)/s, min(V/h(s^(F-1)), U/h(s^F)), V/h(s^F)); if that
   "tail" test says "none", no exponent >= F of s works and the f-loop stops.
4. Work budget exceeded, a prime loop past 2^62, an exponent past 4000: answer "exists".
All comparisons are exact GMP integer comparisons of cross-multiplied fractions. QED.

*Stop rule.* In the enumeration, for the prime q at prefix position j and exponent E >= 2
(after the exact check that the prefix with q^E is deficient), if exist(K-1-j, q; L, U, V)
says "none", then by Lemmas 1 and 2 no OPAN extends the prefix with q^e, e >= E, and the
loop over e stops. The other loops end as in round 5: the prime loop by the long double
bound with a safe margin, the exponent loop when the prefix becomes abundant (now also
checked exactly), the last prime as before (its forced exponent >= 2 found by an unbounded
exact loop). Termination is observed, not assumed: a run counts loops that reach the
safety cap 3000 (`caphit`) and stop tests that gave up (`exist_unknown`); an "unsure" test
only lets the loop continue, so it never affects the count, while a `caphit` would make the
count a lower bound. (Why the loops can end at all: a limit case h(P q^inf ...) = 2 with an
infinite exponent would need q | 2(q-1), impossible for odd q; this explains termination
but is not used in any count.)

Checks of opan2 against the round-5 program: the capped counts agree with the rule on and
off (k = 5, caps 8, 12, 20: 3478405, 3879421, 3913134; k = 6, caps 2, 3: 44129480,
675601771), and the Omega classes (k = 4, 5, 6 at Omega = 7, 8: 50, 1819, 1840607, 137, 6323)
match the recorded splits.

Commands and run times (nice -n 10, shared 4-core box, load about 5, 2026-12-21):

    gcc -O2 -o opan2 opan2.c -lm -l:libgmp.so.10; gcc -O2 -o pisweep pisweep.c -lm
    ./opan2 3 0 0 28; ./opan2 4 0 0 28                    # 8, 576, uncapped (< 1 s each)
    ./opan2 5 0 0 30                                       # 3913172, caphit=0, exist_unknown=0 (5.4 s)
    STOPSCAN=60 ./opan2 5 0 0 27                           # stop for 3 at E = 25: no five-prime OPAN has 3^25 | N
    E1MIN=1 E1MAX=9 PROGRESS=1 ./opan2 6 0 0 32 B6.txt     # the e = 1..9 slices, table parts and intervals (about 1300 CPU s)
    ./pisweep B6.txt 32                                    # pi parts (216 CPU s)
    ./pisweep --check 32                                   # pi(10^k), k <= 14, against known values
    python3 problems/a303933_opan_six_primes/search.py --quick
    python3 problems/a303933_opan_six_primes/verify.py

Validation of pisweep: pi(10^k) for k = 0..12 (table 2^30) and up to 10^14 (table 2^32)
equal the known values; a sieve count of (10^k - 10^6, 10^k] equals the Meissel
difference at each k; on round 5's 461 E = 6 intervals (data/pi_counts_k6_E6.txt, counted
there by both Lucy and Meissel) every interval count is the same (total 198358358850).
The slice counts were produced twice (one run killed after e = 9 without its final
statistics, then the recorded rerun with per-slice statistics); both runs gave the same
table parts and the same interval list.

data/pi_counts_k6_v3_2to9.txt.gz lists every interval beyond 2^32 with its slice e and
prime count. verify.py checks that these add up to the recorded pi parts, that the parts
add up to the slice counts and the slices to the total, and recounts every interval of
length <= 1000 (4451 of them) by Miller–Rabin. The long intervals rest on pisweep.

Total compute this round: about 65 CPU minutes (two aborted full runs, the stop scan for
k = 6, the e = 1..9 run twice, pisweep, tests).

### Round 5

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
Controls: controls/verify/good (the record), controls/verify/bad (15 near misses since round 6).

Total compute used: about 35 CPU minutes.

## Review

### Review by account D, 2026-12-23

Reviewer: account D, model `claude-fable-5-2`. Commit reviewed: 78ab5cb43e4c464701bc0bb4132a22dbff047638
(this folder is the same on main at c75a3d3). Written by another account; the author's model is not
recorded in this folder. No receipt: the status stays `partial`.

Who did what. A helper session of the same model re-ran the repository's checks, wrote the separate
checker in `docs/review-d/` and drafted findings. The lead reviewer re-derived every lemma below by
hand, ran short programs of their own (not in the repository), fed the verify script near misses of
their own, opened the sources marked "read by the reviewer", and decided the verdict. Runs are marked
"helper" or "reviewer".

**Verdict: HOLDS WITH CORRECTIONS.** The window lemma, the stop rule and the lower bound hold. The
corrections: an earlier published lower bound exists, and one flag was missing from the wording.

Re-derived (reviewer), with h(n) = sigma(n)/n.
- N is primitive abundant iff h(N) > 2 and h(N/p) < 2 for every prime p | N.
- Window lemma: for N = P q^e R primitive abundant with e >= E, L < h(R) < U and h(R/t) < V for
  every prime t | R, where L = 2/h(P q^inf), U = 2/h(P q^(E-1)), V = 2/h(P q^E). Three lines:
  h(N) > 2; N/q is deficient and h(q^(e-1)) >= h(q^(E-1)); N/t is deficient and h(q^e) >= h(q^E).
- The test answers "none" only when no R exists. One prime: with x = 1/(L-1), s < x needs exponent
  1, s >= x + 1 can never reach L, and one integer lies between. Several primes: the least prime is
  bounded below by min(U, V) and above by a decreasing product; the tail test covers every larger
  exponent. Read against `opan2.c`; every "unsure" path answers "exists", which is the safe side.
- The lower bound does not depend on the stop rule: it only needs every counted N to be a six-prime
  odd primitive abundant number counted once. The three parts have different exponents of 3.
- Six odd primes without 3 are never abundant: (5/4)(7/6)(11/10)(13/12)(17/16)(19/18) < 2.
- "No stop test can end the loop of 3 below 52" is true for any sound rule at all, because a
  six-prime odd primitive abundant number with 3^51 exists.
- "No truncation" needs four things: caphit = 0, s0_big = 0, no fatal exit, every big interval
  counted. The claim named only the first.

Runs.
- Helper: `verify.py` exit 0 (59 s); controls 1 good accepted, 23 bad rejected; pytest 27 passed,
  2 skipped (the two that build `opan2` need a Linux GMP path).
- Helper: `opan2` built by hand and re-run: a(5) = 3913172 with no cap; the slice e = 1 (22110180);
  slices e = 2..9 (table parts and all 46,483 intervals identical to the record, caphit 0,
  s0_big 0); all fifteen capped slices e = 10..24 (identical). Every recorded interval recounted as
  pi(hi) - pi(lo) with primecount, an unrelated program: 46,483 and 13,438 intervals, no mismatch.
- Helper, separate code: `docs/review-d/a303933_opan_six_primes_check.py` (all-integer enumerator
  with its own window test): a(3) = 8, a(4) = 576, a(5) = 3913172 uncapped, and the slice e = 1.
  No second program has counted the table parts of the slices e = 2..24.
- Reviewer, own program: 3^51 * 5^5 * 17^7 * 251 * 570407 * 3235871116301 is primitive abundant
  (primes by trial division) and deficient with 3^50; all 7181 listed N pass the definition with
  exact fractions, 1421 of them with e > 24; the sums are 57331229367038, 2249383550201 and
  59580612918660; Liddy's value is 107383485785 above. Odd N < 3*10^6 from the definition: the
  three-prime primitive abundant numbers are 945, 1575, 2205, 7425, 78975, 131625, 342225, 570375.

Near misses (reviewer): one more witness with 3^51 than the data file holds; the total of the
slices raised by 1; `caphit` 1 on the uncapped a(5) run: exit 1 each. Helper's findings, which
stand: a table part changed with every sum adjusted to match is accepted (the script cannot
re-run the enumeration), and `s0_big` is neither recorded nor read for the uncapped slices e = 1..9.

Prior art.
- Read by the reviewer from the saved abstract book (Vilnius Conference in Combinatorics and Number
  Theory 2017, pp. 11-12, Internet Archive copy): V. Diciunas, "... we prove that opa(5) =
  3,913,172. ... Up to now more than 50 trillions of such numbers were found, so opa(6) > 5 * 10^13."
  STATEMENT.md lists this source as "not opened" and names no earlier lower bound.
- So round 5's "New lower bound: a(6) >= 25643213398757" was below a published bound, not new.
  The current bound is above 5*10^13; how far Diciunas got beyond "more than 50 trillions" is not
  known (his slides could not be obtained), so it is not claimed as new here.
- Liddy's LaTeX source (public GitHub, read from the saved copy): "|OPAN(6)| = 59687996404445";
  his correctness proof says "THIS PROOF NEEDS WORK"; his "largest" example has 3^38, while this
  record lists N with 3^e up to e = 51. Nothing follows about his total.
- Amato, Hasler, Melfi, Parton (J. Number Theory 201, 2019), helper: cites Liddy's value as
  announced. Table values in `result.json` agree with the paper.
- Not opened: Dickson 1913; Hagis 1980 / Chein 1979 (needed only for the other convention of
  "primitive"). Not searched: MathSciNet, zbMATH, Google Scholar.

Claim changed: "new lower bound" became "lower bound", with Diciunas's published bound named;
"caphit = 0" became "caphit = 0 and s0_big = 0 (the latter from account D's re-run)"; the sentence on
the exponent 52 no longer leans on the lemma. In "Outcome" above, "New lower bound" for round 5 is
the author's text and is left; read it with this paragraph.

Smaller findings: this file says 15 bad controls where there are 23; the documented link flag
`-l:libgmp.so.10` works on Linux only; `opan` and `opan2` exit 3 when intervals are left for the
prime-counting pass, which is not a failure; `verify.py` uses Liddy's unverified value as one of its
consistency tests.

Least sure: the table parts of the slices e = 2..24 (about 1.8*10^13 of the bound) come from one
program, run on two architectures with identical output.

What could become `proved`: nothing for a(6). A frozen statement "a(6) >= B" would need every
counted object checkable by a second program or a certificate; missing: a second count of the table
parts and a statement file. Needs a review by a different model: the checker in `docs/review-d/`,
the reworded claim.

## Dead ends

- Round 10: the uncapped slice e = 10 was not retried (round 8 showed that the exponent loop
  of 5 does not stop with the current test); capping the other exponents was used instead,
  so the slices e >= 10 are lower bounds for their uncapped versions, not exact.
- Round 8: slices e = 10 and 11 of the uncapped enumeration (`E1MIN=E1MAX=10`, `11`,
  `./opan2 6 0 0 32`), run in parallel, did not finish in 21 CPU minutes each and were
  stopped; their interval files are incomplete and nothing from them is counted. A rerun of
  e = 10 with progress per (3^10, p^a) showed why: with 5 as the second prime the exponent
  loop runs through 5^43 (428 CPU s) with no stop, the stop test answering "exists" (prime
  searches in intervals wider than 4e6 beyond the 2^32 table) or giving up on its work
  budget, while the running count stays at 21537090833 (table part only) from 5^28 on.
  Finishing even this slice needs a sharper stop test for the second prime, not more time.
- Round 8: making the stop test for 3 multi-precision was not pursued once the explicit
  3^51 example showed that the test must answer "exists" up to E = 51 (Outcome). A longer
  greedy search (exploration only, probable primes up to 10^80, one base prime and three
  greedy primes) found nothing beyond e = 31, so the largest exponent of 3 is open (at
  least 51).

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
- (Round 5 item above, "No proof that the exponent caps are harmless": resolved in round 6
  by the general stop rule; kept as history.)
- Round 6: running the uncapped six-prime enumeration in one process with buffered output
  and killing it loses the interval file; the runs now flush per slice (`PROGRESS=1`).
- Round 6: the stop test for the prime 3 alone (`STOPSCAN=200 XWMAX=50000000 ./opan2 6 0 0 30`)
  stops nothing for k = 6: for E = 43..62 it gives up (primes beyond 2^62 inside the test,
  or the work budget), about 14 s per E, and was abandoned. A full a(6) needs the test's
  prime loops in multi-precision (or a separate argument for huge last primes), and the
  enumerator's prime table (2e8) may also be too short at large e.
- Round 6: full a(6) by enumeration is about 200-300 CPU s per exponent of 3 here for
  e >= 5; e up to about 40 would take two to three CPU hours plus prime counting with
  endpoints well beyond 2.9e14. Not attempted beyond e = 9.
