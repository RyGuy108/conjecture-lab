# Result: Nonzero determinants of square-sum and cube-sum 0/1 Hankel matrices (A228624), finite check

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Let S_n(i,j) = [i+j is a square], C_n(i,j) = [i+j is a cube], i, j = 1..n (OEIS indexing).

- **Squares (verified, verify.py):** for n <= 10000, det S_n = 0 exactly for
  n in {1, 2, 4, 6, 7, 11, 14, 15, 21} and det S_n != 0 for every other n, in particular for
  all 21 < n <= 10000. The zero set reproduces Sun's b-file (n <= 400); the range 400 < n <= 10000 extends it.
- **Cubes (verified, verify.py):** for n <= 10000, det C_n = 0 exactly for 126 values of n,
  the largest being 176 (list and kernel vectors in `result.json`), and det C_n != 0 for all
  176 < n <= 10000. No published checked range was found; an unreviewed comment in
  open-math-agents claims an indirect audit to 350000 (STATEMENT.md), which this does not use.
- **Unverified evidence (C helper only):** Berlekamp-Massey mod two primes finds no further zero for
  n <= 200000 in either family (see "How it was checked"); the generic O(N^3) method (no Hankel
  theory) agrees with BM for n <= 6000.

Every nonzero claim is det != 0 (mod p = 2^31 - 1), which implies det != 0 over Z. Every zero
claim is an explicit primitive integer vector x != 0 with S_n x = 0 (or C_n x = 0), checked
exactly. Example: S_21 x = 0 for x = -(e_4 + ... + e_10) + (e_13 + ... + e_21).

## The lemma verify.py uses (proved here)

Let s_0, s_1, ... lie in a field F, H_n = (s_{i+j})_{0<=i,j<n} (it uses s_0..s_{2n-2}), and
L_k the linear complexity of s_0..s_{k-1} (length of the shortest LFSR generating it; an LFSR of
length L is a relation s_j = -(c_1 s_{j-1} + ... + c_L s_{j-L}) for L <= j < k, c_L may be 0).
Then **H_n is nonsingular iff L_{2n-1} = n.** For S_n take s_t = [t+2 is a square], since
S_n(i,j) = s_{i+j-2}.

*Massey's step (with proof).* If an LFSR f of length L generates s_0..s_{N-1} but not s_N, every
LFSR g generating s_0..s_N has length L' >= N+1-L. Otherwise L' <= N-L, and
-sum_i a_i s_{N-i} = sum_i a_i sum_k b_k s_{N-i-k} = sum_k b_k sum_i a_i s_{N-k-i} = -sum_k b_k s_{N-k} = s_N
(using g at index N-i >= L', then f at index N-k, L <= N-k <= N-1), contradicting that f fails at N.

*(=>)* If H_n is nonsingular: an LFSR of length L <= n-1 generating s_0..s_{2n-2} would give the
kernel vector v = (c_L, ..., c_1, 1, 0, ..., 0), since (H_n v)_i = s_{i+L} + sum_u c_u s_{i+L-u} = 0
for 0 <= i <= n-1 <= 2n-2-L; so L_{2n-1} >= n. The n-1 equations s_j + sum_{u=1..n} c_u s_{j-u} = 0,
j = n..2n-2, have as coefficient rows the reversed rows 0..n-2 of H_n, which are independent, so
they are solvable: L_{2n-1} <= n.

*(<=)* If H_n v = 0 with v != 0, let d = max{t : v_t != 0} <= n-1, v_d = 1. The rows say
s_{i+d} + sum_{t<d} v_t s_{i+t} = 0 for 0 <= i <= n-1: an LFSR of length d generating s_0..s_{n-1+d}.
If it generates s_0..s_{2n-2}, L_{2n-1} <= d < n. Otherwise it first fails at some M with
n+d <= M <= 2n-2, and Massey's step gives L_{2n-1} >= L_{M+1} >= M+1-d >= n+1. Either way L_{2n-1} != n.

The profile L_k is computed by the Berlekamp-Massey algorithm (J. L. Massey, "Shift-register
synthesis and BCH decoding", IEEE Trans. Inform. Theory 15 (1969) 122-127; cited from standard
knowledge, not opened). Independently of that citation, verify.py compares the BM answer with
direct Gaussian elimination mod p for n <= 120, and the tests do so for p = 2, 3, 5, 7 (where about
1/p of all minors vanish, so look-ahead is exercised hundreds of times).

## How it was checked

```sh
python3 problems/hankel_square_cube_det/search.py 10000         # writes result.json, ~10 s
python3 problems/hankel_square_cube_det/verify.py               # exit 0, ~40 s (Python 3.13)
python3 -m pytest -q problems/hankel_square_cube_det            # 20 tests, ~75 s
# unverified evidence, C helper (gcc -O2 -DPRIME=<p>u hankel_minors.c -lm):
./hm_<p> inv K 6000      # generic bordered inverse, K = 2: 150 s, K = 3: 161 s, p = 2^31-1
./hm_<p> bm  K 200000    # Berlekamp-Massey, p = 2147483647 and 2147483629 (times below)
```

verify.py (pure Python ints, no code shared with search.py or the C helper) checks: each listed
modulus is prime; each kernel vector is a nonzero integer vector annihilated exactly; the set of
n <= N singular modulo every listed prime (by BM + the lemma) equals the claimed zero set; and BM
agrees with direct elimination for n <= 120. Controls: 2 good (N = 300, one and two primes), 10 bad
(missing zero 176, bogus zero 22, wrong or zero kernel vector, composite or weak modulus p = 2,
zero beyond N, missing family, truncated JSON, float N).

C runs (2026-12-13, gcc -O2, one core): `bm K 200000` took 392 s / 376 s (K = 2 / 3, p = 2147483647)
and 369 s / 371 s (p = 2147483629). Each listed exactly the true zeros (9 for squares, max 21;
126 for cubes, max 176) and nothing else, for both primes. These runs are evidence only: the
helper shares the lemma with verify.py but not code, and verify.py's recorded range is 10^4.

## Structure (explanation attempts)

- **Mod 4 (squares; known, unreviewed, credit @Pixelstorm44 via open-math-agents).** Squares are
  0, 1 mod 4. With m = floor((n-1)/4), the rows and columns {4k-1, 4k, 4k+1 : 1 <= k <= m} form a
  block that, after reversing the order of the three families, is block lower triangular with three
  copies of S_m on the diagonal (entries with i+j = 4(k+k') are [k+k' square]; the off-diagonal
  blocks are E(k,k') = [4(k+k')+1 square]); so det S_n = +-a(m)^3 det T for a Schur complement T of
  order n-3m ~ n/4. I re-derived this by hand. It reduces the conjecture to det T != 0, which is the
  open part. Dead end: the cofactor is not integral in general (a(m)^3 does not divide a(n): e.g.
  n = 69, m = 17, a(17) = 2, a(69) = -1681, exact Bareiss values n <= 260).
- **Random-Hankel statistics (new observation, heuristic).** Over F_q exactly a fraction 1/q of all
  n x n Hankel matrices is singular (known count q^{2n-2}(q-1) nonsingular; I brute-forced q = 2, 3,
  n <= 4). For our matrices, the fraction of n in [200, 20000] (squares) and [400, 20000] (cubes) with
  det = 0 mod p is 0.4995 / 0.4990 (p = 2), 0.3372 / 0.3367 (p = 3), 0.1956 / 0.1981 (p = 5); being
  singular mod 2 and mod 3 together has frequency 0.170 / 0.168 (independence predicts 1/6); mod
  2, 3, 5 together: 660 / 719 cases versus 660 / 653 expected. The longest run of consecutive n
  singular mod 2 is 13 in both families (n <= 20000), consistent with the open-math-agents F_2
  hypothesis (an odd leading minor within 2 log2 n). So the 0/1 indicator of squares (and of
  cubes) behaves like a random sequence for every Hankel minor mod small primes; under that model
  a(n) = 0 would need simultaneous vanishing mod all primes, which is why nonvanishing is believable
  but also why no finite modulus can prove it (det = 0 mod p for a positive proportion of n).
- **Size.** |a(n)| grows like 10^(0.07..0.085 n) for n <= 400 (b-file, own Bareiss to 260), far below
  the Hadamard bound (~(2n)^(n/4)); no use was found for this.

## Research value

Honest assessment: this is a modest, solid computational contribution, not a publishable result on
its own. It adds a range checked by verify.py, 21 < n <= 10^4 for squares (25 times the published
b-file range) and 176 < n <= 10^4 for cubes (a larger one is asserted elsewhere without data), with exact zero sets and an
O(N^2) method whose correctness lemma is proved above; plus unverified BM evidence to 2*10^5. The
random-Hankel statistics are a clean new heuristic for why Sun's conjectures should hold and show
that no single-prime or single-2-adic-level argument can work. What would be publishable is a proof
that the mod-4 Schur complement T is nonsingular (or a 2-adic version for cubes); nothing here
proves that.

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

**Verdict: HOLDS WITH CORRECTIONS.** The finite statement and the Hankel lemma hold. The correction:
"cubes: first checked range found" is too strong.

Re-derived (reviewer).
- Massey's step: if a recurrence of length L holds for s_0..s_(N-1) and fails at N, every recurrence
  for s_0..s_N has length at least N + 1 - L. Checked index by index (the indices N - i lie in
  [L', N] and N - k in [L, N-1] when L' <= N - L).
- Lemma: H_n is nonsingular iff the linear complexity of s_0..s_(2n-2) is n. Forward: a shorter
  recurrence gives a kernel vector; length n is solvable because rows 0..n-2 are independent.
  Backward: a kernel vector with last nonzero index d gives a recurrence of length d <= n-1 on
  s_0..s_(n-1+d); it either holds to the end (complexity < n) or first fails at some M, and Massey's
  step gives complexity >= M + 1 - d >= n + 1. Correct.
- What the prime proves: a determinant that is nonzero modulo 2^31 - 1 is a nonzero integer. A zero
  residue proves nothing and is not used: every claimed zero has an exact integer kernel vector, and
  `verify.py` fails unless the set of singular n modulo the prime equals the claimed zero set.
- Not proved in the repository: that the Berlekamp-Massey routine returns the linear complexity
  (Massey 1969 is cited from memory, not opened). `verify.py` cross-checks it by elimination for
  n <= 120 only.

Runs.
- Helper: `verify.py` exit 0; controls 2 good accepted, 10 bad rejected; pytest 20 passed;
  `search.py 10000` reproduces `result.json` byte for byte.
- Helper, separate code: `docs/review-d/hankel_square_cube_det_check.py` and `.c`. Plain elimination
  modulo 2^31 - 1 with no Berlekamp-Massey and no lemma: every n in 23..10000 (squares) and
  178..10000 (cubes) nonzero. Exact determinants over the integers for n <= 400 (modulo 2^1279 - 1
  with Hadamard's bound): all 400 square values equal the OEIS b-file. Its own Berlekamp-Massey
  modulo 2^61 - 1: same zero sets for n <= 10000. This closes the routine's gap above 120.
- Reviewer, own program (plain elimination modulo 10^9 + 7 and 998244353, no lemma): the n with a
  zero residue for both primes are exactly the recorded zeros, squares n <= 150 (9, largest 21) and
  cubes n <= 230 (126, largest 176); all 9 + 126 recorded kernel vectors are exact integer kernel
  vectors.

Near misses (reviewer, on the N = 300 control): an extra "zero" n = 22 with the n = 21 vector padded
by 0; the cube zero 176 left out; the n = 15 vector doubled with one entry off by one: exit 1 each.
Every kernel vector multiplied by -3 (true): exit 0. The helper's six (a vector that is a kernel
vector only modulo p, zero-based indices, a prime dividing one determinant, a boolean, n = 1 dropped,
a rotated vector) are all rejected.

Prior art.
- OEIS A228624 and its b-file (n <= 400), read by the helper; squares: nothing beyond 400 found.
- Read by the reviewer: lefttosolve2/open-math-agents, `reductions/OeisA228624.conjecture_2.R1.lean`
  (2026-11-28), comment: "Exact computations tested H1 through 2000000 and audited all 5788408
  eligible pairs through order 350000. No pair failed." By that file's reduction (H1 and H2 imply the
  cube conjecture) this would give det != 0 for 176 < n <= 350,000. No program or data is public (the
  reproduction branch it names does not exist), so it cannot be checked. One number in it was
  tested by the helper and holds (2-adic valuation 12 of det C_398). STATEMENT.md already names this
  source; the claim and "Research value" still said "first".
- Not in the literature record: Yi Yu, Zenodo 10.5281/zenodo.24706845 (2026-12-01; no computed range).
- Not opened: Massey 1969; Ma-Jonckheere 1989. Not searched: MathSciNet, zbMATH, Google Scholar.

Claim changed: the cube sentence now says a larger range was asserted publicly without data, and
that this is the first range found with a public check that can be re-run; the elimination check of
this review is named. Not touched: "Structure" and "Research value" above ("a clean new heuristic",
the Hankel count over F_q) were not re-checked.

Smaller findings: `verify.py` reads N and the prime from the record (a record with N = 300 passes;
the claim's 10000 holds because `result.json` says 10000); "primitive" kernel vectors are not tested.

Least sure: n between 231 and 10000 rests on the repository's Berlekamp-Massey and the helper's
elimination, both by Claude models; the reviewer's own run stops at 230.

What could become `proved`: nothing here (open conjectures, no frozen statement). The bounded
statement is a finite theorem but a Lean proof for n <= 10000 is out of reach without
`native_decide`. Needs a review by a different model: both programs in `docs/review-d/`, the reworded
claim.

## Dead ends

- Divisibility a(m)^3 | a(n) from the mod-4 reduction: false (n = 69..79 fail).
- A single small prime cannot certify a range: about 1/p of all n are singular mod p.
- Ranges: verify.py n <= 10^4 (both); generic method n <= 6000 (both, p = 2^31-1); BM n <= 2*10^5
  (both, two primes); mod 2, 3, 5 profiles n <= 20000.
