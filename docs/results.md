# Every result in full

Generated from [`status.toml`](../status.toml) and the claim files by `uv run conjecture-lab status --write`; do not edit it by hand. The README has [one line per problem](../README.md#results).

### a013927_sorting_pairs

**[A013927: sorting pairs in bins, terms at Winkler's bound](../problems/a013927_sorting_pairs/)**

- **Status:** partial
- **Strength:** 🔵 Computation or explicit construction, every recorded claim checked by a script in CI
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

a(29) = 551 and a(35) = 805 (OEIS A013927, Winkler's sorting pairs in bins): explicit solutions with exactly ceil(n(2n-1)/3) moves, Winkler's lower bound, replayed exactly by verify.py. Not new: both values were published first in github.com/FlareZ123/sniper (9 December 2026, eight days earlier; found 2026-12-26), whose theorem gets a solution at the bound for 2k - 1 from one for k that starts with a full sweep. The same folder has a(24) = 376 and a(26) = 442, stated open in arXiv:2612.11309, and a(28), a(30) and more terms; verify.py's check accepts its move lists for 24 and 26, the others were not checked here.

### a063880_primitive_omega

**[OEIS A063880: no other primitive term with few distinct primes](../problems/a063880_primitive_omega/)**

- **Status:** partial
- **Strength:** ⚪ Computation or explicit construction, some claims not checked in CI
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Conjecture (OEIS A063880, Eldar 2024; formal-conjectures unique\_primitive\_108) not settled. Exact exhaustive search, every exponent of an odd prime unbounded: no powerful n with sigma(n) = 2 usigma(n) (equivalently no primitive term) with exactly 4 distinct primes that is odd or has 2 \<= v\_2(n) \<= 16 (v\_2 = 15, 16 by search\_fast.c, a node-for-node C port of search.py whose counters equal search.py on v\_2 = 12, 13, 14); hence any 4-prime primitive term has v\_2 \>= 17, all odd primes \> 87380 and n \> 5.8\*10^34. Also none with 3 primes (odd or v\_2 \<= 22) and none with 5 primes (odd, or 2 \<= v\_2 \<= 7); 108 is the only one with 2 primes (odd or v\_2 \<= 60). Not new, all from unreviewed public repositories: at most 3 primes for every v\_2 (GitHub Math-Eray/001, Lean, 2026-11-30; chy4pro/automath, 2026-09-25), odd k = 4, 5 (Math-Eray/001), even k = 4 with v\_2 \<= 15 (Math-Eray/001, exact C search, 2026-12-01), 6 \| n with at most 5 primes and the bound 3q + 4 \> 2^(v\_2+1) (chy4pro/automath). Not found elsewhere: 4 primes with v\_2 = 16, and 5 primes with 3 not dividing n and 2 \<= v\_2 \<= 7. verify.py re-runs k \<= 3 (v\_2 \<= 18) and k = 4 (odd, v\_2 \<= 9) with separate code and checks the 2-adic lemma (the exponent of some odd prime is 3 mod 4) on all terms below 200000; larger runs are recorded with node counts, not repeated, and the k = 5 records are not read by verify.py. Every class was re-run off-CI by account D's separate programs (docs/review-d/a063880\_primitive\_omega\_check.py and .c, 2026-12-22/23): no solution other than 108. Reviewed by account D on 2026-12-23 (RESULT.md): holds with these corrections.

### a067599_fixed_point

**[A067599: no small fixed point of the prime-factorization encoding](../problems/a067599_fixed_point/)**

- **Status:** partial
- **Strength:** 🔵 Computation or explicit construction, every recorded claim checked by a script in CI
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

No n \>= 2 with a(n) = n (OEIS A067599, exponent 1 written; formal-conjectures OeisA67599.conjecture stays open) of the form n = m\*P^e, P the largest prime of n, with m \<= 10^7, for e \>= 2 with P \< 3317044064679887385961981 (the search found no integer solution for larger P either; verify.py does not check that) and for e = 1 with P of at most 400 digits; hence no fixed point for 2 \<= n \<= 3\*10^7. Re-derived by verify.py. The plain range is not new (literature recheck 2026-12-19): GitHub DicksonWu654/conjecture-attempts (Nov 2026) reports a direct sweep to 10^8 and constrained tuples to 10^19 - 1; our m\*P^e family still reaches n far beyond 10^19 for small m. Prior OEIS range: below 3\*10^6 (Hasler 2013).

### a083753_palindrome_divisors

**[OEIS A083753: smallest palindrome with exactly n divisors](../problems/a083753_palindrome_divisors/)**

- **Status:** partial
- **Strength:** 🔵 Computation or explicit construction, every recorded claim checked by a script in CI
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

OEIS A083753 (data stops at n = 45): every composite n in 46..100 except the odd n 49, 51, 55, 57, 65, 69, 77, 85, 87, 91, 93, 95, 99 is settled, 31 values with no earlier published source found (searches of 2026-12-21; Zenodo and figshare not searched, the gfis/OEIS-mat table of small values only partly read; largest a(94) = 2382157605121755571215067512832 = 2^46 \* 33852495635098813); verify.py re-checks each value's palindromicity and divisor count and, for 30 of them, minimality in Python (forced-shape enumeration: tau(P) = n forces p^t \| P for small p; squares for n = 63, 81). a(75) = 12321224243244944234242212321 = 111001010100111^2 is minimal by the C scan of all palindromic squares below 10^32 only. The 13 odd n left (49, 51, 55, 57, 65, 69, 77, 85, 87, 91, 93, 95, 99) have no palindrome with n divisors below 10^40 (C list of all palindromic squares to 40 digits, roots factored in verify.py; to 10^45 if the OEIS A002779 b-file, which agrees to 40 digits, is complete), and a(49), a(91) are 0 or above 10^96 (C list of palindromic 6th powers). Zeros at prime n not claimed.

### a113257_no_square

**[No square in OEIS A113257 beyond a(1) = 1, finite range](../problems/a113257_no_square/)**

- **Status:** partial
- **Strength:** 🔵 Computation or explicit construction, every recorded claim checked by a script in CI
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

a(n) = sum\_{i\<=n} (i^2)^((n-i+1)^2) (OEIS A113257) is not a square for 2 \<= n \<= 10^10 (formal-conjectures OeisA113257.conjecture2 stays open); certified by per-n moduli for n \<= 100000 and a periodic sieve over the prime powers 64, 729, 25, 49 and primes 11..131 for n \<= 10^10, re-checked by verify.py. No covering congruence found. No earlier source found for a range past that of an unreviewed audit, n \<= 2500 (searches of 2026-12-13).

### a182510_xor_zeros

**[OEIS A182510: zeros and sign balance of a(n) = (a(n-1) XOR n) - a(n-2)](../problems/a182510_xor_zeros/)**

- **Status:** partial
- **Strength:** ⚪ Computation or explicit construction, some claims not checked in CI
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

a(0)=0, a(1)=1, a(n) = (a(n-1) XOR n) - a(n-2) (OEIS A182510) has no zero for 54 \< n \<= 5\*10^11 (only 0, 6, 11, 23, 36, 42, 48, 54), and pos - neg over 0..m is \<= 0 at m = 460828375387, the last such m \<= 5\*10^11 (D(5\*10^11) = 1437), so formal-conjectures OeisA182510.conjecture2 fails at n = 460828375388; both conjectures stay open. Computed twice outside CI: one C scan (\_\_int128, states every 10^9), and a separate C program that recomputed all 500 stretches between those states and agreed (account D, 2026-12-23, docs/review-d/a182510\_xor\_zeros\_check.py); in CI verify.py redoes n \<= 10^7 and 10^5-step windows after every checkpoint. Prior range: unreviewed AI note, no zero for n \<= 5\*10^10; no earlier published sign data found (searches of 2026-12-21; the PDF of Yi Yu's preprint, Zenodo 24702384, not read).

### a245211_divisor_moments

**[Fixed points of sums of d\*tau(d) over proper divisors (A245211, A245212), finite check](../problems/a245211_divisor_moments/)**

- **Status:** partial
- **Strength:** ⚪ Computation or explicit construction, some claims not checked in CI
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

No solution of A245211(n) = n other than 21, of A245212(n) = sigma(n) other than powers of 2, or of A245212(n) = 0, for n \<= 10^10 (C sieve, recorded output; verify.py redoes n \<= 10^6 in CI and fails if a recorded run lists another hit; both C runs were reproduced off-CI on 2026-12-22 by a separate sieve, docs/review-d/a245211\_divisor\_moments\_sieve.c, with equal hit lists and checksums). Lemma (proof in RESULT.md): any other A245211 fixed point is odd, prime to 3, and every p^e \|\| n has p \> e\*tau(n/p^e); two-prime solutions p^a q^b (p\<q) have b \<= a and b = 1 only for 21. Exact enumeration (verify.py): 21 is the only fixed point with tau(n) \<= 31, and with omega(n) = 2, tau(n) \<= 1000. Not new for A245211: an exact check to 10^9 has been public since 2026-08-11 (GitHub umaia1234/agentic-conjectures), and unrefereed results (Sugui, Zenodo 10.5281/zenodo.24437886, Lean, Omega(n) \<= 6; formal-conjectures issue \#8382, computer-assisted, least prime factor \<= 199; GitHub blakestone-x/math, at most three primes; Liu 2026) contain the lemmas and, if correct, put any other fixed point above 211^7 \> 10^16. For A245212 the prior ranges found are 10^7 (= 0, OEIS comment) and odd part \<= 10^8 (= sigma, blakestone-x/math, unrefereed); the range 10^10 was not found elsewhere. Reviewed by account D on 2026-12-23 (RESULT.md): holds with these corrections. See STATEMENT.md.

### a303933_opan_six_primes

**[OEIS A303933: odd primitive abundant numbers with 6 distinct prime factors](../problems/a303933_opan_six_primes/)**

- **Status:** partial
- **Strength:** ⚪ Computation or explicit construction, some claims not checked in CI
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

a(6) not settled. Round 10: lower bound a(6) \>= 59580612918660 (round 8: 57331229374219); the earlier published bound is Diciunas (2017, conference abstract): a(6) \> 5\*10^13, and his slides were not obtained, so this bound is not claimed as new. It is the sum of the exact uncapped counts with 3^e \|\| N for e = 1..9 (57331229367038), exact counts of six-prime odd primitive abundant N with 3^e \|\| N for e = 10..24 and every other exponent \<= 40 (total 2249383550201; per e: 66786549562, 81308794094, 111627653380, 117944988669, 139224111660, 126472256317, 150548822648, 154962706060, 238794806151, 222233784266, 313900859777, 187882166512, 114619640437, 189708145232, 33368265436; recorded runs of opan2 + pisweep, caphit = 0 and s0\_big = 0 (for e = 1..9 s0\_big is from account D's off-CI re-run of 2026-12-22, which gave the same table parts and interval lists; every interval was recounted with primecount), intervals beyond 2^32 recorded in data/), and the 1421 explicit round-8 witnesses with e \> 24. Liddy's unverified 59687996404445 is 107383485785 above this bound: neither confirmed nor contradicted (the parts with e \> 24 or another exponent \> 40 are not counted). Round 8 (kept): explicit six-prime OPANs with a large exponent of 3, e.g. 3^51 \* 5^5 \* 17^7 \* 251 \* 570407 \* 3235871116301; 7181 such N with 3^e \|\| N, e \>= 10 (e = 10..43, 45, 51), re-checked by verify.py; since an N with 3^51 exists, no sound stop test can end the exponent loop of 3 below 52. Round 6 (kept): a proved stop rule for every exponent loop; a(3) = 8, a(4) = 576, a(5) = 3913172 reproduced with no exponent cap (reproductions of OEIS / Diciunas 2017); exact counts with 3^e \|\| N for e = 1..9: 22110180, 4639134556, 24431434521, 4029058011, 84896668663, 463098136606, 50568605969342, 5693462411277, 488044443882. Round 5 (kept; its bound 25643213398757 was below Diciunas's published one): exact counts with every exponent \<= E: 14172, 44129480, 675601771, 4710298166, 35174945279, 403420620395 for E = 1..6; Omega splits reproducing Amato et al. (2019) Table 2. Not submitted to OEIS. Reviewed by account D on 2026-12-23 (RESULT.md): holds with these corrections.

### a399762_mesirov_sweet

**[A399762 and A398229: Mesirov-Sweet continuant counts over GF(2), terms for n = 23](../problems/a399762_mesirov_sweet/)**

- **Status:** partial
- **Strength:** ⚪ Computation or explicit construction, some claims not checked in CI
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Terms for n = 23 of OEIS A399762 (min over monic degree-n g in GF(2)\[x\] of the number N(g) of p with all partial quotients of g/p of degree \<= 2) and A398229 (sum of N(g)^2): A399762(23) = 10758 and A398229(23) = 22663994150072096 (OEIS has n = 1..22, D. Niedbala Giraudin 2026; re-read 2026-12-18); no earlier source found (searches of 2026-12-18). Each computed by two C programs (tail tables with carry-less multiplication and an x -\> x+1 fold; plain recursion) that agree on min, sum of squares and total = 2^23 Fibonacci(24) and reproduce the published terms; verify.py checks agreement, the totals and the OEIS terms and recounts n \<= 11 by the Euclidean algorithm. The Mesirov-Sweet conjecture itself is already checked beyond n = 23 (n \<= 27 per OEIS; a reported preprint of the same author, not located, goes to degree 33 and may list A399762(23)). n = 24 computed by one program only (min 17790, sumsq 118668676316360320; unconfirmed, not claimed). Not submitted to OEIS.

### a402762_unimodular_pm1

**[A402762: ±1 polynomials with \|f\| \>= 1 on the unit circle, term a(31)](../problems/a402762_unimodular_pm1/)**

- **Status:** partial
- **Strength:** ⚪ Computation or explicit construction, some claims not checked in CI
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Term of OEIS A402762 (degree-n polynomials with coefficients +-1 and \|f(z)\| \>= 1 on \|z\| = 1): a(31) = 120151336 (OEIS has a(0..30), S. Manyama 2026; re-read 2026-12-18); no earlier source found (searches of 2026-12-18). Computed by two runs of one decision code with different grids and orbit representatives (C, double precision for the grid filter and the interval certification, exact Sturm decision of the 2 undecided cases per run); both reproduce every published term they were run on. The count rests on floating-point decisions with fixed margins, not on a rigorous error bound (RESULT.md); 400 sampled n = 31 decisions re-decided exactly agree. verify.py checks agreement and the OEIS terms and recounts a(0..10) exactly (Sturm sequences over Fraction). Not submitted to OEIS.

### attacking_robber_small

**[Least order of a graph needing four cops against an attacking robber](../problems/attacking_robber_small/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `80a991488363`

Cops and Attacking Robbers, connected graphs (Question 7.2 of arXiv:2612.35905, case k = 2, and the question after it). The least order with cc(G) \>= 4 is 12, attained by exactly one graph, the cubic graph K?ABEagE\`gH\_ of girth 5 (c = 3, cc = 4); the least order with cc(G) - c(G) \>= 2 is 13, attained by L?ABEagE\`gH\`\`c (c = 2, cc = 4). verify.py generates every connected graph of order at most 12 that the guard lemma does not settle and solves the game on each exactly; the guard lemma and the completeness of the generation are hand proofs in PROOF.md, reviewed for correctness by account D on another model on 2026-12-25 (RESULT.md, Review: no error found; orders up to 12 were generated again by a program of another design, with its own solver of the game, and give the same graph). Also by hand, reviewed in the same way: no connected graph with at most 11 vertices has cc \>= 4, without a computer, and cc(G) \<= max(3, floor(3n/8)) for every connected graph on n vertices, given Reed's domination theorem (cited). Checked off-CI by two programs of the same design: exactly 26 connected graphs of order 13 have cc \>= 4, exactly one of them with cc - c \>= 2. (The reviewer solved the game again on these 26 graphs; that there are no others of order 13 was not confirmed in the review.) The published upper bound for both orders is 14 (the same paper). The upper bounds 12 and 13 follow quickly from Lemma 3.1 of that paper once the graphs are known.

### bb6_holdouts

**[Busy beaver BB(6): deciding holdout machines](../problems/bb6_holdouts/)**

- **Status:** open
- **Strength:** ⬜ Open or withdrawn
- **Checks:** none
- **Novelty:** none
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

No claim yet.

### bh_ramsey_small

**[Small B\_h-Ramsey numbers BR\_3(k) and BR\_4(k)](../problems/bh_ramsey_small/)**

- **Status:** partial
- **Strength:** ⚪ Computation or explicit construction, some claims not checked in CI
- **Checks:** `verify.py`, SAT proofs: checked off-CI
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

BR\_3(k) = 3, 7, 10, 17, 21 and BR\_4(k) = 3, 5, 10, 13, 18 for k = 1..5 (BR\_h(k): least n such that \[1, n\] has no partition into at most k B\_h sets; a set is B\_h if its h-multisets have distinct sums; the definition of arXiv:2111.08076). Checked in CI: for each value v, verify.py checks an explicit partition of \[1, v - 1\] and finds no partition of \[1, v\] by its own exhaustive search; the same for the control SR(k) = BR\_2(k) = 3, 8, 15, 25, k \<= 4 (known values, tabulated in arXiv:2309.08553 and credited there to Liang, Li, Xiu, Xu 2013, a source not read). A second route for five of these upper bounds (h = 2, 3, 4 with k = 4; h = 3, 4 with k = 5) is checked off-CI in one step, that the CNFs of gen\_cnf.py say what is claimed: no CI script rebuilds them (SHA-256 in sat\_runs.json, which verify.py does not read). They are unsatisfiable, with CaDiCaL 3.1.1 LRAT proofs accepted by drat-trim's lrat-check (docs/review-d/unsat\_regeneration\_2026-12-22.md) and by cake\_lpr, and DRAT proofs accepted by drat-trim (account D, 2026-12-23, Review in RESULT.md). These five LRAT proofs are now stored (proofs/manifest.json) and cake\_lpr checks them in CI, two on every pull request and three weekly. Computational evidence, no certificate, not in CI: BR\_3(6) = 28 and BR\_4(6) = 25 (lower bounds by partitions checked by verify.py; upper bounds by exhaustive searches: search\_dfs.c and search\_ordered.c for both, search.py for h = 4, and account D's docs/review-d/bh\_ramsey\_small\_search.c for both). Lower bounds by explicit partitions checked by verify.py: BR\_3(k) \>= 35, 41, 46, 52 and BR\_4(k) \>= 29, 33, 37, 41 for k = 7..10. verify.py pins only the k \<= 5 table; the k \>= 6 numbers are those of result.json. No value of BR\_h(k) for h \>= 3 was found in arXiv, OEIS, zbMATH Open, OpenAlex, DataCite or GitHub (2026-12-22 and 2026-12-23; arXiv:2111.08076 gives asymptotics only); not shown to be a first table: MathSciNet and Google Scholar were not searched.

### boxes_by_cubes

**[Boxes tiled by integer cubes of side at least 2](../problems/boxes_by_cubes/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`, `verify_strips.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `c82e0f622167`

Partial answers to a question in arXiv:2308.15317 (section 3): which boxes h x y x z are tiled by integer cubes of side at least 2 ("tileable")? Reviewed for correctness by account D on another model, 2026-12-26 (RESULT.md, Review); novelty is not claimed. Written proof only (PROOF.md): exact conditions for thickness h = 2, 3, 4, 5, 6 and 8 (for 5, 6 and 8 the face y x z must be tiled by squares of sides 5 and 6, 2 and 3, 2 and 15), and if one side is odd, another is not divisible by 3 and the third is not divisible by 5, a cube of side at least 7 is needed. Written proof with a finite construction checked in CI: every box with all three sides at least 38 is tileable, and with all three sides at least 40 cubes of sides 2, 3, 5 and 7 are enough; for h = 7 and every h \>= 9 all boxes with y and z at least an explicit bound N\_h are tileable (N\_7 = 100), and for no other h \>= 2 does such a bound exist. By computer, for every length z: the exact list of tileable boxes 7 x y x z for y = 7 to 36 and for 50 other cross-sections, each proved in CI by a program separate from the search (verify\_strips.py with strip\_check.cpp, reviewed by account D on 2026-12-26; the reviewer's own programs confirm all 80 lists). Open: thickness 7 with both other sides at least 37 and one of them below 100, thickness h \>= 9 in general, and the least bound in place of 38.

### cage_degree6_girth9_10

**[Cages n(6,9) and n(6,10): small 6-regular graphs of girth 9 and 10](../problems/cage_degree6_girth9_10/)**

- **Status:** partial
- **Strength:** 🔵 Computation or explicit construction, every recorded claim checked by a script in CI
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Not a record: n(6,9) \<= 3960 and n(6,10) \<= 6480, from explicit Cayley graphs on SL(2,11) x Z3 and PSL(2,9) x Z18 with girth checked exactly by verify.py, are beaten by the House of Graphs cage records (read 2026-12-17): n(6,9) \<= 3420 and n(6,10) \<= 4896 (Saint, Nov 2026), and n(6,9) \<= 3422, n(6,10) \<= 6250 (Taghiyev, Nov 2026). Table 2 of arXiv:2511.07247 still lists '?' for both cells, which is why the first literature check missed them.

### canonical_ramsey_cr44

**[Unordered canonical Ramsey number CR(4,4): lower bound](../problems/canonical_ramsey_cr44/)**

- **Status:** open
- **Strength:** ⬜ Open or withdrawn
- **Checks:** `verify.py`, SAT proofs: unchecked
- **Novelty:** none
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Corollary, not new: CR(4,4) \>= 37 (orderable K\_4 vs rainbow K\_4, Richer's unordered canonical Ramsey number) by an explicit 35-colour colouring of K\_36, the lexicographic blow-up GK\_6\[GK\_6\] of the 1-factorization of K\_6, checked by verify.py. It follows in two lines from Araujo-Peng (arXiv:2409.11574, Electron. J. Combin. 32(2) P2.41), Claim 4.1, ER(3,l+1,r) \>= (ER(3,l,r)-1)(ER(3,3,r)-1)+1, with CR(l,r) \>= ER(3,l,r) and ER(3,3,4) = CR(3,4) = 7 (literature recheck 2026-12-19); the number 37 itself is not printed there, and arXiv:2511.04364 Table 4 still prints 26 (upper bound 45). No colouring of K\_37 found: for one-vertex extension, drop-k-add-k+1 (k \<= 6), module partitions, Cayley and group-invariant families CaDiCaL answered UNSAT each time; this is evidence, not a result. Not reviewed. The UNSAT answers are unchecked: no certificate.

### choice_threshold_k7n

**[Choice number of K\_{7,n}: the 4-choosability threshold t\_3(4)](../problems/choice_threshold_k7n/)**

- **Status:** partial
- **Strength:** 🔵 Computation or explicit construction, every recorded claim checked by a script in CI
- **Checks:** `verify.py`, `verify_exact.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `15338140f6c4`

t\_3(4) = 91: K\_{7,n} is 4-choosable exactly for n \<= 90. Upper bound: explicit 4-list assignment on K\_{7,91} with no proper colouring (result.json), all 4^7 small-side colourings checked by verify.py; it is an evaluation of Theorem 4.2 and Lemma 4.3 of the preprint arXiv:2612.00371, not claimed as ours. Lower bound: verify\_exact.py checks a list of all 142,879 classes of seven 4-lists without a hitting set of 3 colours (complete by a mass formula, 568,965,183 labelled families) and that each needs at least 91 large-side lists; only one needs exactly 91, so the assignment on K\_{7,91} is unique up to renaming. Method of Section 5 of arXiv:2612.00371, which treats (k,l) = (2,3), (2,4), (3,3). That paper implies 36 \<= t\_3(4) \<= 122; no earlier source for the value was found (searches of 2026-12-17 to 2026-12-24; Google Scholar, zbMATH and MathSciNet not read). With t\_4(3) = 7 and t\_2(5) = 1451 from the same preprint, not checked here, ch(K\_{7,n}) = 4 for 7 \<= n \<= 90 and 5 for 91 \<= n \<= 1450. The upper bound was re-checked by account D on 2026-12-22, and the exact value and the uniqueness were reviewed by account D, on another model, on 2026-12-24 and found to hold (a review of correctness, not of novelty).

### choice_threshold_k8n

**[Choice number of K\_{8,n}: the 6-choosability threshold t\_2(6)](../problems/choice_threshold_k8n/)**

- **Status:** partial
- **Strength:** 🔵 Computation or explicit construction, every recorded claim checked by a script in CI
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Reproduction, not new: t\_2(6) = 21038 was published first by T. Correia, 'The third choice-number threshold and DP-coloring of complete bipartite graphs', Zenodo doi:10.5281/zenodo.25259903 (v1.0, 15 Dec 2026; v2.0 doi:10.5281/zenodo.25260769), which proves Conjecture 8.1 of arXiv:2612.00371 for every l \>= 6 and (its Theorem B, read 2026-12-22) shows that exactly three left families attain the threshold for every l \>= 6, the same three as here (unrefereed, AI-assisted; its proof not checked here). Our independent check: K\_{8,21038} is not 6-choosable (canonical family, every colouring of the small side checked), and every family of eight 6-lists has cov \>= 21038 by the paper's Thms 2.2, 4.2, 7.3, 7.6 plus full type C/T/S sweeps and integer certificates; exactly three families attain it up to isomorphism (all three assignments checked). Reviewed step by step by account D on 2026-12-22 and found to hold; stays partial because there is no frozen statement

### choice_threshold_k9n

**[Choice number of K\_{9,n}: the 7-choosability threshold t\_2(7)](../problems/choice_threshold_k9n/)**

- **Status:** partial
- **Strength:** ⚪ Computation or explicit construction, some claims not checked in CI
- **Checks:** `verify.py`, `verify_types.py`, `verify_dp.py`, `verify_extremal.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Reproduction, not new: t\_2(7) = 363671 was published first by T. Correia, Zenodo doi:10.5281/zenodo.25259903 (v1.0, 15 Dec 2026; v2.0 doi:10.5281/zenodo.25260769), which proves Conjecture 8.1 of arXiv:2612.00371 for every l \>= 6 (literature recheck 2026-12-19; unrefereed, not checked here). Our independent check: K\_{9,363671} is not 7-choosable (canonical family with an explicit completion, every minimal hitting set checked), and every family of nine 7-lists has cov \>= 363671 by the paper's Thms 2.2, 4.2, 7.3, 7.6 plus full type C/T/S sweeps and integer certificates; exactly three families attain it up to isomorphism (F\_0, (0,1,0),(1,1,0)^6 and (0,0,0),(1,1,0)^6; all three 363671-list assignments checked), so the extremal family is not unique at l = 7. The three families are those of Correia's Theorem B (read 2026-12-22), so the classification is a reproduction too. Second methods: a block DP for every type C weight (no eq. (18)) and a brute-force check of all 7^9 small-side colourings for each extremal assignment (independent/allcolourings.c, local run). Reviewed step by step by account D on 2026-12-22 and found to hold; stays partial because there is no frozen statement

### chromatic_gallai_ramsey_cliques

**[Chromatic Gallai-Ramsey numbers for cliques (Budden-Poudel)](../problems/chromatic_gallai_ramsey_cliques/)**

- **Status:** partial
- **Strength:** 🔵 Computation or explicit construction, every recorded claim checked by a script in CI
- **Checks:** `verify.py`, SAT proofs: checked in CI (cake_lpr): the small proofs on each pull request; the large ones by the weekly job and when a pull request adds or changes them, not on each pull request
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

gr^3\_{1,2}(K3,K3,K3; K\_i,K\_j,K\_k) for all i,j,k \>= 2 (35 cells up to symmetry, arguments \>= 6 saturate), gr^4\_{1,2}(K3 x 4; ...) for 262 of the 276 cells with arguments in {3,...,6}, and gr^4\_{1,3}(K3 x 4; ...) for all 70 cells with arguments in {3,...,7} and q^4 = 3,4,6,8,10,12,26 for q = 3..8, 11; lower bounds only for the other 14 gr^4\_{1,2} cells and gr^4\_{1,3}(9^4) \>= 17, (10^4) \>= 19. Lower bounds by explicit colourings checked exactly by verify.py. Upper bounds: 361 LRAT refutations of 341 distinct CNFs, except the n = 26 cells (Chung-Graham 1983) and gr^4\_{1,2}(K5 x 6) = 17; Checked in CI: verify.py rebuilds each refuted CNF and matches its hash, and cake\_lpr checks the 341 stored CNF and LRAT pairs (proofs/manifest.json; the 322 small ones on each pull request, the 19 large ones only when a pull request adds or changes a proof and in the weekly job). The original proofs (accepted by drat-trim's lrat-check on 2026-12-21, drat\_trim\_lrat.json) are lost; the stored ones were regenerated. Re-checked off-CI on 2026-12-22 by account D: all 361 regenerated (CaDiCaL 3.1.1) and accepted by the review's own LRAT checker (docs/review-d/chromatic\_gallai\_ramsey\_cliques\_reprove.py). Known before, per that review: gr^4\_{1,2}(K5 x 6) = 17 (Li-Broersma-Wang, arXiv:2011.01592, Theorem 1.11 and its construction), (5,5,5) = 9 (Budden-Wimbish 2022), the cells equal to gr\_3(K3) = 11 or gr\_4(K3) = 26 (extremal colourings), and the three-colour upper bounds at cells whose value equals gr^3\_2 (Budden-DeJonge 2026). No source found for the remaining cells, e.g. (3,5,5), (4,6,6) and the four-colour off-diagonal tables. Reviewed on 2026-12-22 by account D (RESULT.md).

### circulant_general_position

**[General position sets of the circulant digraphs Circ(n, {1, ..., d})](../problems/circulant_general_position/)**

- **Status:** partial
- **Strength:** ✅ Lean 4 proof of the frozen statement, replayed by the kernel
- **Checks:** `verify.py`, Lean `gp_circulant`
- **Novelty:** nothing new claimed
- **Review:** at commit `9ac5d6454ea6`

Let n \> d \>= 1 and n = qd + r with 1 \<= r \<= d. By a written proof (PROOF.md, reviewed for correctness by account D on another model (RESULT.md, Review)): the general position number of the circulant digraph Circ(n, {1, ..., d}) is max(r, floor(d/r) + 1) for all n and d, as conjectured in arXiv:2604.15909, Section 3.1 (there: the lower bound, the case r = 1, and a computation for n \<= 50, d \<= 15). Also by the written proof: a set of s \>= 2 vertices is in general position if and only if the residues mod d, taken in 1..d, of the gaps between cyclically consecutive elements sum to r, or sum to r + d with each at least r; the number of such sets of each size; and the sizes of the maximal ones. verify.py (CI) confirms the number, the counts and the maximal sizes for every d \< n \<= 22 by going through all sets, with distances from breadth-first search. The formula for the general position number also has a Lean 4 proof of the frozen statement Claim (theorem gp\_circulant; build, kernel replay and axiom audit in CI); the Lean definitions were written by the account that wrote the proof, and account A compared them with the source and STATEMENT.md (RESULT.md, Review). An easy target. No earlier proof was found in the places listed in STATEMENT.md; Google Scholar, MathSciNet, zbMATH and Zenodo were not searched, and no priority is claimed.

### concave_partition_growth_constant

**[The growth constant of concave partitions: ln pc(n) \~ (9 zeta(3)/pi^2)^(1/3) n^(1/3) (ln n)^(2/3)](../problems/concave_partition_growth_constant/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `bb814199fd9e`

Concave partitions (Snellman and Paulsen, J. Integer Seq. 7 (2004), Article 04.1.3; OEIS A084913). Written proof (PROOF.md), reviewed for correctness by account D on another model (RESULT.md, Review), not formalised: ln pc(n)/(n^(1/3)(ln n)^(2/3)) tends to (9 zeta(3)/pi^2)^(1/3) = 1.03107... The order n^(1/3)(ln n)^(2/3), with 2^(-41) n L^2 \<= (ln pc(n))^3 \<= 19^3 n L^2 for n \>= 16, L = 1 + ln n, is earlier work: GitHub richcfno1/formal-math-studies, studies/concave-partition-growth (literature check of 2026-12-20, Lean-checked), whose note leaves open whether the constant exists. Lemma 1 (chains of primitive vectors and their colength) is the block decomposition of Crispin Quiñonez (2002, Theorem 3.8, as cited there). Checked in CI: pc(n) for n \<= 150 (equal to the OEIS b-file, pc(150) = 173960223) by counting chains, and for n \<= 32 from the definition; the lemmas of PROOF.md on small cases (check\_lemmas.py). The analytic estimates are checked by no program. No earlier statement of the constant was found in the places listed in STATEMENT.md; Google Scholar, MathSciNet, zbMATH and Zenodo were not read.

### consecutive_k_ifr_preservation

**[Which consecutive-type systems preserve an increasing failure rate](../problems/consecutive_k_ifr_preservation/)**

- **Status:** partial
- **Strength:** 🟡 Written proof, waiting for a review of its current text
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Systems of n parts in a line or in a circle with independent, identically distributed lives. IFR means that minus the logarithm of the survival function is convex; a system preserves IFR if its life is IFR whenever the life of its parts is. N\_i is the number of sets of i failed parts with which the system still works, and d is the largest i with N\_i \> 0. Written proofs (PROOF.md), waiting for a review by a different model, not formalised: (1) for all n \>= k \>= 2 the consecutive-k-out-of-n:F system (it fails when k neighbouring parts have failed) preserves IFR if and only if N\_(d-1) \<= d N\_d, which Cui, Hawkes and Jalali conjectured in 1995; the pairs (n, k) are listed, and the largest n is 8 for k = 2, 3k for 3 \<= k \<= 14 and 3.0543...k + O(1) in a line, and 11 for k = 2, 4k + 1 for 3 \<= k \<= 12 and 3.1835...k + O(1) in a circle. (2) Of the five conjectures on p. 225 of their paper, numbers 1, 3, 4, 5 and the first half of 2 are true. The second half of 2 is false as printed: for every k \>= 13 the circle with n = 3k + 1 preserves IFR (the smallest is n = 40, k = 13); with 5 in place of 4 it is true. (3) The same rule holds for the 2-within-consecutive-k-out-of-n:F system (it fails when k neighbouring parts contain two failed ones), and with exponential parts its failure rate has at most one turn, from increasing to decreasing. In CI: the answer for all 3,840 systems with k \<= 16 and n \<= 8k, from the definition. Known before: the rule as a conjecture (1995); IFR is lost if N\_(d-1) \> d N\_d (Hwang and Yao 1990); complete answers for k \<= 5 (Hwang and Yao 1990; Cui, Hawkes and Jalali 1995); a bound for the largest n (Cui 2002); conditions for a loss in the second family (Triantafyllou and Koutras 2011). The paper of 1995 was read in full. The full texts of the other three, and the book of Chang, Cui and Hwang (2000), were not read, and one of them may hold an earlier proof. Google Scholar and MathSciNet were searched for citing works only, and zbMATH not at all.

### constant_weight_codes

**[Constant-weight codes: lower bounds in Brouwer's table](../problems/constant_weight_codes/)**

- **Status:** partial
- **Strength:** 🔵 Computation or explicit construction, every recorded claim checked by a script in CI
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Reproduction, no record: explicit group-invariant codes giving A(23,8,7) \>= 253, A(24,8,8) \>= 759, A(26,8,6) \>= 130 (all three exact, known values) and A(27,8,6) \>= 130 (the lower bound in Brouwer's table, read 2026-12-20), plus A(28,8,7) \>= 273, below the table's 321. Checked pairwise by verify.py. Prescribed-automorphism searches (d = 8, n = 27, 28, w = 6, 7, 13, 14; groups listed in RESULT.md) found no code above the table on 2026-12-20. Not reviewed.

### convex_polygon_fewer_vertices

**[Convex polygons with fewer vertices inside and around a convex polygon](../problems/convex_polygon_fewer_vertices/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `50fe1665c768`

P is a convex n-gon of area A. Written proofs (PROOF.md), reviewed for correctness by account D on another model, not formalised. (1) If 24k \<= 7n, n \>= 4, then P contains a convex polygon with n - k vertices and area at least A (1 - (4k/n) sin^2(pi/n)); this is best possible, and there is a larger one unless P is affinely regular. The same for n \>= N\_k, with N\_1, ..., N\_12 = 4, 6, 10, 13, 17, 20, 24, 27, 30, 34, 37, 41. (2) This formula is false for 2k \< n \<= 3k - 2, and for all large n with 2k \<= n \<= 3.098 k, so at n = 3k + c for every integer c and all large k. (3) If k \>= 2 and n \>= 5k - 1, then P lies in a convex polygon with n - k sides and area at most A (1 + (k/n) tan(pi/n) tan(2 pi/n)), with equality only for affinely regular P; this formula fails for 2k \< n \<= 3k - 2, n \>= 11. In CI, with whole numbers and fractions: polygons for which the formula in (1) fails with (n, k) = (77, 26), (89, 30) and (135, 45), so at n = 3k - 1 and n = 3k; the finite steps of the proofs. The question is of Fleischer, Mehlhorn, Rote, Welzl and Yap (1992), quoted in arXiv:2104.12172, section 1; the version for polygons around P is in arXiv:2108.00326. Known before: k = 1 inside (D. Trela, arXiv:2611.33233, through an inequality of L. Fejes Toth that is also the key inequality here), k = 1 outside (Gronchi and Longinetti 2008, as quoted), n \<= 6 inside, and the failure at (n, k) = (7, 3) (D. Ireland, github.com/dylanireland/convex-hull-second-copy, 24 December 2026, from a lemma of Du and Ding 2008); the whole range 2k \< n \<= 3k - 2 in (2) is a short step from values of Du, Feng and Tan 2013. No earlier proof of the formula for k \>= 2 and general n was found in the places listed in STATEMENT.md, but Gronchi and Longinetti's paper was not read in full, and Google Scholar, MathSciNet and zbMATH were not searched.

### cube_no_four_coplanar

**[Cube no-four-coplanar: large point sets in the n×n×n grid](../problems/cube_no_four_coplanar/)**

- **Status:** partial
- **Strength:** 🔵 Computation or explicit construction, every recorded claim checked by a script in CI
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Not new (literature recheck 2026-12-19): b(28) \>= 59 was published first by S. Park, 'A 59-point configuration for the no-four-in-plane problem in the 28 x 28 x 28 grid (OEIS A280537)', Zenodo record 23868353 (v2, 1 Nov 2026), before our set (13 Dec 2026). Ours is an independent 59-point set in {0..27}^3 with no four coplanar, checked by verify.py (all 4-subsets, integer determinants). Earlier best 57 (Foden's 66-point set for n = 29 from the 2016 AZsPCs Tetrahedra contest, restricted to a 28-box).

### cube_no_three_in_line

**[Cube no-three-in-line: large point sets in the n×n×n grid](../problems/cube_no_three_in_line/)**

- **Status:** partial
- **Strength:** 🔵 Computation or explicit construction, every recorded claim checked by a script in CI
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Explicit sets with no three collinear give a(12) \>= 194 and a(13) \>= 222 (symmetric tabu, 2026-12-21; earlier 179 and 205; cited best a(13) \>= 169 = 13^2, arXiv:2609.25133; none stated for n = 12), and a(14) \>= 242, a(15) \>= 266, a(16) \>= 296, a(17) \>= 314, a(18) \>= 344 (easy to search; no earlier source found stating a bound for these n except a(17) \>= 289 = 17^2, searches of 2026-12-21 and 2026-12-22; Al Zimmermann's full contest list not reached); a(8) \>= 94 reproduced; a(9) \>= 117 (Usta, Zenodo 25362645) not reached. Checked by verify.py (all triples, integer cross products); own tabu search (c3l\_ls.c) also reproduces a(5) = 40, a(6) = 64, a(9) \>= 116, a(10) \>= 138, a(11) \>= 164 (arXiv:2609.25133 values).

### curve_to_ellipse_steps

**[Turning a closed curve into an ellipse by the steps 1 + D^2/(2 pi k)^2](../problems/curve_to_ellipse_steps/)**

- **Status:** partial
- **Strength:** 🟡 Written proof, waiting for a review of its current text
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Written proof (PROOF.md), not yet reviewed by a different model, not formalised, that the conjecture of W. Schuster (Elem. Math. 53 (1998) 61-72, p. 65) is false: applying P\_k = 1 + D^2/(2 pi k)^2 for k = 2, 3, ... to a closed curve does not lead to an ellipse, in any order, if the curve is C^infinity and contains a straight piece run through with constant velocity. In the natural order the sequence converges, as distributions, exactly if the Fourier coefficients satisfy \|a\_l\| \<= C \|l\|^N (1 + sqrt 2)^(-2\|l\|), so it also diverges for some real-analytic curves, and the e^2 of his Satz 2 can be replaced by (1 + sqrt 2)^2 and by nothing smaller. An ellipse in its arc-length parameter diverges if the ratio of its axes is below 0.96862... and converges otherwise. There is one order of the same steps that works for all real-analytic closed curves, and none that works for all C^infinity ones. In CI: for a\_l = 5^(-\|l\|), an order of 155 steps that keeps all coefficients with \|l\| \>= 2 at most 10^-2 from step 3 on and at most 10^-11 at the end, while the natural order makes one larger than 10^10. No earlier answer was found in the places listed in STATEMENT.md; Google Scholar and MathSciNet were not searched, a citing book and two works of Carleman were not read, and a note of 1996 with the same title was seen only through a page reader.

### cyclic_polygon_product

**[Area of a cyclic polygon against the product of s - a\_i](../problems/cyclic_polygon_product/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `a0751ae023b9`

Written proof (PROOF.md), reviewed for correctness by account D on another model (RESULT.md, Review), not formalised: for n \>= 5 and every convex n-gon inscribed in a circle, with sides a\_i, semiperimeter s and area A, A \<= (n/(n-2))^2/(n tan(pi/n)) \* (product of (s - a\_i))^(2/n), with equality only for the regular n-gon. This is the strongest case of Question 3.5, inequality (21), of Ku, Ku and Zhang (Bull. Austral. Math. Soc. 56 (1997) 409-420), stated as a conjecture of Zhang in arXiv:math/0103210. The proof leaves six inequalities in one variable, which verify.py proves in rational arithmetic (CI). Inequality (22) of the source is not treated. No earlier proof was found in the places listed in STATEMENT.md, but two papers of X.-M. Zhang (1997, 1998) that may have one were not read, and neither were Google Scholar, MathSciNet, zbMATH and Zenodo. A lemma on the way, the right-hand part of a problem of P. Levy, is announced in earlier records of H. C. Jung.

### cyclic_ramsey_nested_matching

**[Small cyclic Ramsey numbers of nested matchings](../problems/cyclic_ramsey_nested_matching/)**

- **Status:** partial
- **Strength:** ⚪ Computation or explicit construction, some claims not checked in CI
- **Checks:** `verify.py`, SAT proofs: checked in CI (cake_lpr): the small proofs on each pull request; the large ones by the weekly job and when a pull request adds or changes them, not on each pull request
- **Novelty:** nothing new claimed
- **Review:** at commit `f4f14abc537b`

R\_cyc(NM\_2k,K\_l) = kl for (k,l) = (5,4), (4,6), (3,8), (6,4), (5,5), (7,4). No earlier source for these upper bounds was found (searches of 2026-12-13 to 2026-12-24; Google Scholar, zbMATH and MathSciNet not read); Table 28 of arXiv:2604.16188 has lower bounds only for these cells. Reproductions, not new: the l = 3 values 21, 24, 27, 30 for k = 7..10 (D. Stephen, Zenodo doi:10.5281/zenodo.24954490, 8 Dec 2026), and R\_cyc(NM\_12,MP\_5) = 22, R\_cyc(NM\_16,MP\_4) = 23, which follow from claimed public proofs of Conjecture 4.32 of arXiv:2604.16188 (GitHub, Nov and Dec 2026, not checked here). Lower bounds: explicit colourings of K\_(kl-1) checked by verify.py; the bound kl for all k, l is elementary (RESULT.md). Upper bounds: verify.py rebuilds each refuted CNF and matches its hash, and cake\_lpr checks the 15 stored CNF and LRAT pairs (proofs/manifest.json; the 4 small ones on each pull request, the 11 large ones only when a pull request adds or changes a proof and in the weekly job); the encoding and the symmetry breaking rest on the argument in RESULT.md. Re-checked off-CI on 2026-12-22 by account D (all 15 refutations regenerated and accepted by drat-trim's lrat-check) and on 2026-12-24 by account B with a second encoding. Reviewed for correctness by account D on another model on 2026-12-25 (RESULT.md, Review): every recorded value holds; all 15 refuted cells were done again with a formula written by the reviewer (a colouring on one point less, a refutation at the value), the LRAT proofs accepted only by a checker written in this repo's reviews; the general lower bound argument was read, no error found. The equality with kl fails for larger k: see cyclic\_ramsey\_nested\_words.

### cyclic_ramsey_nested_words

**[Explicit cases of R\_cyc(NM\_2k, K\_l) \> kl from circular words](../problems/cyclic_ramsey_nested_words/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`, `verify_lowgroup.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `80a991488363`

Explicit circular words give R\_cyc(NM\_36,K\_10) \>= 181, R\_cyc(NM\_60,K\_7) \>= 211, R\_cyc(NM\_84,K\_8) \>= 337, R\_cyc(NM\_62,K\_9) \>= 281, R\_cyc(NM\_70,K\_9) \>= 321 and R\_cyc(NM\_80,K\_11) \>= 451, each above kl, the value in Conjecture 4.36 of arXiv:2604.16188; checked from the definition by verify.py. PROOF.md proves by hand R\_cyc(NM\_{2(l+8)},K\_l) \>= l^2+9l-9 for l \>= 5, which is above kl from l = 10 on. The conjecture was already refuted, for every fixed l \>= 3 and large k that are not named, by Kucheriya, Petr and Yan (arXiv:2611.08375, Theorem 4.1, Nov 2026); only the explicit cases are from here. No earlier source with an explicit k was found (searches of 2026-12-24; Google Scholar, zbMATH, MathSciNet and the OEIS search not read). Not shown: the smallest k for any l, upper bounds, anything explicit for l \<= 6. PROOF.md was reviewed by account D, on another model, on 2026-12-24 and found to hold (a review of correctness, not of novelty; Theorem 4.1 of arXiv:2611.08375, on which only Corollary 8 rests, was not opened in it).

### de_bruijn_mean_eccentricity

**[Constant words are the worst placed vertices of a de Bruijn network](../problems/de_bruijn_mean_eccentricity/)**

- **Status:** partial
- **Strength:** 🟡 Written proof, waiting for a review of its current text
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Written proofs (PROOF.md), reviewed for correctness by account D on another model (RESULT.md, Review), not formalised, for the conjecture of J.-C. Bermond, Z. Liu and M. Syska, Mean eccentricities of de Bruijn networks, Networks 30 (1997) 187-203 (p. 17 of the authors' copy). (1) For every d \>= 2 and D \>= 2, in the undirected de Bruijn network of the words of length D over d letters, the mean distance to the other vertices is largest exactly for the d words a...a. (2) In every network of words whose arcs move letters by injective partial maps of the places and write free letters, no ball of radius k has fewer elements than the ball of radius k around a...a; the comparison lemma is a standard compression argument. (3) For fixed d and D -\> infinity the largest mean distance is D - c\_d + o(1), with c\_d given by a recursion; c\_2 = 2.199706..., c\_3 = 1.096052... That D - e(a...a) tends to this c\_d, with a recursion and the values for d = 2 to 7, is in the article; added is that it is the largest value. In CI, in exact arithmetic: (1) and the comparison of all balls for 19 networks (d = 2, D \<= 10; d = 3, D \<= 6; d = 4, D \<= 4; d = 5, D \<= 3), and c\_d for d = 2, 3, 4, 5, 10 to six decimals. The article reports a check for d = 2, D \<= 18. The article was read in the authors' copy of 1993, not in print; no earlier answer was found in the places listed in STATEMENT.md, and Google Scholar, MathSciNet and zbMATH were not searched.

### ducci_two_dimensional_vanishing

**[Two-dimensional Ducci sequences: which sizes always vanish](../problems/ducci_two_dimensional_vanishing/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `d8430e16cf66`

Map D2(a)\_{i,j} = \|a\_{i,j} + a\_{i+1,j+1} - a\_{i+1,j} - a\_{i,j+1}\| on n1 x n2 integer arrays with cyclic indices (F. Breuer, Ducci sequences in higher dimensions, INTEGERS 7 (2007) A24, p. 11). Written proof (PROOF.md), reviewed for correctness by account D on another model (RESULT.md, Review), not formalised: all D2-sequences vanish if and only if min(n1, n2) \<= 2 (the 'if' direction is stated in the source, and that not all vanish if neither side is a power of 2 follows from its Theorem 10); if n1 or n2 is a power of 2, every D2-sequence vanishes or is unbounded; if 4 divides n1 and n2 \>= 3 (or the reverse), some D2-sequence is unbounded. So the suggestion of the source that all D2-sequences vanish when n1 or n2 equals 4 is false. Checked exactly in CI: an explicit 4-row pattern P with D2^4(P) = 4 S(P) on the cylinder, the same identity on every 4 x n torus for n = 4..120, and a 4 x 3 array A with D2^3(A) = 2A. Not shown: the 3 x 3 divergence that the source attributes to Chamberland, and whether some sequence is unbounded for sizes such as 3 x 5 where 4 divides neither side. No earlier answer was found in the places listed in STATEMENT.md; Google Scholar, MathSciNet, zbMATH and Clausing's Ducci matrices (Amer. Math. Monthly 2018) were not read.

### election_solution_points

**[Which solution points of a spatial election are unique?](../problems/election_solution_points/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`, `verify_plane.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `47ac44c8bf6f`

Written proofs (PROOF.md), reviewed for correctness by account D on another model (RESULT.md, Review), not formalised, for questions left open by C. A. Tovey (J. Theoretical Politics 23 (2011) 135-139, author's copy p. 3) and Z. Nganmeni (thesis, Cergy-Pontoise 2016, p. 112). Voters are points of R^m, and y beats x if a winning set of voters (for majority rule: more than half) is strictly closer to y. Theorem 1: in the plane, for every proper simple game without a core point, there is exactly one finagle point, the eps\*-core is exactly one point, and neither the finagle radius nor the epsilon radius has another local minimum; for majority rule with an odd number of voters in the plane both are always one point. Theorem 4: in the plane, for every proper simple game, the points where one of these radii is at most c form a connected set without holes, or none. Theorem 2: in every dimension m \>= 2, for every proper simple game without a core point, the volume of the win set is a convex function and there is exactly one strong point; for majority rule with an odd number of voters there is always exactly one. For the plane and majority rule this was known (Owen and Shapley 1989, as quoted in the thesis). Theorem 3: for majority rule in every dimension m \>= 3 there are nine voters with whole-number coordinates for which there are at least two finagle points and at least two points in the eps\*-core. In CI, in whole numbers: the finite part of Theorem 3, that both radii of these nine voters are at least 93/20 at every point of the plane x3 = 0 and less than 93/20 at (0, 0, 4); and for the five voters that Tovey (Math. Social Sciences 60 (2010) 178-180, author's copy of 16 August 2010, section 5) prints as an example with three local minima of the epsilon radius, lower bounds that are larger than the three printed values, and that the function is not convex, as he says. The journal version of that paper was not read. No earlier answer was found in the places listed in STATEMENT.md, but the papers of Wuffle and others (1989), Owen and Shapley (1989), Owen (1990) and Nganmeni and Tovey (2023) were not read, and neither were Google Scholar, MathSciNet and zbMATH.

### even_shift_rado_numbers

**[Even-shift Rado numbers: R^e\_0(a,b) = a(a+b)(a+b-1) + b for every 2 \<= a \<= b with a + b even](../problems/even_shift_rado_numbers/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `3e43a19209b5`

Even-shift Rado numbers (B. Hopkins, Introducing shift-constrained Rado numbers, INTEGERS 21A (2021) A16, p. 12: 'we have not determined R^e\_0(a,b) for a+b even with a\>1'). Written proof (PROOF.md), reviewed for correctness by account D on another model, not formalised: for every 2 \<= a \<= b with a + b even, R^e\_0(a,b) = a(a+b)(a+b-1) + b; more strongly, no 2-colouring of \[1, a(a+b)(a+b-1) + b\] with chi(1) = 0 whose first 1 is at an odd position avoids monochromatic solutions. Fact D0 and the chain of case II.1 are Claim 2.1 and Section 2 of Guo and Sun (JCTA 115 (2008) 345-353, arXiv:math/0601409), proved again with ranges for the smaller N; a = 1 is Hopkins's Theorem 4 (which lists R^e\_0(1,1) = 1; it is 2). Checked in CI: R^e\_0(a,b) = a(a+b)(a+b-1) + b for all 78 pairs with a + b \<= 26 (the colouring of \[1, N-1\] and a complete search of \[1, N\], from the definitions), the colouring for a + b \<= 40, and the case tree, the Coverage Lemma and the stronger form on small cases (check\_lemmas.py). The statement for all pairs is checked by no program. The only work citing the source, P. Graham (Hexagon 2611.00866), treats the golden shift, and GitHub blakestone-x/math treats Conjecture 2 (golden shift), not this question. No earlier answer was found in the places listed in STATEMENT.md, but Google Scholar, MathSciNet, zbMATH and Zenodo were not searched.

### ex_c6_small

**[Turán numbers ex(n, C6) for n = 38..41: beat the known lower bounds](../problems/ex_c6_small/)**

- **Status:** open
- **Strength:** ⬜ Open or withdrawn
- **Checks:** `verify.py`
- **Novelty:** none
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Reproduction, not new: C6-free graphs with 98, 101, 105, 108 edges on 38, 39, 40, 41 vertices (and 95 on 37), matching the Afzaly-McKay lower bounds (McKay's extremal-graph page), re-checked by verify.py. Beating them stays open: no C6-free graph with 99, 102, 106 or 109 edges found in about 5 CPU-hours of annealing with exact one-vertex extension, vertex re-insertion search, and cyclic-symmetric annealing (see RESULT.md).

### fermat_digit_sum_prime

**[No prime digit sum of a Fermat number for n = 12 to 35 (OEIS A108301)](../problems/fermat_digit_sum_prime/)**

- **Status:** partial
- **Strength:** ⚪ Computation or explicit construction, some claims not checked in CI
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Reproduction, not new (literature recheck 2026-12-19): the terms a(28..35) were published first in 'Nine Further Terms of OEIS A108301 and Their Compositeness' (anonymous, Pilcraft), Zenodo doi:10.5281/zenodo.24083898 (10 Nov 2026), with a(28..33) cross-checked and a(34..36) provisional; our values agree with it for every n = 28..35, so our two-method a(34), a(35) are a separate recomputation of its provisional terms. No prime a(n) for 12 \<= n \<= 35, a(n) = decimal digit sum of 2^(2^n)+1 (formal-conjectures OeisA108301.conjecture). n \<= 30: verify.py (CPython str) recomputes the values recorded by search.py (GMP); a(31), a(32) by search.py, one manual verify.py run (646 s) and both chunked.py methods (terms\_31\_32.json); a(33), a(34), a(35) each by two chunked.py methods (different splits, GMP vs CPython leaf conversion) that agree and pass exact invariants (position-class digit sums against F\_n mod 10^12-1, last 40 digits, digit count) (terms\_33.json, terms\_34.json, terms\_35.json). conjecture-lab check runs verify.py on n \<= 30 only.

### four_colour_torus_decay

**[Exponential decay of correlations on tori for 4-colourings of the square lattice and the antiferromagnetic Potts model](../problems/four_colour_torus_decay/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`, `verify_potts.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `80a991488363`

Written proof, read once by a second agent of the same model and reviewed for correctness by account D on another model on 2026-12-25 (PROOF.md; RESULT.md, Review, says what the review recomputed and what it did not check), for uniform proper 4-colourings of the square lattice. A: for every W \>= 2 the largest eigenvalue of the row transfer matrix T\_W on colourings of the cycle C\_W is simple and all others have modulus at most 24/25 of it (47/50 for even W); verify.py recomputes the finite input in exact integers (Z(8,8) = 424518796977565508499204, Z(8,16) = 161485832045949677571622409088047299983902219364, the colourings of C\_16 x P\_5 and C\_16 x P\_7, small widths) and checks every numerical inequality, and the step to all W is the doubling recursion proved in PROOF.md. B: on every torus Z\_n x Z\_m with n, m \>= 2, any parity and aspect ratio, covariances of functions of two boxes with sides at most r at distance d are at most 2 exp(max(20, r/50)) \|A\| \|B\| exp(-d/100). C: the torus measures converge to one Gibbs measure mu, with decay 0.94^d between half planes. D: mu is the only translation-invariant Gibbs measure, the only one invariant under a finite-index group of translations, and the only translation-invariant measure of maximal entropy. B, C and D are checked by no script. The doubling criterion is that of Grover (arXiv:2611.07400) and Lu (arXiv:2611.11049), and D follows a scheme of Tasaki (arXiv:2610.34330); the manuscript of Sussman and Alpoge on SU(2) gauge theory has the same scheme. Answers only a part of the case q = 4 of Sokal's Problem 3.2 (arXiv:cond-mat/0004231): uniqueness among all Gibbs measures, and decay in boxes with arbitrary boundary colours, are not shown. Potts part (PROOF\_POTTS.md, read and reviewed in the same way): A to D hold, with constants uniform in w, for the antiferromagnetic Potts model with weight w = exp(-beta) per equal neighbouring pair for q = 4 and q = 5 at every w in \[0,1\] and for q = 3 at every w in \[61/256,1\], and the free energy is continuously differentiable in beta with Lipschitz derivative there. The other eigenvalues of T\_W are at most 24/25, 77/100, 973/1000 of the largest for q = 4, 5, 3 (47/50, 37/50, 97/100 for even W). verify\_potts.py checks the finite input for all w at once and recomputes every coefficient for q = 5 on \[0,1\], q = 4 on \[3/32,1\] and q = 3 on \[19/64,1\]; for q = 4 below 3/32 and q = 3 below 19/64 the largest polynomials were computed off CI by two programs and are compared in CI at w = 0, 1, 2 only. Strong spatial mixing, a stronger property, was published for q = 4 with w \>= 0.262, q = 5 with w \>= 0.127 and q = 3 with w \>= 0.393 (arXiv:math-ph/0507067); below these values uniqueness among all Gibbs measures is not shown.

### fractional_defect_two_colours

**[Two-colourings with fractional defect: outerplanar graphs and rook's graphs](../problems/fractional_defect_two_colours/)**

- **Status:** partial
- **Strength:** ✅ Lean 4 proof of the frozen statement, replayed by the kernel
- **Checks:** `verify.py`, Lean `fractional_defect_claim`
- **Novelty:** nothing new claimed
- **Review:** at commit `7a880ba7c768`

D(G,2) is the least possible largest defect when each vertex splits its weight 1 between two colours. Written proof (PROOF.md), reviewed for correctness by account D on another model at commit 85308d5540ba (RESULT.md, Review): D(G,2) \< 2 for every outerplanar graph G, and D(K\_m \[\] K\_n, 2) \< (m+n)/2 - 1 for all odd m, n \>= 3 with mn \> 9. These are Conjectures 1 and 3(b) of Goddard and Xu, arXiv:1702.01442v2. Checked in CI from the definition: the first for all outerplanar graphs with at most 10 vertices, the second for all such boards up to 11 x 11, with explicit boards. Added 2026-12-28 by account D (Lean 4, kernel-checked in CI, no sorry and no axioms beyond the three standard ones): with colourings, the defect, D(G, k) as the infimum over colourings of the largest defect, and outerplanar (a numbering of the vertices round a circle with no two edges crossing) defined in the frozen challenge, both statements are the frozen statement Claim (theorem fractional\_defect\_claim), the second with the bound ceil(m/2) + ceil(n/2) - 2 of the source; the same file proves that the infimum is attained. The Lean proof of the second statement uses explicit matrices and not Lemma 5 of PROOF.md, which has no Lean proof. The Lean definitions were written by the account that wrote the Lean proof, and account A compared them with the source (RESULT.md, Review). Their Conjectures 3(a) and 4 are not treated, and Conjecture 2 was refuted by others in December 2026. No earlier proof was found in the places listed in STATEMENT.md; the page on Conjecture 1 at mathdb.com, Google Scholar, MathSciNet, zbMATH and Zenodo were not read.

### fractran_bbf24

**[Fractran busy beaver BBf(24): deciding holdouts](../problems/fractran_bbf24/)**

- **Status:** partial
- **Strength:** 🔵 Computation or explicit construction, every recorded claim checked by a script in CI
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

No holdout decided. For \[14/15, 1/66, 9/2, 121/3, 5/7, 10/11\] (the bbchallenge wiki's 'Time Vampire'): a re-derivation and machine check of the macro rules that were already on the wiki (Fractran page, S. Ligocki, 2026-11-14; found only at review). In the form S(n,e) = 2\*5^n\*11^e -\> S(n+1, f(n,e)) (the wiki's S(d,e) = 7^d\*11^e is this S(d+1, e-1)) the map is given as 15 parametric cases with exact rule traces and step counts, each checked for all parameter values by verify.py, which also checks that the cases cover all (n,e) (29-leaf split tree), that halting is exactly the line 3e = n+2, and the invariant e = n(n+2) mod 7; only the loop induction step is argued in prose (RESULT.md). No residue-class set mod M \<= 1000 rules out halting. Exact iteration: no halt within 628,669,494 steps (in CI); off-CI, account D: plain simulation with no halt to 2\*10^11 steps. The wiki reports a simulation with no halt to S(328049602068474, 354891313199578) (J. Mandelson), far beyond this record and not re-run here. Not found elsewhere (the wiki's sources are Discord posts that could not be read): a proof of the rules, the step counts, the mod 7 invariant and the mod M statement. Reviewed by account D on 2026-12-23 (RESULT.md): holds with these corrections.

### gated_transversals_cubic

**[Smallest claw-free subcubic graphs with no (1,1,3,3,4)-packing colouring](../problems/gated_transversals_cubic/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `80a991488363`

By a written proof (PROOF.md), reviewed for correctness by account D on another model on 2026-12-25 (RESULT.md, Review: no error found), with a finite check: every connected claw-free subcubic graph (maximum degree at most 3) on at most 36 vertices with no (1,1,3,3,4)-packing colouring is T(K\_4) (12 vertices) or one of four graphs on 36 vertices, three of them cubic. So the least order of such a graph other than T(K\_4), asked for in Romaniello, arXiv:2610.33803v1, Section 6, is 36; the upper bound 36, by T(R\_3), is that paper's, and before it R. Zhang's (Zenodo 10.5281/zenodo.23384102, 15 Oct 2026), who claims no smallest counterexample. verify.py (CI) recomputes the finite parts: the tables for shortening strings of path vertices, triangles and diamonds, the completeness of the list of 3075 connected cubic multigraphs on 2 to 12 vertices, 38462 forest colourings for the 38467 instances (the other five are T(K\_4) and the four graphs), and by exhaustive search that T(K\_4) and the four graphs have no colouring. By hand only: that shortening a string keeps a graph without a colouring, and the reduction to those cases. Off CI, a separate program that uses only the splitting into triangles, diamonds and path vertices found no other graph of minimum degree at least 2 up to 32 vertices; a vertex of degree at most 1 is removed by the first step of Lemma 6 (by hand). The reviewer's own program, with no lemma used, finds only T(K\_4) among all 332204 connected claw-free subcubic graphs on at most 21 vertices. The least order and the count of four were not found elsewhere in the places listed; OEIS was not searched, and House of Graphs, Zenodo, Google Scholar, MathSciNet and zbMATH only by Ryan's browser agent.

### gcd_matrix_eigenvalue

**[A lower bound for the largest eigenvalue of the gcd matrix](../problems/gcd_matrix_eigenvalue/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `6b3b58780317`

Written proof (PROOF.md), reviewed for correctness by account D on another model, not formalised, that the largest eigenvalue of the gcd matrix of order n, and even the sum of its entries divided by n, is larger than (6/pi^2) n log n for every n \>= 1, as conjectured by J. K. Merikoski (Czechoslovak Math. J. 66 (2016) 1027-1038, pp. 1029 and 1037). In CI: the inequality for n \<= 20000 with whole numbers, of which the proof needs n \<= 2000. No earlier answer was found in the places listed in STATEMENT.md; Google Scholar and MathSciNet were searched only in part, zbMATH not, and a paper of Balatoni (1969) was not read.

### generalized_schur_four_colour

**[Four-colour off-diagonal generalized Schur numbers S(4; t0, t1, t2, t3)](../problems/generalized_schur_four_colour/)**

- **Status:** partial
- **Strength:** 🔵 Computation or explicit construction, every recorded claim checked by a script in CI
- **Checks:** `verify.py`, `verify_upper.py`, SAT proofs: checked in CI (cake_lpr): the small proofs on each pull request; the large ones by the weekly job and when a pull request adds or changes them, not on each pull request
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Reproduction, not new: the values here except 135 were already published by Ahmed, Boza, Revuelta and Sanz, 'Valores exactos del numero de Schur S(2,a,b,c)', XIII EAMD, Cadiz, July 2023 (their S(2,2,2,5) = 137, S(2,2,2,6) = 175, S(2,2,3,3) = 101, S(2,2,3,4) = 143 in the shifted convention a = t - 1; their (2,3,3,3) row did not extract, so 135 is not matched to their table and is not claimed as new), found after this work was done. Least-n convention. Lower bounds by explicit good colourings checked by verify.py: S(4;3,3,3,6) \>= 137, S(4;3,3,3,7) \>= 175, S(4;3,3,4,4) \>= 101, S(4;3,3,4,5) \>= 143, S(4;3,4,4,4) \>= 135. Upper bounds by SAT (CaDiCaL 1.9.5, UNSAT at n) with LRAT proofs first checked only by this repo's lrat\_check.c: S(4;3,3,3,6) \<= 137, S(4;3,3,3,7) \<= 175, S(4;3,3,4,4) \<= 101, S(4;3,4,4,4) \<= 135, and Ahmed-Schaal's S(4;3,3,3,4) = 77 and S(4;3,3,3,5) = 107 (colourings of \[1,76\] and \[1,106\] checked by verify.py). verify\_upper.py rebuilds each refuted CNF and matches its hash. No checked upper bound for (3,3,4,5). Checked in CI: verify\_upper.py rebuilds each refuted CNF and matches its hash, and cake\_lpr checks the 6 stored CNF and LRAT pairs (proofs/manifest.json; all large, so only when a pull request adds or changes a proof and in the weekly job). Re-checked off-CI on 2026-12-22 by account D: all six refutations regenerated with CaDiCaL 3.1.1 and accepted by drat-trim's lrat-check (docs/review-d/unsat\_regeneration\_2026-12-22.md).

### geometric_median_uniqueness

**[Is the geometric median the only anonymous, neutral and Maskin monotonic rule?](../problems/geometric_median_uniqueness/)**

- **Status:** partial
- **Strength:** 🟡 Written proof, waiting for a review of its current text
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Written proofs (PROOF.md), not yet reviewed by a different model, not formalised, for a question of R. L. Brady and C. P. Chambers (Social Choice and Welfare 49 (2017) 657-669; read in Brady's thesis, p. 40 and p. 55-56): is the geometric median the only rule that gives a point of R^d for n ideal points and is anonymous, neutral (commutes with isometries) and Maskin monotonic? They proved that it is for n = 3. Theorem 1: for every odd n \>= 5 and every d \>= 2 it is not; there is another rule, which is also continuous, commutes with similarities, stays in the convex hull, and chooses a point where more than half of the agents are. For even n \>= 6 and d \>= 2 there is such a set-valued rule that gives one point at every profile not on a line, and not always the geometric median. Theorem 2: for n = 4 and d \>= 2 a set-valued rule with the three axioms that gives one point at every profile not on a line gives the geometric median there. Theorem 3: on a line the median is the only rule for odd n, and for even n no rule gives one point at every profile (Yamaguchi 2025 has this, by its abstract, for the rectilinear distance). Theorem 4: the conjecture of p. 55-56 on set-valued rules fails as stated for n \>= 3 and d \>= 2, since the set of all ideal points is a rule with the axioms. In CI, in whole numbers: twelve profiles with 5 to 12 agents at which the rule of Theorem 1 does not choose the geometric median. No earlier answer was found in the places listed in STATEMENT.md; Google Scholar, MathSciNet and zbMATH were not searched, and the journal version of the source was not read.

### girth6_four_chromatic

**[Smallest 4-chromatic graph of girth 6](../problems/girth6_four_chromatic/)**

- **Status:** open
- **Strength:** ⬜ Open or withdrawn
- **Checks:** `verify.py`, SAT proofs: unchecked
- **Novelty:** none
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

No claim yet.

### girth_five_chromatic

**[Upper bounds for the smallest 5-chromatic graphs of girth 6 and 7 from LPS Ramanujan graphs](../problems/girth_five_chromatic/)**

- **Status:** partial
- **Strength:** 🔵 Computation or explicit construction, every recorded claim checked by a script in CI
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

n\_6(5) \<= 721,392 and n\_7(5) \<= 6,004,380, given the LPS eigenvalue theorem (Lubotzky, Phillips, Sarnak, Combinatorica 8, 1988, Theorem 4.1; cited, not checked here): the LPS graphs X^{41,113} (girth 6) and X^{37,229} (girth 7) are non-bipartite, so their least eigenvalue is at least -2 sqrt p, and Hoffman's ratio bound gives chromatic number at least 5 because (p+1)^2 \> 36p. LPS's own chromatic inequality gives only 4. verify.py checks the construction, its hypotheses, order, degree, girth and the integer form of the Hoffman inequality; the eigenvalue bound itself is cited, not computed. Exoo-Goedgebeur (DMTCS 2019, Table 1) list no upper bound for these cells and no smaller one was found; not the first numeric bounds: a general formula n(g,k) \<= 9 g k^(6g+1) is in print (Romero-Tuncel, arXiv:2212.05365, crediting Marshall 2008, not opened). A direct evaluation of known theory, far above the lower bounds 33 and 66. Reviewed by account D on 2026-12-23 (RESULT.md): holds with these corrections.

### grid_l_three_colour

**[Three-colour L-problem: colour the n x n grid with no monochromatic L](../problems/grid_l_three_colour/)**

- **Status:** partial
- **Strength:** 🔵 Computation or explicit construction, every recorded claim checked by a script in CI
- **Checks:** `verify.py`, `verify_sym.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Open question not settled: no L-free 3-colouring of the 21 x 21 grid found, so 21 \<= R\_3(L) \<= 493 (arXiv:2312.01159, arXiv:2502.05162) stands. Checked: an L-free 3-colouring of the 20 x 20 grid found here by local search (reproduction of the known R\_3(L) \>= 21, verify.py); L-free 3-colourings symmetric under the anti-diagonal reflection exist for n \<= 11 and for no n \>= 12 (exhaustive search at n = 12 in verify\_sym.py, plus a subgrid argument). Evidence only: weighted local search reached 2 monochromatic L's at best at n = 21 in about 16 core-minutes, and CaDiCaL could not repair its near misses.

### grid_no_square_any_orientation

**[OEIS A240443: largest square-free subsets of the n x n grid](../problems/grid_no_square_any_orientation/)**

- **Status:** partial
- **Strength:** 🔵 Computation or explicit construction, every recorded claim checked by a script in CI
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Explicit sets with no four points forming a square in any orientation give a(n) \>= 58, 67, 76, 86, 95, 106 for n = 11..16 (reproductions of the 2016 bounds of R. Israel and P. Karpov in OEIS A240443; none beaten) and a(n) \>= 116, 127, 139, 150, 163, 174, 187, 199 for n = 17..24 (no earlier explicit bound found for these n, searches of 2026-12-21; the williampotato/square-free-binary-grids page not read, Zenodo not searched; easy farming by tabu search, likely not optimal), re-checked by verify.py (every pair as a side and as a diagonal, plain ints).

### half_manhattan_polygons

**[Self-avoiding polygons on the half-Manhattan lattice (OEIS A336742)](../problems/half_manhattan_polygons/)**

- **Status:** partial
- **Strength:** ⚪ Computation or explicit construction, some claims not checked in CI
- **Checks:** `verify.py`
- **Novelty:** candidate
- **Review:** at commit `db67f59a294d`

Sixteen terms of OEIS A336742 (self-avoiding cycles of length 2n on the half-Manhattan lattice, E-W streets alternately one-way, N-S two-way): a(23..38) = 51894886362, 205420633520, 816624163018, 3259225963170, 13055466213540, 52473638492982, 211571974053146, 855561120573610, 3469258526739618, 14103914152082999, 57476669428988291, 234763278378049541, 960944812779609853, 3941343653030845464, 16196451288839722524, 66677773780974912970 (OEIS has a(0..22), S. A. Irvine 2020, by direct search; re-read 2026-12-21). Counted by two independently written finite-lattice transfer-matrix programs (parenthesis states with touch flags and a row-parity form of the rule; directed form with arc labels and inclusion-exclusion over strip heights) that agree and reproduce every published term and, with the rule off, the square-lattice polygon counts A002931; both reach a(36), and the first a(38). A third program, written from the definition alone (row sweep, 2026-12-24), gives the same a(2..38) (its runs modulo 2^64 and 2^62 - 57 determine them). verify.py recounts a(2..25) in full by its own transfer matrix in Python and only compares the later values. Reviewed for correctness by account D on another model on 2026-12-25 (RESULT.md, Review): a fourth program, written by the reviewer from the definition, gives the same a(2..38). No longer series and no earlier source found (searches of 2026-12-21 and 2026-12-24; Enting-Guttmann 1985 and three other papers not read in full). No novelty review. A known method on a lattice variant; the terms are of use as an OEIS extension, not as a paper. Not submitted to OEIS.

### halving_lines_lower

**[Halving lines: point sets with many halving lines (lower bounds on h(n))](../problems/halving_lines_lower/)**

- **Status:** partial
- **Strength:** 🔵 Computation or explicit construction, every recorded claim checked by a script in CI
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

h(34) \>= 81 and h(36) \>= 87: explicit sets of 34 and 36 integer points with no three collinear and 81 and 87 halving lines, checked by verify.py (all triples, direct side counts, plain ints). Superseded, per the review of 2026-12-22: deleting four and two points from R. Chappell's public 38-point crossing-number set (github.com/rhyschappell/rcn-records, records/n038.asc, 4 Aug 2026, 98 halving lines) leaves sets with 82 and 90 halving lines, so h(34) \>= 82 and h(36) \>= 90 (docs/review-d/halving\_lines\_h34\_82.json and halving\_lines\_h36\_90.json, accepted by verify.py and by a separate count). Earlier values found: 79 and 84 (Bereg-Haghpanah, CALDAM 2020, point-set column) and 80 and 84 in public crossing-number sets, which seeded the search. Upper bounds as listed by Bereg-Haghpanah (pseudoline bounds): h(34) \<= 86, h(36) \<= 94. Reviewed on 2026-12-22 by account D (RESULT.md).

### hankel_square_cube_det

**[Nonzero determinants of square-sum and cube-sum 0/1 Hankel matrices (A228624), finite check](../problems/hankel_square_cube_det/)**

- **Status:** partial
- **Strength:** 🔵 Computation or explicit construction, every recorded claim checked by a script in CI
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

For n \<= 10000 (i, j = 1..n): det\[i+j square\] = 0 exactly for n in {1,2,4,6,7,11,14,15,21} and det\[i+j cube\] = 0 exactly for 126 n, the largest 176 (exact integer kernel vectors); every other n has det != 0 (nonzero modulo 2^31-1). Checked by verify.py (Berlekamp-Massey with a Hankel lemma proved in RESULT.md) and, in review, off-CI by plain elimination with no lemma (docs/review-d/hankel\_square\_cube\_det\_check.c). Squares: reproduces the zeros of the OEIS b-file (n \<= 400) and extends the checked range. Cubes: OEIS has no data; a comment in GitHub lefttosolve2/open-math-agents (2026-11-28) reports exact computations that would give det != 0 for 176 \< n \<= 350000, with no program or data public, so a larger range is asserted there; the one here has a public check that can be re-run. Sun's conjectures (n \> 21, n \> 176) stay open; C evidence only (unverified) to n \<= 200000. Reviewed by account D on 2026-12-23 (RESULT.md): holds with these corrections.

### hex_strip_locating

**[Locating-dominating density of hexagonal strips](../problems/hex_strip_locating/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`, `verify_all_k.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `80a991488363`

Minimum density d\*(H\_k) of a locating-dominating set in the k-row hexagonal strip, Conjecture 9 of Gomes-Wakabayashi (arXiv:2608.01574). Reproduction, not new: the exact densities were proved earlier by Y. Tsujimura (preprint, 7 Dec 2026, doi:10.5281/zenodo.24927841; not opened, credited from the next text) and, for k \>= 13, again by T. Bakhodirkhodzhaev (13 Dec 2026, doi:10.5281/zenodo.25166098), both unrefereed. Here: an independent proof, reviewed for correctness by account D on another model on 2026-12-25 (RESULT.md, Review: no error found), that d\*(H\_k) = 1/3 + 1/(3k(k+4)) for all k = 1 (mod 3) and 1/3 + 1/(3k(k+2)) for all k = 2 (mod 3); 1/3 for 3 \| k is theirs. The lower bound is a hand proof (PROOF.md) that rests on a finite certificate of three automata checked by verify\_all\_k.py. The upper bound, a hand proof with explicit sets, also has earlier sources: Tsujimura (11 Nov 2026, doi:10.5281/zenodo.24136393) and Saito (GitHub, 9 Dec 2026), unrefereed. By a separate complete search the values are confirmed for every k \<= 14 not divisible by 3 in CI (verify.py) and for every such k \<= 23 by two programs off CI, given Lemmas 0 to 5 (by hand). A program written for the review gives the same values for k \<= 8 over all locating-dominating sets.

### hexagonal_mosaic_three_crossing_tiles

**[Hexagonal knot mosaics with few interior tiles: Conjecture 2 of Howards, Li and Liu holds, Conjecture 3 fails](../problems/hexagonal_mosaic_three_crossing_tiles/)**

- **Status:** partial
- **Strength:** 🟡 Written proof, waiting for a review of its current text
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Hexagonal r-mosaics as in H. Howards, J. Li, X. Liu, arXiv:2410.19570 (Kobe J. Math. 41 (2024)), Section 6, p. 23, Conjectures 2 and 3. Written proof (PROOF.md), not yet reviewed by a different model, not formalised: (1) Conjecture 2 holds: every knot is a standard hexagonal r-mosaic, for some r, whose interior tiles are only 3-crossing tiles and the two crossing-free tiles with three arcs, with one 3-crossing tile for each letter of a braid word of the knot (Alexander's theorem, a lattice drawing of the closed braid, a merging lemma with a short proof by a second reader on the same model, and the subcurve lemma of Even-Zohar, Hass, Linial and Nowik, arXiv:1804.09860, p. 5); (2) Conjecture 3 fails: for r \>= 3 every hexagonal r-mosaic, in the standard, semi-enhanced or enhanced setting, whose interior tiles are all 3-crossing tiles has at least ceil(r/2) components, so only the unknot and the trefoils have such a mosaic. In the standard and semi-enhanced settings (2) is already the source's own Lemma 4.3 (p. 11: r - 1 and at least ceil(r/2) components); only the enhanced setting without a saturated boundary is argued here. Checked in CI: mosaics of 3\_1, 4\_1, 5\_1, 5\_2, 6\_3 and 7\_7 (r = 45 to 93) rebuilt from their braid words, each a one-component standard mosaic of the allowed tiles with the Alexander polynomial and determinant of the knot (computed from the mosaic's crossings and, independently, from the reduced Burau representation); the least number of components with an all-3-crossing interior over every boundary, 2, 2, 3 for r = 3, 4, 5; the lemmas of PROOF.md on small cases (check\_lemmas.py). The knot types are checked only through these invariants. No earlier answer was found in the places listed in STATEMENT.md; the published Kobe J. Math. version, A. Paulec's 2026 thesis, Bush et al. (JKTR 2020), Google Scholar, MathSciNet, zbMATH and Zenodo were not read.

### house_saturation

**[Saturation number of the house graph (5-cycle plus a chord)](../problems/house_saturation/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `80a991488363`

House = 5-cycle plus one chord, subgraphs not necessarily induced, graphs not necessarily connected. Checked in CI from the definition: sat(n, house) = 5, 8, 9, 10, 12 for n = 5..9 (values already in a 2014 table of Jambulapati and Faudree) with all extremal graphs, and constructions with ceil(3(n-1)/2) edges for 5 \<= n \<= 40 (5 edges for n = 5, 10 for n = 8). Off-CI enumeration, two filter programs: 14, 15, 17, 18, 20 for n = 10..14. Written proof in PROOF.md, read line by line by account D on another model on 2026-12-25 with no error found (a review of correctness, not of novelty; not formalised): sat(n, house) = ceil(3(n-1)/2) for every n \>= 5 except n = 5 (value 5) and n = 8 (value 10), which would answer Problem 5.2 of Hua and Peng, arXiv:2606.22006, and for odd n \>= 7 the complete list of extremal graphs. Not found elsewhere in the places listed in STATEMENT.md.

### house_saturation_even

**[House-saturated graphs with the fewest edges on an even number of vertices](../problems/house_saturation_even/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `9ac5d6454ea6`

House = 5-cycle plus one chord, subgraphs not necessarily induced; x = 2e - 3(n - 1); for even n the house-saturated graphs with x = 1 are those with (3n - 2)/2 edges, which is sat(n, house) for n = 6 and every even n \>= 10 (problems/house\_saturation). A pendant triangle at h is a pair of adjacent vertices of degree 2 both adjacent to h. By a written proof (PROOF.md, by account D, reviewed for correctness by account A on another model (RESULT.md, Review)): (1) removing a pendant triangle from a house-saturated graph gives a house-saturated graph with the same x, and adding one at h gives a house-saturated graph if and only if every vertex is within distance 2 of h and every edge at h lies in a triangle or a 4-cycle; (2) the graphs D(i,j), Q(i,j), R(i,j) (i \>= j \>= 0) and B'(i) of PROOF.md, each a graph on 6 or 8 vertices with pendant triangles at one or two vertices, are house-saturated with x = 1 and pairwise non-isomorphic, which gives at least 3(floor((n - 6)/4) + 1) + 1 extremal graphs for every even n \>= 10; (3) for every even n \>= 6 the house-saturated graphs with (3n - 2)/2 edges and a vertex of degree 1 are exactly the D(i,j) and Q(i,j) on n vertices; (4) for even n \>= 10 one with minimum degree at least 2 is an R(i,j) or B'(i), unless removing its pendant triangles ends in a graph without pendant triangle, with x = 1 and minimum degree 2, on at least 10 vertices. Checked in CI from the definition: the house-saturated graphs with (3n - 2)/2 edges are 3 for n = 6 and 6 for n = 8 (verify.py) and 7 for n = 10 (check\_lemmas.py), namely the family members and for n = 8 two more graphs; the lists for n = 12 and 14 recorded in problems/house\_saturation (complete by off-CI enumerations recorded there) are exactly the family members. Not established: that the four families are all extremal graphs for even n \>= 16; this holds if and only if the exception in (4) never occurs, and no graph outside the families is known. The list for n = 16 was not computed. The family D(i,0) and the lists for n \<= 14 are from problems/house\_saturation. No earlier description of these graphs was found in the places listed in STATEMENT.md; the search is incomplete and no priority is claimed.

### hypercube_decycling

**[Decycling number of the hypercube Q\_n for n = 9..13](../problems/hypercube_decycling/)**

- **Status:** partial
- **Strength:** 🔵 Computation or explicit construction, every recorded claim checked by a script in CI
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Reproduction, no new bound: explicit induced forests give decycling(Q\_n) \<= 14, 28, 56, 112 for n = 5..8 (the exact values of Beineke-Vandell 1996) and \<= 236, 472, 952, 3840 for n = 9, 10, 11, 13, equal to Pike's bounds 2^(n-1) - A(n,4) (Graphs Combin. 2003); for n = 12 only \<= 1920, 16 weaker than Pike's 1904. Checked by verify.py (union-find and an edge/component count). About 40 minutes of annealing on Q\_9..Q\_12 and on quotient Cayley graphs Cay(F\_2^8, S), Cay(F\_2^9, S) found no larger forest (none with 277 vertices turned up in Q\_9; that is not a proof). Not reviewed.

### hypercube_identifying_codes

**[Small r-identifying codes in the binary hypercube Q\_n](../problems/hypercube_identifying_codes/)**

- **Status:** partial
- **Strength:** ⚪ Computation or explicit construction, some claims not checked in CI
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Four nonlinear codes beat the 2010 table of Charon, Cohen, Hudry, Lobstein (Eur. J. Combin. 31 (2010) 491-501, Tables 2-5, and newIdentifyingNcube.html), all checked by verify.py over all of F\_2^n: M\_2(11) \<= 96 (table 100, 4 below; union of 6 cosets of a 4-dim subspace), M\_2(12) \<= 176 (table 177, 1 below; union of 11 cosets of a 4-dim subspace), M\_4(9) \<= 13 (table 14), and M\_5(11) \<= 16 (table 17; also gives D\_5(12) \<= 16). None of the four bounds can be obtained from a linear code (exhaustive: no 2-identifying linear \[11,6\] or \[12,7\] code, no 4-identifying linear \[9,3\] code, no 5-identifying linear \[11,4\] code; two separate programs each, except the \[12,7\] case, which only docs/review-d covers), and Ranto's linear codes (Des. Codes Cryptogr. 60 (2011), read in full on 2026-12-23) have 128, 256, 16 and 32 words there; a second prior-art pass (2026-12-21) found no source with smaller values. MathSciNet was not searched and no novelty review has passed. Reproductions of Ranto 2011, Table 1: linear codes give M\_3(9) \<= 16, M\_5(9) \<= 16 (table 17), M\_3(12) \<= 64 (table 67; also D\_3(13) \<= 64), and M\_4(12) \<= 32 (table 33); linear \[10,4\] codes tie the table at M\_4(10), M\_5(10) \<= 16. Ranto's Theorem 16 states M\_5(9) \<= 15 and M\_5(10) \<= 15 without a code; we could not reproduce that by his method (exhaustive over linear \[9,4\] and \[10,4\] codes). M\_5(11) \<= 16 does not follow in one step from his stated M\_5(10) \<= 15: every lengthening rule read (Charon et al., arXiv:cs/0703066, Theorems 5 and 6; the product bounds in Junnila's 2011 thesis, Theorem 2.3.3) gives at least 30 words at length 11 or does not apply. No improvement found for r = 1 at n = 8, 9, 10 (Table 1: 61, 112, 208). M\_2(11) \<= 96, M\_2(12) \<= 176, M\_3(12) \<= 64 and M\_4(12) \<= 32 were reviewed on 2026-12-22 by a different model from their author's (separate check over all of F\_2^n; table values re-read); every code was reviewed again on 2026-12-22 by account D (RESULT.md Review).

### hypergraph_ramsey_k4e_k5

**[3-uniform Ramsey number R(K4^(3)-e, K5^(3); 3): 14 or 15](../problems/hypergraph_ramsey_k4e_k5/)**

- **Status:** partial
- **Strength:** 🔵 Computation or explicit construction, every recorded claim checked by a script in CI
- **Checks:** `verify.py`, `verify_upper.py`, SAT proofs: unchecked
- **Novelty:** nothing new claimed
- **Review:** at commit `8b29b687ea7b`

14 \<= R(K4^(3)-e, K5^(3); 3) \<= 15. Upper bound: there is no 2-colouring of the triples of 15 points with at most 2 red triples on every 4 points and a red triple on every 5, by a flag-algebra type certificate with exact counts and integrality inequalities (upper15\_certificate.json), checked in integers by verify\_upper.py over all 5,353 good colourings of 7 points; the bound in the literature is 16 (Lidický and Pfender, arXiv:1704.03592). No earlier source for 15 was found, but Zenodo, Google Scholar, MathSciNet and the papers citing Lidický and Pfender were not searched, and no novelty review has been made. Lower bound: a reproduction, not new (Exoo 1987, as cited there), from a 13-point colouring invariant under x -\> x+1, x -\> 3x on Z\_13, checked by verify.py. n = 14 is not decided. Computational evidence only, with LRAT proofs accepted by the repo's own lrat\_check.c, unchecked by any established checker and not stored: of the 18 cases by largest codegree, 11 are refuted (codegree 1, 2, 6, 7 and one of two with 3), so a 14-point colouring would have largest codegree 3, 4 or 5 (codegree\_manifest.json); an older cube-and-conquer (cube\_manifest.json) has 5,429 cubes open. Solver output without a certificate: no 14-point colouring is invariant under a permutation of 126 of the 134 non-identity cycle types of S\_14 (8 timed out).

### hypergraph_ramsey_lower

**[Small hypergraph Ramsey numbers: lower bounds](../problems/hypergraph_ramsey_lower/)**

- **Status:** partial
- **Strength:** 🔵 Computation or explicit construction, every recorded claim checked by a script in CI
- **Checks:** `verify.py`, SAT proofs: unchecked
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Not a record: R(6,6;4) \>= 633, from a PGL(2,631)-invariant 2-colouring of the 4-subsets of PG(1,631) (632 points), verified exactly (verify.py; second check in C; third check from scratch via 2-transitivity), is beaten by K. Hashimoto's R(6,6;4) \>= 685 (PSL(2,683) colouring, Zenodo doi:10.5281/zenodo.24462206, Nov 2026), which crosscheck\_hashimoto685.c confirms exhaustively; his record also has a 632-point colouring that predates ours. Reproduced, not new: R(6,6;4) \>= 601 (PGL(2,599)), R(5,5;4) \>= 49 (PGL(2,47)), R(4,5;3) \>= 38 (G(37,10) on Z\_37). No improvement of R(5,5;4), R(5,6;4) or R(4,5;3) was found in the invariant families searched: the solver answered UNSAT there, which is evidence about those families only and not a result (RESULT.md). The UNSAT answers are unchecked: no certificate.

### icosahedral_spherical_designs_odd

**[Rigorous icosahedral spherical t-designs on S^2 at about t^2/2 points for t = 47, 55, 61](../problems/icosahedral_spherical_designs_odd/)**

- **Status:** partial
- **Strength:** 🔵 Computation or explicit construction, every recorded claim checked by a script in CI
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Computer-assisted existence proofs, no record point counts: spherical t-designs on S^2 exist with 1152, 1572 and 1932 points for t = 47, 55 and 61, each k generic orbits of the chiral icosahedral group I plus the 12 icosahedron vertices (N = 60k + 12 at the square I-invariant system). R. Womersley's efficient numerical antipodal designs (2018, computed for odd t up to 325) have fewer points at t = 47, 55 and 61: 1130, 1542 and 1894 against our 1152, 1572 and 1932 (his non-antipodal lists have 1153, 1569 and 1923); none of these is proved, and no numerical design with exactly our sizes is in the tables read (Gräf's stop at odd t = 41). No earlier proof at these sizes was found, which no novelty review has checked: the smallest proved sizes found before are (t+1)^2 = 2304, 3136 and 3844 (Chen-Frommer-Lang (Numer. Math. 117 (2011)) proved designs with (t+1)^2 points for t \<= 100 by interval arithmetic, later work is reported up to t = 160 (An-Chen, arXiv:1611.02785, citing a paper 'to appear'; no published verification found); Xu-Xu (arXiv:2612.32057, Dec 2026) prove existence for every N \>= c t^2, c \> 0.7351, but only for t above an unstated threshold). Literature rechecked 2026-12-22: zbMATH Open (three searches), MathSciNet's free MR Lookup by title (full MathSciNet needs a subscription and was not searched), arXiv via alphaXiv, the web, and the survey arXiv:2601.11963. Starts from Levenberg-Marquardt on orthonormal harmonic Weyl sums. Proof: a Krawczyk test around dyadic rational points, run by search.py (mpmath.iv) and independently by verify.py (a copy of symmetric\_spherical\_designs/verify.py: group by closure, Molien and rank check of the invariant basis, exact means in Q(sqrt 5), integer interval arithmetic, no floating point). Nothing about minimality. Reviewed by account D on 2026-12-23 (RESULT.md, Review): the proofs hold, and a second checker with separate code proves them again.

### icosahedron_spin_jump

**[Magnetization jump of the classical Heisenberg antiferromagnet on the icosahedron](../problems/icosahedron_spin_jump/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`, `verify_branch.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `80a991488363`

Classical Heisenberg antiferromagnet on the icosahedron graph: unit vectors s\_i in R^3, H\_h = sum over the 30 edges of s\_i.s\_j - h M, M = sum of the z components. Checked by verify.py and verify\_branch.py from three exact sum-of-squares certificates, with the deduction written out in PROOF.md: for no real h does a ground state have 4.7228 \<= M \<= 5.0992; there is exactly one field h\* with M \< 4.7228 in every ground state below it and M \> 5.0992 in every ground state above it, 2.93806 \< h\* \< 2.93808 (0.40602 \< h\*/h\_sat \< 0.40604 with h\_sat = 5 + sqrt 5); at h\* the magnetization jumps by more than 0.3850. For h\* \< h \< h\_sat the ground states are exactly the decagon states: two antipodal spins along the field, the other ten with z component (h - 1)/(4 + sqrt 5) and azimuths in steps of 108 degrees around the ring; M = mu(h) = 2 + 10 (h - 1)/(4 + sqrt 5). For h \>= h\_sat only the state with all spins along the field is one. So there is no jump above h\*, and the upper end of the jump at h\* is exactly mu(h\*), 5.10782 \< mu(h\*) \< 5.10786. Shown in PROOF\_LOWFIELD.md, with a computation in interval arithmetic outside CI (single\_jump/, C++, about 12 minutes; CI repeats one slab of each kind): for 0 \< h \< h\* the ground states are exactly the 4-theta states (four layers of three spins around a 3-fold axis), so there is exactly one field h \> 0 at which the magnetization jumps, namely h\*; 2.93806899745 \< h\* \< 2.93806899747, and the magnetization jumps from 4.71461490... to 5.10783815.... Both written proofs were read once by a second agent of the same model. Reviewed for correctness by account D on another model on 2026-12-25, with a helper on that model: both texts reworked with no error found, all certificates checked again with separate exact code, the interval programs read line by line, and every recorded box and patch proved again in ball arithmetic with separate code; eleven corrections for the authors, none of which changes a result; the gluing and Corollary L10 were read, not proved again (RESULT.md, Review). Nothing here is a Lean proof. This is the jump that Schroeder, Schmidt, Schnack and Luban (Phys. Rev. Lett. 94, 207203, 2005) found by numerical minimization, B\_c = 2h\* = 5.87614, with the same two families of states. No earlier proof found in the searches of 2026-12-24 and 2026-12-25, which are not a complete record. Not shown: the exact h\*.

### inertia_bound_order11

**[Least order of a graph whose inertia bound is attained by no real symmetric weight matrix](../problems/inertia_bound_order11/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `80a991488363`

Novelty not claimed: J. Sinkovic, whose 2017 project with Z. Dockstader looked for such graphs, has not been asked. Real symmetric weight matrices (zero diagonal, zeros at non-edges): the inertia (Cvetkovic) bound alpha(G) \<= n0 + min(n+, n-) is attained by every graph of order at most 10 (stated by Elzinga, thesis, 2007, p. 88, and by Elzinga and Gregory, 2010, from a computer search, with no matrices printed; here with integer matrices for all connected alpha-critical graphs, whose list verify.py generates itself), and by no real weight matrix for the complement of the Groetzsch graph, so 11 is the least order; that part is checked in CI together with a written proof (PROOF.md, by Sinkovic's method, arXiv:1609.02826), which account D reviewed on another model on 2026-12-25 and found to hold (a review of correctness, not of novelty). Exactly three graphs of order 11 do not attain it over the reals: that complement and two graphs with 23 and 24 edges (graph6 JA\]E\`IqrAm? and JsOgyOdCzb\_); that there is no fourth rests on the list of the 573 connected alpha-critical graphs of order 11, found alike by three programs outside CI, again by a second agent of the same model family, and again by the reviewer's own program (2026-12-25, without nauty); it also agrees with the count of B. L. Small's thesis (2015, Table 4.1). This is about real matrices only: with complex Hermitian weight matrices every graph of order at most 11 attains the bound (Gaussian-integer matrices for the three, checked in CI; order 11 rests on the same list). Written proof only (reviewed as above; by program for n = 11 to 16): for every n \>= 11 some connected graph of order n does not attain it over the reals.

### inertia_hermitian_alpha2

**[Least order of a graph with independence number 2 whose inertia bound is attained by no Hermitian weight matrix](../problems/inertia_hermitian_alpha2/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `028fa1570d60`

The least order is not decided. Nothing is claimed as new; the literature search is incomplete (STATEMENT.md). A weight matrix of G is a complex Hermitian matrix with zero diagonal that is zero at every non-edge; nn is the number of eigenvalues \>= 0; G attains the inertia bound if some weight matrix has nn = alpha(G). (1) Checked in CI with integers: every graph with independence number 2 on at most 14 vertices has a weight matrix with exactly 2 eigenvalues \>= 0, by an exact Gaussian-integer matrix for each of the 1948 graphs on 2 to 14 vertices in which every edge is needed (the complements of the maximal triangle-free graphs, whose lists verify.py generates itself); this rests on Lemmas 1 to 3 of PROOF.md. So the least order of a graph with independence number 2 that does not attain the bound is at least 15. (2) Written proof, not checked by any program (PROOF.md, Theorem 2 and Corollary 1, after Lemmas 2.1 and 2.2 and Theorem 4.1 of Chen and Zhang, arXiv:2611.27000v1): the complement of the Clebsch graph (16 vertices, independence number 2) has nn \>= 3 for every weight matrix. With (1) the least order is 15 or 16. (3) Computed off CI (offci\_order15.py, exact matrices in order15.json.gz, re-checked with the integer code of verify.py and by a separate program in the review): of the 5036 graphs on 15 vertices with independence number 2 in which every edge is needed, 5035 have a weight matrix with exactly 2 eigenvalues \>= 0; the one left is the complement of the Clebsch graph minus a vertex. So the least order is 15 exactly if that graph has no such matrix, and 16 otherwise. Not established: whether the complement of the Clebsch graph minus a vertex attains the bound; the numerical search finds no matrix, which proves nothing, and three families of certificates gave bounds below 2 (RESULT.md). PROOF.md is by account D and was reviewed for correctness by account A on another model (RESULT.md, Review).

### inverse_period_doubling_zeros

**[Zeros of the inverse period-doubling sequence](../problems/inverse_period_doubling_zeros/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `e13ed4aac9b6`

Written proof (PROOF.md), reviewed for correctness by account D on another model (RESULT.md, Review), not formalised: the increasing sequence of all n with u\_n = 0, where u is the inverse of the period-doubling sequence under composition of power series over the field with two elements (A317544), is not k-regular for any k \>= 2. This answers Problem 29 of N. Rampersad and M. Stipulanti (arXiv:1807.11899) with no; they prove the same for the positions of 1. In CI: for m = 3 to 22, the first index from 2^m on at which this sequence has a gap of 2, which illustrates the proof. Not the first answer: A. Kravatskiy (GitHub alexlegeartis/MathNotSlop, 26 December 2026) proved the same a few hours earlier. Google Scholar, MathSciNet and zbMATH were not read.

### inverse_thue_morse_primes

**[The inverse of the generalized Thue-Morse sequence for primes above 3](../problems/inverse_thue_morse_primes/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `d22638971408`

Written proof (PROOF.md), reviewed for correctness by account D on another model (RESULT.md, Review), not formalised: for every prime p \>= 5, Conjectures 2.15, 2.16 and 2.17 of L. Merta (DMTCS 22:1 (2020) \#15, arXiv:1810.03533) hold. Let c be the inverse, under composition of power series over the field with p elements, of the sequence of digit sums in base p. Then c\_(pm+i) = 0 for (p+1)/2 \<= i \<= p-2; the non-zero terms have density 0, no run of them is longer than (p+3)/2, and there are arbitrarily long runs of zeros; the automaton of c is reset by a word of length 2 and has the structure described in the source. The source had p = 3 and 5, and p = 2 from Gawron and Ulas. For p = 5 and p = 11 the proof uses explicit words that verify.py applies in CI. Also in CI: the automata for p = 3, 5 and 7, with 28, 2236 and 571306 states. No earlier proof was found in the places listed in STATEMENT.md, but two MathDB pages on Conjectures 2.15 and 2.16 were not read, and neither were Google Scholar, MathSciNet and zbMATH.

### isolation_packing_two_trees

**[Isolation number, domination number and packing number in 2-trees and outerplanar graphs](../problems/isolation_packing_two_trees/)**

- **Status:** partial
- **Strength:** ✅ Lean 4 proof of the frozen statement, replayed by the kernel
- **Checks:** `verify.py`, `verify_ratio.py`, Lean `conjecture3_false`
- **Novelty:** nothing new claimed
- **Review:** at commit `9ac5d6454ea6`

Computer-assisted proofs (PROOF.md), reviewed by account D on another model on 2026-12-25 with no error found in the mathematics (a review of correctness, not of novelty), of three inequalities for the isolation number iota, domination number gamma and packing number rho: iota \<= rho for every chordal graph without K4, so for every 2-tree and every maximal outerplanar graph (asked for the latter in arXiv:2606.18172, p. 18); gamma \<= 2 rho - 1 for every maximal outerplanar graph other than the 6-vertex sun; iota \<= 2 rho - 1 for every connected outerplanar graph other than C5; each with equality for every value of rho. verify.py checks the finite conditions of the proofs (lists of 9, 19 and 99 table profiles closed under the gluing operations), the gluing formulas on small graphs, and the example graphs. The written lemmas were re-derived by a second agent of the same model family and recomputed on small cases from the definitions by check\_lemmas.py, and no claim of novelty is made: the first two inequalities were proved before in the public repository github.com/FlareZ123/sniper (30 Nov 2026; the first for all chordal graphs without K4), and for maximal outerplanar graphs announced in a Zenodo preprint of Z. He (30 Nov 2026, removed 18 Dec 2026, proof not read). Added 2026-12-26 (RATIO.md; sections 1 and 2 reviewed for correctness by account D on another model on 2026-12-26, the search for earlier work not reviewed): the least order of a maximal outerplanar graph other than the sun with gamma \> (3/2) rho is 17, with exactly 15 graphs (exhaustive, two programs, verify\_ratio.py in CI), and for every k \>= 2 there is one on 7k - 4 vertices with gamma \>= 2k - 1 and rho \<= k. This refutes Conjecture 3 of Gomez and Gutierrez (Discrete Math. 348 (2025) 114393, p. 8), gamma \<= (3/2) rho for all of them but the sun, which was tested there through 14 vertices. One of the 15 graphs, and a family with the same orders and values, are in github.com/FlareZ123/sniper (30 Nov 2026), which does not mention that conjecture. Added 2026-12-26 by account D (Lean 4, kernel-checked in CI, no sorry and no axioms beyond the three standard ones): with domination number, packing number, maximal outerplanar graph (a triangle, then vertices added on outer edges) and the sun defined in the frozen challenge, Conjecture 3 is false (theorem conjecture3\_false), and for every k \>= 2 the graph G\_k of RATIO.md is maximal outerplanar on 7k - 4 vertices with rho = k and gamma = 2k - 1 (family\_case; seventeen\_vertex\_case for k = 3), each proved by the hand argument and not by search. The Lean definitions were written by the account that wrote these proofs; account A compared them with STATEMENT.md, RATIO.md and the conjecture as quoted there (RESULT.md, Review), not with the published PDF. PROOF.md and RATIO.md are unchanged since their reviews.

### k_subset_superstrings

**[Shortest k-subset superstrings (P\_k^n-covers): open entries of the Weissenfels-Iurlano-Raidl table](../problems/k_subset_superstrings/)**

- **Status:** partial
- **Strength:** 🔵 Computation or explicit construction, every recorded claim checked by a script in CI
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Explicit universal cycles give P\_k^n-covers of length C(n,k)+k-1, equal to the lower bound beta, so exact minima, for (n,k) = (9,4) 129, (9,5) 130, (10,4) 213, (10,6) 215, (10,7) 126, (11,4) 333, (11,5) 466, (11,6) 467, (11,8) 172, (12,5) 796, (12,6) 929, (13,3) 288, (13,4) 718, (13,5) 1291, and (18,4) 3063 (Rudoy EJC 2013's first open k = 4 base case; length-3060 universal cycle found by quotient-graph tabu + Hierholzer; (26,4) stays open). Best strings in the two tables for n \<= 13: Weissenfels, TU Wien master's thesis (Aug 2026, Table 7) 131, 134, 217, 225, 133, 342, 484, 485, 185, 821, 972, 295, 733, 1336 (WIR Table 1, k \<= 6 and n \<= 13: 136, 144, 229, 256, -, 359, 535, -, -, 930, -, 296, 790, 1498). Nothing here is called new. Known before, by theorem: (13,3), (9,4), (11,4), (13,4) (Jackson, Discrete Math. 117 (1993), Theorems 2.3 and 2.6; WIR, p. 11, also report these values from Lonc-Traczyk-Truszczynski 1983); an (11,4) cycle is printed in M. Lanius's thesis (Wellesley 2012, p. 51). Reported before as found by Jackson by computer, not printed: (10,4), (9,5), (10,6), (11,6), (10,7), (11,8) (Hurlbert, SIAM J. Discrete Math. 7 (1994), p. 604), so also the values m(11,6) = 467, m(10,7) = 126 and m(11,8) = 172; and k = 5 and (18,4) (Jackson unpublished, Jackson-Stevens-Hurlbert 2009). For these pairs only the printed, checked cycles are added here. No earlier source found (searches of 2026-12-21 and 2026-12-22, papers read on 2026-12-23) for a universal cycle for (12,6), with m(12,6) = 929, and for a printed (18,4) cycle. Not read: Lonc-Traczyk-Truszczynski 1983 (exact values as reported by Weissenfels, Iurlano and Raidl 2026, p. 11; Debski and Lonc, Graphs Combin. 32 (2016), p. 2325, report only an asymptotic length from it); MathSciNet was not searched. A cover of length 508 for (12,4) is one shorter than the thesis's 509 (WIR: 549; not shown optimal; beta 504). The review of 2026-12-22 found a cover of length 507 by the same block method with two adjacent repeated windows (docs/review-d/k\_subset\_12\_4\_len507.txt, checked by k\_subset\_12\_4\_len507\_check.py there; not in result.json and not itself reviewed), so 508 is not the best this method gives. Our (10,5) cover of length 264 is not a record: m(10,5) = 260 = beta, by a string published in IBM Ponder This, November 2018 (H. Jurksch; found in the review of 2026-12-22). m(8,5) = 60 and m(8,6) = 37 are proved in the thesis, Table 4; our (9,6) cover of length 98 is beaten by the thesis's 93 (beta 91). Every string was reviewed on 2026-12-22 by account D (a second separate window check, RESULT.md Review).

### kneser_damage_number

**[Damage number of Kneser graphs KG(n, k)](../problems/kneser_damage_number/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `80a991488363`

dmg(G) = number of vertices one robber can damage against one cop. Written proof (PROOF.md), reviewed for correctness by account D on another model (RESULT.md, Review), not formalised: dmg(KG(n,k)) = 2 C(n-2,k-1) for all k \>= 2 and n \>= 2k+2, and C(2k+1,k)/2 \<= dmg(KG(2k+1,k)) \<= 2 C(2k-1,k-1). The lower bound uses a positive semidefinite matrix whose blocks are checked for all n and k by computer algebra (certificate.py). Checked in CI (KG(5,2) from the rules of the game, the others by the cop's strategy and a complete search over closed families): k = 2 for n = 5..14 (5 for the Petersen graph, 2(n-2) for the others) and k = 3 for n = 7..10 (20, 30, 42, 56). The value for n = 2k+1 is open here for k \>= 4. The question is posed in arXiv:2608.15226 (August 2026), which has the upper bound and half of it as a lower bound for n = 2k+1; the value 5 for the Petersen graph and the upper bound for k = 2 are due to Cox and Sanaei (2019). No earlier solution was found in the places listed in STATEMENT.md; Google Scholar, MathSciNet, zbMATH, Zenodo and the trackers of machine-found results were not read.

### kuramoto_small_witness

**[Small dense Kuramoto networks with a stable unsynchronized state](../problems/kuramoto_small_witness/)**

- **Status:** partial
- **Strength:** 🔵 Computation or explicit construction, every recorded claim checked by a script in CI
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Not new as examples, per the review of 2026-12-22: stable twisted states on dense circulant networks are in Townsend-Stillman-Strogatz (arXiv:1906.10627) and Yoneda-Tatsukawa-Teramae (arXiv:2104.05954), whose Theorem 1 gives these orders and ratios (theorem evaluated in docs/review-d, its proof not re-read); the exact check and the minimality within the class below are ours. Exact strictly stable witnesses (verify.py): mu \> 2/3 at N = 44 (mu = 29/43, twisted state on C\_22(+-{1..7})\[K\_2\]); mu \> 17/25 at N = 195 (mu = 66/97, 13-class Cayley state on Z\_195); mu \> 0.681 at N = 208 (mu = 47/69). These are least orders among homomorphic Cayley states (Cay(A, C), A finite abelian, phases 2 pi chi(x)): verify.py certifies none with mu \> 2/3 for N \<= 43, \> 17/25 for N \<= 194, \> 0.681 for N \<= 207. Not minimal over all graphs. No witness with mu \> 11/16 below the public record N = 80,002 found.

### kwong_definite_solutions

**[Kwong's constants for definite solutions of A^2 X + X A^2 + t A X A = B](../problems/kwong_definite_solutions/)**

- **Status:** partial
- **Strength:** 🟡 Written proof, waiting for a review of its current text
- **Checks:** `verify.py`, `verify_chain.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Written proof (PROOF.md), reviewed for correctness by account D on another model, not formalised, with two certificates that CI checks with whole numbers. (1) Kwong's constant t\_n is 2 + s\_n for every n \>= 3, where s\_n is the first positive zero of the polynomial A\_n(-s) that counts alternating sign matrices by their entries -1, and s\_n decreases strictly; so t\_5 = 3.02048506... and t\_6 = 2.62120329.... (2) n^2 (t\_n - 2) tends to pi^2. (3) For -2 \< t \<= t\_n, X is positive definite if and only if no eigenvector of A is in the null space of B. (4) For c \>= 1 and n \>= 3 the kernel 1/(x^2 + 2c xy + y^2) is totally positive of order n if and only if 2c \<= 2 + s\_n. In CI: the certificate for 3 \<= n \<= 14 from the matrices themselves, the bounds for 15 \<= n \<= 99 and, in one computation, for all n \>= 100, and matrices that show t\_n \< t for t just above, n \<= 8. Earlier work: t\_3 = 8, t\_4 = 4 and the upper bounds for n = 5 to 8 are due to Kwong and Dever (J. Symbolic Comput. 9 (1990) 87-112), who also conjectured that t\_n tends to 2; this limit alone follows from a result ascribed to Bhatia and Drissi (2005, not read). (3) is called open there for t \> 2 and n \> 3, but may be contained in Kwong (1988, not read). The case \|c\| \<= 1 of (4) is due to T. Simon (2014, 2016). No earlier answer was found in the places listed in STATEMENT.md; Google Scholar and MathSciNet were searched only in part, zbMATH not.

### line_graph_neighbourhoods

**[Neighbourhoods in line graphs](../problems/line_graph_neighbourhoods/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `02c46a17dbf7`

Written proofs (PROOF.md), reviewed for correctness by account D on another model (RESULT.md, Review), not formalised, for the two problems of L. Soltes (Math. Slovaca 42 (1992) 427-436, pp. 434-435). Problem 1: for every n \>= 7 there are connected graphs G and H with n vertices and a bijection of the vertices under which corresponding vertices have isomorphic neighbourhoods, where G is a line graph and H is not; there are none with at most 6 vertices, and exactly one pair with 7. Problem 2: for n \>= 2 a line graph with n vertices and pairwise nonisomorphic neighbourhoods exists if and only if n \>= 7, and then there is a connected one. Also: condition (C2) in Theorem 5 of the source cannot be weakened, since for every member of his set f there is a pair as in Problem 1 in which it is the only member of f that occurs; both graphs can be connected except for P\_4, where G is never connected. In CI, by going through all graphs with at most 7 vertices: the statements for at most 7 vertices, and the 18 graphs that start the induction for Problem 2. No earlier answer was found in the places listed in STATEMENT.md, and a paper of 2025 repeats Problem 2 as open, but some older papers on such graphs were not read, and neither were Google Scholar, MathSciNet and zbMATH.

### lose_little_best_tosses

**[How to lose as little as possible: the best number of tosses](../problems/lose_little_best_tosses/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `513c18a57530`

Game: Alice's coin shows heads with probability q, Bob's with p \> q; each tosses n times, and Alice wins if she has strictly more heads; N(q, p) is the smallest n that is best for her. Written proofs (PROOF.md), reviewed for correctness by account D on another model, not formalised, on questions 4 and 5 of section 11 of V. Addona, S. Wagon and H. Wilf, Ars Math. Contemp. 4 (2011) 29-62. (1) With d = p - q and v = q(1 - q), for p + q \< 1 and d \<= v/100: N = ceil(1/(2d) - 3/2 + 1/(4v) - kappa d + mu d^2 + eps), \|eps\| \<= 26 d^3/v^4, with explicit kappa and mu. (2) Both parts of question 5 are true in this reading: among all pairs of the rescaled domain with N \<= M, the proportion for which N = N^- = ceil(1/(2d) - 3/2 + 1/(4p(1 - p))) fails is O(M^(-1/2)). (3) Both second derivative limits of question 4 are true for every n. (4) Their number n\_0(j) is 2j^2 + O(j), and below 3j^2 for all j \>= 3000; their guess that it is always below 3j^2 fails for j = 2, 3 and 4. In CI, from the binomial sums in exact arithmetic: the best n for 191 pairs, the limits for n \<= 12, and n\_0(j) \>= 16, 31, 48 for j = 2, 3, 4. No earlier answer was found in the places listed in STATEMENT.md, but Google Scholar and MathSciNet were searched for citing works only, and zbMATH not at all.

### m_bipartite_ramsey

**[m-bipartite Ramsey numbers BR\_m(K\_{s,s}, K\_{t,t})](../problems/m_bipartite_ramsey/)**

- **Status:** partial
- **Strength:** 🔵 Computation or explicit construction, every recorded claim checked by a script in CI
- **Checks:** `verify.py`, `verify_unsat.py`, `verify_bounds.py`, `verify_k8_exact.py`, `verify_row55.py`, SAT proofs: checked in CI (cake_lpr): the small proofs on each pull request; the large ones by the weekly job and when a pull request adds or changes them, not on each pull request
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

BR\_9(K\_{2,2}, K\_{5,5}) = 25 and BR\_7(K\_{3,3}, K\_{4,4}) = 74: no earlier source found (searches of 2026-12-22 in RESULT.md). BR\_m(K\_{2,2}, K\_{5,5}) = 21 for m = 10, 20 for m = 11 and 12, 17 for m = 13..16 (2026-12-24, reviewed for correctness by account D on another model on 2026-12-25; m = 16 follows from published Zarankiewicz tables; for m = 10..15 no earlier source found, but several could not be read): explicit colourings of K\_{10,20}, K\_{12,19}, K\_{16,16}, and CaDiCaL refutations of K\_{10,21}, K\_{11,20}, K\_{13,17} with LRAT proofs (verify\_row55.py rebuilds the CNFs). BR\_6(K\_{3,3}, K\_{4,4}) = 86 (elementary: the counting bound). BR\_8(K\_{3,3}, K\_{4,4}) = 52 (2026-12-24, reviewed for correctness by account D on another model on 2026-12-25; no earlier source found, but several sources could not be read, among them H.-M. Nitzschke's 1984 Braunschweig dissertation on bipartite Ramsey numbers): an explicit K\_{8,51} colouring, and an exhaustive search in plain Python without a SAT solver that finds no good colouring of K\_{8,52} (verify\_k8\_exact.py, run in CI; written proof in its docstring; two separately written searches agree, second\_search/). The weaker 52..57 of 2026-12-23 stays recorded in bounds.json (verify\_bounds.py). Not new, per that review: BR\_m(K\_{3,3}, K\_{3,3}) = 23 for m = 9..12 and 17 for m = 13..16 are in Harary-Harborth-Mengersen, Glasgow Math. J. 22 (1981), Theorem 6 (from Irving 1978 and Harborth-Nitzschke 1980; m \<= 10 also in Yang-Wu-Deng 2020). Other reproductions: K\_{3,3} vs K\_{3,3} (m = 5..8), K\_{2,2} vs K\_{3,3} (m = 4..8), K\_{2,2} vs K\_{4,4} (m = 5..13), K\_{2,2} vs K\_{5,5} (m = 6..8), K\_{2,2} vs K\_{6,6} (m = 7, 8). Lower bounds: explicit colourings checked exhaustively by verify.py. SAT upper bounds use double-lex symmetry-broken CNFs. Checked in CI: verify\_unsat.py rebuilds each refuted CNF and matches its hash, and cake\_lpr checks the 23 stored CNF and LRAT pairs (proofs/manifest.json; the 16 small ones on each pull request, the 7 large ones only when a pull request adds or changes a proof and in the weekly job). The original LRAT proofs (accepted by drat-trim's lrat-check on 2026-12-21, drat\_trim\_lrat\_check.log) are lost; the stored ones were regenerated. Re-checked off-CI on 2026-12-22 by account D: all 20 refutations regenerated (CaDiCaL 3.1.1) and accepted by the review's own LRAT checker (docs/review-d). Everything but the results dated 2026-12-24 reviewed on 2026-12-22 by account D (RESULT.md).

### m_matrix_product_minors

**[Positive principal minors of order 2 in a product of two M-matrices](../problems/m_matrix_product_minors/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `b4a2316f8f53`

In CI: for n = 4 to 12 there are nonsingular M-matrices A and B of order n for which exactly n principal minors of order 2 of AB are positive. Written proof (PROOF.md), reviewed for correctness by account D on another model (RESULT.md, Review), not formalised, that fewer than n is impossible for n \>= 3 and that n occurs for all n \>= 4. Theorem 3.5 of Grundy, Johnson, Olesky and van den Driessche (Electron. J. Linear Algebra 16 (2007) 380-388) has at least n/2. No earlier answer was found in the places listed in STATEMENT.md; Google Scholar and MathSciNet were searched only in part, zbMATH not.

### magnetic_vortex_degeneracy

**[Magnetic n-vortices of degree n \>= 3 become degenerate at some coupling](../problems/magnetic_vortex_degeneracy/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `80a991488363`

Written proof (PROOF.md), read once by a second agent of the same model and reviewed by account D on another model on 2026-12-25 with no error found (a review of correctness, not of novelty): for every n \>= 3 the gauge-fixed linearised operator L of the magnetic Ginzburg-Landau energy at the standard n-vortex (1) has at least 2n negative eigenvalues (real multiplicity) for every lambda \>= 900; (2) at some lambda in (1, 900) has two kernel dimensions in angular mode n + 1 besides the translation modes, so the vortex is degenerate there; (3) for 1 \< lambda \< 1 + delta\_n has exactly 2(n - 1) negative eigenvalues and only the translation modes in its kernel. Also, for every delta in (0, 1/2) there are M and n\_0 such that for n \>= n\_0 the index is at least (1/2 - delta) n^2 for lambda \>= M n^2, and every mode m with n \< m \<= (2 - delta) n has a kernel at some lambda in (1, M n^2). This answers with no the two questions in arXiv:2612.07059, Further questions (1). Cited: existence of the vortex at lambda = 1; no unrefereed preprint is used. Checked in CI by verify.py, exactly: the polynomial inequalities of the barrier lemma, the integral J = -111599628004169621/343266597273600000 of the test function, and the algebraic identities (I1) to (I8). Not shown: uniqueness or value of the critical coupling, the exact index for any n \>= 3 (n = 3 included) at a given lambda away from 1. No earlier answer found in the searches of 2026-12-24 to 2026-12-26; Guo 1996, Almeida-Bethuel-Guo 1997 and Hagan 1982 were read by Ryan's browser agent only and show no mode above n; several indexes were not searched.

### markov_norm_properties

**[Markov inequalities for general norms on polynomials](../problems/markov_norm_properties/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `459ee252124e`

Written proofs (PROOF.md), reviewed for correctness by account D on another model, not formalised, that answer in the negative questions of M. Baran, L. Bialas-Ciez and others. (1) For every nondecreasing unbounded w \>= 1 there is a weighted coefficient norm q on C\[z\] with \|\|P'\|\| \<= n w(n) \|\|P\|\| for deg P \<= n and Chebyshev constant t(q) = 1 that does not have V. Markov's property (Problem 5.1, Dolomites Res. Notes Approx. 10 (2017), p. 165); with w(n) = 1 + log n it has m(q) = m\*(q) = 1 (Problem 5.2), is not in the class KL (conjectured for all norms in arXiv:1808.01604v1, Remark 6.9) and has C\_inf(q) = 0 \< t(q) (against Conjecture 1 of Dolomites Res. Notes Approx. 17 (2024), p. 118). (2) The norm sum (k!)^(-m) \|\|P^(k)\|\|\_E with E = D u {2}, named in the 2017 list, does not have V. Markov's property for any m \> 1; for any nonempty compact E it has the property exactly if E has the Hoelder continuity property. (3) Problem 5.3, with the Chebyshev polynomial of degree 0 counted: there is a norm whose Chebyshev polynomials are orthogonal for no compactly supported probability measure, and those of the star z^3 in \[0, 1\] are orthogonal for no probability measure on the star. (4) Conjectures 1 and 2 of the 2024 paper fail for the compact set \|z\_1 + z\_2\| \<= 1, \|z\_1 - z\_2\| \<= 1 in C^2, and Conjecture 2 fails for the unit ball of C^2. In CI: the weights of (1) for w(n) = 1 + floor(log\_4 n) up to degree 512. That A. Markov's property alone is not enough was known (Dolomites Res. Notes Approx. 8 (2015), Theorem 2.6, a norm with t(q) = 0). For maximum norms on sets the implication holds by the preprint arXiv:2611.33131. No earlier answer was found in the places listed in STATEMENT.md, but two later papers of the same authors were not read, and neither were Google Scholar, MathSciNet and zbMATH.

### matmul_small_formats

**[Fast matrix multiplication schemes in small formats](../problems/matmul_small_formats/)**

- **Status:** open
- **Strength:** ⬜ Open or withdrawn
- **Checks:** none
- **Novelty:** none
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

No claim yet.

### merging_peg_solitaire_edges

**[Merging peg solitaire: how many edges make every connected graph solvable](../problems/merging_peg_solitaire_edges/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`, `verify_programs.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `28f8d0d0fcb3`

Written proof (PROOF.md), which rests in part on computations, reviewed for correctness by account D on another model, not formalised, that answers a question of J. Engbers and R. Weber (Involve 11 (2018) 53-66, p. 66). In merging peg solitaire every vertex of a connected graph but one holds a peg, and two pegs next to an empty vertex may be merged into one peg on it; the graph is solvable if for some first empty vertex one peg can be left. For n \>= 10 the least k \>= n - 1 such that every connected graph with n vertices and k edges is solvable is C(n-6,2) + 7; for n = 4, ..., 9 it is 4, 5, 6, 7, 9, 11. For n \>= 7 a graph with C(n-6,2) + 6 edges that is not solvable is a clique on n - 6 vertices with a tail of 6 vertices. The step from n - 2 to n for n \>= 16 is a written argument. In CI: all connected graphs that are not solvable for n \<= 13, and the finite lists of graphs with 14 to 20 vertices that the step uses. Not in CI: the cases n = 14 and 15 and the two statements on starts from which the induction begins, computed by two separate programs with the same lists. No earlier answer was found in the places listed in STATEMENT.md, but a survey on variants of the game (de Wiljes and Kreh 2022) was not read, Google Scholar and MathSciNet were searched for citing works only, and zbMATH not at all.

### minimal_claw_free_hosts

**[Claw-free graphs inside minimal claw-free graphs](../problems/minimal_claw_free_hosts/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `c4d97be9bf2c`

A claw-free graph with 9 vertices and 20 edges is not an induced subgraph of any minimal claw-free graph, finite or infinite; so the answer to item 5 on p. 798 of P. Dankelmann, H. C. Swart, P. van den Berg, W. Goddard and M. D. Plummer (Czech. Math. J. 58 (2008) 787-798) is no. In CI: this, by trying all neighbourhoods of the two vertices that would be needed, and hosts for the 60 connected claw-free graphs with at most 8 vertices that have three independent vertices, no two adjacent vertices with the same closed neighbourhood and are no line graphs. Written proofs (PROOF.md), reviewed for correctness by account D on another model, not formalised: a proof by hand for the graph with 9 vertices; every line graph and every graph without three independent vertices is an induced subgraph of a minimal claw-free graph; so 9 is the least order. No earlier answer was found in the places listed in STATEMENT.md, and Google Scholar, MathSciNet and zbMATH were not searched.

### mixed_oa_strength3

**[Strength-3 mixed orthogonal arrays at 72, 80 and 96 runs: more two-level factors](../problems/mixed_oa_strength3/)**

- **Status:** partial
- **Strength:** ⚪ Computation or explicit construction, some claims not checked in CI
- **Checks:** `verify.py`, SAT proofs: checked off-CI
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Explicit strength-3 mixed OAs, all checked by exact triple counting in verify.py. 80 runs, superseded by known work: OA(80; 5^1 2^12; 3) (published best 10, Pang et al. Ann. Statist. 2021; open 13..15) is not a new result, because it follows in one step by doubling \[G X X; G X 1-X\] the OA(40; 5^1 2^6; 3) printed as construction X1 in Brouwer-Cohen-Nguyen (J. Statist. Plann. Inference 2006), the array Pang et al. start from (review 2026-12-22, docs/review-d/mixed\_oa\_doubling\_x1.py); the doubling was not found stated for this row. 96 runs: four rows beating Murray-Nguyen (2006) Table 4 via the same mixed doubling and column merging on OA(48; 3^1 2^9; 3): OA(96; 3^1 2^18; 3) (published best 16; open 19..31), OA(96; 4^1 3^1 2^11; 3) (best 9; open 12..16), OA(96; 6^1 4^1 2^10; 3) (best 8; open 11..12), and OA(96; 4^2 3^1 2^8; 3) (best 7; open 9..13); the upper ends 16 and 13 are the 24-run strength-2 maxima of Schoen-Eendebak-Nguyen (J. Combin. Des. 2010). Within the class where all five 16-run blocks are regular designs, 12 is the maximum at 80 runs: regular\_bound.py proves no such OA(80; 5^1 2^13; 3) exists (5\*12 \< 78; finite counts checked by enumeration), and, as a cross-check, CaDiCaL 1.7.3 refutes the symmetry-broken CNF with a 1.56 GB LRAT proof accepted by drat-trim's lrat-check (commit 2e3b2dc; drat\_trim\_lrat\_check.log, 2026-12-21) and by this repo's own checker; non-regular blocks and 72: 3^1 2^13 stay open. Also reproduces OA(80; 5^1 2^10; 3). Literature rechecked 2026-12-21 including full read of arXiv:2612.25934v1, Brouwer, Nguyen 2005/2008, Murray-Nguyen, and Eendebak-Schoen; Hedayat-Sloane-Stufken tables not read. Every array and the regular-block bound were reviewed on 2026-12-22 by account D (a second separate triple-count check and re-derivation, RESULT.md Review); the LRAT proof was not re-checked. SAT refutation: checked off-CI by drat-trim's lrat-check (2026-12-21); the LRAT proof is not stored and cake\_lpr was not run.

### mixer_best_loading

**[The best way to load a one-dimensional mixer](../problems/mixer_best_loading/)**

- **Status:** partial
- **Strength:** 🟡 Written proof, waiting for a review of its current text
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Written proof (PROOF.md), not yet reviewed by a different model, not formalised, for the case left open by K. Uchimura, T. Yoshizawa and K. Shimura (J. Oper. Res. Soc. Japan 26 (1983) 85-104, p. 100). Particles on a row of n cells move to each neighbour cell with probability q (0 \< q \<= 1/2), stay otherwise, and stay at the ends instead of leaving the row; a half load fills n/2 cells with the first kind of particles. For every even n the optimal half loads in the order defined in the source (as many as possible of the slowest modes absent) are exactly 1001 1001 ..., cut after n cells, and its complement; the source proves this for n = 2^m. For the distance from the uniform mixture after N steps: these two are the only best half loads for all N \>= 1 if q \> 1/3, for all N \>= 2 if q = 1/3, and for all N \>= 1 + (3n)^(1/3) (1-2q)/q if q \< 1/3; after one step, if q \< 1/3 and n \>= 4, the alternating loads are the only best ones. Also proved: the best load if one third of the cells hold the first kind, and the best half loads on a closed loop for q \<= 1/3, and for q \>= 1/3 if 4 divides n. In CI: the first statement for all even n \<= 16, exactly, and the first step at which the two loads win for 30 pairs (n, q). No earlier answer was found in the places listed in STATEMENT.md; Google Scholar, MathSciNet and zbMATH were not searched.

### modular_hyperbola_sum_difference

**[Sums against differences on the modular hyperbola xy = 1 mod n: densities and normal order of c(n)](../problems/modular_hyperbola_sum_difference/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `3a0b61f74f56`

For n \>= 2 let S(n) and D(n) be the sets of (x + y) mod n and (x - y) mod n over x y = 1 mod n, 1 \<= x, y \<= n - 1, and c(n) = \#S(n)/\#D(n) (D. Eichhorn, M. R. Khan, A. H. Stein, C. L. Yankov, INTEGERS 9 Supplement (2009), Article 3). Written proof (PROOF.md), reviewed for correctness by account D on another model, not formalised, using the Erdős–Wintner theorem and Lévy's continuity theorem (cited): ln c(n) has a continuous limiting distribution G; so {n : c(n) = 1} has density 0 (their question 1); {n : c(n) \< 1} has density G(0) (about 0.138 numerically, value not determined) and lower density more than 0.012 by an explicit construction n = 9m (their question 2, and Khan's question in INTEGERS 11A (2011), Article 13, on {n : \#S(n) \<= \#D(n)}); and c has no non-decreasing normal order (their question 3, in that sense). Checked in CI: \#S(n) and \#D(n) for 2 \<= n \<= 3000 from the definition, the facts used (multiplicativity, the values at primes and at 9) in that range, the counts 412, 664 and 1923 of n \<= 3000 with c(n) \< 1, = 1, \> 1, and the constants of the construction as exact rationals. The limit theorems are checked by no program. No earlier answer was found in the places listed in STATEMENT.md; Google Scholar, MathSciNet, zbMATH and Zenodo were not read.

### monotone_linked_pairs

**[Pairs of points joined by monotone sequences](../problems/monotone_linked_pairs/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `56af54f0d0ce`

Written proof (PROOF.md), reviewed for correctness by account D on another model (RESULT.md, Review), not formalised, of Conjectures 1 and 2 of T. Nakamigawa and M. Watanabe (Australas. J. Combin. 30 (2004) 223-227, p. 224): every set of n points in the plane has at least t(n, k) pairs that are the ends of a monotone sequence of k + 1 of the points, and if n = mk + 1 with m \>= k \>= 1, some point is in at least m - k + 1 such pairs. The source proves this for k = 3 and for m \>= (k - 1)^2, and quotes k = 2 from Alon, Füredi and Katchalski (1985). The proof shows more: at most k points are enough so that every right end of such a pair is paired with one of them. In CI: the least numbers for up to 7 points and k \<= 3, by going through all permutations. No earlier proof was found in the places listed in STATEMENT.md, but Google Scholar, MathSciNet and zbMATH were not searched.

### naw_bcc_walks

**[Neighbour-avoiding self-avoiding walks on the bcc lattice (OEIS A336906)](../problems/naw_bcc_walks/)**

- **Status:** partial
- **Strength:** ⚪ Computation or explicit construction, some claims not checked in CI
- **Checks:** `verify.py`
- **Novelty:** candidate
- **Review:** at commit `f4f14abc537b`

Terms of OEIS A336906 (n-step self-avoiding walks on the bcc lattice with no non-contiguous adjacencies): a(17) = 5514055728440, a(18) = 29605912267400, a(19) = 158688978672872 (OEIS has a(0..16), S. A. Irvine 2020; re-read 2026-12-24). The first two counted by two independently written C programs (cubic-group symmetry reduction in Cartesian coordinates; a different lattice basis with direct neighbour scans) that agree and reproduce every published term; all three by two other programs that cut each walk in the middle (C++ and Python, 2026-12-24). verify.py recounts a(0..17) in full in plain Python and only compares the later values. Reviewed for correctness by account D on another model on 2026-12-25 (RESULT.md, Review): a fifth program, a direct search written by the reviewer, gives the same a(17), a(18) and a(19). Earlier bcc series: Torrie-Whittington, J. Phys. A 10 (1977) 1345, to 13 terms; no longer series and no earlier source of these terms found (searches of 2026-12-17 and 2026-12-24; no novelty review). Not hard to get: an OEIS extension, not a paper. Not submitted to OEIS.

### naw_fcc_walks

**[Neighbour-avoiding self-avoiding walks on the fcc lattice (OEIS A336907)](../problems/naw_fcc_walks/)**

- **Status:** partial
- **Strength:** ⚪ Computation or explicit construction, some claims not checked in CI
- **Checks:** `verify.py`
- **Novelty:** candidate
- **Review:** at commit `026c4a13f6f4`

Terms of OEIS A336907 (n-step self-avoiding walks on the fcc lattice with no non-contiguous adjacencies): a(16) = 24724822825740, a(17) = 161334270752988 (OEIS has a(0..15), S. A. Irvine 2020; re-read 2026-12-24). The first counted by two independently written C programs (cubic-group symmetry reduction in Cartesian coordinates; the primitive lattice basis with direct neighbour scans) that agree and reproduce every published term; both by two other programs that cut each walk in the middle (C++ and Python, 2026-12-24). verify.py recounts a(0..16) in full in plain Python and only compares the later values. Reviewed for correctness by account D on another model on 2026-12-25 (RESULT.md, Review): a fifth program, a direct search written by the reviewer, gives the same a(16) and a(17). Earlier fcc series: Ishinabe, Phys. Rev. A 41 (1990) 2919, Table I, to 14 steps (read 2026-12-17; 12 times its values equals a(1) and a(3..14) here; its N = 2 entry matches all 132 two-step SAWs instead, or is a misprint), and Torrie-Whittington, J. Phys. A 10 (1977) 1345, to 12; no earlier source of these terms found (searches of 2026-12-17 and 2026-12-24; no novelty review). Not hard to get: an OEIS extension, not a paper. Not submitted to OEIS.

### neighbourhood_realization_posets

**[Finite neighbourhood realizations of posets](../problems/neighbourhood_realization_posets/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `3b85d45f3714`

Written proof (PROOF.md), reviewed for correctness by account D on another model (RESULT.md, Review), not formalised, that every finite transitive acyclic digraph has a finite neighbourhood realization, that is, a finite digraph in which the out-neighbours of every vertex induce a copy of it. Acyclic digraphs of height 1 are of this kind, so this answers the problem of B. Zelinka (Arch. Math. (Brno) 27 (1991) 133-135, p. 134) with yes. For height 2 it can fail: a digraph with 6 points and 9 arcs has no realization, finite or infinite. Zelinka himself had finite realizations of some posets, among them all with at most 3 points (1986 to 1991). In CI: realizations of all 15 connected posets with at most 4 points, and the digraph with 6 points. No earlier answer was found in the places listed in STATEMENT.md, but Google Scholar, MathSciNet and zbMATH were not searched.

### norm_attaining_points

**[At how many points does a matrix from l\_2^n to l\_p^n attain its norm?](../problems/norm_attaining_points/)**

- **Status:** partial
- **Strength:** 🟡 Written proof, waiting for a review of its current text
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Written proof (PROOF.md), not yet reviewed by a different model, not formalised, that for every real p \> 2 every invertible real n x n matrix attains its norm from l\_2^n to l\_p^n at finitely many unit vectors, with a bound that depends on n only. This is the case that W. Linde (Note di Matematica 12 (1992) 145-155) calls open in the abstract; the paper itself was not read. In CI: the exact numbers for five 2 x 2 matrices and p = 4, 6, 8. No earlier answer was found in the places listed in STATEMENT.md; Google Scholar and MathSciNet were searched only in part, zbMATH not.

### normal_matrix_distance

**[Distance to the normal matrices: a fixed fraction of the departure from normality](../problems/normal_matrix_distance/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `4e8b1bdfd7bc`

dist(A) is the Frobenius distance of a complex n x n matrix A to the normal matrices, and dep(A)^2 = \|\|A\|\|\_F^2 - sum \|lambda\_i(A)\|^2 is the square of Henrici's departure from normality. Written proof (PROOF.md), reviewed for correctness by account D on another model (RESULT.md, Review), not formalised: there is a constant c \> 0 with dist(A)^2 \<= (1 - c) dep(A)^2 for every n and every A. The value of c was not worked out; the proof makes it very small. It goes on from a question on p. 223 of L. Laszlo, Math. Inequal. Appl. 6 (2003) 223-228, where 1 - 1/n was known (a conjecture of Laszlo, a theorem through Friedland 2002) and a gain larger than 1/n was asked for. The same paper gives one, n/(n(n - 1) + 2) for every n \>= 3 and about 1.27/n for large n; here the gain does not go to 0. In CI, with integers: a certificate for a matrix of order 5 with dist(A)^2 \>= (5/8) dep(A)^2, so that c \<= 3/8 (the reduction to it is a written proof too). No earlier answer was found in the places listed in STATEMENT.md, but papers of Gabriel, Dazord and Friedland on the same problem were not opened, and Google Scholar, MathSciNet and zbMATH were not searched.

### octahedron_ramsey_k222

**[Two-colour Ramsey number of the octahedron K\_{2,2,2}](../problems/octahedron_ramsey_k222/)**

- **Status:** partial
- **Strength:** 🔵 Computation or explicit construction, every recorded claim checked by a script in CI
- **Checks:** `verify.py`, `verify_unsat.py`, SAT proofs: checked in CI (cake_lpr): the small proofs on each pull request; the large ones by the weekly job and when a pull request adds or changes them, not on each pull request
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Reproduction plus partial screens; the cell stays open (30 \<= R(K222,K222) \<= 31, DS1.18 item 5.13; lower bound Harborth-Krause 2006, upper bound Lidicky-Pfender arXiv:1704.03592). (1) Reproduction, not new: R(K222,K222) \>= 30, from the Paley colouring of K\_29 (red iff i - j is a nonzero square mod 29), checked by verify.py. (2) Screens of K\_30 by SAT with LRAT proofs, reviewed by account D on another model on 2026-12-24 and found to hold (a review of correctness, not of novelty; no earlier screen found, searches of 2026-12-21 and 2026-12-23; the SIAM Review 2026 version of Lidicky-Pfender and the full Harborth-Krause paper not read, MathSciNet and Google Scholar not searched): no 2-colouring of K\_30 without a monochromatic K\_{2,2,2} is invariant under any permutation with k cycles of prime length p and 30 - kp fixed points, for (p,k) = (29,1), (23,1), (19,1), (17,1), (13,1), (13,2), (11,1), (11,2), (7,1), (7,2), (7,3), (7,4), (5,5), (5,4), (5,3), (5,2); so the automorphism group of any such colouring has an order with no prime factor \>= 7. Also the Paley colouring of K\_29 has no one-vertex extension. verify\_unsat.py rebuilds the 17 CNFs and matches their SHA-256; cake\_lpr checks a stored proof of each (the 12 large ones weekly and when changed, not on every pull request). (3) Computational evidence only (C code, no certificate): no K\_{2,2,2}-free circulant colouring of K\_n for n = 26, 27, 28, 30, 31, and exactly two (Paley and its complement) for n = 29. Not shown: cycle types 5^1 1^25 and 5^6, 3^k 1^(30-3k), 2^k 1^(30-2k) (CaDiCaL timed out or not run), and the general K\_30 case; R is still 30 or 31.

### odd_domination_cycle_powers

**[Odd dominating sets of complements of cycle powers](../problems/odd_domination_cycle_powers/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `726741fbafe5`

Written proofs (PROOF.md), reviewed for correctness by account D on another model (RESULT.md, Review), not formalised, for one conjecture and six problems of Y. Caro, W. F. Klostermeyer, J. L. Goldwasser and R. Yuster (doi:10.7151/dmgt.1137, Conjecture 1, Problems 1 and 7; J. Combin. Math. Combin. Comput. 44 (2003), Problems 1, 2 and 4; doi:10.7151/dmgt.1276, section 4). For n \>= 2k + 2 let G be the complement of the k-th power of the n-cycle and K the even one of k, k + 1. The least odd dominating set of G has n/max(gcd(n, k), gcd(n, k + 1)) elements for odd n, n/gcd(n, K) for even n if 2 does not divide n more often than K, and otherwise n/2. For n \>= 2k + 3 some odd dominating set induces a connected graph, except exactly if 8 \| n, n \>= 16, k is n/2 - 2 or n/2 - 3 and (n, k) is not (24, 9); this part, the three problems of section 4, was answered first by D. Ireland on 24 December 2026 (https://github.com/dylanireland/connected-odd-domination-cycles, not refereed), and the proof here was found separately three days later. The period of an odd dominating set of G divides 2k(k + 1). For every even n \>= 6 there is a graph of order n for which the least sizes for it and its complement add up to 2n - 3, and for every odd n \>= 5 one with 2n; that these sums can't be larger for these n was proved by Caro and Klostermeyer in 2003. In CI: small orders, by going through all sets. For the other questions no earlier answer was found in the places listed in STATEMENT.md, but a thesis of 2015 on the subject was not read, and Google Scholar, MathSciNet and zbMATH were not searched.

### one_interior_lattice_point

**[Width, inradius, circumradius and diameter of convex sets with one interior lattice point](../problems/one_interior_lattice_point/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `c60526313e60`

K is a compact convex set in the plane with exactly one interior point of the lattice Z^2; w, r, R, d are its width, inradius, circumradius and diameter. In CI, with integers: a triangle of this kind with w - 2r \> 0.79805 and 2R - d \> 0.42767, so both inequalities of the Conjecture on p. 150 of Awyong and Scott (Bull. Austral. Math. Soc. 59 (1999) 147-152), w - 2r \<= (sqrt2/12)(5 + sqrt3) = 0.7933... and 2R - d \<= sqrt2 (7/6 - sqrt3/2) = 0.4251..., are false. Written proof (PROOF.md), reviewed for correctness by account D on another model (RESULT.md, Review), not formalised: w - 2r \<= sqrt(4 + sqrt3)/3 and 2R - d \<= (2/3)(2 - sqrt3) sqrt(4 + sqrt3), with equality, in either, only for the equilateral triangle of altitude sqrt(4 + sqrt3) with the lattice points (-1, 0), (-1, -1) and (0, 1) on its sides, and its images under the symmetries of Z^2. The proof uses w \<= 1 + sqrt2 for these sets (P. R. Scott 1985, as quoted in the source) and a case check over 24096 boxes, done in CI with integers. The review found one enclosure in that program that was not rounded outward, for angles within 0.0054 degrees of 30 degrees; it is repaired, and a program of the reviewer covers those angles separately (RESULT.md, Review). No earlier solution was found in the places listed in STATEMENT.md, but one of the two papers that cite the source (Hillock and Scott, JIPAM 3(2) (2002), article 23) was not read, and neither were Google Scholar, MathSciNet and zbMATH.

### one_plus_n_vortex_equilibria

**[The (1+N)-vortex problem with identical weak vortices has exactly three relative equilibria](../problems/one_plus_n_vortex_equilibria/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `80a991488363`

Exact check for every N from 3 to 100 (verify.py, integer interval arithmetic): the limit potential V of Barry, Hall and Wayne (arXiv:1012.1002) for N identical weak vortices around one strong vortex has exactly three critical points up to rotation and relabelling, each nondegenerate, with Hessian indices 2 (regular N-gon), 0 and 1. The case N = 3 is known (stated in the source, by 'straightforward computations'; 14 labelled equilibria in arXiv:1508.07520, which are these three classes); for N \>= 4 the source observes the three families numerically for N \<= 100. Written proof (PROOF.md), read once by a second agent of the same model and reviewed by account D on another model on 2026-12-25 with no error found (a review of correctness, not of novelty; its statements for every N are not checked by any script): the same for every N \>= 3, and for V\_kappa = -sum log\|z\_i - z\_j\| - (kappa/2)\|sum z\_j\|^2 with every kappa \> (N-1)/N; exactly two critical points, of index 0 and 1, for the log gas on the circle in a field a cos theta, every a \> 0; and, for circulations 1, eps, ..., eps with eps != 0 small, exactly three relative equilibria, up to rotation, translation, scaling and relabelling, whose weak vortices have mutual distances \>= m when scaled to angular velocity 1 or -1 (m below the smallest distance in the three classes, eps small depending on N and m), one of them linearly stable if eps \> 0 (stability by Theorem 2 of the source). Equilibria whose weak vortices merge as eps -\> 0 exist for eps \> 0 and are not counted. Not claimed: that V has no local maximum for N \>= 4, hence no linearly stable equilibria of this kind for eps \< 0 (X. Wang, GitHub vexpaer/justsomepaper, December 2026). The literature search is incomplete: the list of papers citing the source, and Barry's 2012 thesis, could not be read (STATEMENT.md).

### ordered_ramsey_alt_paths

**[Small ordered Ramsey numbers of cliques and monotone cycles versus alternating paths](../problems/ordered_ramsey_alt_paths/)**

- **Status:** partial
- **Strength:** 🔵 Computation or explicit construction, every recorded claim checked by a script in CI
- **Checks:** `verify.py`, `verify_unsat.py`, SAT proofs: checked in CI (cake_lpr): the small proofs on each pull request; the large ones by the weekly job and when a pull request adds or changes them, not on each pull request
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Reproduction, not new (literature recheck 2026-12-19): both entries were posted first by D. Gerloski, GitHub DylanGerloski/ordered-ramsey-K3-P9alt (commits 19 and 28 Nov 2026; 256 SAT cubes checked by drat-trim; also a K\_22 colouring for K\_4 vs P\_7^alt), cited by Q. Wu, Zenodo doi:10.5281/zenodo.24854835 (5 Dec 2026). The cells are in arXiv:2604.16188 Table 9 (K\_3, b = 9) and Table 15. Our independent check, as Conjecture 4.22 predicts: (1) R\_ord(K\_3, P\_9^alt) = 20 (table: \>= 20). Lower bound: a colouring of ordered K\_19, checked by brute force in verify.py. Upper bound: the CNF for N = 20 (dp encoding, rebuilt independently by verify\_unsat.py) is UNSAT by CaDiCaL 1.9.5 with a 759 MB LRAT proof (kept outside the repo, SHA-256 in unsat.json) accepted by two LRAT checkers written in this repo (lrat\_check.c and check\_lrat.py). (2) R\_ord(K\_4, P\_7^alt) \>= 23 (table: \>= 22), from a colouring of ordered K\_22 checked by verify.py; no upper bound. Also a reproduction: R\_ord(K\_3, P\_6^alt) \<= 13 (table: 13), dp CNF UNSAT with an LRAT proof accepted by the same two checkers. R\_ord(K\_4, P\_6^alt) \<= 19 is not shown (a cube split was started, not finished). Conjectures 4.13 and 4.22 stay open. Checked in CI: verify\_unsat.py rebuilds each refuted CNF and matches its hash, and cake\_lpr checks the 2 stored CNF and LRAT pairs (proofs/manifest.json; the small one on each pull request, the large one only when a pull request adds or changes a proof and in the weekly job). Re-checked off-CI on 2026-12-22 by account D: both refutations (N = 13 and N = 20) regenerated with CaDiCaL 3.1.1 and accepted by drat-trim's lrat-check (docs/review-d/unsat\_regeneration\_2026-12-22.md).

### ordered_ramsey_five_vertex

**[Ordered Ramsey numbers of two 5-vertex ordered graphs (Table 7 of arXiv:2511.04364)](../problems/ordered_ramsey_five_vertex/)**

- **Status:** partial
- **Strength:** 🔵 Computation or explicit construction, every recorded claim checked by a script in CI
- **Checks:** `verify.py`, `verify_unsat.py`, SAT proofs: checked in CI (cake_lpr): the small proofs on each pull request; the large ones by the weekly job and when a pull request adds or changes them, not on each pull request
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

R\_ord(G5) = 19 and R\_ord(G6) \>= 26 for rows 5 and 6 of Table 7 of arXiv:2511.04364 (published 19..30 and 24..33). Upper bound for G5 (no earlier source found, searches of 2026-12-17 to 2026-12-22; I. Damnjanovic's 2026 thesis and the SIAM Review 2026 paper of Lidicky and Pfender not opened, MathSciNet and zbMATH not searched): the CNF for ordered K\_19 (pair (1,2) fixed red by colour symmetry) is UNSAT. Checked in CI: verify\_unsat.py rebuilds each refuted CNF and matches its hash, and cake\_lpr checks the stored CNF and LRAT pair (proofs/manifest.json; it is large, so only when a pull request adds or changes a proof and in the weekly job). The original 407 MB LRAT proof is not stored (prove\_unsat.py regenerates it) and was checked by drat-trim lrat-check and by this folder's lrat\_check.c and check\_lrat.py. Re-checked off-CI on 2026-12-22 by account D: proof regenerated twice (python-sat CaDiCaL 1.9.5 and CaDiCaL 3.1.1) and accepted by drat-trim lrat-check. Lower bound for G6 (no earlier source found in the same searches, same sources unread): a 2-colouring of ordered K\_25 with no monochromatic increasing G6, checked by verify.py over all 5-subsets; the G5 lower bound 19 is reproduced the same way at n = 18. The G6 upper bound 33 is not improved, and a 2026-12-21 search (exact one-vertex extensions of the K\_25 colouring, neighbourhood and random-walk search with an uncertified CDCL solver, about 40 CPU-minutes) found no K\_26 colouring, and a second 2026-12-21 run of CaDiCaL 1.7.3 (about 83 CPU-minutes: the full n = 26 CNF in --unsat mode with an LRAT proof and in --sat mode, cubes on the pairs at vertex 1, runs phase-seeded from the K\_25 colouring) gave no answer either way, so nothing is claimed about n = 26; a third 2026-12-21 round (about 90 CPU-minutes) showed that reversal is not a symmetry and that, apart from the pairs {1,25} and {1,26}, which occur in no clause, colour swap is the only symmetry of the CNF, found no K\_26 colouring among reversal- or shift-invariant colourings (largest found: K\_20 and K\_21), and with a lookahead cuber and adaptive cube-and-conquer refuted 21% of one of 1,024 depth-10 cubes (LRAT proofs checked only by this folder's checker, so evidence only), which extrapolates to some 4,000 CPU-hours for all of n = 26. Literature: arXiv, Zenodo and GitHub searches and the paper's citations on 2026-12-17, refreshed on arXiv, GitHub, zerothesis.com, OpenAlex citations and alphaXiv on 2026-12-21, found no later value for either row (one citing 2026 thesis could not be opened). Reviewed on 2026-12-22 by account D (RESULT.md).

### ordered_ramsey_k4_minus_edge

**[Ordered Ramsey numbers of the orderings of K4 minus an edge](../problems/ordered_ramsey_k4_minus_edge/)**

- **Status:** partial
- **Strength:** ⚪ Computation or explicit construction, some claims not checked in CI
- **Checks:** `verify.py`, `verify_unsat.py`, SAT proofs: checked off-CI
- **Novelty:** nothing new claimed
- **Review:** at commit `39cdbf8e7e3c`

Certified reproduction: every ordered Ramsey number R\_ord(H1, H2) with H1, H2 orderings of K\_4 minus an edge (D\<ab\> = all pairs of 1 \< 2 \< 3 \< 4 except {a, b}). Diagonal: R\_ord(D12) = R\_ord(D34) = 12, R\_ord(D23) = 13, R\_ord(D13) = R\_ord(D24) = 14, R\_ord(D14) = 15. Off-diagonal, nine pairs up to reflection: (D12, D13) = (D12, D14) = (D12, D24) = (D13, D23) = (D14, D23) = 14, (D12, D23) = (D12, D34) = 13, (D13, D14) = (D13, D24) = 15. Not new values: every one equals the uncertified Minisat Table 1 of Overman, Alm, Coffey, Langhoff (Australas. J. Combin. 88 (2024)), and arXiv:2511.04364 (Section 4.3, Table 6) cites the diagonal ones as known. What this record adds is certificates; none were found in the searches listed in STATEMENT.md (MathSciNet, zbMATH and Google Scholar not searched; Balko-Cibulka-Kral-Kyncl 2015 not opened). Corrections 2026-12-23: earlier versions said that Overman's D13 and (D13, D14) entries were wrong (both agree) and that this closes three cells arXiv:2511.04364 leaves open (that paper calls the values known). Lower bounds, checked in CI: 21 explicit colourings (all 6 diagonal and 15 off-diagonal cases) checked over all 4-subsets by verify.py. Upper bounds: CaDiCaL 1.7.3 UNSAT on 393 CNFs (colour-swap unit for diagonal cases only; D14 at N = 15 and five off-diagonal pairs split into 64 cubes each; mirror pairs by reversing the vertex order); verify\_unsat.py rebuilds them and matches their hashes but checks no proof, and would accept a false bound with a recomputed hash; 393 text LRAT proofs (34.5 GB, kept outside the repo, SHA-256 in unsat.json) all checked off-CI by this repo's lrat\_check.c (accepted), and 99 of them (all 69 diagonal, the 4 single off-diagonal CNFs, 26 of the 64 (D12, D24) cubes) also by check\_lrat.py. Re-checked off-CI on 2026-12-22/23 by account D: all 393 solved again with CaDiCaL 3.1.1, every proof accepted by drat-trim, lrat-check and cake\_lpr; the 324 off-diagonal proofs of that run were deleted afterwards and the repo holds no log of it. The 69 diagonal proofs of that run (not the author's files: 37 differ from the lrat\_sha256 in unsat.json) are stored (proofs/manifest.json) and checked in CI by cake\_lpr, 19 large ones only when added or changed and weekly. Literature rechecked 2026-12-23. Reviewed by account D on another model on 2026-12-25 (RESULT.md, Review; a review of correctness): all 21 values computed again with separate code, the upper bounds from solver answers, with proofs checked only for 13 single CNFs and only by checkers written in this repo; the author's 393 proofs and the off-CI pass were not checked again.

### orientation_distance_paths

**[Colouring the orientation distance graphs of paths](../problems/orientation_distance_paths/)**

- **Status:** partial
- **Strength:** ✅ Lean 4 proof of the frozen statement, replayed by the kernel
- **Checks:** `verify.py`, Lean `orientation_distance_claim`
- **Novelty:** nothing new claimed
- **Review:** at commit `c79e414b0b36`

Written proofs (PROOF.md), reviewed for correctness by account D on another model at commit 85308d5540ba (RESULT.md, Review), for two questions of W. Goddard and K. Kanakadandi (Discuss. Math. Graph Theory 27 (2007) 125-136, p. 136). First: the orientation distance graph of the path with 2k vertices has chromatic number 1 for k = 1, 3 for k = 2 and 4 for every k \>= 3. The source conjectures 3 (it prints 'n odd', a slip for even, since for odd n the graph is bipartite). Second: if a graph G has an orientation that is isomorphic to no other orientation of G, then the orientation distance graph of G is bipartite; this proves a claim of Chartrand, Erwin, Raines and Zhang whose proof the source calls incomplete. In CI: the chromatic numbers for 2, 4, ..., 14 vertices, from the definition. Added 2026-12-28 by account D (Lean 4, kernel-checked in CI, no sorry and no axioms beyond the three standard ones): with orientations, their isomorphisms, the reversal of an arc and the orientation distance graph of a simple graph defined in the frozen challenge, the chromatic number 4 for every k \>= 3 and the second result for every finite simple graph are the frozen statement Claim (theorem orientation\_distance\_claim). The cases k = 1 and k = 2 and the more general form of the second result in PROOF.md have no Lean proof. The Lean definitions were written by the account that wrote the Lean proof, and account A compared them with the source (RESULT.md, Review). No earlier answer was found in the places listed in STATEMENT.md, but a thesis of 2009 that cites the source was not read, and neither were Google Scholar, MathSciNet and zbMATH.

### p_compatible_finite_basis

**[Finite bases for P-compatible identities](../problems/p_compatible_finite_basis/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `0812421e0f06`

Written proofs (PROOF.md), reviewed for correctness by account D on another model (RESULT.md, Review), not formalised, for a question of J. Plonka (Math. Slovaca 40 (1990), p. 29): is there a finitely based variety K of finite type such that for some partition P of the operation symbols the variety K\_P, defined by the P-compatible identities of K, is not finitely based? Yes. For a finite type and a partition P, K\_P is finitely based for every finitely based K if and only if at most one block of P contains symbols of positive arity. Two unary symbols in different blocks and five identities give an example of the other case. There is also an algebra with 330 elements, with two binary operations, two constants and two operations with five arguments, whose variety V is finitely based while V\_P, again generated by a finite algebra, is not finitely based for any P that separates the last two operations. If the type is finite, all symbols have arity at most 1 and K is generated by a finite algebra, K\_P is always finitely based. In CI: in the example with two unary operations, nine P-compatible identities none of which follows from other P-compatible identities of K. No earlier answer was found in the places listed in STATEMENT.md, but papers of K. Halkowska (1989 to 1999), of Chajda, Denecke and Wismath (2007) and later papers of Plonka were not read, and neither were Google Scholar, MathSciNet and zbMATH.

### percolation_threshold_bounds

**[Rigorous bounds on the square-lattice site percolation threshold](../problems/percolation_threshold_bounds/)**

- **Status:** partial
- **Strength:** 🔵 Computation or explicit construction, every recorded claim checked by a script in CI
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Reproduction, not a record: p\_c(site, Z^2) \<= 0.64614 (= 32307/50000) by Wierman's substitution method on 4x4 tiles in two stages, LG at 0.50001 -\> H at 0.5754 -\> S at 0.64614 (LG = line graph of Z^2, p\_c = 1/2), every partition law and the coupling checked in exact integers by verify.py from a flow certificate. Below the peer-reviewed 0.666894 (Wierman-Oberly 2024); same chain as the unreviewed AI-generated hexagon:2611.00065v1 (0.6463; its counts and 2x2 calibration reproduced here); not better than later unreviewed AI-agent claims (0.6275, hexagon:2612.00400v2; Lean-checked 0.6198, dsnsgithub/percolation-lean). No lower bound obtained (published 0.556, van den Berg-Ermakov 1996). Not reviewed.

### petersen_ramsey_lower

**[Ramsey number of the Petersen graph: lower bound R(P,P) \>= 23?](../problems/petersen_ramsey_lower/)**

- **Status:** open
- **Strength:** ⬜ Open or withdrawn
- **Checks:** `verify.py`, SAT proofs: unchecked
- **Novelty:** none
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Reproduction, not new: R(P,P) \>= 22 (McCarthy, arXiv:2612.06228), from the Sachs-graph colouring of K\_21, re-checked by verify.py. R(P,P) \>= 23 stays open: no Petersen-free 2-colouring of K\_22 found among one-vertex extensions of that colouring (solver answer UNSAT), blow-ups of quotient graphs on at most 7 parts with clique or independent parts (maximum 21 vertices), circulant colourings (none Petersen-free for 19 \<= n \<= 30), and colourings invariant under a cyclic permutation of the 22 vertices with at most two fixed points (lazy SAT: the solver answered UNSAT for 485 of 512 cycle types, 27 undecided; see RESULT.md). The UNSAT answers are unchecked: no certificate, so they are evidence and not results.

### pframe_circle_ngon

**[Equally spaced lines minimize the p-frame energy of N points on the circle for 2 floor(N/2) - 2 \< p \< 2 floor(N/2)](../problems/pframe_circle_ngon/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `c82e0f622167`

Let N \>= 5 and m = floor(N/2). By a written proof (PROOF.md, reviewed for correctness by account D on another model (RESULT.md, Review), one sign in Lemma 9 corrected since) with a finite check: for every real p with 2m - 2 \< p \< 2m the N equally spaced lines are, up to rotation, the only minimum of the p-frame energy, the sum of \|\<x\_i, x\_j\>\|^p over i != j, among all N points on the circle. This is the range that D. Riley, arXiv:2612.29816 (18 December 2026), Sections 1.3 and 2.3, leaves open and expects from numerical experiments; the method, power sums and Newton's identities, is that paper's in part. N \>= 80 is by hand (Lemma 6). For N = 6 to 81 and N = 5 the proof reduces the claim to finitely many inequalities, and verify.py (CI) checks them in exact integer arithmetic; for N = 5 this is a convexity argument near the pentagon and 59,246 boxes elsewhere. Also by hand: just below p = 2m - 2 the equally spaced lines are not a minimum. No earlier proof was found in the places listed in STATEMENT.md; Google Scholar, MathSciNet, zbMATH and the trackers of machine-found results were not searched for this folder, and no priority is claimed.

### planar_hypohamiltonian_35

**[Planar hypohamiltonian graph on 35 vertices (and planar almost hypohamiltonian on 32)](../problems/planar_hypohamiltonian_35/)**

- **Status:** partial
- **Strength:** 🔵 Computation or explicit construction, every recorded claim checked by a script in CI
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Both questions open. No counterexample found in a stated class (computational, not a proof; not reviewed: these none-found results need a check by a different model before they count, and verify.py cannot re-check that a search was exhaustive). Class: 3-connected plane graphs whose faces are all 4-gons and 5-gons and whose 4-gons form one disk patch, the rest of the sphere filled with pentagons in every way. 35 vertices, nine 4-gons: all 23,414 nine-4-gon disk patches, 127,356,745 graphs, 1,564,708 non-Hamiltonian, none hypohamiltonian (21 almost hypohamiltonian, a kind already known at 35). 32 vertices: the one three-4-gon patch that blocks a Hamiltonian cycle by Grinberg's theorem (1,995 graphs) and all 23,414 nine-4-gon patches (16,874,388 graphs, 153,622 non-Hamiltonian), no almost hypohamiltonian graph. Not searched: faces other than 4- and 5-gons; 4-gons not forming one disk; 15 4-gons at either order; even numbers of 4-gons (left out by the Grinberg heuristic of Durias et al., arXiv:2610.21210); at 35 three 4-gons; at 32 the two non-blocking three-4-gon patches. Reproduction: over all 31 five-4-gon disk patches the generator returns exactly Tsai's two 34-vertex hypohamiltonian graphs and, at 31, Wiener's almost hypohamiltonian graph (arXiv:2403.18384, arXiv:2610.21210); verify.py re-checks these and one almost hypohamiltonian 35 exactly.

### planar_non4choosable_small

**[Smallest planar graph that is not 4-choosable (beat Mirzakhani's 63)](../problems/planar_non4choosable_small/)**

- **Status:** partial
- **Strength:** ⚪ Computation or explicit construction, some claims not checked in CI
- **Checks:** `verify.py`, SAT proofs: checked off-CI
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Not a record: nothing below 63 found; 27 \<= N \<= 63 stands (AAAI 2026 SAT search also failed to beat 63). Reproduction of N \<= 63 (Mirzakhani 1996): a 63-vertex non-4-choosable planar graph built from four copies of her 17-vertex block, checked exactly by verify.py (sphere triangulation, no list colouring for each apex colour). It is not her graph: the blocks agree up to colour names but share other edges; her graph, typed in from page 4 of a preprint scan, is a control and passes the same check. Computational, exhaustive: in Mirzakhani's apex scheme a smaller graph needs a forcing disk with \<= 16 vertices, and none exists among polygon dissections with one hub per face of size \>= 4 (all 2,143 disks, boundary 4..15); at 17 vertices the author's search finds only Mirzakhani's block, whose forbidding pattern is unique up to colour permutation (not repeated by the reviewer). Computational, exhaustive (2026-12-20): in the same palette model, no forcing disk with \<= 16 vertices exists among all near-triangulated disks (boundary a cycle on the apex's neighbours, inner faces triangles): every vertex of every minimum-degree-4 sphere triangulation on \<= 17 vertices from plantri 4.5 (65,619 on 16 and 357,504 on 17 vertices) tested exactly, with a reduction showing smaller gadgets need no other disks; positive control re-finds Mirzakhani's block. Computational, exhaustive (2026-12-23), reviewed by account D the same day and found to hold: the same for ANY lists. Precise form (the reviewer's wording, proof of the reduction in RESULT.md): every planar graph on at most 17 vertices can be coloured from any lists with one vertex precoloured and 4 colours at every other vertex; Mirzakhani's block plus the apex (18 vertices) cannot. Method: the statement reduces to 11,828,059 (triangulation, apex) pairs; Nullstellensatz certificates (coefficients mod 2^61-1) for all but 19, those 19 decided colourable by a hub decomposition plus SAT. The reviewer redid every pair with separate code (plantri 5.8, mod 2^31-1: the same 19 left over) and settled the 19 by exhaustive search and by SAT with LRAT proofs accepted by cake\_lpr. All of this was checked off-CI; the proofs are not stored. Consequence: each forcing block has at least 17 vertices, so a construction with one apex whose four blocks share at most 6 vertices in all, as in Mirzakhani's graph, has at least 63; constructions whose blocks overlap more, or without an apex, are not covered. No earlier source found (searches of 2026-12-23); Mirzakhani's 1996 paper, read on 2026-12-23, makes no claim about the least size of a block or about small planar graphs. The full text of the AAAI 2026 paper was not read, and no novelty review has passed. Stays partial: the question N \<= 62 is open.

### polygon_squared_distances

**[Least sum of squared distances in a convex polygon of given perimeter](../problems/polygon_squared_distances/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `953d103cd9b6`

Written proof (PROOF.md), reviewed for correctness by account D on another model (RESULT.md, Review), not formalised: for n \>= 3 the sum T\_n of the squared distances of all pairs of vertices of a convex n-gon with perimeter P satisfies T\_n \>= (n^2 - 1)/(8n) P^2, and the constant is best possible for every n. Among strictly convex polygons only the equilateral triangle has equality; for n \>= 4 the polygons that come close are near an isosceles triangle with base (n-1)P/(2n) and the other n - 3 vertices at the midpoint of the base. This answers remaining open problem 1 of Larcher and Pillichshammer (Amer. Math. Monthly 115 (2008), p. 354). Not the first proof: A. Kravatskiy (GitHub alexlegeartis/MathNotSlop, 23 December 2026) has the same constant and the same limiting triangle, and credits the value to Januszewski. Also proved here, and not in that note: the best constants for closed polygons that need not be convex, which sharpen Theorems 1 and 3 of arXiv:0912.3929. In CI: for n = 3 to 24, a strictly convex polygon with integer corners within the factor 1 + 10^-7 of the bound. Earlier bounds were 2n/(3 pi^2) P^2 and smaller. The paper of J. Januszewski (Geombinatorics XXI(3), 2012) with the extremal example was not read, and neither were Google Scholar, MathSciNet and zbMATH.

### polynomial_preserving_maps

**[Maps that preserve a polynomial and are not linear](../problems/polynomial_preserving_maps/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `c96ca5a95539`

In CI: over the field with 4 elements a cubic form in 6 variables, and over the fields with 2 to 5 elements forms in 2 or 3 variables, are preserved by maps that are not linear, while only one of the two conditions of Theorem 5.5 of A. Yurkov (arXiv:2604.23690) fails. So neither condition can be omitted. Written proof (PROOF.md), reviewed for correctness by account D on another model (RESULT.md, Review), not formalised, of such examples in every positive characteristic. The version in J. Algebra was not read. No earlier answer was found in the places listed in STATEMENT.md; Google Scholar, MathSciNet and zbMATH were not searched.

### product_prime_automorphisms

**[Automorphisms of prime order without fixed vertices in products of graphs](../problems/product_prime_automorphisms/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `2b18b939fae5`

Written proof (PROOF.md), reviewed for correctness by account D on another model, not formalised, for all finite graphs G and H, connected or not, every prime p, and the Cartesian and the strong product: the product has an automorphism of order p without fixed vertices if and only if G or H has one, and an automorphism f with f^2 = 1 and exactly one fixed vertex if and only if both have one. So a product is palindromic if and only if both graphs are, or one is and has an even number of vertices. For p = 2 and connected graphs this was proved by R. H. Hammack and J. L. Shive (doi:10.26493/2590-9770.1312.5b4); Shive's thesis (2021, section 1.1) leaves the disconnected case open. The proof quotes known theorems on products. In CI: p = 2 and 3 for all 467 pairs with at most 12 vertices in the product. No earlier answer was found in the places listed in STATEMENT.md, but Google Scholar, MathSciNet and zbMATH were not searched.

### q8_c4_free_extremal

**[Largest C4-free subgraph of the 8-cube: ex(Q\_8, C\_4) in {682, 683}](../problems/q8_c4_free_extremal/)**

- **Status:** withdrawn
- **Strength:** ⬜ Open or withdrawn
- **Checks:** `verify.py`
- **Novelty:** none
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Settled elsewhere, not here: arXiv:2611.27284v2 (1 Dec 2026, Zhou, Ma, Yang, Ren, Yang, Li) claims a computer-assisted proof that ex(Q\_8, C\_4) = 682 (propositional refutations plus an exact rational certificate; not checked here), so no 683-edge subgraph exists if that proof holds. Our own work, unchanged: No 683-edge C4-free subgraph of Q\_8 found, so ex(Q\_8, C\_4) stays in {682, 683} (arXiv:2611.27284). Reproduction only: C4-free subgraphs of Q\_n with 9, 24, 56, 132, 304 edges (n = 3..7, the exact values of arXiv:2611.27284 Table 1) and 682 edges (n = 8, the known lower bound; arXiv:2603.29127), found here by a weighted local search and checked by verify.py (exact square check). Searches for 683 found nothing: local search (10 seeds x 120 s, best 683-edge sets keep one 4-cycle), exact large-neighbourhood search from two 682-edge sets (about 62,600 subproblems), and HiGHS/CaDiCaL programs over edge sets invariant under subgroups of Aut(Q\_8) (63 group runs: infeasible or excluded by orbit sizes in 57, no answer in 6); solver answers are uncertified evidence. Not reviewed.

### qary_covering_codes

**[q-ary covering codes K\_q(n,R) for 6 \<= q \<= 21](../problems/qary_covering_codes/)**

- **Status:** partial
- **Strength:** 🔵 Computation or explicit construction, every recorded claim checked by a script in CI
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Reproduction, no record: explicit linear codes over Z\_7 (checked by verify.py over every word of Z\_7^n) give K\_7(7,3) \<= 343 and K\_7(8,5) \<= 49, equal to the best known upper bounds (Keri 2011, unchanged in arXiv:2608.19872 and in the Mapika/coldcase table at 56a8cce). One-core local search found no 342-word code for K\_7(7,3) (best 29 words uncovered) and no 48-word code for K\_7(8,5) (best 156), and from random starts did not reach a 1300-word cover for K\_6(7,2) (incumbent 1296); no upper bound improved.

### quadratic_vdw_four_colour

**[Four-colour quadratic polynomial van der Waerden numbers W(x^2 + jx; 4)](../problems/quadratic_vdw_four_colour/)**

- **Status:** partial
- **Strength:** 🔵 Computation or explicit construction, every recorded claim checked by a script in CI
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Reproduction, not new: W(x^2 + jx; 4) = 82, 81, 75, 89, 73, 53 for j = 2, 3, 4, 5, 6, 8 (Definition 1.3 of arXiv:2611.14913) were published on 25 Nov 2026 by O'Neill, Kirkby and Astra (github.com/charlieoneill11/maths-releases, Theorem 2; found 2026-12-24), who also prove C\_4 = 57. Our independent check: for each of 45 pairs (e, f), verify.py checks a recorded 4-colouring of \[W - 1\] and shows by its own exhaustive search that \[W\] has none. The 45 are the six above, the nine values of Table 1 of arXiv:2611.14913, W(x^2; 4) = 58, and 29 other small (e, f), of which two follow in one line from published values and the rest are plain finite computations with no earlier source found; none is claimed as new.

### r_stable_second_hypersimplex

**[Log-concavity of the h\*-polynomials of the r-stable second hypersimplices (Braun-Solus)](../problems/r_stable_second_hypersimplex/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `a034afda02ed`

Let r \>= 1, n \>= 2r + 1, and let P be the r-stable second hypersimplex, the convex hull of the e\_i + e\_j with i, j at circular distance at least r mod n. By a written proof (PROOF.md, reviewed for correctness by account D on another model (RESULT.md, Review)): h\*\_i(P) is the number of sets of 2i elements of Z\_n with at most i elements in each window of r + 1 consecutive elements; the h\*-polynomial of P is log-concave without internal zeros, hence unimodal, for all n and r (Conjecture 4.16 of Braun and Solus, arXiv:1408.4713); and so are the independence polynomials I(G\_{n,r,l}; x) of their Conjecture 4.17, for all n, r, l. Not new: the formula and the log-concavity of h\*, and with them Conjecture 4.16, were proved first in github.com/octopus-sios/math-killer (28 November 2026), with another proof of the formula and the same step from it to log-concavity (found only after this folder was written). The inequality behind the log-concavity is a known theorem (Klartag-Lehec; Gozlan-Roberto-Samson-Tetali), proved again in PROOF.md. verify.py (CI) confirms the formula and the log-concavity of h\* for all 2r + 1 \<= n \<= 13 from the numbers of lattice points in the dilates of P. For Conjecture 4.17 no earlier proof was found in the places listed in STATEMENT.md; Zenodo was not searched, a related preprint there (Schubr, November 2026) was read only as an abstract, and no priority is claimed.

### rado_numbers_dwivedi_tripathi

**[Two-colour Rado numbers of x1 + a x2 - x3 = c and x1 + ... + x(m-2) + a x(m-1) - xm = c for c \<= 0 (Dwivedi-Tripathi conjectures)](../problems/rado_numbers_dwivedi_tripathi/)**

- **Status:** partial
- **Strength:** 🟡 Written proof, waiting for a review of its current text
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Two-colour Rado numbers (repeats allowed) of x1 + a x2 - x3 = c and of x1 + ... + x(m-2) + a x(m-1) - xm = c for c \<= 0 (Dwivedi and Tripathi, INTEGERS 20 (2020) \#A36, p. 10, Conjecture 1, still Open Problem 1 in their INTEGERS 25 (2025) \#A108, p. 10; INTEGERS 22 (2022) \#A90, p. 11, Conjecture 1, and the existence question on p. 8). Written proofs (PROOF.md), reviewed for correctness by account D on another model (RESULT.md, Review), not formalised: (A) for every a \>= 1 and c \<= 0 with nu2(a) \<= nu2(c), Rad\_2(1,a,-1;c) = (a+3)(a-c)+1, which with the authors' Theorem 1 (no Rado number when nu2(a) \> nu2(c)) settles their Conjecture 1; (B) for every m \>= 4, a \>= 1 and c \<= 0, R(a,c;m) exists iff c(a+m) is even and then equals (a+m)(a+m-c-3)+1 (their Conjecture 1, stated for 4 \<= m \<= a), through the Rado number (B+4)(B+1+d)+1 of x + y + Bw + d = z (B \>= 1, d \>= 0, not both odd); and, answering the question on p. 8 of \#A90, for every m \>= 4, a \>= 1 and every integer c, R(a,c;m) exists iff c(a+m) is even (PROOF.md, Theorem 6.8, with no cited result; the bases c = a+m-5 and, for a+m even, c = a+m-2 and c = a+m-4 were found by second readers on the same model and checked here; \#A90's existence result for a+m even, Theorem 2, assumes m \<= a). Corollary: (S+2)(S-1+d)+1 for sum a\_i x\_i + d = x\_0 when some a\_i = 1 and nu2(S-1) \<= nu2(d), or when two a\_i = 1 and S or d is even. The lower bounds are the authors' colourings (\#A36 Theorem 2, \#A90 Theorem 5, re-proved for all m); Step 1 is their chain from the proof of \#A36 Theorem 3; the scaling lemma is Arora-Dwivedi-Tripathi's (arXiv:2410.16051v1 Theorem 10), proved again. Checked in CI from the definitions (complete search, no solver): (A) for all 40 pairs with 1 \<= a \<= 6, -8 \<= c \<= 0, nu2(a) \<= nu2(c); (B) for all 59 cases with 4 \<= m \<= 6, 1 \<= a \<= 5, -4 \<= c \<= 0, c(a+m) even, and five more, among them (a,m,c) = (7,4,-2), (7,4,-6), (6,5,-2) and (4,7,-2) (a \< m); for c \> 0 and a \< m, the exact value in all 51 cases with 4 \<= m \<= 6, 1 \<= c \<= 6, c(a+m) even (e.g. R(2,1;4) = 13, R(5,2;6) = 67), and no Rado number in the 21 with c(a+m) odd; the steps of the proofs on small cases (check\_lemmas.py). The statements for all parameters are checked by no program. Side findings: the odd-a bound of \#A36 Theorem 1 is false at a = 1, and Arora-Dwivedi-Tripathi's existence criterion fails for x + 4y + 2 = z. facebookresearch/atlas-lean formalises \#A90 Theorem 6 and results of \#A108, not the conjectures; Klawitter and Gasarch's survey (September 2026, p. 14) calls the case elusive. No earlier answer was found in the places listed in STATEMENT.md, but MathSciNet and zbMATH were not searched, Google Scholar only for the works citing \#A36 and \#A90, and Zenodo only in its recent records.

### rado_three_colour_ax_ay_bz

**[Three-colour Rado numbers of ax + ay = bz at a = 15, b = 26, 28, 29](../problems/rado_three_colour_ax_ay_bz/)**

- **Status:** partial
- **Strength:** ⚪ Computation or explicit construction, some claims not checked in CI
- **Checks:** `verify.py`, SAT proofs: checked off-CI
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

R3(15, b) \>= 15^3 b for b = 26, 28, 29 by explicit colourings checked by verify.py; R3(15, b) \<= 15^3 b for the same b by SAT refutations of a subset of the instance, with LRAT proofs accepted by cake\_lpr and by drat-trim's lrat-check. So R3(15, 26) = 87750, R3(15, 28) = 94500, R3(15, 29) = 97875 as Conjecture 1.2 of arXiv:2505.12085 predicts; these b are outside the paper's Table 2 (b \<= 25). verify.py checks only that each refuted CNF is a sub-instance with the recorded hash. LRAT proofs of all 36 recorded refutations, made anew with CaDiCaL 3.1.1, are stored (proofs/manifest.json); cake\_lpr checks one of them in CI on every pull request and the others weekly. Re-checked off-CI on 2026-12-22 by account D: all 36 recorded refutations, including b = 26, 28, 29, regenerated with CaDiCaL 3.1.1 and accepted by drat-trim's lrat-check (docs/review-d/unsat\_regeneration\_2026-12-22.md).

### rado_three_colour_b11

**[Three-colour Rado number of ax + 11y = 11z](../problems/rado_three_colour_b11/)**

- **Status:** partial
- **Strength:** ⚪ Computation or explicit construction, some claims not checked in CI
- **Checks:** `verify.py`, `verify_subset.py`, SAT proofs: checked off-CI
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

R3(a) = a^3 + a^2 + 23a + 1 for 17 \<= a \<= 32, a != 22: upper bound by SAT (CaDiCaL 1.7.3, LRAT proofs verified by drat-trim lrat-check), lower bound by Theorem 1.3 of arXiv:2505.12085. For 34 \<= a \<= 52, a != 44, the same value with the same lower bound; upper bound: the instance restricted to S = {1} u {x \<= N(a): x = 1 mod a or 11 \| x} (4,853 integers at a = 34, 15,664 at a = 52) is UNSAT, with LRAT proofs accepted by cake\_lpr and by drat-trim's lrat-check; verify\_subset.py checks each CNF is a sub-instance. a = 22, 33, 44 are outside the hypotheses. Open for every a \>= 53. An unreviewed preprint (doi:10.5281/zenodo.25131076, December 2026) claims a proof of the formula for all a; not checked here. The verify scripts check only that each refuted CNF matches its recorded hash. LRAT proofs made anew with CaDiCaL 3.1.1 are stored (proofs/manifest.json) for 40 of the 48 refutations: all 33 subset instances (a = 17..52) and the full instances a = 17..24; cake\_lpr checks eight of them in CI on every pull request and the others weekly. The full instances a = 25..32 have no stored proof. Re-checked off-CI on 2026-12-22 by account D: all 48 refutations (full instances a = 17..32, subset instances a = 17..52) regenerated with CaDiCaL 3.1.1 and accepted by drat-trim's lrat-check (docs/review-d/unsat\_regeneration\_2026-12-22.md).

### ramsey_c4c4k4k4

**[Multicolour Ramsey number R(C4, C4, K4, K4), lower bound](../problems/ramsey_c4c4k4k4/)**

- **Status:** partial
- **Strength:** 🔵 Computation or explicit construction, every recorded claim checked by a script in CI
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `15338140f6c4`

R(C4, C4, K4, K4) \>= 97: explicit 4-colouring of K\_96 (result.json) with no monochromatic C4 in colours 0, 1 and no monochromatic K4 in colours 2, 3, checked exactly by verify.py. Best earlier lower bound found: 88 (L. Boza, unrefereed Zenodo preprint doi:10.5281/zenodo.23961944, 4 Nov 2026, which also gives the upper bound 173); before that 87 (Xu, Shao, Radziszowski, Ars Combin. 90 (2009); Radziszowski survey DS1 rev. 18, April 2026, lists 87 \<= R \<= 177). No earlier source for a bound above 88 was found (searches of 2026-12-17 to 2026-12-24; Google Scholar, zbMATH and MathSciNet not read), but bounds up to 92 come quickly from the template of Boza and a SAT solver. The colouring splits 11 blocks of the 85-vertex Paley(17) product, found by a computer search (LEMMA.md). The 89-vertex colouring recorded earlier (\>= 90) was re-checked by account D on 2026-12-22, and the 96-vertex one was reviewed by account D, on another model, on 2026-12-24 and found to hold (a review of correctness, not of novelty).

### rational_gap_measures

**[Compact sets on the line whose gaps all have rational equilibrium measure](../problems/rational_gap_measures/)**

- **Status:** partial
- **Strength:** 🟡 Written proof, waiting for a review of its current text
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Written proofs (PROOF.md), reviewed for correctness by account D on another model (RESULT.md, Review), not formalised, for Problem 9 of G. Alpan and A. Goncharov (Dolomites Res. Notes Approx. 10 (2017), arXiv:1612.00862v1, p. 7). K is a regular non-polar compact subset of R, the position of a gap is mu\_K(\[alpha, c\]) for c in the gap, and F\_n = f\_n o ... o f\_1. (1) Both questions have the answer no: there is a K whose gaps have exactly the positions 1/3, 1/9, 1/27, ..., and a Cantor set K whose gaps have exactly the rational numbers in (0, 1) as positions, neither of which is the Julia set of (F\_n) for any polynomials f\_n of degree at least 2 or the intersection of a decreasing sequence F\_n^(-1)\[-1, 1\] for any admissible f\_n. (2) K is such an intersection if and only if there are integers d\_n \>= 2 such that, with N\_n = d\_1 ... d\_n, every gap position is a multiple of some 1/N\_n, and the function h that is the maximum of the Green function on a gap at its position, and 0 elsewhere, satisfies h(2j/N\_n - x) = h(x) for all n, 1 \<= j \< N\_n and (j-1)/N\_n \< x \< j/N\_n. Not described: which sets are polynomial generalized Julia sets. In CI: the last step of the proof of (1) for degrees 2 to 2000, and an explicit set of four intervals with gap positions 1/4, 1/2, 3/4 that has no centre of symmetry. For finitely many gaps the answer was known (Theorem 1 of the source, after Totik). No earlier answer was found in the places listed in STATEMENT.md; Google Scholar, MathSciNet and zbMATH were not searched.

### regular_induced_six_lower

**[Graphs with no regular induced subgraph on six vertices: lower bounds for N\_6 and N\_{\>=6}](../problems/regular_induced_six_lower/)**

- **Status:** partial
- **Strength:** 🔵 Computation or explicit construction, every recorded claim checked by a script in CI
- **Checks:** `verify.py`, SAT proofs: checked in CI by this repository's own checker, not cake_lpr
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

No new bound: N\_6 \>= 28 and N\_{\>=6} \>= 21 stand (Dyson-McKay, arXiv:2604.08215). Reproduced: McKay's 8 sample graphs of R\_6(27) (and so their complements) checked by verify.py. Proved by independently checked certificates: no graph on 28 vertices with no regular induced 6-vertex subgraph contains C\_5\[C\_5\], or C\_5\[C\_5\] minus a vertex, as an induced subgraph; none of the known order-27 witnesses extends by one vertex (CaDiCaL 1.7.3 LRAT proofs in proofs/, accepted by drat-trim's lrat-check, commit 2e3b2dc, on the CNF verify.py builds itself, drat\_trim\_lrat\_check.log, 2026-12-21; also by verify.py's own checker). Uncertified CaDiCaL UNSAT (evidence only): the same for C\_5\[C\_5\] minus any 2 or 3 vertices (all 4 and 8 orbits), for every one-vertex deletion of the 16 witnesses, and for the 28 Cayley graphs of Z\_25 and Z\_5 x Z\_5 in R\_6(25). Exhaustive enumeration by one program (cayley.c), with no second check: no Cayley graph of any group of order 26, 27 or 28 has the R\_6 property, and none of order 21 (Z\_21, Z\_7:Z\_3) has it, so none is in R\_{\>=6}(21). Simulated annealing found nothing at n = 28 (R\_6) or n = 21 (R\_{\>=6}). Not reviewed. SAT refutations: the 10 LRAT proofs in proofs/ are checked in CI by this repository's own checker, not cake\_lpr; cake\_lpr also accepted all 10 off-CI on 2026-12-23 (on the CNFs verify.py builds). The uncertified UNSAT answers are unchecked.

### representation_number_chessboards

**[Representation numbers of rook and knight graphs](../problems/representation_number_chessboards/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`, `verify_knight.py`, SAT proofs: checked off-CI
- **Novelty:** nothing new claimed
- **Review:** at commit `80a991488363`

Representation number R (least k with a k-uniform word in which two vertices alternate exactly when they are adjacent). Rook graphs: for 2 \<= m \<= n, R(K\_m x K\_n) = m if m = n and m + 1 if m \< n, by a written proof (PROOF.md, Theorem 1; read by one other agent of the same model family and reviewed by account D on another model on 2026-12-25 with no error found, a review of correctness and not of novelty), which would answer an open problem printed by Kitaev and Pyatkin (arXiv:2609.22311, Section 3); the upper bound m + 1 is Theorem 10 of Broere and Zantema (arXiv:1808.01800), whose Theorem 9 is the case m = 2, and the case m = 3 is a one-step consequence of it and of a computer search which Kitaev and Pyatkin report but do not regard as a proof. The cases m = 3 and m = 4 (all n) were public before this record as Lean proofs in github.com/SaiCateDoan/rook-three-rows and rook-four-rows (29 Nov 2026), and m = 3 again in github.com/yLP67/rook-graph-representation (19 Dec 2026). In CI: explicit words for 2 \<= m \<= 6, m \<= n \<= m + 2, and by an exhaustive search without a solver R = 4 for 3 x 4 and R = 5 for 4 x 5. Knight graphs, 4 \<= m \<= n: R(Knight\_{m,n}) \>= 4 except for 4 x 4, 4 x 5, 4 x 6, 4 x 7 and 5 x 5, where it is 3, so the value 3 that the same paper calls conceivable for n \>= m \>= 3 fails on all other boards with m \>= 4; from UNSAT answers for the 4 x 8 board and for the 5 x 6 board without its corners, LRAT proofs checked off-CI by cake\_lpr and lrat-check (both formulas solved again on 2026-12-25 by the reviewer, and the proofs of those runs accepted by the reviewer's own checker, also off CI); CI only rebuilds the two CNFs and compares them with pinned hashes, it does not check that they are unsatisfiable. For m, n \>= 7 the bound also follows from the theorem of Pyatkin and Safarova (2026) on the cube Q\_4. For n \<= 8 the bound 4 is the value, by a 4-uniform word for the 8 x 8 board checked in CI, as are 3-uniform words for 4 x 7 and 5 x 5; for n \> 8 only R \>= 4 is known here. Nothing is claimed as new: Zenodo, OEIS, Google Scholar and MathSciNet were not searched (2026-12-24).

### representation_number_cube5

**[Representation numbers of the cubes Q\_4, Q\_5 and Q\_6](../problems/representation_number_cube5/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`, SAT proofs: checked off-CI
- **Novelty:** nothing new claimed
- **Review:** at commit `b96bfb02d79c`

Representation number R(Q\_n) of the n-dimensional cube (least k with a k-uniform word in which two vertices alternate exactly when they are adjacent): R(Q\_5) = R(Q\_6) = 4, and R(Q\_n) = n for n = 1, 2, 3, 4, so 5 is the least n with R(Q\_n) \< n. With 'much smaller than n' read as 'less than n', this is the question of Hefty, Horn, Muir and Owens (Electron. J. Combin. 31(4) (2024) P4.2, Remark 29), stated as open again by Pyatkin and Safarova (Diskretn. Anal. Issled. Oper. 33(2) (2026) 97-114). Upper bounds: explicit words, tested by verify.py on all pairs of letters from the definition; also R(Q\_7) \<= 5. Lower bound: Q\_4 has no 3-uniform word, not our result (Pyatkin and Safarova 2026, a computer search of about 300 hours); reproved here by an exhaustive search that verify.py replays in seconds with no solver, and by an UNSAT answer with an LRAT proof checked off-CI by cake\_lpr and lrat-check. R(Q\_n) \<= n - 2 for all n \>= 6 follows with a cited theorem of Broere and Zantema (arXiv:1808.01800, Theorem 7; written argument). R(Q\_7) is 4 or 5, not decided. Reproduction, not new: a Zenodo deposit of Halldorsson and Kitaev (doi:10.5281/zenodo.23296522, 11 Oct 2026; record page read, files not opened) already announces 4-uniform words for Q\_4, Q\_5, Q\_6, 5-uniform words for Q\_7 and Q\_8 and an LRAT proof that Q\_4 has no 3-uniform word; the words and the solver-free search here were found independently. Reviewed for correctness by account D on another model on 2026-12-25 (RESULT.md, Review): no error found; the words were tested again from the definition, and that Q\_4 has no 3-uniform word was confirmed with a separate formula, the LRAT proof accepted only by a checker written in this repo's reviews.

### ring_loading_beta

**[Schrijver–Seymour–Winkler ring loading constant: lower bound by finite certificate](../problems/ring_loading_beta/)**

- **Status:** partial
- **Strength:** 🔵 Computation or explicit construction, every recorded claim checked by a script in CI
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Reproduction, not new: beta (C\_95) \>= 9/8 from Maks23's published m = 14 certificate (Oct 2026), re-checked exactly over all 2^14 choices by verify.py. No instance above 9/8 found (annealing, m \<= 20, N \<= 48; LP/MILP ascent from the 9/8 certificates with extra pairs, m \<= 20; exact block search, m \<= 22, N in {16, 32, 48}; see RESULT.md).

### rook_total_domination

**[Total k-domination of the rook's graph](../problems/rook_total_domination/)**

- **Status:** partial
- **Strength:** ✅ Lean 4 proof of the frozen statement, replayed by the kernel
- **Checks:** `verify.py`, Lean `rook_domination_claim`
- **Novelty:** nothing new claimed
- **Review:** at commit `366a38f7f3b2`

gamma\_kt(K\_n \[\] K\_m) is the least number of cells of an n x m board such that every cell has at least k of them in its row and column, itself not counted. f(n,m,k) is the minimum over a + b = k of the least integer T with T \>= an, T \>= bm and T + a floor((T-an)/2) + b floor((T-bm)/2) \>= an + bm. Written proof (PROOF.md), reviewed for correctness by account D on another model at commit 85308d5540ba (RESULT.md, Review): gamma\_kt \>= f for all n, m, k; gamma\_kt = f for all k \>= 2 and m \>= n \>= 6k+12; gamma\_kt = kn if n \>= 2, m \>= k and m \>= (2k+1)n/3; so gamma\_kt(K\_n \[\] K\_n)/n tends to (k^2+4k+1)/(2(k+2)) for odd k. This concerns Open Problems 1 and 2 of Carballosa and Wisby, arXiv:2001.07850v4. Checked in CI: with the theorems, gamma\_kt = f for all m \>= n \>= 2k+2 and 2 \<= k \<= 20, and explicit sets, for k = 3 of 20 cells on 9 x 9 and 27 on 12 x 12 (the source has 21 and 28). For n \< 2k+2 the formula is only a lower bound. Added 2026-12-28 by account D (Lean 4, kernel-checked in CI, no sorry and no axioms beyond the three standard ones): with total k-dominating sets, gamma\_kt as the least size of one, the rook's graph and f defined in the frozen challenge, the first and the third of these statements are the frozen statement Claim (theorem rook\_domination\_claim): gamma\_kt \>= f on every board that has a total k-dominating set, and for n \>= 2, m \>= k and 3m \>= (2k+1)n a set of kn cells exists and gamma\_kt = f = kn. The second statement (m \>= n \>= 6k+12), the limit and Lemma 1 have no Lean proof: Lemma 1 uses an integral flow, which Mathlib does not have. The Lean definitions were written by the account that wrote the Lean proof, and account A compared them with the source (RESULT.md, Review). The values for k = 2 (arXiv:1509.08208) and k = 3 (arXiv:1807.08104) and the limit for even k (the source) were known. No earlier general formula was found in the places listed in STATEMENT.md; two papers of Burchett and others (2009, 2011), Google Scholar, MathSciNet, zbMATH and Zenodo were not read.

### ruin_time_least_variance

**[Several gamblers: least variance of the time to ruin](../problems/ruin_time_least_variance/)**

- **Status:** partial
- **Strength:** 🟡 Written proof, waiting for a review of its current text
- **Checks:** `verify.py`, `verify_convex.py`, `verify_top_pair.py`, `verify_constrained.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Game: several players hold whole-number fortunes; in each round a strategy picks two players with positive fortunes, and a fair coin moves one unit from one to the other; T is the number of rounds until one player has everything. Written proof (PROOF.md), reviewed for correctness by account D on another model (RESULT.md, Review), not formalised: for every number of players and every start, always playing two players whose fortunes have the least difference gives the least variance of T among all strategies, and this least variance is the sum over M \>= 1 of M times the maximum of N^2 - sum x\_i^2 - 2M sum (i - 1) x\_i over the partitions x of N (the number of units) that majorize the start. This answers problem (7) of I. Grigorescu and Y.-C. Yao, Adv. Appl. Probab. 48 (2016) 610-630, which they leave open; they solve the problem of the largest variance. Second written proof (PROOF\_CONVEX.md), reviewed for correctness by account D on another model (RESULT.md, Review), not formalised: the same rule gives the largest mean of min(T, t) for every t, so T is smallest in the convex order, and its generating function is a product of cosh(g theta)/cosh((g + 2) theta) with cosh(2 theta) = 1/z. In CI: the least variances, the largest means of min(T, t) for t up to 101 and the law of T up to round 100 for all 914 states with at most 16 units, checked from the rules of the game. Added on 2027-01-01, three written proofs, reviewed for correctness by account D on another model (RESULT.md, Review), not formalised. PROOF\_TOP\_PAIR.md: always playing the two largest fortunes gives the smallest mean of min(T, t) for every t, so T is largest in the convex order, with a law of the same kind; Grigorescu and Yao (Theorem 1) have this for the variance, where they also show that no other rule is optimal. PROOF\_BROWNIAN.md: for Brownian motions and strategies that divide the time among the pairs, the two rules give the two ends of the convex order, with formulas for both laws. PROOF\_CONSTRAINED.md: in the constrained game of their section 8, where a chosen pair plays on until one of the two is ruined, the variance is a number that depends on the start only plus one seventh of the sum of ab(a - b)^2 over the duels, and to decide whether it can be at most a given number is strongly NP-complete. In CI: the smallest means of min(T, t) for t up to 101 and the law of T for the two largest fortunes, for all 914 states with at most 16 units; the least variances of the constrained game for all 2713 states with at most 20 units; the reduction behind the hardness for 882 lists. No earlier answer was found in the places listed in STATEMENT.md; Google Scholar and MathSciNet were not read.

### schur_number_two

**[Schur number S(2) = 4](../problems/schur_number_two/)**

- **Status:** partial
- **Strength:** ✅ Lean 4 proof of the frozen statement, replayed by the kernel
- **Checks:** `verify.py`, Lean `schurNumber_two`
- **Novelty:** no claim file yet
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

S(2) = 4, a reproduction of a classical result (Schur 1916; OEIS A045652), nothing new: the 2-coloring {1, 4}, {2, 3} of {1, ..., 4} has no monochromatic x + y = z (x = y allowed), and no 2-coloring of {1, ..., n} has that property for any n \>= 5. The Lean 4 proof of the frozen Claim checks (kernel decide for n = 4 and n = 5, a restriction lemma for n \> 5; lake build, leanchecker, standard axioms only), and verify.py re-checks the witness and all 32 colorings of {1, ..., 5} without a solver. Only the review is missing: the author's model was not recorded, so no review by a model known to differ from the author's has passed. The review of 2026-12-22 (reviews/schur\_number\_two/proved.toml) is kept for the record and does not count.

### self_generating_numeration_based

**[A self-generating numeration system of Garth, Palmer and Ta is based and greedy](../problems/self_generating_numeration_based/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `1fe30d664d5f`

S\_F = smallest set containing 0 closed under the maps of F, in binary, in radix order (D. Garth, J. Palmer, H. Ta, Self generating sets and numeration systems, INTEGERS 9 Supplement (2009) Article 4, Section 5, p. 14). Written proof (PROOF.md), reviewed for correctness by account D on another model (RESULT.md, Review), not formalised: for F = {2x, 4x+1, 16x+3, 32x+11}, S\_F is based with base 1, 2, 4, 7, 13, b\_n = b\_(n-1) + b\_(n-2) + b\_(n-4) + b\_(n-5), and greedy, which is the conjecture of the source; its non-zero elements are the binary words starting with 1 that avoid 111 and 11011. More generally, for the maps F\_d = {2^j x + c\_j : t\_j = 1} of a binary simple Parry word d = t\_1 ... t\_m, S\_F\_d is based if and only if every minimal forbidden word of the beta-shift of d is a palindrome, and then it is greedy; this covers Theorem 2 of the source, whose systems are therefore also greedy. The general characterization asked for in the source, for all F, is not given. Checked in CI: the conjecture on all 173244 elements below 2^20, greediness for all n \< b\_16 by listing all binary words of at most 16 letters, and the avoided words. The greedy-language lemma is a form of Bertrand-Mathis (1989), proved in full here. No earlier proof was found in the places listed in STATEMENT.md; Google Scholar, MathSciNet, zbMATH, OEIS and the beta-numeration surveys were not read.

### sibuya_stirling_second_kind

**[Sibuya's 1988 ratio conjecture for Stirling numbers of the second kind](../problems/sibuya_stirling_second_kind/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `6a988dc56d46`

S(n,m) = Stirling numbers of the second kind. Written proof (PROOF.md), read by one other agent of the same model and reviewed for correctness by account D on another model on 2026-12-26 with no error found (RESULT.md, Review), not formalised: for every n \>= 3 the sequence (m-1)^2/(n-m+1) \* S(n,m)/S(n,m-1), m = 2..n, is strictly decreasing, that is (m-1)^2 (n-m) S(n,m)^2 \> m^2 (n-m+1) S(n,m-1) S(n,m+1) for 2 \<= m \<= n-1, which Sibuya suggested on numerical evidence (Ann. Inst. Statist. Math. 40 (1988), p. 699, (3.5)). It rests on a case of Gy's inequality for products of three Stirling numbers (Integers 26 (2026) A108; proved in doi:10.5281/zenodo.22960306), for which PROOF.md has a short proof taken from a public repository, and sharpens Sibuya's own (3.2) by the factor m^2/(m^2-1) only. Checked in CI: n \<= 300 and the twelve finite cases the proof leaves over. No earlier proof was found in the places listed in STATEMENT.md; MathSciNet, Google Scholar and the trackers of machine-found results were not read.

### sign_symmetric_spectra

**[Eigenvalues of sign symmetric P-matrices and Q-matrices](../problems/sign_symmetric_spectra/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `b4a2316f8f53`

Written proof (PROOF.md), reviewed for correctness by account D on another model (RESULT.md, Review), not formalised, that the eigenvalues other than 0 of sign symmetric P-matrices of order 3, and of sign symmetric Q-matrices, are exactly the complex numbers with an argument below pi/6, and that the bound (5.4) of D. Hershkowitz and N. Keller (Electron. J. Linear Algebra 13 (2005) 90-110) is never attained. It also shows that for order 4 and more every argument below phi = 0.18013955... pi occurs, where tan^2 phi is the positive root of 529 t^3 - 22 t^2 - 50 t - 11. In CI: three sign symmetric P-matrices of order 4 with an eigenvalue of argument above pi/6. Problem 5.3 stays open for order 4 and more. No earlier answer was found in the places listed in STATEMENT.md; Google Scholar and MathSciNet were searched only in part, zbMATH not.

### simplex_edge_lengthening

**[Lengthening all edges of a simplex: the sharp volume bound in every dimension](../problems/simplex_edge_lengthening/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `8fc771deeac2`

X is a nondegenerate simplex with edges d\_ij, n its dimension, t \> 0. Written proofs (PROOF.md), reviewed for correctness by account D on another model (RESULT.md, Review), not formalised. In Euclidean space, for every n \>= 2: the simplex with edges d\_ij + t exists and its volume is at least (1 + t/(mean edge))^n times that of X, with equality only for the regular simplex. For n = 3 this is Theorem 1.1 of R. E. Schwartz (arXiv:1407.4104), proved there by computer; for other n the source has existence and growth of the volume without the factor, and it wishes for a conceptual proof of its Theorem 1.4, where only some edges grow, which is not treated here. In hyperbolic space of any dimension the longer simplex exists and has a larger volume, which answers a wish on p. 6 there. On a sphere it can fail to exist; a condition under which it exists is given, and nothing is shown about its volume. In CI, with integers: the Euclidean bound for 64290 simplices with small integer edges, n = 2 to 5. No earlier proof was found in the places listed in STATEMENT.md, but several papers on inequalities for simplices could not be read there, Leng 1997 (Geom. Dedicata 68) first of all, so nothing is called new.

### small_arithmetic_circuits

**[Small Boolean circuits for SUM, MAJ and SORT](../problems/small_arithmetic_circuits/)**

- **Status:** partial
- **Strength:** 🔵 Computation or explicit construction, every recorded claim checked by a script in CI
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Not new, per the review of 2026-12-22. Explicit XAIG (B2) circuits SORT\_12 \<= 57, SORT\_16 \<= 81, MAJ\_13 \<= 41, each checked on every input by verify.py. They are below the sizes in Cirbo (arXiv:2412.14933, Tables 4 and 5: 58, 82, 45), but github.com/alexanderskulikov/boolean-circuits (A. S. Kulikov, created 4 Dec 2026) already had MAJ\_13 with 41 gates (7 Dec) and 39 (8 Dec, credited to Z. Wilson), SORT\_16 with 80 (7 Dec) and 79 (9 Dec) and SORT\_12 with 56 (9 Dec), before PR \#18 here (13 Dec); those five circuits were simulated on every input in the review. Best known: 56, 79, 39. D. Rebellato also posted a 41-gate MAJ\_13 (Zenodo record 25174387, 14 Dec 2026). No lower bounds. Reviewed on 2026-12-22 by account D (RESULT.md).

### small_folkman_numbers

**[Small Folkman numbers for arrowing K2 and K3](../problems/small_folkman_numbers/)**

- **Status:** partial
- **Strength:** 🔵 Computation or explicit construction, every recorded claim checked by a script in CI
- **Checks:** `verify.py`, SAT proofs: unchecked
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Reproductions only, no table entry improved: Fv(3,3;C4) \<= 63 (the graph G8 of arXiv:2605.16542) and Fv(3,3;J4) \<= 45 (a Z\_15-invariant 45-vertex graph found independently here; the paper's bound is 45), each checked by verify.py (brute-force forbidden-subgraph check, exhaustive search over 2-colourings). Structured searches (circulants, polycirculants on 2 to 6 blocks, repairs of G8) found no C4-free arrowing graph on \<= 62 vertices or J4-free one on \<= 44 in the ranges listed in RESULT.md (SAT-based). The UNSAT answers behind 'found no' are unchecked: no certificate, so this is evidence and not a result.

### sorting_network_depth

**[Sorting networks: depth and size for 18 to 40 channels](../problems/sorting_network_depth/)**

- **Status:** open
- **Strength:** ⬜ Open or withdrawn
- **Checks:** none
- **Novelty:** none
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

No claim yet.

### spencer_discrepancy_lower

**[Spencer discrepancy constant (Tao C\_10c): lower bound from small matrices](../problems/spencer_discrepancy_lower/)**

- **Status:** partial
- **Strength:** 🔵 Computation or explicit construction, every recorded claim checked by a script in CI
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Reproduction, not new: C\_10c \>= 5/sqrt(8) from the 8 x 8 Hamming-code matrix over {-1,0,1} of Huang et al. (arXiv:2610.24944, page 10c of Tao's list), re-checked exactly over all 2^7 sign classes by verify.py. No matrix beating 5/sqrt(8) found by 300 s tabu searches at n = 13 (entries in (1/2)Z, (1/4)Z), 14, 15 (ternary and (1/2)Z), 18, 19, 20 (ternary); see RESULT.md.

### stratified_sampling_precedence

**[Stratified against simple random sampling in the stochastic precedence order](../problems/stratified_sampling_precedence/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `25b9a66c4f39`

Written proof (PROOF.md), reviewed for correctness by account D on another model (RESULT.md, Review), not formalised, for a conjecture of P. J. Boland, H. Singh and B. Cukic (J. Appl. Prob. 41 (2004) 73-82, Remark 3, p. 80). Let X be the number of successes in n independent trials with rates t\_1, ..., t\_n and let Y be binomial with n trials and the mean rate m, independent of X. If max t\_i + 2m \<= 3/2, then P(X \> Y) \>= P(X \< Y), with equality only if all rates are equal; if min t\_i + 2m \>= 3/2, the reverse holds. So the arithmetic mean is at most theta\_sp of the source whenever m \<= 1/4, and whenever all rates are at most 1/2; the source conjectures it for small rates and settles two single trials. The constants 3/2, 1/4 and 1/2 can't be raised (also proved there). For small rates (max t\_i + m \<= 1/2) the statement also follows from Darroch's theorem of 1964 with an identity in I. Kleiner, arXiv:2610.10664, and from Kleiner's Theorem 1.1; this is credited in PROOF.md. In CI the statement is checked with integers for all rates on seven grids with 2 to 8 rates. No earlier proof was found in the places listed in STATEMENT.md, but a chapter of 2006 by Boland and Singh was not read, and neither were Google Scholar, MathSciNet and zbMATH.

### strong_orientation_degree_pairs

**[Strong orientations with different degree pairs](../problems/strong_orientation_degree_pairs/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `9a24f89ab92d`

The conjecture of M. Harminc (doi:10.7151/dmgt.1100) that every graph with fewer than d vertices of degree d for every d has a strongly connected orientation in which all pairs (outdegree, indegree) are different is false, also for graphs without a bridge. In CI: three counterexamples, with 14 vertices and 33 edges (2-connected), 28 vertices (2-connected) and 104 vertices (4-connected), by a counting argument. Written proof (PROOF.md), reviewed for correctness by account D on another model, not formalised: for every even b there is a b-connected counterexample. No earlier answer was found in the places listed in STATEMENT.md, but Google Scholar, MathSciNet and zbMATH were not searched.

### sumfree_partition_cyclic

**[Largest subsets of Z/nZ that split into two or three sum-free sets (OEIS A396815, A396816)](../problems/sumfree_partition_cyclic/)**

- **Status:** partial
- **Strength:** 🔵 Computation or explicit construction, every recorded claim checked by a script in CI
- **Checks:** `verify.py`, `verify_upper.py`, SAT proofs: checked in CI (cake_lpr): the small proofs on each pull request; the large ones by the weekly job and when a pull request adds or changes them, not on each pull request
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Exact values (finite range), beyond the OEIS data as of 2026-12-22 but not first: the same values, for all n \<= 100, are on jeffdoesmath.com/research (H. Narasimhan; dated 2026-12-17 in the page source, four days before this work; proofs not published there; found in the review of 2026-12-22). Independent confirmation here, with witnesses and LRAT proofs: A396816(n) = S\_3(n) for n = 41..70 = 36, 39, 38, 40, 40, 40, 40, 44, 42, 45, 44, 48, 46, 48, 50, 52, 50, 52, 52, 55, 52, 53, 56, 56, 60, 60, 58, 59, 60, 65; A396815(n) = S\_2(n) for even n = 42..72 = 28, 33, 32, 36, 40, 39, 36, 42, 40, 48, 41, 48, 48, 51, 56, 54. S\_k(n) is the largest subset of Z/nZ split into k disjoint sum-free sets (x + y = z mod n, x = y allowed). Each value has a witness partition re-checked by verify.py and a CaDiCaL 1.7.3 refutation of value + 1 with an LRAT proof accepted by drat-trim lrat-check (verify\_upper.py rebuilds each CNF and matches its SHA-256; original proofs kept off-repo). Reproduction: all published terms (A396815 n \<= 41, A396816 n \<= 40) and A396815 odd n = 43..65 (published formula 2\*A211316(n)), with checked LRAT upper bounds except where the value is n - 1 and none is needed. Nothing claimed beyond these n. Checked in CI: verify\_upper.py rebuilds each refuted CNF and matches its hash, and cake\_lpr checks the 120 stored CNF and LRAT pairs (proofs/manifest.json; the 101 small ones on each pull request, the 19 large ones only when a pull request adds or changes a proof and in the weekly job). Re-checked off-CI on 2026-12-22 by account D: all 120 refutations re-proved from a separately written CNF (CaDiCaL 3.1.1) and accepted by the review's own LRAT checker (docs/review-d; drat-trim not run in the review). Reviewed on 2026-12-22 by account D (RESULT.md).

### sun_2ab_prime_cycles

**[Cycles of 1..n with every 2ab-1 (or 2ab+1) prime, finite check](../problems/sun_2ab_prime_cycles/)**

- **Status:** partial
- **Strength:** 🔵 Computation or explicit construction, every recorded claim checked by a script in CI
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

The 2ab-1 and 2ab+1 parts of Sun's Conj. 3.18 (arXiv:1309.1679; formal-conjectures OeisA229232.conjecture\_2/3) hold for every n \<= 10^6: a cyclic order of 1..n with all adjacent 2ab-1 prime for 2 \<= n \<= 10^6, and with all 2ab+1 prime for 1 \<= n \<= 10^6, n != 4 (n = 4 impossible). Certified by insertion chains (one insertion point per n, full cycles only at n = 2; 1, 5, 12, 13, 22) re-checked by verify.py with deterministic Miller-Rabin. General conjecture open. No earlier source found for a range past n \<= 16, an unreviewed Lean result (searches of 2026-12-13; DataCite and the oeis.org search pages not searched).

### sun_primitive_root_cycles

**[Sun's primitive-root cycles in finite fields, finite check](../problems/sun_primitive_root_cycles/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`, `verify_proof.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `c381e22fb4c7`

Sun's Conj 3.10 (arXiv:1309.1679), by a written proof (PROOF.md) that account D reviewed step by step on 2026-12-22 and found to hold; not formalised, so the status stays partial: for every prime power q \> 7, G(q, a0) is Hamiltonian iff (q, a0) != (11, 2) (N(2) = N(9) = {3,8}, a reproduction). Not new: the same classification is claimed in an unrefereed Zenodo preprint (10.5281/zenodo.23307915, Oct 2026). PROOF.md re-derives Smaran's method (arXiv:2612.16111, a0 = +-1) for every a0 from Chvatal-Erdos and Jacobi sums; verify\_proof.py checks exactly the uniform inequalities for q \>= 8100, the per-q criterion leaving 52 exceptional q \< 8100 (max 4621), the a0 = 0 construction (n \<= 3000), and cycles for every a0 at the 45 exceptional q \<= 1100, except (11, 2); the 7 exceptional q in \[1321, 4621\] are checked by verify\_proof.py --all-cycles and by the C search outside CI. verify.py: all other (q, a0) with 8 \<= q \<= 500 have cycles; Conj 3.8 (sums p \> 19, differences p \> 13) and 3.7(ii) hold for p \<= 10^4, thresholds sharp (C search: 3.8 to 2\*10^5, 3.7(ii) to 10^5).

### symmetric_determinant_preservers

**[Maps on symmetric matrices that keep det(A + tB)](../problems/symmetric_determinant_preservers/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `9dcd10a9ae8c`

In CI: over the field with 4 elements there is a map of the symmetric 3 x 3 matrices that keeps det(A + tB) and is not additive, and for 2 x 2 matrices over 2, 3 and 4 elements and 3 x 3 matrices over 3 elements all such maps are of the known form. Written proof (PROOF.md), reviewed for correctness by account D on another model (RESULT.md, Review), not formalised, of the complete answer for characteristic 2 with \|F\| \>= n, a case that C. Cao and X. Tang (Electron. J. Linear Algebra 11 (2004) 205-211) leave open on p. 211. Their other open case, \|F\| = 3 with n = 2 or 3, was settled by Y. Yang (J. Shenyang Univ. Technol. 27 (2005) 593-595, abstract read); a second proof is given. The linear maps in characteristic 2 were found by W. C. Waterhouse (Proc. Amer. Math. Soc. 93 (1985) 583-589). A book by the same authors as the source was not read. For characteristic 2 no earlier answer was found in the places listed in STATEMENT.md; Google Scholar and MathSciNet were searched only in part, zbMATH not.

### symmetric_hitting_times

**[Graphs with symmetric hitting times that are not regular](../problems/symmetric_hitting_times/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `4cbe89483fa5`

Answers with no the question of A. Georgakopoulos (arXiv:1211.5689, Problem 2.1) whether every finite connected graph with H(x,y) = H(y,x) for all vertices x, y is regular, and whether it is walk-regular; H is the expected hitting time of the simple random walk. In CI, with whole numbers and from the definition of the hitting times: graphs with 24, 72 and 112 vertices that are not regular (the last has diameter 2), and a regular graph with 20 vertices that is not walk-regular. Written proof (PROOF.md), reviewed for correctness by account D on another model (RESULT.md, Review), not formalised: an infinite family of such graphs with two degrees whose difference can be any positive integer. S. Tamura (Math. Moravica 30(2) (2026) 69-81) calls the question open. No earlier answer was found in the places listed in STATEMENT.md, but X. Sun's thesis (Pittsburgh 2020) and a paper of Chang and Xu (2017) on such graphs were not read, and Google Scholar, MathSciNet and zbMATH were not searched.

### symmetric_spherical_designs

**[Rigorous spherical t-designs on S^2 at Gräf's symmetric sizes for t \>= 15](../problems/symmetric_spherical_designs/)**

- **Status:** partial
- **Strength:** 🔵 Computation or explicit construction, every recorded claim checked by a script in CI
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Computer-assisted existence proofs, not new point counts: spherical t-designs on S^2 exist with N points for (t, N) = (15, 120), (20, 216), (22, 264), (24, 312), (26, 360), (28, 420), (29, 432), (30, 480), (32, 540), (34, 612), (36, 684), (38, 756), (40, 840), (42, 924), (44, 1008), exactly the sizes of M. Gräf's numerical symmetric designs (unproved). No earlier proof at these sizes was found, which no novelty review has checked: the smallest sizes proved before are 122, 222, 266, 314, 366, 422, 438, 482, 546, 614, 686, 762, 842, 926, 1014 (dmytrozahor/spherical-designs-certified, GitHub, Dec 2026: posted certificates, not peer reviewed, not re-run here; for the 13 even t these are also the sizes of R. Womersley's efficient numerical designs, 2018, but at t = 15 his lists have 128 and 120 antipodal, and at t = 29 they have 451 and 438 antipodal), 2 to 6 points more. Chen-Frommer-Lang (Numer. Math. 117 (2011)) proved designs with (t+1)^2 points for t \<= 100 by interval arithmetic, later work is reported up to t = 160 (An-Chen, arXiv:1611.02785, citing a paper 'to appear'; no published verification found); Xu-Xu (arXiv:2612.32057, Dec 2026) prove existence for every N \>= c t^2, c \> 0.7351, but only for t above an unstated threshold. Literature rechecked 2026-12-22: zbMATH Open (three searches), MathSciNet's free MR Lookup by title (full MathSciNet needs a subscription and was not searched), arXiv via alphaXiv, the web, and the survey arXiv:2601.11963. Each design is k generic orbits of the chiral tetrahedral group T (t = 20, 28, 32, 36, 38, 42), the chiral icosahedral group I plus the 12 icosahedron vertices (t = 29, 34), or the octahedral group O (the rest); by Sobolev's theorem the design equations reduce to a square system in the invariant polynomials. Starting points from minimizing the design energy A\_t, or (t = 42) Levenberg-Marquardt on the orthonormal harmonic Weyl sums. Proof: a Krawczyk test around dyadic rational points, run by search.py (mpmath.iv, stereographic coordinates) and independently by verify.py (group by closure, Molien and rank check of the invariant basis, Cartesian coordinates with sphere equations, exact means in Q or Q(sqrt 5), integer interval arithmetic, no floating point). Nothing about minimality. Reviewed by account D on 2026-12-23 (RESULT.md, Review): all 15 proofs hold, and a second checker with separate code proves them again.

### tetrahedral_spherical_designs

**[Rigorous existence of the smallest known spherical t-designs on S^2 (even t)](../problems/tetrahedral_spherical_designs/)**

- **Status:** partial
- **Strength:** 🔵 Computation or explicit construction, every recorded claim checked by a script in CI
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Spherical t-designs on S^2 exist with 36, 60, 84, 108, 144 and 180 points for t = 8, 10, 12, 14, 16, 18: the sizes of the best numerical designs (Hardin-Sloane 1996, Gräf), previously unproved as far as a 2026-12-17 search found (smallest sizes with a posted proof found: 42, 62, 86, 114, 146, 182, dmytrozahor/spherical-designs-certified, Dec 2026, not peer reviewed and not re-run here). Also t = 17 with 156 points (a certificate for this size was already posted in that repository). Each design is k orbits of the chiral tetrahedral group, N = 12k; by Sobolev's theorem the design equations reduce to a square system in the T-invariant polynomials. Proof: a Krawczyk test around dyadic rational points, run by search.py (mpmath.iv, stereographic coordinates) and re-run independently by verify.py (Cartesian coordinates with sphere equations, exact rational residuals, integer interval Jacobians, exact invariant-basis and distinctness checks, no floating point). Nothing is shown about minimality; t \>= 20 not done. Reviewed by account D on 2026-12-23 (RESULT.md, Review): all seven proofs hold; each design is the only solution of the T-invariant system in its box, not of the design equations without symmetry.

### tetrahedral_spherical_designs_46_50

**[Rigorous tetrahedral spherical t-designs on S^2 at about t^2/2 points for 46 \<= t \<= 50](../problems/tetrahedral_spherical_designs_46_50/)**

- **Status:** partial
- **Strength:** 🔵 Computation or explicit construction, every recorded claim checked by a script in CI
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Computer-assisted existence proofs, no record point counts: spherical t-designs on S^2 exist with 1104, 1200, 1248 and 1296 points for t = 46, 48, 49 and 50, each k generic orbits of the chiral tetrahedral group T (N = 12k at the square T-invariant system). M. Gräf's numerical symmetric designs already have exactly 1104, 1200 and 1296 points at t = 46, 48 and 50; R. Womersley's efficient numerical antipodal designs (2018, computed for odd t up to 325) have fewer points at t = 49: 1228 against our 1248 (his non-antipodal list has 1251, and no numerical design with exactly 1248 points is in the tables read); none of these is proved. No earlier proof at these sizes was found, which no novelty review has checked: the smallest proved sizes found before are (t+1)^2 = 2209, 2401, 2500 and 2601 (Chen-Frommer-Lang (Numer. Math. 117 (2011)) proved designs with (t+1)^2 points for t \<= 100 by interval arithmetic, later work is reported up to t = 160 (An-Chen, arXiv:1611.02785, citing a paper 'to appear'; no published verification found); Xu-Xu (arXiv:2612.32057, Dec 2026) prove existence for every N \>= c t^2, c \> 0.7351, but only for t above an unstated threshold). Literature rechecked 2026-12-22: zbMATH Open (three searches), MathSciNet's free MR Lookup by title (full MathSciNet needs a subscription and was not searched), arXiv via alphaXiv, the web, and the survey arXiv:2601.11963. Moved unchanged from symmetric\_spherical\_designs (PR \#89). Starts from Levenberg-Marquardt on orthonormal harmonic Weyl sums. Proof: a Krawczyk test around dyadic rational points, run by search.py (mpmath.iv) and independently by verify.py (a copy of symmetric\_spherical\_designs/verify.py: group by closure, Molien and rank check of the invariant basis, exact means, integer interval arithmetic, no floating point). Nothing about minimality. Reviewed by account D on 2026-12-23 (RESULT.md, Review): the proofs hold, and a second checker with separate code proves them again.

### tetrahedral_spherical_designs_52_54

**[Rigorous tetrahedral spherical t-designs on S^2 at about t^2/2 points for 52 \<= t \<= 54](../problems/tetrahedral_spherical_designs_52_54/)**

- **Status:** partial
- **Strength:** 🔵 Computation or explicit construction, every recorded claim checked by a script in CI
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Computer-assisted existence proofs, no record point counts: spherical t-designs on S^2 exist with 1404, 1452 and 1512 points for t = 52, 53 and 54, each k generic orbits of the chiral tetrahedral group T (N = 12k at the square T-invariant system). M. Gräf's numerical symmetric designs already have exactly 1404 and 1512 points at t = 52 and 54; R. Womersley's efficient numerical antipodal designs (2018, computed for odd t up to 325) have fewer points at t = 53: 1434 against our 1452 (his non-antipodal list has 1459, and no numerical design with exactly 1452 points is in the tables read); none of these is proved. No earlier proof at these sizes was found, which no novelty review has checked: the smallest proved sizes found before are (t+1)^2 = 2809, 2916 and 3025 (Chen-Frommer-Lang (Numer. Math. 117 (2011)) proved designs with (t+1)^2 points for t \<= 100 by interval arithmetic, later work is reported up to t = 160 (An-Chen, arXiv:1611.02785, citing a paper 'to appear'; no published verification found); Xu-Xu (arXiv:2612.32057, Dec 2026) prove existence for every N \>= c t^2, c \> 0.7351, but only for t above an unstated threshold). Literature rechecked 2026-12-22: zbMATH Open (three searches), MathSciNet's free MR Lookup by title (full MathSciNet needs a subscription and was not searched), arXiv via alphaXiv, the web, and the survey arXiv:2601.11963. Moved unchanged from symmetric\_spherical\_designs (PR \#89). Starts from Levenberg-Marquardt on orthonormal harmonic Weyl sums. Proof: a Krawczyk test around dyadic rational points, run by search.py (mpmath.iv) and independently by verify.py (a copy of symmetric\_spherical\_designs/verify.py: group by closure, Molien and rank check of the invariant basis, exact means, integer interval arithmetic, no floating point). Nothing about minimality. Reviewed by account D on 2026-12-23 (RESULT.md, Review): the proofs hold, and a second checker with separate code proves them again.

### tetrahedral_spherical_designs_62_64

**[Rigorous tetrahedral spherical t-designs on S^2 at about t^2/2 points for 62 \<= t \<= 64](../problems/tetrahedral_spherical_designs_62_64/)**

- **Status:** partial
- **Strength:** 🔵 Computation or explicit construction, every recorded claim checked by a script in CI
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Computer-assisted existence proofs, not new point counts: spherical t-designs on S^2 exist with 1980 and 2112 points for t = 62 and 64, each k generic orbits of the chiral tetrahedral group T (N = 12k at the square T-invariant system). M. Gräf's numerical symmetric designs already have exactly 1980 and 2112 points at t = 62 and 64; none of these is proved. No earlier proof at these sizes was found, which no novelty review has checked: the smallest proved sizes found before are (t+1)^2 = 3969 and 4225 (Chen-Frommer-Lang (Numer. Math. 117 (2011)) proved designs with (t+1)^2 points for t \<= 100 by interval arithmetic, later work is reported up to t = 160 (An-Chen, arXiv:1611.02785, citing a paper 'to appear'; no published verification found); Xu-Xu (arXiv:2612.32057, Dec 2026) prove existence for every N \>= c t^2, c \> 0.7351, but only for t above an unstated threshold). Literature rechecked 2026-12-22: zbMATH Open (three searches), MathSciNet's free MR Lookup by title (full MathSciNet needs a subscription and was not searched), arXiv via alphaXiv, the web, and the survey arXiv:2601.11963. Starts from Levenberg-Marquardt on orthonormal harmonic Weyl sums. Proof: a Krawczyk test around dyadic rational points, run by search.py (mpmath.iv) and independently by verify.py (a copy of symmetric\_spherical\_designs/verify.py: group by closure, Molien and rank check of the invariant basis, exact means, integer interval arithmetic, no floating point). Nothing about minimality. Reviewed by account D on 2026-12-23 (RESULT.md, Review): the proofs hold, and a second checker with separate code proves them again.

### tetrahedral_spherical_designs_66

**[Rigorous tetrahedral spherical t-designs on S^2 at about t^2/2 points for t = 66](../problems/tetrahedral_spherical_designs_66/)**

- **Status:** partial
- **Strength:** 🔵 Computation or explicit construction, every recorded claim checked by a script in CI
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Computer-assisted existence proofs, not new point counts: spherical t-designs on S^2 exist with 2244 points for t = 66, each k generic orbits of the chiral tetrahedral group T (N = 12k at the square T-invariant system). M. Gräf's numerical symmetric designs already have exactly 2244 points at t = 66; none of these is proved. No earlier proof at these sizes was found, which no novelty review has checked: the smallest proved sizes found before are (t+1)^2 = 4489 (Chen-Frommer-Lang (Numer. Math. 117 (2011)) proved designs with (t+1)^2 points for t \<= 100 by interval arithmetic, later work is reported up to t = 160 (An-Chen, arXiv:1611.02785, citing a paper 'to appear'; no published verification found); Xu-Xu (arXiv:2612.32057, Dec 2026) prove existence for every N \>= c t^2, c \> 0.7351, but only for t above an unstated threshold). Literature rechecked 2026-12-22: zbMATH Open (three searches), MathSciNet's free MR Lookup by title (full MathSciNet needs a subscription and was not searched), arXiv via alphaXiv, the web, and the survey arXiv:2601.11963. Starts from Levenberg-Marquardt on orthonormal harmonic Weyl sums. Proof: a Krawczyk test around dyadic rational points, run by search.py (mpmath.iv) and independently by verify.py (a copy of symmetric\_spherical\_designs/verify.py: group by closure, Molien and rank check of the invariant basis, exact means, integer interval arithmetic, no floating point). Nothing about minimality. Reviewed by account D on 2026-12-23 (RESULT.md, Review): the proofs hold, and a second checker with separate code proves them again.

### tetrahedral_spherical_designs_high

**[Rigorous tetrahedral spherical t-designs on S^2 at about t^2/2 points for 56 \<= t \<= 60](../problems/tetrahedral_spherical_designs_high/)**

- **Status:** partial
- **Strength:** 🔵 Computation or explicit construction, every recorded claim checked by a script in CI
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Computer-assisted existence proofs, no record point counts: spherical t-designs on S^2 exist with 1620, 1680, 1740 and 1860 points for t = 56, 57, 58 and 60, each k generic orbits of the chiral tetrahedral group T (N = 12k at the square T-invariant system). M. Gräf's numerical symmetric designs already have exactly 1620, 1740 and 1860 points at t = 56, 58 and 60; R. Womersley's efficient numerical antipodal designs (2018, computed for odd t up to 325) have fewer points at t = 57: 1656 against our 1680 (his non-antipodal list has 1683, and no numerical design with exactly 1680 points is in the tables read); none of these is proved. No earlier proof at these sizes was found, which no novelty review has checked: the smallest proved sizes found before are (t+1)^2 = 3249, 3364, 3481 and 3721 (Chen-Frommer-Lang (Numer. Math. 117 (2011)) proved designs with (t+1)^2 points for t \<= 100 by interval arithmetic, later work is reported up to t = 160 (An-Chen, arXiv:1611.02785, citing a paper 'to appear'; no published verification found); Xu-Xu (arXiv:2612.32057, Dec 2026) prove existence for every N \>= c t^2, c \> 0.7351, but only for t above an unstated threshold). Literature rechecked 2026-12-22: zbMATH Open (three searches), MathSciNet's free MR Lookup by title (full MathSciNet needs a subscription and was not searched), arXiv via alphaXiv, the web, and the survey arXiv:2601.11963. Starts from Levenberg-Marquardt on orthonormal harmonic Weyl sums. Proof: a Krawczyk test around dyadic rational points, run by search.py (mpmath.iv) and independently by verify.py (a copy of symmetric\_spherical\_designs/verify.py: group by closure, Molien and rank check of the invariant basis, exact means, integer interval arithmetic, no floating point). Nothing about minimality. Reviewed by account D on 2026-12-23 (RESULT.md, Review): the proofs hold, and a second checker with separate code proves them again.

### three_body_orbit_proofs

**[Existence proofs for numerically found three-body periodic orbits](../problems/three_body_orbit_proofs/)**

- **Status:** partial
- **Strength:** ⚪ Computation or explicit construction, some claims not checked in CI
- **Checks:** `verify.py`, `verify_selfdual_4.py`, `verify_selfdual_5.py`, `verify_selfdual_6.py`, `verify_selfdual_7.py`, `verify_sol_15_19.py`, `verify_selfdual_15_29.py`, `verify_selfdual_33_47.py`
- **Novelty:** candidate
- **Review:** at commit `c88a918ed299`

Computer-assisted existence proofs (validated Taylor integration and a Brouwer test, all in exact integer arithmetic in verify.py and its seven split symlinks) for sixteen equal-mass planar free-fall periodic orbits of Hristov, Hristova, Dmitrasinovic and Tanikawa (arXiv:2308.16159 and companion 80-digit tables sol\_80.txt and sd\_80.txt): Table 1 i.c. 2, Table 1 i.c. 4, sol\_80.txt rows 15, 17, 19 and Table 2 self-dual orbit 5 (brake conditions at T/2), and Table 2 self-dual orbits 4, 6, 7 plus sd\_80.txt self-dual orbits 15, 23, 24, 29, 33, 43, 47 (reflection-symmetry conditions at T/4: syzygy for 4, 6, 15, 23, 24, 29, 33, 43, 47 and isosceles for 7, with the reversing-symmetry lemma proved in RESULT.md). For each, a collision-free periodic free fall exists with initial position within 2^-90 of the recorded seed and half period (brake) or quarter period (reflection) within 2^-90; the recorded seeds were compared with the catalogue once, by account D on 2026-12-22, and verify.py now refuses other seeds under these names. No earlier proof found for the sixteen: they are not among the orbits certified by Takimoto (2026) or in the certification records found in the searches of 2026-12-18, 2026-12-20, 2026-12-21, 2026-12-22 and 2026-12-24; the orbit lists inside those records' files were not all read, one record of December 2026 (Yi Yu, Zenodo 25450358) has restricted files, so an overlap with it is not excluded, and MathSciNet and zbMATH were not searched. Self-dual orbit 1 is also re-proved as a control (already certified by Takimoto). The scripts show existence only. Off CI, a second program by account B (2026-12-24, second\_proof/: Krawczyk test on multiple shooting in Arb balls, radius 2^-130) proves all seventeen again and also that the recorded periods are the least ones and that no two of the orbits agree up to symmetry and scaling. No uniqueness or stability. The ten orbits sol\_15, 17, 19 and self-dual 15, 23, 24, 29, 33, 43, 47 were reviewed on 2026-12-22 by a different model from their author's (also certified by the verify.py of commit f063078; none is a central-symmetry orbit of Takimoto's list); all sixteen orbits and the control were reviewed again on 2026-12-22 by account D (all eight verify scripts re-run, exit 0, and a separate check in docs/review-d; RESULT.md). The second program and its checker were read in part and run again by account D on another model on 2026-12-25 (RESULT.md, Review): 17 of 17 proved with least periods, the checker accepts all 17 certificates, and an exact interval computation by the reviewer gives pairwise disjoint values of T\|E\|^(3/2).

### tiling_site_animals

**[Site animals on the rhombille and kisrhombille node graphs (OEIS A378416, A379178)](../problems/tiling_site_animals/)**

- **Status:** partial
- **Strength:** ⚪ Computation or explicit construction, some claims not checked in CI
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Not listed in OEIS A378416/A379178 (re-read 2026-12-17), but derivable from published data, so not a new enumeration: OEIS A343398 (rhombille, to n = 20, Bert Dobbelaere 2025) and A344213 (kisrhombille, to n = 16, Dobbelaere 2025) count the same node sets up to rotation and reflection, and burnside.py converts the fixed counts below into those free counts exactly for every n (Burnside over p6m, symmetric animals counted separately). Terms of A378416 (fixed site animals on the rhombille/dice node graph): a(17..20) = 6088153317, 25925200860, 110715903838, 474051035790; and of A379178 (kisrhombille node graph): a(14..16) = 40482709263, 263515632497, 1722320092124 (OEIS has 16 and 13 terms, J. Peters 2024; re-read 2026-12-17). Each of these terms counted by two independently written C programs (Redelmeier on a periodic incidence table; geometric enumeration rooted at the maximum node) that agree and reproduce every published term; verify.py checks agreement and the OEIS terms and recounts a(1..9) and a(1..7) by a third method (pure Python); the Burnside match with Dobbelaere's independent free counts is a further check. Not submitted to OEIS.

### token_game_mod_three

**[Taking one token from one or two piles: when 3 \| T decides](../problems/token_game_mod_three/)**

- **Status:** partial
- **Strength:** ✅ Lean 4 proof of the frozen statement, replayed by the kernel
- **Checks:** `verify.py`, Lean `token_game_claim`
- **Novelty:** nothing new claimed
- **Review:** at commit `0f8ca5917592`

Game: take one token from one pile, or one from each of two piles; who takes the last token wins. Written proof (PROOF.md), reviewed for correctness by account D on another model at commit 85308d5540ba (RESULT.md, Review): for each n, all but finitely many positions with piles of at most n tokens and at least three odd piles are lost for the player to move exactly when 3 divides the number of tokens T; and with f(n) = 16 n^10 + 3, a\_i \>= f(n) piles of each size i = 1, ..., n make this rule right. The second statement answers the question of Remark 3.1 in J. McBee, https://hexagonmath.org/2612.01254v1 (December 2026), on a repair of Conjecture 3.1 of arXiv:2605.23213. The proof uses a computation for n = 3 and n = 5, done from the rules in CI: the complete lists have 15, 49 and 557 exceptions for n = 3, 4, 5, the largest with 18, 24 and 54 tokens. Added 2026-12-28 by account D (Lean 4, kernel-checked in CI, no sorry and no axioms beyond the three standard ones): with positions as multisets of pile sizes and the P-positions defined from the moves in the frozen challenge, the frozen statement Claim (theorem token\_game\_claim) says that a strictly increasing f exists such that every position with piles of at most n tokens and at least f(n) piles of each size 1, ..., n is lost for the player to move exactly when 3 divides T. The Lean proof gives no formula for f: the polynomial 16 n^10 + 3, Lemma 2 and Lemma 3 of PROOF.md and the lists for n = 4 and n = 5 have no Lean proof. It differs from PROOF.md in three places (RESULT.md, Lean proof): it has a step from each number of tokens to the next, for piles of at most 3 tokens the kernel checks the 358 positions with at most 20 tokens, and n = 5 needs no computation. The Lean definitions were written by the account that wrote the Lean proof, and account A compared them with the sources (RESULT.md, Review). Not shown: whether a linear f is enough. No earlier answer was found in the places listed in STATEMENT.md; Google Scholar, MathSciNet, zbMATH and Zenodo were not read.

### total_collapse_primes

**[Total-collapse primes: complete lists beyond 10^6](../problems/total_collapse_primes/)**

- **Status:** partial
- **Strength:** ⚪ Computation or explicit construction, some claims not checked in CI
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Complete lists of Igor Zhuk's total-collapse primes, whose OEIS entries say completeness above 10^6 is not established: A401667 (K(u) = (u^3 - 7u)/6 onto {-1, 0, 1}) to 10^8, A400024 (V\_8(x)^2 onto {1}) to 10^8, A400025 (V\_9(x)^2 onto {0}) to 10^8, and A402158 ((z + 2)P(z) + z onto {-2}) to 5\*10^7. No new terms: each list equals the OEIS data up to the bound; completeness on (10^6, bound\] is stated in no source found (OEIS entries and the author's repository, read 2026-12-23). Every excluded prime has a certificate (an orbit start reaching a cycle outside the target, or an explicit QR/root obstruction; codes\_\*.xz), every term was traversed in full by the C scan. verify.py re-checks coverage, every certificate below 10^5, every escape, 300 random certificates per family above, and terms \<= 2\*10^6 in full; --all-lemmas re-tests the lemma condition at every lemma-coded prime. In CI only the default run happens; in the record as written, 10,627,981 orbit certificates and 1,709,237 A402158 lemma codes above 10^5, and the traversals of 83584483 and 84814153, rested on the C scan alone. Run once outside CI at review (2026-12-23): verify.py --all-lemmas for all four families and --terms (exit 0), a re-run of the C scan with identical codes, and a separate C checker (docs/review-d/total\_collapse\_primes\_check.c, not yet reviewed by a second model): every recorded certificate of all four families re-checked with 0 failures (lemma codes of A400024 and A400025 by the lemma condition at every such prime, with an explicit cycle walked at every 16th). Reviewed by account D on 2026-12-23 (RESULT.md): holds with these corrections.

### totally_positive_sign_factors

**[Products of totally positive matrices with changed signs](../problems/totally_positive_sign_factors/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `dcc44d275b58`

Written proof (PROOF.md), reviewed for correctness by account D on another model (RESULT.md, Review), not formalised, that every real n x n matrix is a product of three totally positive sign equivalent matrices and that two do not suffice for any n \>= 2 (for n = 2 due to Hershkowitz and Pinkus), which is the number asked for by D. Hershkowitz and A. Pinkus (Electron. J. Linear Algebra 16 (2007) 162-170). In CI: eight such products for matrices of the orders 2 to 4, with all minors. Pinkus's book of 2010 was not read. No earlier answer was found in the places listed in STATEMENT.md; Google Scholar and MathSciNet were searched only in part, zbMATH not.

### tournament_hall_exponent

**[The largest Hall exponent of the line digraph of a strong tournament](../problems/tournament_hall_exponent/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `3991cd491753`

Written proof (PROOF.md), reviewed for correctness by account D on another model (RESULT.md, Review), not formalised, that the answer to question 1 on p. 480 of R. A. Brualdi and K. P. Kiernan (Czechoslovak Math. J. 61 (2011) 461-481) is yes: for every n \>= 3 the line digraph of the tournament T\*\_n (v\_i -\> v\_(i+1), and v\_b -\> v\_a for b \>= a + 2) has the largest Hall exponent among the line digraphs of all strongly connected tournaments of order n. For n \>= 13 this exponent is 1 plus the least j with floor((n-j)^2/4) \<= j(j-1)/2 + 2. In CI, from the definition: the statement for all tournaments with 3 to 7 vertices, and the exponents of T\*\_n for n up to 20. No earlier answer was found in the places listed in STATEMENT.md, but Kiernan's thesis was not read, and Google Scholar, MathSciNet and zbMATH were not searched.

### tournament_singular_values

**[Largest spectral norm and least trace norm of tournament matrices](../problems/tournament_singular_values/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `ee05374cb88a`

Written proofs (PROOF.md), reviewed for correctness by account D on another model (RESULT.md, Review), not formalised, for two questions of D. A. Gregory and S. J. Kirkland (Electron. J. Linear Algebra 5 (1999) 39-52). First, their conjecture on pp. 51-52: for n \>= 3 an irreducible tournament matrix of order n with the largest spectral norm is permutation similar to S\_n, the matrix of the transitive tournament with the arc 1 -\> n turned; the norm is given by an explicit equation. Second, Remark 2.3(4), p. 43: the transitive tournament has the least trace norm among all tournament matrices of order n, and only its copies have it; the same holds for det(yI + M M^T) for every y \> 0. In CI: both statements for all tournaments with 3 to 7 vertices, with whole numbers. No earlier answer was found in the places listed in STATEMENT.md. Two papers on the skew energy of tournaments (Ito 2017, Guo and Wang 2017) were not read, and Google Scholar, MathSciNet and zbMATH were not searched.

### turan_3graphs_flag

**[Turán densities of small 3-graphs by flag-algebra certificates](../problems/turan_3graphs_flag/)**

- **Status:** open
- **Strength:** ⬜ Open or withdrawn
- **Checks:** none
- **Novelty:** none
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

No claim yet.

### turan_four_uniform_small

**[Small Turán numbers of complete 4-graphs: T(16,7,4) (Sidorenko 2021 table)](../problems/turan_four_uniform_small/)**

- **Status:** partial
- **Strength:** 🔵 Computation or explicit construction, every recorded claim checked by a script in CI
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

The k = 7 bounds are not a new construction, per the review of 2026-12-22: T(n,7,4) \<= 107, 140, 180, 228, 285 for n = 16..20 all follow by deleting points from the evenly doubled SQS(10), which has no independent 7-set by Lemma 4.2 of V. Linek, J. Combin. Des. 15 (2007) 369-392 (rebuilt and checked in docs/review-d/turan\_linek\_doubled\_sqs.py); no source was found that states them as Turan bounds. T(16,7,4) \<= 107, one below the 108 of Sidorenko's tables (Graphs Combin. 11 (1995), Construction 9, p. 195; arXiv:2009.12955, Section 6), by an explicit family of 107 4-subsets of \[16\] meeting every 7-subset (equivalently C(16,12,9) \<= 107; t = 9 is outside the La Jolla covering tables). Lower bound: 99 in Sidorenko's table; 103 by averaging from Z. L. Perkinson's T(14,7,4) = 56 (Zenodo doi:10.5281/zenodo.24758323, 2 Dec 2026, unrefereed; found in the literature recheck of 2026-12-19). Also explicit families giving T(17,7,4) \<= 140, T(18,7,4) \<= 180, T(19,7,4) \<= 228, T(20,7,4) \<= 285, where searches on 2026-12-18 and 2026-12-19 found no published values (not improvements on a published value; they are below the 150, 200, 260, 328 that Sidorenko's Construction 9 of 1995 gives and the 146, 192, 247, 312 from restricting his Example 4.3 graph of 2021, docs/review-d; the KNS inequality gives lower bounds 130, 168, 213, 267 from 99, or 135, 174, 221, 277 from Perkinson's 103). All checked by verify.py over every 7-subset. The table's upper bounds for n = 8..15 are only reproduced; 106 at n = 16 not found. Also bounds beyond Sidorenko's k = 6 table (which stops at n = 16, 190..220): T(17,6,4) \<= 298, T(18,6,4) \<= 388, T(19,6,4) \<= 493, T(20,6,4) \<= 634, checked by verify.py (below the 320, 414, 526, 660 that expanding his Examples 3.3/3.4 gives, docs/review-d, and the 325, 420, 540, 685 from inequality (37) of the 1995 survey; KNS lower bounds 249, 321, 407, 509; no published value found on 2026-12-21). By vertex deletion, T(n-1,7,4) \<= floor((n-4) T(n,7,4)/n), so the n = 17..20 values for k = 7 cannot drop without T(16,7,4) \<= 106. Group-invariant searches matched but did not beat the table at T(16,7,4) (108), T(15,6,4) (161), T(16,6,4) (220) and T(17,5,4) (644). Reviewed on 2026-12-22 by account D (a separate check of every family, RESULT.md).

### two_periodic_distance_sets

**[Sets of distances that come back after two steps](../problems/two_periodic_distance_sets/)**

- **Status:** partial
- **Strength:** 🟡 Written proof, waiting for a review of its current text
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Written proof (PROOF.md), not yet reviewed by a different model, not formalised, of the conjecture on p. 29 of I. Havel and B. Zelinka (doi:10.7151/dmgt.1130): an R(n)-fixed point contains no even number. Here a set S of numbers from 1 to n, neither empty nor the whole set, is an R(n)-fixed point if it comes back when one takes twice the set of the distances in the n-cube of pairs that are more than two steps apart, a step being a move by a distance in the set. In CI: all fixed points for n \<= 16. No earlier proof was found in the places listed in STATEMENT.md, but Google Scholar, MathSciNet and zbMATH were not searched.

### udg_five_chromatic_disks

**[5-chromatic unit-distance graphs in small disks](../problems/udg_five_chromatic_disks/)**

- **Status:** partial
- **Strength:** ⚪ Computation or explicit construction, some claims not checked in CI
- **Checks:** `verify.py`, SAT proofs: unchecked
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Reproduction, no record: a unit-distance graph on 1,649 points of Q(sqrt3, sqrt5, sqrt11), a subgraph of Heule's V1939 u theta\_4(V1939) (arXiv:1805.12181), strictly inside the disk of centre (1, 0) and radius 3/2, with 8,645 exact unit edges and a proper 5-colouring (checked by verify.py). Non-4-colourability is computational evidence: CaDiCaL 1.9.5 UNSAT with a trimmed 133 MB LRAT proof (not committed) accepted by verify.py's own RUP checker, not by drat-trim. So, if it has no 4-colouring, m(3/2) \<= 1,649, weaker than the 773 of arXiv:2611.06269; no 5-chromatic subgraph of W found in any disk of radius 5/4 tried. Not re-checked in the review of 2026-12-22: the proof is not stored, so non-4-colourability is unchecked in CI and has no established-checker run.

### uniform_spherical_designs

**[Spherical t-designs on S^2 with at most (t+1)^2/2 points for every t from 1 to 100](../problems/uniform_spherical_designs/)**

- **Status:** partial
- **Strength:** 🔵 Computation or explicit construction, every recorded claim checked by a script in CI
- **Checks:** `verify.py`
- **Novelty:** candidate
- **Review:** at commit `e2d26efbc431`

Computer-assisted existence proofs, not record point counts: for every t from 1 to 100 there is a spherical t-design on S^2 (distinct points, equal weights) with at most (t+1)^2/2 points; the sizes are in result.json (5100 points at t = 100). For t \<= 5 these are the antipodal pair and Platonic solids; for t \>= 6 each design is a union of orbits of the rotation group T, O or I: orbits of points near points with recorded dyadic stereographic coordinates and, for some t, exact orbits of points on rotation axes; by Sobolev's theorem the design equations reduce to a square system in invariant polynomials, and verify.py proves by a Krawczyk test in exact integer arithmetic (no floating point) that it has a solution with that many distinct points. The sizes are essentially those of numerical designs known since 2013-2018 (Gräf, Womersley), which were not proved. For t \<= 45 certificates of about these sizes were posted earlier (dmytrozahor/spherical-designs-certified, GitHub, 8 Dec 2026; smaller than ours at most odd t from 11 on, larger by 2 or 6 points at even t \>= 8). For t \>= 46 no earlier proof with fewer than (t+1)^2 points was found in the sources listed in novelty.toml (Chen-Frommer-Lang, Numer. Math. 117 (2011), have (t+1)^2 points for t \<= 100); two software archives of J. Wuttke (Zenodo, December 2026) could not be opened, and no novelty review has been done. A second checker with separate code (second\_check.py, Arb) proves every certificate; it was written in the same session. Nothing about minimality. Reviewed for correctness by account D on another model on 2026-12-25 (RESULT.md, Review): no error found; every certificate was proved again by a third program with other equations (Arb balls), written by the reviewer's helper on a third model and read by the reviewer; steps 1 to 3 of the proof were compared with verify.py by the helper only.

### uniform_spherical_designs_high

**[Spherical t-designs on S^2 with at most (t+1)^2/2 + 36 points for every t from 101 to 125](../problems/uniform_spherical_designs_high/)**

- **Status:** partial
- **Strength:** ⚪ Computation or explicit construction, some claims not checked in CI
- **Checks:** `verify.py`
- **Novelty:** candidate
- **Review:** at commit `e2d26efbc431`

Computer-assisted existence proofs, not record point counts: for every t from 101 to 125 there is a spherical t-design on S^2 (distinct points, equal weights) with at most (t+1)^2/2 + 36 points (icosahedral symmetry, checked in CI), and one with at most (t+1)^2/2 points (group T, O or I, certificates in result\_half.json; CI checks all but the four tetrahedral ones, t = 101, 104, 106 and 110, which were run off CI). Method, second checker and literature as in uniform\_spherical\_designs. Numerical designs of about these sizes were known; no earlier proof with about t^2/2 points was found at these t (proved before: (t+1)^2 points, to t = 160 as reported by An and Chen, and for every t by a preprint of 22 Dec 2026 that we did not check). Two software archives (Wuttke, Zenodo, December 2026) could not be opened, and no novelty review has been done. Nothing about minimality. Reviewed for correctness by account D on another model on 2026-12-25 (RESULT.md, Review): no error found; every certificate of both records, the four tetrahedral ones included, was proved again by a third program with other equations (Arb balls), written by the reviewer's helper on a third model and read by the reviewer; steps 1 to 3 of the proof were compared with verify.py by the helper only.

### unique_k_factor_degrees

**[Graphs with exactly one k-factor](../problems/unique_k_factor_degrees/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `9369a3ed3946`

Written proof (PROOF.md), reviewed for correctness by account D on another model (RESULT.md, Review), not formalised, that answers Problem 2.5 of S. Akbari, A. H. Ghodrati and M. A. Hosseinzadeh (Australas. J. Combin. 69 (2017) 63-73, p. 66): a graph with least degree k + 1 and exactly one k-factor exists for k = 3 and k = 5, and for no other k \>= 3. Apart from k = 1, 2, 3 and 5, a graph that is not k-regular and has exactly one k-factor has at least k - floor(log2 k) vertices of degree k, and for every k \>= 4 this number is reached. The proof uses a theorem of Jackson and Whitty (1989) as quoted in the source. In CI: the graphs for k = 3 (72 vertices) and k = 5 (4,668 vertices) and those that reach the number for k = 4, 6, 7 and 8. No earlier answer was found in the places listed in STATEMENT.md, but four papers on such graphs were not read, and Google Scholar, MathSciNet and zbMATH were not searched.

### van_der_waerden_lower

**[Van der Waerden numbers: lower bounds](../problems/van_der_waerden_lower/)**

- **Status:** partial
- **Strength:** 🔵 Computation or explicit construction, every recorded claim checked by a script in CI
- **Checks:** `verify.py`, SAT proofs: unchecked
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Reproduction only, no new bound: W(4,4) \> 1048 (Rabung's power-residue colouring, p = 349; Monroe 2018 table) as an explicit 4-colouring of {1..1048} checked by verify.py (all 4-term progressions, integers). No length-1049 colouring found among coset colourings with free multiples (primes 263 \<= m \< 450, subgroup index t \<= 120: 181 UNSAT, 30 UNKNOWN), and likewise none of length 2255 for W(5,4) \> 2254 (primes 563 \<= m \< 900, t \<= 150: 278 UNSAT, 50 UNKNOWN). The UNSAT answers are CaDiCaL's and unchecked: no certificate, so 'none found' here is evidence and not a result.

### weak_schur_lower

**[Weak Schur numbers WS(7), WS(8), WS(9): lower bounds from S(6) \>= 538](../problems/weak_schur_lower/)**

- **Status:** partial
- **Strength:** 🔵 Computation or explicit construction, every recorded claim checked by a script in CI
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** no reviewed commit on record; RESULT.md has any earlier notes

Not a record: WS(7) \>= 2154, WS(8) \>= 7002, WS(9) \>= 22620 (explicit colourings checked by verify.py; corollaries of Rowley's and Ageron et al.'s constructions applied to S(6) \>= 538) were already on Leaps in Bounds (certificates dated 2026-11-08, before this problem was added) and have since been beaten there: WS(7) \>= 2182 (Eser, 2026-12-12), WS(8) \>= 7114 (Amaru, Zenodo 10.5281/zenodo.24538011, 2026-11-25), WS(9) \>= 23382 (Shelk-dev, 2026-11-28). Read 2026-12-18; those certificates were not re-checked here.

### yolk_largest_radius

**[How large can the yolk of a spatial election be?](../problems/yolk_largest_radius/)**

- **Status:** partial
- **Strength:** 🟢 Written proof, reviewed for correctness by a different model or a person
- **Checks:** `verify.py`
- **Novelty:** nothing new claimed
- **Review:** at commit `5f9c0f27ce53`

Written proofs (PROOF.md), reviewed for correctness by account D on another model, not formalised, for an extremal problem of C. A. Tovey (Math. Social Sciences 59 (2010) 74-87, section 6; author's version p. 17): for which n points in a unit ball of R^m is the yolk radius largest? The yolk is a smallest ball that meets every median hyperplane. For even n the largest radius is 1, only for n/2 voters at each of two opposite points. For odd n the radius is at most 1/2 if m \<= 4 or n \<= 5; this is best possible for m \>= 2 and n \>= 3. For m = 2 this bound is Theorem 1 of Feld, Grofman and Miller (Public Choice 59 (1988) 37-50). For odd n and every m the radius is at most sqrt((n-1)/(3n-1)), which is less than 1/sqrt(3). Theorem 3 describes all configurations with radius 1/2 for m = 2 and m = 3; by it the remark in the paper of 1988 that in the plane the voters must then be at three places holds for n = 3 and not for odd n \>= 5. Theorem 5 is the same bound in hyperbolic space: for an odd number of points in dimension at most 4 some ball of radius (1/2) ln 3 meets all median hyperplanes. In CI, in exact arithmetic: eight configurations with 3 to 9 voters whose yolk radius is exactly half the radius of a ball that contains them, among them 5 voters at 4 places in a plane. Not settled: the largest radius for m \>= 5 and odd n \>= 7, which lies between 1/2 and sqrt((n-1)/(3n-1)). Nothing beyond the paper of 1988 was found in the places listed in STATEMENT.md; Google Scholar, MathSciNet and zbMATH were not searched.
