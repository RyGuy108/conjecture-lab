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
its own. New: a certified (verify.py) range 21 < n <= 10^4 for squares (25 times the published
b-file range) and the first checkable range 176 < n <= 10^4 for cubes, with exact zero sets and an
O(N^2) method whose correctness lemma is proved above; plus unverified BM evidence to 2*10^5. The
random-Hankel statistics are a clean new heuristic for why Sun's conjectures should hold and show
that no single-prime or single-2-adic-level argument can work. What would be publishable is a proof
that the mod-4 Schur complement T is nonsingular (or a 2-adic version for cubes); nothing here
proves that.

## Review

None yet.

## Dead ends

- Divisibility a(m)^3 | a(n) from the mod-4 reduction: false (n = 69..79 fail).
- A single small prime cannot certify a range: about 1/p of all n are singular mod p.
- Ranges: verify.py n <= 10^4 (both); generic method n <= 6000 (both, p = 2^31-1); BM n <= 2*10^5
  (both, two primes); mod 2, 3, 5 profiles n <= 20000.
