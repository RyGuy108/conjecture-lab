# Constant words are the worst placed vertices of a de Bruijn network

- **Field:** graph theory (interconnection networks)
- **Source:** J.-C. Bermond, Z. Liu, M. Syska, "Mean eccentricities of de Bruijn networks", Networks 30 (1997) 187-203, doi:10.1002/(SICI)1097-0037(199710)30:3<187::AID-NET4>3.0.CO;2-H (also INRIA report RR-2114, 1993). Read on 2027-01-01 in the authors' copy, dated August 6, 1993 (www-sop.inria.fr/members/Jean-Claude.Bermond/PUBLIS/BLS97.pdf); page numbers here are the printed ones of that copy, and the pages of the journal were not compared. p. 17:
  "Conjecture: For any d >= 2 and D >= 2, the vertices a· · ·a, a in A, have the maximal mean eccentricity in UB(d, D)."
  "This conjecture is numerically verified for the binary de Bruijn network UB(2, D) with diameters up to 18. However, we were unable to prove it for the general case."
  The conjecture does not say that no other vertex reaches the maximum.
- **Earlier version:** M. Syska, "Communications dans les architectures à mémoire distribuée", thesis, Université de Nice - Sophia Antipolis, 15 December 1992 (www-sop.inria.fr/members/Michel.Syska/publications/sys92b.pdf). p. 103, in French: the same conjecture for d >= 2 and D >= 2, with the remark that it "devrait bientôt devenir une proposition" (should soon become a proposition). p. 113: "Conjecture 4.3.1 The vertex 0· · ·0 is the vertex of maximal mean eccentricity." The computations up to diameter 25 that are mentioned there were a search for the least mean eccentricity.
- **Added:** 2027-01-01
- **Other AI projects on this source:** no match in 34 of the 35 repositories of prior-repos.toml, searched on 2027-01-01 just before this folder was added (one could not be fetched; the copy of lefttosolve2/open-math-agents was from earlier that day).
- **Note on the DOI:** it contains the characters < > and ;, at which the checker ends a source. So `status.toml` has its first part, which names the issue of the journal, together with the address of the authors' copy that was read.

## Statement

The undirected de Bruijn network UB(d, D), d >= 2, has the n = d^D words of length D over an alphabet of d letters as vertices. The word x_0 x_1 ... x_(D-1) is joined to x_1 ... x_(D-1) b and to b x_0 ... x_(D-2) for every letter b. The source defines "e(X), the mean eccentricity of a vertex X, as the average distance from X to all the other vertices of the graph". So e(x) is the sum of the distances from x divided by n - 1 (its formula (2.1), p. 4).

**Target (the conjecture).** In UB(d, D) the words a...a, with all letters equal, have the largest mean eccentricity.

**Claimed here (written proof, PROOF.md):** this is true for all d >= 2 and D >= 2, and no other word has the same value. So the largest value is D - c_d + o(1) for fixed d and D -> infinity, where c_d is the limit of D - e(a...a). That this limit exists, a recursion for it and its values for d <= 7 are in the source (below); what is added is that it belongs to the largest value.

There is no Lean statement.

## Literature check

- **Searches** (2027-01-01):
  - `conjecture-lab prior` with the source and the terms "eccentricities of de Bruijn", "de Bruijn network", "mean eccentricity": nothing on the question (the last term occurs in work of FlareZ123/sniper on other graphs). 34 of 35 repositories were searched; files above 256 kB were left out.
  - OpenAlex: the 10 works that cite the article, by title, and the abstracts given there; 82 titles found with six wordings on distances, balls, eccentricity and path lengths in de Bruijn networks. None is about the conjecture.
  - GitHub repository search: 0 results. alphaXiv and web searches, also with the words Zenodo 2026, hexagonmath.org, evidencepress.org, airr.science and clanklab.org: nothing on the conjecture.
  - Web and alphaXiv searches again just before this folder was added, in other words (average distance, transmission, closeness of the loop vertices): nothing on the conjecture.
  - Not searched: Google Scholar, MathSciNet, zbMATH, and Zenodo's own search.
- **Sources, opened 2027-01-01:**
  - J. Fàbrega, J. Martí-Farré, X. Muñoz, "Distance-layer structure of the De Bruijn and Kautz digraphs: Analysis and application to deflection routing" (Networks, 2023, doi:10.1002/net.22177): searched for the words of the question. It is on directed networks and on the mean distance over all pairs, and cites the article as a related result.
  - V. Horan and others, on identifying codes in undirected de Bruijn graphs, arXiv:1508.00403: searched for the words of the question. It cites the report RR-2114 and asks about the usual eccentricity, not about the mean.
  - The source, in the authors' copy. Compared with PROOF.md: Proposition 3.2 (p. 11) and Lemma 3.3 (p. 19) describe the vertices at a given distance from a...a, as Lemmas 3 and 4 here do. Proposition 3.4 (p. 21) proves that D - e(a...a) has a limit, and p. 22 to 24 give a recursion for it with two indices. Its values are 2.199706532 for d = 2 (Table 4, p. 26) and 1.09605, 0.72359, 0.53752, 0.42652, 0.35304 for d = 3 to 7 (Proposition 3.6, p. 27, called truncated there; for d = 4 the value is 0.723600..., so the printed digit is one unit low). The recursion of Theorem 3 here gives the same numbers, computed again on 2027-01-01. Propositions 3.8 and 3.9 (p. 32, 33): the limsup of e(x) - e(a...a) is less than 0.2155 for d = 2, 0.0393 for d = 3, and less for larger d. Theorem 1 replaces these bounds by 0.
- **UNREAD, with what has to be compared:**
  - The printed article in Networks: whether its text differs from the authors' copy.
  - Z. Liu, T.-Y. Sung (1996), on routing and transmitting problems in de Bruijn networks; the theses of Moreno and of D. Coudert; papers on broadcasting in de Bruijn networks. Only titles or parts were seen.
- **What is known:** the conjecture with a check for d = 2 and D <= 18, bounds for all vertices, and the asymptotic value for a...a with a recursion, all in the source.
- **Verdict:** no earlier answer was found in the places above. This folder adds a written proof. Its comparison lemma (PROOF.md, Lemma 1) is a standard compression argument and is not presented as a contribution.

## Target screen

- **Why this target:** it is the main conjecture of the article and stands in its abstract; the words a...a are natural places to avoid when a service is placed in such a network.
- **Best known and the gap:** a check for d = 2, D <= 18, and a bound on the difference (less than 0.2155 in the limit for d = 2); no proof.
- **What would count:** a proof for all d and D, or a counterexample; the list of all extremal words.
- **First attack:** describe the ball around x as a union of sets of words with prescribed letters, and compare with the ball around a...a for each radius. This settled it.

## Plan

search.py computes the distances in small networks from the displacement of the walks and writes the largest sums. verify.py computes them again by breadth-first search. The theorem is proved by hand.
