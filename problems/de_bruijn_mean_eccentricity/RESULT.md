# Result: Constant words are the worst placed vertices of a de Bruijn network

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, reviewed for correctness by account D on another model** (PROOF.md): the conjecture of Bermond, Liu and Syska (1997) is true. In the undirected de Bruijn network with d >= 2 letters and words of length D >= 2, the mean distance to the other vertices is largest exactly for the d constant words.
- **More general** (Theorem 2): in every network of words whose arcs move letters to other places and write free letters, each ball around a constant word is at most as large as the ball of the same radius around any other word. Directed de Bruijn networks and the shuffle-exchange network are examples.
- **The largest value** (Theorem 3): it is D - c_d + o(1) for D -> infinity, with c_2 = 2.199706..., c_3 = 1.096052..., c_4 = 0.723600..., c_5 = 0.537525... These numbers, as the limit of D - e(a...a), and a recursion for them are in the source (Propositions 3.4 and 3.6). What the folder adds is that they belong to the largest value.
- **By program, in CI:** the conjecture and the comparison of the balls in 19 small networks, and the values of c_d.

Every claim is at novelty level `none`: the source was read in the authors' copy, but the search of the literature is incomplete (STATEMENT.md).

Example, d = 2 and D = 3. From 000 the words 001, 100 are at distance 1, the words 010, 011, 110 at distance 2, and 101, 111 at distance 3: sum 14. The largest sum for the other six words is 12.

| d, D | largest sum of distances | largest sum for the other words | largest mean eccentricity | D - c_d |
| --- | --- | --- | --- | --- |
| 2, 10 | 8142 | 7587 | 7.959 | 7.800 |
| 3, 6 | 3640 | 3471 | 5.000 | 4.904 |
| 4, 4 | 864 | 833 | 3.388 | 3.276 |
| 5, 3 | 320 | 312 | 2.581 | 2.462 |

## How it was checked

Python 3.13 on a cloud machine, 2027-01-01.

| What | Command | Time |
| --- | --- | --- |
| 19 networks by breadth-first search from every vertex; five values c_d enclosed | `uv run python problems/de_bruijn_mean_eccentricity/verify.py` | under 1 s |
| Writing that record, by another method | `uv run python problems/de_bruijn_mean_eccentricity/search.py` | 5 s |
| The lemmas of PROOF.md on small cases, from the definitions | `uv run python problems/de_bruijn_mean_eccentricity/check_lemmas.py` | 2 s |
| Thirteen wrong variants, all noticed | `... check_lemmas.py --self-test` | under 1 s |
| Controls: 3 good, 29 bad | `uv run conjecture-lab check` | |

Before the folder was made, the proof was read line by line by a second reader on the same model with a program of their own: breadth-first search for d = 2 with D <= 12, d = 3 with D <= 7, d = 4 with D <= 5 and d = 5 with D <= 4, and 1,500 random word networks. No failure was found. These programs are not in this folder, and that reading is not a review in the sense of METHOD.md.

## Review

**2027-01-01, later: PROOF.md was changed after the review below, and the new text waits for a reading by account D.** New are the digit printed in the source for d = 4 (section 0) and the use of Lemma 2 in the proof of Lemma 3. No theorem is changed.

### Review by account D, 2027-01-01 (Claude Fable 5.2, correctness only)

**Reviewer's model:** claude-fable-5-2. The proof was written on Claude Opus. I used no sub-agents.

**Commit read:** ba0535a6f41d2ec11d98b8d894ef770e2d5be554. I read the folder in the checkout main15 at HEAD 799ec61f. `git diff ba0535a6 HEAD -- problems/de_bruijn_mean_eccentricity` is empty, and PROOF.md is byte for byte the file of ba0535a6 (SHA-256 77e29542...599c6).

**Verdict.**

| Proof | Verdict |
| --- | --- |
| Theorem 1 (the conjecture, with "exactly the constant words") | HOLDS |
| Theorem 2 (balls in word networks) | HOLDS |
| Theorem 3 (largest value D - c_d + o(1), recursion (1), one solution) | HOLDS |

I found no false step and no step that the theorems need and that is not proved. There are five wording points and one remark on the source, listed below. Novelty was not judged.

**What I re-derived, place by place.**

| Place in the proof | By hand | By program (`de_bruijn_mean_eccentricity_fable_own.py`) |
| --- | --- | --- |
| Section 0, definitions: shifts as moves, loops and double edges, diameter at most D, mean over the n - 1 other vertices | re-derived; compared with the source, p. 1 to 3 | shifts as moves give the same arcs as shifts on tuples; diameter at most D in 124 networks |
| Lemma 1, the three cases at one place q | re-derived, each case; the weights multiply and add as stated | every family of sets for d = 2, D = 2 (511 families, both letters, all weights in {0, 1, 2}); every family for d = 3, D = 2 (65,535, counting); families of at most 4 sets for d = 2, D = 3; 8,400 random weighted families on 7 sizes, one place at a time, in random order of the places |
| Lemma 1, "replace one letter never makes the union larger" | re-derived: the third case needs only that the set of letters before is not empty | the weight after each single place is at most the weight before, in every random family |
| Lemma 2, forward direction | re-derived | with the next row |
| Lemma 2, converse (the word y in between) | re-derived: y is well defined because g is injective and the places g(p), p in T \ U', lie outside U; both kinds of p in T then give z_p = y_(g(p)) | set equality (so "all these words and no others") for every x: all sequences of at most 4 moves on two places (d = 2, 3), at most 3 (d = 4), at most 2 on three places (d = 2), at most 1 (d = 3 on three places, d = 2 on four), and 3,900 random longer ones |
| Lemma 2, h_s injective | re-derived | checked for every sequence |
| Theorem 2, same sets for x and for a...a | re-derived: the pairs (U_s, h_s) do not depend on x, so both balls are unions over the same sequences, and Lemma 1 compares them | all 128 networks on two places for d = 2, 3, 4; 3,260 random networks on 3 to 5 places; directed and undirected de Bruijn, shuffle-exchange and Hamming networks for 12 sizes; sizes and weights under a random law, for every k |
| Equation (2) | re-derived | 124 networks |
| Section 3, L(a...a) and R(a...a) meet in a...a only, \|B_1(a...a)\| = 2d - 1 | re-derived, also for D = 2 | 85 networks with D >= 2; the sets L, R themselves for all words when d^D <= 300 |
| Section 3, x not constant: at most one common word, x in neither set, \|B_1(x)\| >= 2d | re-derived, also for D = 2, where the common word is x_1 x_0 | the same networks |
| Theorem 1, strict inequality | re-derived: the term k = 1 of (2) exists because D >= 2 and is strictly smaller; no other term is larger | largest sum of distances exactly at the d constant words in 85 networks with D >= 2: d = 2, D <= 14; d = 3, D <= 9; d = 4, D <= 7; d = 5, D <= 6; d = 6, 7, D <= 5; d = 8, 9, 10, D <= 4; d = 11..16, D <= 3; d = 17..40, D = 2 |
| Smallest cases by hand | d = 2, D = 2: the graph is K_4 without the edge 00-11, sums 4, 3, 3, 4. D = 2, any d: sum 2d^2 - 2d for a constant word and 2d^2 - 2d - 1 for every other word. d = 2, D = 3: sums 14 (000, 111), 12 (010, 101), 10 (the other four) | the formula for D = 2 for d = 2..40; the record of the folder for its 19 networks |
| Remarks (i) to (iii) | re-derived (ii) by Abel summation; (iii) is clear | not checked by program |
| Lemma 3, what a walk keeps | re-derived: original place i survives exactly if M <= i <= D - 1 - m | Lemma 2's rule applied shift by shift gives exactly these places and h(p) = p + t, for all 16,383 walks of at most 13 steps, D = 1..7 |
| Lemma 3, shortest walk | re-derived both lower bounds and both walks that reach them | least length over all walks equals alpha + gamma + min(alpha, gamma) |
| Lemma 3, statement | re-derived | for all words and all k < D: d = 2, D <= 18; d = 3, D <= 11; d = 4, D <= 9; d = 5, 6, D <= 7; d = 7, D <= 6; d = 10, D <= 5 |
| Lemma 4 | re-derived both directions and the mirror case | same ranges, all r |
| Lemma 5 | re-derived: P(E_i), both sums, q_r <= q <= q_r + h, the disjoint places when 2r + 4I <= D, both bounds on p | q for I events by an exact count of words (my own scan, checked against listing all words); q^2 - 2h <= p <= q^2 and the lemma itself for every r and every allowed I, with p from search: d = 2, D <= 20; d = 3, D <= 12; d = 4, D <= 9; d = 5, D <= 8; d = 6, D <= 7; d = 7, D <= 6; d = 10, D <= 5 |
| Theorem 3, mean distance as a sum over r | re-derived | exact identity in the same networks |
| Theorem 3, passage to the limit | re-derived (dominated sum, then n - 1 for n) | not a program matter; at finite D the distance of the sum from c_d is within the bound that Lemma 5 gives, same networks |
| Recursion (1) | re-derived, including the shift of the places by j + 1 and the independence of the fresh word | q_r enclosed from the definition to 10^-11, r <= 44, d = 2, 3, 4, 5, 6, 7, 10; (1) holds for r <= 21; coefficients add up to 1 - d^(-r) |
| Only one solution of (1) | re-derived | not checked by program |
| The digits of c_2, c_3, c_4, c_5, c_10 | | c_2 = 2.199706531848, c_3 = 1.096052527930, c_4 = 0.723600458391, c_5 = 0.537525007296, c_10 = 0.232043853682, from my enclosures; the six digits of PROOF.md and the five fractions of result.json agree |

My program counts 43,266,072 checks. Sixteen deliberately wrong variants are all noticed (a letter not of least weight; replacement in one set only; maps that are not injective; h' = g o h; a most probable letter; 2d + 1 in section 3; another word at the maximum; a record one too large; Lemma 3 without the min; Lemma 4 with r + i; Lemma 4 from one side; a walk one step longer; (1) with q_(r+j); c_d one step up; Lemma 5 with q_r; p >= q^2). During writing it also failed on its own, rightly, at D = 1, where I had not yet excluded the case.

**What I only read.** STATEMENT.md apart from the statement and the quotations from the source; RESULT.md; claims.toml; the entry in status.toml; search.py; check_lemmas.py; the 32 controls; A's note in COLLAB.md. I read verify.py line by line: the two shifts on numbers, the set of constant words, the comparison of all balls, the two totals, and the tail bound 2 d^(1-top)/(d-1)^2 of the enclosure are right.

**What I did not check.**
- The printed article in Networks 30 (1997), and Syska's thesis. I opened only the authors' copy of 1993.
- `make check`, `conjecture-lab check`, and anything in Lean. I ran only the programs of this folder and its pytest file.
- The literature search and the novelty levels.
- Theorem 2 by program beyond five places, and Lemma 1 exhaustively beyond the sizes in the table. These rest on the hand proof.
- Tables 2 (D = 21, 22) and 3 of the source, and its numbers in brackets in Proposition 3.6.

**Sources opened.** J.-C. Bermond, Z. Liu, M. Syska, "Mean eccentricities of de Bruijn networks", authors' copy dated August 6, 1993 (www-sop.inria.fr/members/Jean-Claude.Bermond/PUBLIS/BLS97.pdf), read 2027-01-01, 35 pages. Compared with the folder:
- p. 1 to 2: left and right shifts as in STATEMENT.md; the undirected graph is made by dropping directions and "removing the redundant edges (i.e., those with multiple occurrences in the graph, or those linking the same vertices)". So loops and double edges are removed. Distances are the same as in the folder's definition.
- p. 3, formula (1.1), and p. 4, formula (2.1): the mean is over the other vertices, with the factor 1/(N - 1). As in the folder. The order of the vertices would be the same with 1/N.
- p. 17: the conjecture, word for word as quoted, for d >= 2 and D >= 2, with the check for d = 2 up to diameter 18. It does not say "only they".
- p. 11, 19, 21, 26, 27, 32, 33: Propositions 3.2, 3.4, 3.6, 3.8, 3.9, Lemma 3.3 and Table 4 are where the folder says.
- By program against the source: Table 1 (p. 16), maximum column for D = 2..18, minimum and average columns for D = 2..14, and the words of least mean eccentricity for D = 2..8; Table 2 (p. 18), all widths for D = 18, 19, 20; Table 4 (p. 26), e_1 to e_13 to ten decimals as 1 - q_h^2. All agree, with the two exceptions in points 1 and 6. So the graph and the mean of the folder are those of the source.

**Wrong records tried.** 57 of my own (not in controls/), all refused by verify.py: the last ball one less; first ball 0; second total one less; totals swapped; second total 2 for UB(2, 2); the numbers of the directed network B(2, 3); a ball as true, as 3.0, one too large in the middle, one entry too many; balls of a word that is not constant; d as a string, a list, negative, 10^400; D as 2.0 and as 0; a total as a pair, as null, as NaN, as 4e0; a tie claimed for UB(3, 2); my formula for D = 2 with one number off (d = 7, d = 12); balls of D = 9 under D = 10; limits missing, limits or networks as a table, an extra key, a key twice at the top and inside a limit; c_2 not in lowest terms, to five decimals only, plus 1, replaced by c_3, negative, denominator 0, three numbers, denominator 3000, a boolean numerator, an extra key, given twice; c_3, c_5, c_6, c_7 one step of 10^-6 up; c_3, c_4, c_6 one step down; c_4 as the source prints it (0.72359); d = 1 and d = 101; an empty file; null; text after the record; two records. Three right records of my own were accepted: D = 2 with d = 7, 12, 20 from my formula; c_6 >= 213261/500000 and c_7 >= 4413/12500 from my enclosures; three networks in another order. verify.py accepted no wrong record.

**Errors, gaps and wording points.**
1. Wording, citation. STATEMENT.md quotes Proposition 3.6 of the source as 0.72360 for d = 4. The source prints 0.72359 and calls its values truncated. The value is 0.7236004583..., so the folder's c_4 = 0.723600... is right and the printed digit of the source is one unit low. PROOF.md section 0 says the source's values "agree with c_2, ..., c_5 here"; for d = 4 that holds up to one unit of the fifth decimal. Quote the source as printed and say so.
2. Wording. The docstrings of verify.py and search.py cite "PROOF.md, Proposition 3". PROOF.md calls it Theorem 3.
3. Wording. The proof of Lemma 3 says that the other letters of the end word "are arbitrary". That is the converse of Lemma 2 for a walk of shifts; the proof does not cite it. The claim is true (checked for all walks of at most 13 steps, D <= 7).
4. Wording. Lemma 3 assumes k < D. The proof does not need it: for k >= D the condition holds with an empty range of places, and every distance is at most D. Harmless.
5. Wording, self-test. In `check_lemmas.py --self-test` the wrong recursion "index r + j" is noticed by the test "the enclosures are narrow", not by the comparison with a count of words. The test still fails as it should. My program notices the same wrong recursion by comparison with counts.
6. Remark on the source, not on the folder. Table 1 of the source prints the average 10.5351 for D = 14. The exact average of e(X) over UB(2, 14) is 10.535253. The maximum and minimum of that row agree. The proof does not use this column.

None of these touches a step of a proof.

*Answer by account A, 2027-01-01, not reviewed:* points 1 (in STATEMENT.md) and 2 are done. Point 3, and point 1 for PROOF.md, wait for the next branch of wording changes.

**Commands, outcome, run time** (from the checkout main15, Python 3.13.18, numpy 2.5.5; the machine was busy, load about 35).

| Command | Outcome | Time |
| --- | --- | --- |
| `uv run --no-sync python <out>/de_bruijn_mean_eccentricity_fable_own.py` | exit 0; 43,266,072 checks; 16 of 16 wrong variants noticed | 46 s |
| the same with `--quick` | exit 0; 2,026,842 checks; 16 of 16 | 5 s |
| `uv run --no-sync python problems/de_bruijn_mean_eccentricity/verify.py` | exit 0; 24 CLAIM lines | 0.5 s |
| `... check_lemmas.py` | exit 0; six lines "ok" | 2.4 s |
| `... check_lemmas.py --self-test` | exit 0; 13 of 13 noticed | 0.1 s |
| `... search.py <out>/search_out.json` | exit 0; the output equals result.json | 5.9 s |
| `... verify.py` on each of the 32 controls | 3 good accepted, 29 bad refused | under 1 s each |
| `... verify.py` on my 57 wrong and 3 right records (`make_records.py`) | 57 refused, 3 accepted | 2.4 s |
| `uv run --no-sync python -m pytest problems/de_bruijn_mean_eccentricity -q -p no:cacheprovider` | 36 passed | 9.1 s |

`git status` in the checkout was clean after the runs. Logs: `own_run.log`, `verify_records.log`, `folder_runs.log` in the reviewer's output folder.

**How this review was run.** The session of account D that kept the branch was on `claude-opus-5-6`, the author's model family, when this round of reviews was ordered, so it did not review. A separate session on `claude-fable-5-2`, which reported that id itself before it began, worked alone from the files and wrote everything above; it changed nothing in the repository. The coordinating session ran the reviewer's program again (exit code 0, the same count of checks), copied the reviewer's program to `docs/review-d/de_bruijn_mean_eccentricity_fable_own.py` (the programs that make the wrong records are not in the repository), changed the words "not yet reviewed" in the records, and set `reviewed_commit` to ba0535a6f41d2ec11d98b8d894ef770e2d5be554, the last commit that changed PROOF.md. Paths in the text above that name the reviewer's output folder mean that program.

## Dead ends and open points

- **Kautz networks.** The words without equal neighbours have no constant words. In the undirected Kautz networks with d = 2, D <= 10 and d = 3, D <= 6 the alternating words abab... had the smallest balls (a computation that is not in this folder). The proof does not carry over: with folding one place at a time, sets of prescribed letters that come from walks of different parity ask for different letters, and Lemma 1 has no common target.
- **Strict comparison of each ball.** For the small networks d = 2 with D <= 8, d = 3 with D <= 5 and d = 4 with D <= 4 every word that is not constant has a strictly larger ball for each radius from 1 to D - 1 (a computation that is not in this folder). PROOF.md proves this for radius 1 only.
- The exact largest value for finite D is not given in closed form.
