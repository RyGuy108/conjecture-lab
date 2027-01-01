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

## Dead ends

- There is no version with exactly one fixed vertex for odd primes: 2K1 times 2K1 has such a map of order 3, and 2K1 has none.
