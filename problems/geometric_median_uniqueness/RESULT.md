# Result: the geometric median is not the only anonymous, neutral and Maskin monotonic rule

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Is the geometric median the only rule with the three axioms? For dimension d >= 2:

| Agents | Answer | Where |
| --- | --- | --- |
| n = 3 | yes | Brady and Chambers 2017 |
| odd n >= 5 | **no**, for every d >= 2 | PROOF.md, Theorem 1 |
| n = 4 | yes at every profile that is not on a line, among set-valued rules that give one point there | Theorem 2 |
| even n >= 6 | no, among the same kind of rules | Theorem 1 |
| even n, one point at every profile | there is no such rule at all | Theorem 3(b) |

- For n >= 5 the other rule lets agent i pull towards the ideal point z_i with a force w_i, which depends only on the directions in which all agents pull. It is also continuous, commutes with similarities, stays in the convex hull of the ideal points, and chooses a point where more than half of the agents stand. So these further properties do not single out the geometric median either.
- On a line the median is the only rule for odd n (Theorem 3(a)).
- The conjecture for set-valued rules (p. 55-56 of the source) fails as it is stated for every n >= 3 and d >= 2, for the simple reason that the set of all ideal points is a rule with the three axioms (Theorem 4). The authors may have had a stronger axiom in mind. Theorem 1 for even n >= 6 is the more serious answer: there the rule gives one point at each profile that is not on a line, and it is not always the geometric median.
- **By program, in CI:** twelve profiles with whole-number coordinates, with 5 to 12 agents in a plane and 5 and 6 agents in dimension 3 and 4, where the rule does not choose the geometric median.

Every claim is at novelty level `none` (STATEMENT.md lists what was not read).

**How far the two rules are apart.** The proof needs a small number eps. Then the two outcomes are very close. For the five directions with cosines 1, 1/4, 1/4, -3/4, -3/4 the geometric median is 0, and the program finds:

| eps | outcome | status |
| --- | --- | --- |
| 1/200 | (-1.0e-9, 0) | near the size that Lemma 1 allows, if K is close to the largest ratio seen in tests, 2.3 |
| 1000 | (-2.0e-4, 0) | one outcome not proved |
| 100000 | (-8.4e-3, 0) | one outcome not proved |

In tests with such large eps (120 profiles, 4 starting points each) only one outcome was ever found; some runs did not converge and say nothing. That is an observation, not a claim.

## How it was checked

Python 3.13 on a cloud machine, 2027-01-01.

| What | Command | Time |
| --- | --- | --- |
| Twelve profiles, exact | `uv run python problems/geometric_median_uniqueness/verify.py` | under 1 s |
| Writing that record | `uv run python problems/geometric_median_uniqueness/search.py` | 2 s |
| The steps of the proof on examples, mostly in floating point | `uv run python problems/geometric_median_uniqueness/check_lemmas.py` | 6 s |
| Eleven wrong variants, all noticed | `... check_lemmas.py --self-test` | 1 s |
| Controls: 6 good, 25 bad | `uv run conjecture-lab check` | |

Before the folder was made, separate programs looked for a second outcome from many starting points (60 profiles for each of (n, d) = (5, 2), (5, 3), (6, 2), (7, 3), 24 starts) and tested Lemma 1 on 24000 random inputs. They found no failure. The proof was written by account A and read again line by line on the same model; that reading led to three clearer passages (the centroid in Step A, the density argument at the end of section 6, the scope of the statement for n = 4) and changed no statement.

## Review

None yet by a different model.

## Dead ends

- **Plain weights.** A weight for each agent that depends only on the direction pattern keeps the axioms for free, but w_i = 1 + eps a_i without the factor chi is not enough for the proof: when two agents are much closer to x than the others and lie in nearly parallel directions, the main matrix is nearly singular in this direction, and a fixed perturbation can outweigh it. The factor chi makes the perturbation smaller than what is left.
- **n = 4 with the same construction** gives the geometric median again. The symmetry of four unit vectors with sum 0 explains it and led to Theorem 2.

## What stays open

- Which further axiom singles out the geometric median for a fixed number of agents. With a variable number of agents Brady and Chambers (2015) have such a list.
- All rules with the three axioms for n >= 5, and whether the distance between the outcome of such a rule and the geometric median can be large.
- For even n, rules whose value off the line has more than one point.
