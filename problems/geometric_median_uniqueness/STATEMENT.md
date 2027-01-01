# Is the geometric median the only anonymous, neutral and Maskin monotonic rule?

- **Field:** social choice (spatial voting), with convex geometry
- **Source:** R. L. Brady, C. P. Chambers, "A spatial analogue of May's theorem", Social Choice and Welfare 49 (2017) 657-669, doi:10.1007/s00355-017-1065-5 (also registered as Social Choice and Welfare 47 (2016), doi:10.1007/s00355-016-0949-0). Read as chapter 2 of R. L. Brady's thesis (University of California San Diego, 2016), https://escholarship.org/uc/item/8fj6j7mr, of which the thesis says that it "will appear in a forthcoming issue of Social Choice and Welfare". The text of the thesis was read through a page reader; the journal's own pages are UNREAD (paywall), and the wording there has to be compared.
  p. 40: "Moreover, in the case of three agents, it is the unique such rule. More generally, we do not know whether the geometric median is the unique rule satisfying the properties, but it seems plausible that with a high enough dimension of the underlying Euclidean space, it will be."
  p. 55-56, on even numbers of agents and set-valued rules: "Our conjecture in this general environment is that, for a sufficient number of dimensions, the rule selecting the geometric median is the smallest rule satisfying our three axioms, in the sense that any other nonempty-valued rule satisfying our three axioms must contain the set of geometric medians for any profile of ideal points."
- **Added:** 2027-01-01
- **Other AI projects on this source:** none of the 34 repositories of prior-repos.toml that could be searched on 2027-01-01, just before this folder was added, names the source (one could not be fetched; the copy of lefttosolve2/open-math-agents was from earlier that day).

## Statement

There are n agents with ideal points z_1, ..., z_n in R^d with the Euclidean norm; points may coincide. Z = (z_1, ..., z_n) is the profile. A rule gives a point phi(Z) for every profile, a set-valued rule a non-empty set of points. The axioms of the source (Axioms 2.2.1 to 2.2.3) are:

- anonymity: renaming the agents does not change the outcome;
- neutrality: phi(f(z_1), ..., f(z_n)) = f(phi(Z)) for every isometry f of R^d;
- Maskin monotonicity: if x = phi(Z) and z'_i is on the segment from z_i to x for every i, then phi(Z') = x. (The source states the axiom with Maskin's monotonic transformations at x and shows in its Lemma 2.3.1 that these are the profiles Z' just described.)

For set-valued rules the last axiom reads: if x is in phi(Z) and Z' is as above, then x is in phi(Z'). The source does not write the axioms out for this case, but speaks of their natural counterparts.

The geometric median GM(Z) is the set of the points x with the smallest sum of the |z_i - x|. It is one point if n is odd or Z is not on a line.

**Target.** For which n >= 4 and d is GM the only rule with the three axioms? The source takes n odd throughout its main part, so the first case is n = 5.

**Claimed here (written proof, PROOF.md):** for d >= 2 and every odd n >= 5 there is another rule, defined on all profiles, with the three axioms. For even n >= 6 and d >= 2 there is a set-valued one that gives a single point at every profile not on a line. For n = 4 a set-valued rule that gives a single point at every profile not on a line equals GM at these profiles.

There is no Lean statement.

## Literature check

- **Searches** (2027-01-01):
  - `conjecture-lab prior --no-fetch` with both DOIs of the source, the address of the thesis, and the words "geometric median", "Maskin monoton", "Brady, Chambers", "May's theorem", "spatial voting": 28 of the 29 repositories were searched (aadrianvv/kiwi-math-slopdrop had no copy; about 24000 files above 256 kB were not read). No match on the DOIs, the address, "Maskin monoton" or "Brady, Chambers". The matches on "geometric median" are about random polygons, mean deviation of polynomial roots, integrals, polygon fans and CAT(0) spaces, or are parts of "hypergeometric median"; those on "May's theorem" and "spatial voting" are about other questions.
  - OpenAlex: the 3 works that cite the record of 2016 and the 4 that cite the record of 2017 (listed below). A search of titles, abstracts and keywords for geometric median with Maskin monotonicity, anonymity, neutrality, axioms or social choice, for "May's theorem" with spatial, for directional equilibrium with voting and for Fermat point with social choice: 9 works, read by title; only the source and two of the works below are on the subject.
  - GitHub: code search for "geometric median" with "Maskin monotonicity" (0 files), with neutrality and anonymity (13 files, seen by name: copies of other papers and word lists); repository search for geometric median axioms voting (0).
  - Two web searches ("geometric median unique rule anonymity neutrality Maskin monotonicity more than three agents counterexample ..." and one with the names of evidencepress.org, airr.science and hexagonmath.org): the source, the works below, and works on strategyproofness of the geometric median. These three sites were not searched with their own search pages.
  - Again just before this folder was added: 34 of 35 repositories for "geometric median", "Maskin", "Brady and Chambers", "May's theorem", "social choice", "spatial voting" and "Fermat-Weber"; four web searches and one on alphaXiv, with a look at the newest papers on rules for points in Euclidean space (arXiv:2609.19394, abstract: strategyproof rules, no geometric median). Nothing on the question. hexagonmath.org could not be opened from here; a web search for it gave no page of that site.
  - Not searched: Google Scholar, MathSciNet, zbMATH; Zenodo only through the web searches.
- **Sources, opened on 2027-01-01 or the day before:**
  - The source, as said above. Theorem for n = 3: the geometric median is the only rule with the three axioms, in every dimension.
  - R. L. Brady, C. P. Chambers, "Spatial implementation", Games and Economic Behavior 94 (2015) 200-205, in the preprint https://chambers.georgetown.domains/SI6-1-15.pdf: with a variable number of agents, the geometric median is singled out by Maskin monotonicity together with reinforcement, replication invariance, mean equality and continuity (Theorem 2.1).
  - C. P. Chambers, F. Echenique, T. Hayashi, "Manipulation of belief aggregation rules", arXiv:2405.01655, extracts: uses the geometric median as one example of a rule with an invariance that is equivalent to Maskin monotonicity; nothing on uniqueness.
  - E. Shapiro, N. Talmon, "Constitutional governance in metric spaces", arXiv:2605.13362 (ADT 2026), extracts: cites the source for "axiomatic characterisations of the median as the unique rule satisfying anonymity and Maskin monotonicity". No new result on the question. (Theorem 1 here shows that in the plane this needs the restriction to three agents, which the source makes.)
- **Not read:**
  - UNREAD: K. Yamaguchi, "May's theorem in a rectilinear spatial model", Social Choice and Welfare 65 (2025) 701-719, doi:10.1007/s00355-025-01587-w (paywall). Seen: the abstract. With the distance |x_1 - y_1| + ... + |x_d - y_d| the median for this distance is the only rule with the three axioms for every odd n, and for even n "there exists no social choice function that satisfies these three conditions" (from the abstract). To compare: whether the body says anything on the Euclidean case with five or more agents, and its proof for even n with Theorem 3(b) here.
  - UNREAD: J. Duggan, "May's theorem in one dimension", Journal of Theoretical Politics 29 (2017) 3-21, doi:10.1177/0951629815603694. Seen: a summary of the abstract. It is on social preferences over a line with single-peaked voters (anonymity, neutrality, Pareto, transitivity), and characterizes majority rule for an odd number of voters. To compare: Theorem 3(a) here, which has other axioms.
  - UNREAD: D. P. Cervone and others, "Voting with rubber bands, weights, and strings", Mathematical Social Sciences 64 (2012) 11-27, doi:10.1016/j.mathsocsci.2011.08.003. Seen: a summary of the abstract. It defines voting rules by the geometric median (there called mediancentre); no characterization by axioms is announced.
  - UNREAD: H. Chung, J. Duggan, "Directional equilibria", Journal of Theoretical Politics 30 (2018) 272-305, doi:10.1177/0951629818775515. Seen: the abstract. A directional equilibrium is a point where forces of equal strength along the gradients of the voters balance; for Euclidean preferences this is the geometric median, which is the case of equal weights of the rule here. To compare: whether they use weights that depend on the directions.
  - UNREAD: S. Goel, W. Hann-Caruthers, "Optimality of the coordinate-wise median mechanism for strategyproof facility location in two dimensions", Social Choice and Welfare 61 (2023) 11-34 (arXiv:2007.00903); A. D. Miller, "The limits of tolerance", Games and Economic Behavior (2026), doi:10.1016/j.geb.2026.104103 (abstract seen: aggregation of intervals); and a paper on health risk (doi:10.1002/mma.9339). They cite the source; by title and abstract they are on other questions.
- **What is known:** n = 3: unique, in every dimension (Brady and Chambers). With more axioms and a variable number of agents: unique (Brady and Chambers 2015). With the rectilinear distance: unique for all odd n (Yamaguchi, by the abstract). That even n leaves no single-valued rule is known for the rectilinear distance (Yamaguchi, by the abstract); the source itself turns to set-valued rules for even n.
- **Verdict:** open in the source; no earlier answer was found in the places above. This folder adds written proofs that uniqueness fails for every n >= 5 in every dimension d >= 2, and that for n = 4 it holds off the line. On a line the median is the only rule for odd n; this short case is included for completeness.

## Target screen

- **Why this target:** May's theorem singles out majority rule by three simple axioms. The source asks whether the same three axioms single out the natural spatial rule, and names the number of agents and the dimension as the two unknowns.
- **Best known and the gap:** n = 3 settled, every other odd n open, with the guess that a high dimension helps.
- **What would count:** a second rule for some n and d, or a proof of uniqueness; better, the exact list of n and d.
- **First attack:** for the geometric median unit forces balance. Weights that depend only on the directions of the forces keep all three axioms. The work is to show that there is always exactly one point of balance.

## Plan

search.py writes profiles with whole-number coordinates at which the rule of PROOF.md does not choose the geometric median. verify.py checks this in exact arithmetic. That the rule has the axioms and exactly one outcome is proved by hand.
