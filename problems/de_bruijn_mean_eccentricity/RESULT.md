# Result: Constant words are the worst placed vertices of a de Bruijn network

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, waiting for a review by a different model** (PROOF.md): the conjecture of Bermond, Liu and Syska (1997) is true. In the undirected de Bruijn network with d >= 2 letters and words of length D >= 2, the mean distance to the other vertices is largest exactly for the d constant words.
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

None yet by a different model.

## Dead ends and open points

- **Kautz networks.** The words without equal neighbours have no constant words. In the undirected Kautz networks with d = 2, D <= 10 and d = 3, D <= 6 the alternating words abab... had the smallest balls (a computation that is not in this folder). The proof does not carry over: with folding one place at a time, sets of prescribed letters that come from walks of different parity ask for different letters, and Lemma 1 has no common target.
- **Strict comparison of each ball.** For the small networks d = 2 with D <= 8, d = 3 with D <= 5 and d = 4 with D <= 4 every word that is not constant has a strictly larger ball for each radius from 1 to D - 1 (a computation that is not in this folder). PROOF.md proves this for radius 1 only.
- The exact largest value for finite D is not given in closed form.
