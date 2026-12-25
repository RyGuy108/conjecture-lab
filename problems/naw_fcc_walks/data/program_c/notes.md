# Blind recount of neighbour-avoiding walks (bcc, fcc) by meet in the middle

Blind: no lab repository, no other folder, no record of the count was opened. OEIS could not be read
(oeis.org refused by the network, HTTP 403), so the comparison with the OEIS terms has to be made by the reader
of this file; terms up to bcc 11, fcc 10, sc 13 were instead checked against a plain brute-force program.

Files: naw_mitm.cpp (the counter), splits.sh (consistency tests), brute.cpp / brute.py (plain counts from the
definition), sq.cpp (square lattice, for residues), queue.sh (production), *.out / *.log (results).
Scratch and checkpoints: . Build: g++ -O3 -march=native (needs AVX512 VPOPCNTDQ).

## 1. Counting identity
Definition: w_0=0,...,w_n distinct, |i-j|=1 => w_i ~ w_j, |i-j|>1 => w_i, w_j not adjacent. N[v] = v and its
neighbours; for a walk A from 0, A' = its sites other than 0.

Lemma 1. For p,q >= 1, a(p+q) = number of ordered pairs (A,B), A a NAW of length p, B a NAW of length q, both
from 0, with no a in A', b in B' equal or adjacent (that is, N[A'] and B' disjoint).
Proof. Given w put a_i = w_{p-i}-w_p, b_j = w_{p+j}-w_p. This is a bijection from walks of length p+q (up to the
translation that puts w_0 at 0) to pairs of walks from 0. A pair of indices of w lies in [0,p], or in [p,p+q], or
is (p-i,p+j) with i,j >= 1. The first two kinds of condition say exactly that A and B are NAWs. For the third kind
the index difference is i+j >= 2, so the condition is always "not equal and not adjacent". QED.
The case i=j=1 is included: on fcc a_1 and b_1 can be adjacent (triangle 0,a_1,b_1), which must be refused; on
bcc and sc (bipartite) two neighbours of 0 are never adjacent, so there it only says a_1 != b_1.

## 2. Bit-parallel evaluation
B-walks are split by their first r steps P. For one P the q-step continuations are numbered 0..m-1 (any order), and
for each site s, F(s) = set of numbers l such that s is in N[b_j] for some r<j<=q of continuation l.
For an A-walk that avoids N[P'], the number of compatible B in the block is m - |union of F(a_i)|.
All A-walks are visited in depth-first order of a stored tree; the surviving set is a bit vector per depth.
The code generates walks with occ[t] = number of walk vertices v with t in N[v]; stepping from end e to neighbour t
is legal iff occ[t] = 1 (only e itself).

Lemma 2 (orbits). G = point group, 48 elements, permutes lattice, NAWs and compatible pairs. So for fixed set of
B closed under G, the sum over A in one G-orbit is constant times orbit size. The tree holds the lexicographically
least walk of each orbit (prefixes of least walks are least, so it is a tree) with weight 48/|stabiliser|.

Lemma 3 (mirror, q=p). c(A) = orbit number of the first r steps of A. Pairs (A,B)->(B,A) maps compatible pairs to
compatible pairs, so a(2p) = #{c(A)=c(B)} + 2 #{c(A)<c(B)}. For given c the set of B is closed under G, so Lemma 2
still applies.
Lemma 3' (mirror, q=p+1). Split a walk of length 2p+1 at vertex p; B = (b_1, then B~ = b_1..b_{p+1} seen from b_1, length p).
Reversing the walk exchanges A and B~. Same formula with c(A), c(B~), c = orbit number of the first r-1 steps.

Lemma 4 (skipping). If no site within p-d steps of the end of a depth-d prefix is in N[P'] or has F != {}, every
completion has the same surviving set; the code multiplies by the number of completions (weighted).

## 3. Would a length-doubling formula (Schram-Barkema-Bisseling) help?
Exact identity, from sum_{S subset X} (-1)^|S| = [X empty] with X = N[A'] n B':
   a(p+q) = sum_S (-1)^|S| x_p(S) y_q(S),  x_p(S) = #{A : S in N[A']},  y_q(S) = #{B : S in B'}.
It is correct but, unlike the self-avoiding case, not symmetric: for B there are 2^q sets S, for A there are the
subsets of N[A'] (about 50-90 sites at p=10), of which one needs all that also lie in some B'. Equality of sites need
be tested only at the join: if a_i=b_j with i>=2 then a_{i-1} is adjacent to b_j; so X can be cut to adjacencies
plus the single condition a_1 != b_1, which lowers the cost only by a small factor.
Cost (an estimate, not a proof that nothing better exists): the y side alone needs a(n) 2^n/48 table updates with
random access, about 1e11 for bcc n=12, similar to the WHOLE cost of the bit-parallel count at n=12, and the x side
is larger by a factor that grows like c^n, c>1. So I found no length-doubling formula that pays at these lengths.
The bit-parallel pairing costs ~ a(n)^2/(48*2*512) word operations for a(2n), further cut by pruning, Lemma 4 and
sparse F: in practice minutes for bcc 22 and fcc 20.

## 4. Residue check
A walk with non-trivial stabiliser lies in a mirror plane. Let s(n) be the NAW count on the square lattice.
bcc: the only mirror planes holding steps are the 6 {110} planes, each a square-lattice graph; the 8 straight walks lie in 3 each:
     a(n) = 48K + 6(s(n)-4) + 8.   As 8 | s(n)-4, a(n) = 8 mod 48 (n>=1).
fcc: only the 3 {100} planes (square lattice); non-straight walks in them have stabiliser of order 2 (orbit 24), the 12 straight walks form one orbit:
     a(n) = 48K + 3(s(n)-4) + 12.
sc:  a(n) = 48K + 3(s(n)-4) + 6.
(fcc straight walk along (1,1,0): one {100} plane and one {110} plane; the {110} plane holds no other fcc walk.)

## 5. Results (state: finished)
See results-table.txt: every term, residue test, ratio, and the runs that gave it. "8+9" = plain split p+q,
"8+9m" = split with the mirror symmetry (Lemma 3 / 3') and skipping (Lemma 4), "brute" = brute.cpp.
bcc a(17)..a(24): 5514055728440, 29605912267400, 158688978672872, 851192367077384, 4559262490817960,
  24435791659710584, 130809791633402744, 700617909862198088
fcc a(16)..a(21): 24724822825740, 161334270752988, 1052197410854820, 6859106457171372, 44694802811041260,
  291126925521870996
Two different splits (one without mirror/skipping) agree for bcc n<=23 and fcc n<=20
(mirror splits 7+7, 7+8, and bcc 8+8, were run last, by hand: they gave the table's bcc 14,15,16 and fcc 14,15). bcc a(24) and fcc a(21) rest on ONE run each, mirror split, plus residue test.
All runs use one program; the only independent code is the brute force (bcc n<=11, fcc n<=10, sc n<=13).
Residue test: WEAK here. The program multiplies each generic A-walk's count by 48, so an error there changes the total by a
multiple of 48 and passes; the test only covers the walks of low symmetry index. It would be a real test for a program
that does not use the symmetry group. The ratios a(n)/a(n-1) are smooth to about 1e-5, which excludes only gross errors.
To give bcc a(24) and fcc a(21) a second split: ./queue.sh "fcc 10 11 5 0" (est. 2-3 h), "bcc 11 13 7 0" (est. 4-6 h).
Not done: comparison with OEIS (site unreachable), fcc 22 (est. 3-5 h), bcc 25 (est. 7-9 h), one free core.
Rerun: ORDER=1 ./naw_mitm LATTICE p q r swap 0 1 CHECKPOINT ; e.g. bcc 9 9 4 1. ORDER only permutes bits.
An early version of Lemma 4's code was wrong (skipped past the end of a partial scan); splits.sh caught it before
any production run, and the fix (nd.next<=to) is in the saved source.
