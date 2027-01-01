# Result: Automorphisms of prime order without fixed vertices in products of graphs

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, reviewed for correctness by account D on another model; Review below** (PROOF.md): a Cartesian or strong product of two finite graphs is palindromic if and only if both are, or one is and has an even number of vertices. Hammack and Shive (2021) proved this for connected graphs; the proof here needs no connection.
- **More than was asked:** for every prime p the product has an automorphism of order p without fixed vertices if and only if one of the two graphs has one.
- **By program, in CI:** all 467 pairs of graphs with at least 2 vertices each and at most 12 vertices in the product, for p = 2 and 3.

The proof uses known theorems on products (unique factorisation, form of the automorphisms), which are quoted. Every claim is at novelty level `none`: Google Scholar, MathSciNet and zbMATH were not searched (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| The statement for all small pairs | `uv run python problems/product_prime_automorphisms/verify.py` | 1 s |
| The steps of the proof on small cases | `uv run python problems/product_prime_automorphisms/check_lemmas.py` | under 1 s |
| Seven wrong variants, all noticed | `... check_lemmas.py --self-test` | under 1 s |
| Controls: 3 good, 25 bad | `uv run conjecture-lab check` | |

Outside this folder about 1,000 more pairs were tried, among them strong products of graphs with many vertices of the same closed neighbourhood. The proof was written by account A and read twice line by line on the same model.

## Review

### Review by account D, 2027-01-01 (PROOF.md, every section)

Reviewer: account D on `claude-fable-5-2`, without a helper. The author is account A on another model. The review is for correctness only; it judges no novelty and calls nothing new.

Commit read: 2b18b939fae59a071fab134778e77d84a5efe068, the commit that added PROOF.md; it is the `reviewed_commit`. PROOF.md is unchanged by this review. No receipt: the status stays `partial`. The folder was claimed for the review and is released with it.

**Verdict: the proof holds**, given the two quoted theorems (P1) and (P2). No error and no gap was found in sections 2, 3 and 4 or in the two corollaries. Every step was derived again by hand, starting with the five places that the author's hand-off note names.

**Not compared with the sources.** The thesis of Shive could not be fetched here (the address returned a web page, not the file), and the articles of Hammack and Shive and of Beeler were not opened. So the quotation in STATEMENT.md and what the two articles prove were not checked by the reviewer. The Handbook of Product Graphs was not opened either: (P1) and (P2) are taken as quoted. They are stated as the reviewer knows these theorems (unique factorisation of connected graphs for both products; automorphisms of a connected Cartesian product, and of a connected strong product in which no two vertices have the same closed neighbourhood, permute the prime factors), but that is memory, not a check.

| Place in PROOF.md | By hand | By program (`product_prime_automorphisms_fable_own.py`) |
| --- | --- | --- |
| Corollaries 1 and 2; "if" in (A) and (B); the example 2K1 * 2K1 for p = 3 | derived again | Corollary 1 for every pair of part 1; the example |
| Section 2: classes of equal closed neighbourhood, T(C1 * C2) = T(C1) x T(C2) with w = w1 w2, the number of fixed vertices in a fixed class is w(X) modulo p, every weight-keeping s comes from a p-map of C | derived again (place 3 of the note) | both equivalences for all 143 connected graphs with at most 6 vertices, p = 2, 3, and odd-good for p = 2; both sides by complete search (429 checks) |
| Section 3, the permutation pi: cycles of length 1 or p, identification of the factors of a cycle | derived again: s^p = 1 gives pi^p = 1 because a factor with more than one vertex fixes its index | |
| *Splitting functions*: the parts f_A, uniqueness, f_A(x) = f_pi(A)(s(x)), f_A = 0 unless A lies in I1 or in I2 | derived again: x -> f_pi(A)(s(x)) depends on the coordinates in A only and adds up to zero over each, because the s_i are bijections | |
| *Mixed cycles*: a part f_A that meets K lies in one class of ~; two indices of one mixed cycle are not equivalent; orbits of length p with k >= 1 classes in I1 and l = p - k >= 1 in I2 | derived again (place 1) | |
| *Form of the functions*: one function b_O for all p classes of an orbit, a1 kept by s on J1; *The maps*: t1 and t2 are p-maps and keep the weights | derived again (place 1). The constant part (A empty) can go into a1 | |
| *Counting*: a fixed vertex of s, v = a1 + a2 + p (sum of b_O), N(s) = N1 N2 (product of m_O), N(t1) = N1 (product of m_O^k), N(t2) likewise; the two conclusions | derived again (place 2), also with m_O = 1 and with weights divisible by p, where N1 or N2 is 0 | the two conclusions of the Lemma, and their converses, for 3,592 weighted products of connected graphs with at most 4 vertices each and at most 12 in the product, weights up to 6 with multiples of p among them, p = 2, 3, by complete search through all weight-keeping p-maps of the product and of the factors; for the strong product only factors without two vertices of equal closed neighbourhood |
| Section 4: graphs as polynomials over F_p, the ideal J, (i), (ii) | derived again | (A) for all pairs below |
| (iii) and (iv): the monomial of an odd-good graph, and that a product of two polynomials over F_2 is one monomial only if both are, in the quotient by J | derived again (place 5): the quotient is a polynomial ring over a field, and for any order of the monomials the largest and the least monomial of a product are the products of the largest and of the least ones | (B) for all pairs below |
| The Theorem as a whole | | from the definitions, by complete search: all 52 graphs with at most 5 vertices (connected or not, K1 included), every pair with at most 16 vertices in the product, both products; (A) for p = 2 on all of them and for p = 3, 5 where the search is small, (B) and Corollary 1 on all of them (3,546 checks) |

The program has 7,722 checks, imports nothing from `problems/`, and is kept as `docs/review-d/product_prime_automorphisms_fable_own.py`. It ends with exit code 0 (16 s).

**Wrong records.** 25 records of the reviewer's own were given to verify.py. Refused with exit code 1 and a reason (20): a wrong value of "three", "one" and "two"; the value 1 for true; a string for a value; a graph given twice under another name; `largest` 8 with the graphs up to 3 vertices only; `largest` true, NaN, 6.0, 13 and 3; a graph with more vertices than `largest` allows; an edge with a float, with three ends, with a negative end; edges out of order; edges null; a broken file; an empty file. Accepted with exit code 0 (5), all rightly: the unchanged record; an edge renamed to give an isomorphic graph; the list of graphs in reverse order; the graphs with 2 vertices alone with `largest` 4 and 5, which is a true smaller record. No wrong record was accepted.

The folder's scripts ran here: verify.py exit code 0 (1 s), check_lemmas.py exit code 0, `check_lemmas.py --self-test` exit code 0.

**Points for the author.** None is an error of the proof.

1. The hypothesis of the Lemma, that T1 and T2 are quotients as in section 2, is needed for the strong product, and it is stated. Without it the Lemma is false: K2 x K2 = K4 with all weights 1 has a map of order 3 with N(s) = 1, and K2 has only the identity as a 3-map, with N = 2. The reviewer's program ran into this before it left such factors out.
2. *Form of the functions* does not say where the constant part of f1 goes; it is in a1, and *Counting* then moves constants between a1 and the b_O. Nothing is missing.
3. (P1) and (P2) carry the whole of section 3. They are quoted from a book that neither the author nor the reviewer opened; the statement and the page should be compared with the book before more is built on them.
4. verify.py reads graphs with at least 2 vertices; K1 is covered by the reviewer's program only. RESULT.md says so ("at least 2 vertices each").

**Not checked.** The sources named above. The code of check_lemmas.py and search.py line by line (both ran). The "about 1,000 more pairs" that RESULT.md reports from outside the folder. The literature record.

### Second review by account D, 2027-01-01 (a separate session, independent of the review above)

Two sessions of account D reviewed this folder on the same day without knowing of each other. The review above was pushed first and set `reviewed_commit`. This one was written independently, by a separate session on `claude-fable-5-2` that saw neither the other review nor its programs; it reaches the same verdict. It is kept as a second reading. Its own heading was: Review by account D, 2027-01-01 (model claude-fable-5-2; the proof was written on Claude Opus)

**Commit read.** The folder `problems/product_prime_automorphisms` as of commit 2b18b939fae59a071fab134778e77d84a5efe068.
The checkout I worked in moved from 799ec61f to 21cbd816 during the review (commits that record other reviews);
`git diff 2b18b939 HEAD -- problems/product_prime_automorphisms` was empty at the start and at the end and the folder had
no uncommitted change, so PROOF.md is the same file. I changed nothing in the checkout.

**Verdict.** The proof HOLDS: Theorem (A) and (B) and Corollary 1, for all finite graphs with at least one vertex, for the
Cartesian and the strong product. I found no false step and no counterexample. Two limits on this verdict:

- It rests on the two quoted theorems (P1) and (P2). I did not open the Handbook of Product Graphs. I read both statements
  as they are quoted from it in Hammack and Shive (2021) and in two other papers (below), and the proof uses them inside the
  hypotheses given there. I did not prove them. I tested (P2) by program on 14 explicit products and on the products of the lemma cases.
- Corollary 2, and the wording "automorphism of order p" in claims.toml, fail for the graph with no vertices (point 1 below).
  This is a wording point.

This is a review of correctness only. I did not judge novelty and did not repeat the literature search.

**What I re-derived, place by place.**

| Place in PROOF.md | By hand | By program (my own) |
| --- | --- | --- |
| Theorem, "if" in (A) and (B); remark on odd p (2K1 x 2K1) | re-derived | all pairs (part `theorem`); the p = 3 variant of (B) fails on 2K1 x 2K1 as stated |
| Corollary 1 from (A) and (B) | re-derived, both parities | checked from the definition of palindromic on all 5,602 pairs |
| Corollary 2 | re-derived; fails for the empty graph (point 1) | (A) for p = 2, 3, 5, 7 on the pairs where p divides the number of vertices |
| Section 2: classes, quotient T(C), T(C) has no two vertices with the same closed neighbourhood | re-derived | 428 connected graphs: all with at most 6 vertices, every third with 7 |
| Section 2: T(C1 * C2) = T(C1) x T(C2), weights multiply | re-derived from N[(a,b)] = N[a] x N[b] | all pairs of connected graphs with at most 4 vertices |
| Section 2: a p-map of C gives a weight-keeping p-map s; fixed vertices in a fixed class are w(X) modulo p | re-derived (congruent, point 2) | every automorphism f with f^p = 1 of the 428 graphs, p = 2, 3, 5 |
| Section 2: every s with N(s) = 0 (or 1, p = 2) comes from an automorphism | re-derived | the lift is built as the proof says and tested: automorphism, f^p = 1, number of fixed vertices |
| Section 2: p-free iff some N(s) = 0; odd-good iff some N(s) = 1 | re-derived | same 428 graphs, against the whole automorphism group |
| Section 3: cycles of pi have length 1 or p; composition around a cycle is the identity | re-derived (pi is unique because every Q_i has more than one vertex) | every p-map of the products listed below |
| Section 3, *Splitting functions*: uniqueness, f_A(x) = f_pi(A)(s(x)), f_A = 0 unless A lies in I1 or I2 | re-derived | not directly; its consequences below are |
| Section 3, *Mixed cycles*: a part f_A that meets K lies in one class of ~; orbits of classes have length p; k, l >= 1 | re-derived | classes and orbits computed from the definition: every class on one side, every orbit of length p, k, l >= 1 |
| Section 3, *Form of the functions*: v1 = a1(u1) + sum of b_O(x_E), one b_O for all classes of an orbit, on both sides | re-derived, constants included | for every kept weighting: the form of v1 and v2, and b_pi(E)(s(x_E)) = b_E(x_E) across both sides |
| Section 3, *The maps*: t1, t2 are p-maps and keep w1, w2 | re-derived | for every kept weighting (part `p2lemma`, 901,113 checks of all kinds) |
| Section 3, *Counting*: N(s) = N1 N2 prod m, N(t1) = N1 prod m^k, N(t2) = N2 prod m^l | re-derived, also for m_O = 1, for a factor with all weights divisible by p, and for T1 = K1 | all three equalities with N1, N2, m_O, k, l computed from their definitions; (p,k,l) = (2,1,1), (3,1,2), (3,2,1), (5,3,2); m_O from 1 to 6; classes with two indices; two orbits of classes; J1 or J2 not empty; N(s) = 0, 1 and more |
| Section 4: graphs as polynomials, [G * H] = [G][H] | re-derived. Only the semiring of polynomials with coefficients 0, 1, 2, ... is used, never unique factorisation of disconnected graphs | not checked by program |
| Section 4: a connected graph is p-free iff its monomial is in J | re-derived (induction on the prime factors, K1 gives 1) | covered by the pairs of connected graphs in `theorem` |
| Section 4 (i) | re-derived | all 256 disconnected graphs with at most 7 vertices, p = 2, 3, 5, 7 |
| Section 4 (ii): the quotient by J has no zero divisors | re-derived | not checked by program |
| Section 4 (iii) | re-derived | the same 256 graphs |
| Section 4 (iv): a product of two polynomials over a field is one monomial only if both are | re-derived (largest and smallest monomial of each factor in a monomial order) | not checked by program |
| The Theorem as a whole | see above | no counterexample: 5,602 pairs (K1 included, sizes below) and 5,454 products in four families in the default run, 5,892 more pairs of sizes (3,7) and (4,6), each with both products |

**The quoted theorems (P1) and (P2).**

- What PROOF.md quotes. (P1): a connected graph is a product of prime graphs in only one way, for both products; a
  product of connected graphs is connected. (P2): for a product T of connected prime graphs every automorphism permutes the
  coordinates; for the strong product only if no two vertices of T have the same closed neighbourhood.
- What I could confirm. Hammack and Shive quote the Handbook: their Theorem 2.2 is "[2, Theorem 6.8]" (isomorphisms between
  connected Cartesian products of prime graphs permute the factors) and their Theorem 3.1 is "[2, Theorem 7.16]" ("Let phi
  be an automorphism of an S-thin connected graph G with prime factorization G = G1 x ... x Gk. Then there is a permutation
  pi ... and isomorphisms phi_i : G_pi(i) -> G_i ..."). Soltani and Alikhani quote the same theorem from the second edition
  (their Theorem 1.2). Hellmuth states unique factorisation of connected graphs for both products (his Theorem 2.1, with
  Sabidussi, Vizing, Doerfler and Imrich, McKenzie) and that G/S is thin and (G1 x G2)/S = G1/S x G2/S (his Lemma 2.4).
  These agree with (P1) and (P2) as PROOF.md states them.
- Use inside the hypotheses. (P1) is used only for connected graphs (section 4: connected graphs are monomials). The
  failure of unique factorisation for disconnected graphs does not matter, because section 4 never factors a disconnected
  graph; it only multiplies polynomials. (P2) is applied to T = T(C1) x T(C2), which is connected, and for the strong
  product has no two vertices with the same closed neighbourhood (section 2; I re-derived this and checked it by program).
  Hammack and Shive apply Theorem 7.16 to G/S x H/S in the same way. The prime factors of T1 and T2 together are a prime
  factorisation of T, which is what (P2) needs.
- By program: all automorphisms of 14 products of prime graphs (7 Cartesian, 7 strong, up to 32 vertices and 3,840
  automorphisms, with repeated factors) and of the products in the lemma cases permute coordinates. The check refuses
  K2 x K2 (strong, equal closed neighbourhoods) and C4 x K2 (Cartesian, C4 not prime), as it should.
- **Plainly: the claim `all_products` rests on Handbook Theorems 6.8 and 7.16 and on unique factorisation of connected graphs.
  I read these statements only in papers that quote them, not in the Handbook, and the original papers were not opened.**
  The attributions in PROOF.md section 1 (Imrich 1969, Miller 1970, Doerfler and Imrich 1970) I could not confirm.

**Sources opened (2027-01-01).**

- R. H. Hammack, J. L. Shive, "Palindromic products", Art Discrete Appl. Math. 4 (2021) #P1.01, doi:10.26493/2590-9770.1312.5b4,
  PDF from adam-journal.eu: the definition, Theorem 1.1, Lemma 2.1, Theorems 2.2, 2.3, 3.1, 3.2, the proof of 3.2 up to (3.3),
  section 4. The Target of STATEMENT.md is their Theorems 2.3 and 3.2 without "connected"; the definition of palindromic in
  STATEMENT.md agrees with their Theorem 1.1. Their open questions (section 4) name the direct and the lexicographic product only.
- S. Soltani, S. Alikhani, "Distinguishing number and distinguishing index of strong product of two graphs", arXiv:1703.01874:
  Theorem 1.2 and its source.
- M. Hellmuth, "A local prime factor decomposition algorithm for strong product graphs", arXiv:1705.03817: Theorem 2.1,
  section 2.3, Lemma 2.4.
- Not opened: the Handbook of Product Graphs (publisher's pages only); Shive's thesis (the VCU site answered with a robot
  check, so the sentence quoted from its section 1.1 is not confirmed by me); Beeler's paper (I saw only Hammack and Shive's
  report that Beeler calls the converse unknown); the original papers behind (P1) and (P2).

**My program.** `product_prime_automorphisms_fable_own.py` imports nothing from `problems/`, uses integers only, and takes
the list of graphs with at most 7 vertices from networkx (compared with my own enumeration for n <= 6; for n = 7 only the
count 1,044). It decides "has an automorphism f with f^p = 1 and c fixed vertices" in two ways (cycle by cycle, and from
the whole automorphism group) and compares them on all graphs with at most 6 vertices, every ninth with 7, and every
product with at most 12 vertices whose group has at most 3,000 elements.

- `theorem`: all pairs with sizes (1,n) and (2,n) for n <= 7, (3,3), (3,4), (3,5), (3,6), (4,4), (4,5), (5,5): 5,602 pairs,
  both products, (A) for the primes among 2, 3, 5, 7 that divide the number of vertices (2 always), (B), Corollary 1.
  The folder's 467 pairs are among them (count confirmed).
- `families`: 992 products of unions a0 K1 + a1 Q + a2 (Q*Q) for Q = K2, P3, K3, where coefficients cancel modulo p;
  products with repeated factors G*G, G*(G*G), (G*G)*(G*G), G*(G*H); unions a C + b D with multiplicities up to 5;
  graphs with up to 4 vertices of the same closed neighbourhood in each class. Products up to 40 vertices; p = 2, 3, 5.
- Larger sizes, run apart (`more_by_size.py`): all 4,176 pairs of sizes (3,7) and all 1,716 pairs of sizes (4,6) pass.
  The runs for the sizes (4,7) and (5,6) were stopped at the limit of 20 minutes before they ended; they had reported no
  failure, but I do not know how many pairs they had reached, so these two sizes count as not checked.
- `wrong`: ten deliberately wrong variants, all noticed: (A) with "and"; (B) with "or"; (B) for p = 3; section 2 with all
  fixed classes counted; the lemma with weights that s does not keep; the exponents k and l exchanged; (P2) for K2 x K2
  (strong); (P2) for C4 x K2 (Cartesian); section 4 (i) without the multiplicities; section 4 (iii) with any single component.

**What I only read.** search.py; test_problem.py; check_lemmas.py (read, run, not re-derived line by line); the Searches in
STATEMENT.md; COLLAB.md's note.

**What I did not check.** (P1) and (P2) themselves. The Handbook, the thesis, Beeler. Novelty and prior art. `make check`,
`conjecture-lab check`, the Lean build (there is no Lean statement). The Theorem by program beyond the sizes above (the sizes (4,7) and (5,6) were started and not finished); p >= 11
by program at all; p = 7 only on products with 7 or 14 vertices. The main lemma by program for the strong product beyond
P3 x P3 x P3 (27 vertices). Completeness of the networkx list for n = 7 (count only).

**Wrong records fed to verify.py** (`make_wrong_records.py`, 32 records of my own, none from `controls/`; outcome in
`wrong_records.log`). All 29 wrong ones were refused: a value flipped for a graph with 6 vertices ("two", "one", "three");
"two" and "three" exchanged; one class replaced by a renumbered copy of another; the last graph dropped; one graph replaced
by its complement; `largest` true, "12", 13, 3, NaN, 1e1, and 10 with the 6-vertex graphs left in; a float number of
vertices; an edge of booleans, of three numbers, a loop, a negative vertex, edges as an object; an entry that is a number;
edges in reverse order; a key twice with two values; text after the record; an empty file; a graph with 7 vertices; values
1 and null for true; "three" false for the triangle. All 3 right ones were accepted: every graph replaced by its
complement; the list reversed and renumbered; `largest` 11 with the graphs up to 5 vertices (it then prints 111 pairs and
11 vertices, a weaker true claim). verify.py accepted nothing wrong.

**Errors, gaps and wording points.** No error and no gap that the Theorem needs. Wording points:

1. *The empty graph.* Corollary 2 fails for it: (empty) * K2 is empty and has no automorphism other than the identity, and
   K2 has one with all cycles of length 2. The same for "an automorphism of order p without fixed vertices" in claims.toml
   (`all_products`, "for all finite graphs") and RESULT.md. (A) as stated with "p-free" is true there, since the identity
   of the empty graph is a p-map without fixed vertex. Say once that graphs have at least one vertex.
2. Section 2: "The number of fixed vertices of f in a fixed class X is w(X) modulo p" should read "is congruent to w(X)
   modulo p". The argument uses only the congruence.
3. Section 5 does not list what no small case of check_lemmas.py reaches, as METHOD.md section 7 asks: *Splitting
   functions*; *Mixed cycles* with more than one mixed cycle, with classes of more than one index, or with J1, J2 not empty
   (there t1 and t2 are not the identity); section 4 (ii) and (iv). In check_lemmas.py the test of section 3 has one cycle,
   t1 = t2 = identity, and looks for some a, b in {0, 1} and some m that fit, instead of computing N1, N2 and m from their
   definitions. My program does the latter and reaches the cases named, so nothing is wrong; the list is missing.
4. check_lemmas.py takes its list of graphs from search.py. verify.py does not (it builds its own), so the rule for verify
   scripts is kept; the lemma check is just not independent of search.py in this one function.
5. STATEMENT.md, "What is known", cites Hammack and Shive's Lemma 2.1 and Theorem 2.3. The strong product is their
   Theorem 3.2; name it too.
6. The Lemma in section 3 could say k + l = p. It is said in the proof and used in the count (the term p b_O(r_O)).
7. PROOF.md section 1 states (P2) with s_i from Q_i to Q_pi(i); the Handbook's form, as quoted, has phi_i from G_pi(i) to
   G_i. These are the same statement with pi replaced by its inverse. No change needed.

**Commands, outcomes, run times** (Python 3.13.18, from the checkout, 8 cores shared with other reviews):

| Command | Outcome | Time |
| --- | --- | --- |
| `uv run --no-sync python problems/product_prime_automorphisms/verify.py` | exit 0, prints the claim with 467 pairs | 1.1 s |
| `uv run --no-sync python problems/product_prime_automorphisms/check_lemmas.py` | 5 sections ok | 0.3 s |
| `... check_lemmas.py --self-test` | 7 wrong variants noticed | 0.2 s |
| verify.py on each file of `controls/verify/` | 3 good accepted, 25 bad refused | not timed |
| `uv run --no-sync python -m pytest -p no:cacheprovider -q problems/product_prime_automorphisms` | 32 passed | 1.6 s |
| `uv run --no-sync python <out>/product_prime_automorphisms_fable_own.py` | exit 0, "ALL PARTS PASS: 1014368 checks" (8 parts; log in `run_default.log`) | 46 s (62 s on the loaded machine) |
| `uv run --no-sync python <out>/more_by_size.py 3,7 4,6` | ok: 41,761 and 13,729 checks (`run_more_by_size.log`) | 215 s and 3 s |
| `uv run --no-sync python <out>/more_by_size.py 5,6` and `... 4,7` | stopped at 20 minutes, not finished, no output | 20 min each |
| `python3 -I <out>/make_wrong_records.py <checkout>/problems/product_prime_automorphisms/result.json <out>/wrong_records`, then verify.py on each | 29 refused, 3 accepted, as expected | not timed |

Two earlier runs of my program (parts `families` and `more`) were stopped by me after 10 and 13 minutes: the first version
of my search was slow on graphs with many components. I changed the order of the search (component by component, and the
complement when it is disconnected) and ran everything again; the results above are from the final program. A run of all
four larger sizes together was also stopped at 20 minutes. No run of any version reported a failure of the Theorem.

**How this review was run.** The session of account D that kept the branch was on `claude-opus-5-6`, the author's model family, when this round of reviews was ordered, so it did not review. A separate session on `claude-fable-5-2`, which reported that id itself before it began, worked alone from the files and wrote everything above; it changed nothing in the repository. The coordinating session ran the reviewer's program again (exit code 0, the same count of checks), copied the reviewer's program to `docs/review-d/product_prime_automorphisms_fable_second_own.py` (the programs that make the wrong records are not in the repository), found the records already changed by the first review, with `reviewed_commit` 2b18b939fae59a071fab134778e77d84a5efe068, the last commit that changed PROOF.md. Paths in the text above that name the reviewer's output folder mean that program.

## Dead ends

- There is no version with exactly one fixed vertex for odd primes: 2K1 times 2K1 has such a map of order 3, and 2K1 has none.
