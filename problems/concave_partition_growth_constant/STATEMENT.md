# The growth constant of concave partitions: ln pc(n) ~ (9 zeta(3)/pi^2)^(1/3) n^(1/3) (ln n)^(2/3)

- **Field:** combinatorics (integer partitions, monomial ideals)
- **Source:** J. Snellman, M. Paulsen, "Enumeration of concave integer partitions", J. Integer Seq. 7 (2004), Article 04.1.3, https://cs.uwaterloo.ca/journals/JIS/VOL7/Snellman/snellman2.pdf, p. 9:
  "We also conjecture that log pc(n) grows as n1/3, i.e. approximately as fast as super-concave partitions."
  (arXiv math/0309065 is the preprint.) The order of growth was settled first by GitHub richcfno1/formal-math-studies, `studies/concave-partition-growth` (2026-12-20), which leaves the constant open; that is the target here.
- **Added:** 2026-12-27
- **Other AI projects on this source:** richcfno1/formal-math-studies (above): the order n^(1/3)(ln n)^(2/3) with explicit constants, Lean-checked; its note says "The estimates leave open whether G^3/(nL^2) tends to a constant." Since then (read 2027-01-01) alexlegeartis/MathNotSlop, `results/number-theory/snellman-paulsen-concave-partition-growth` (29 December 2026, A. Kravatskiy), gives another proof of the order; it credits the order to richcfno1 and names this folder for the constant, which it does not prove.

## Statement

For a partition lambda = (lambda_1 >= lambda_2 >= ... > 0) let F(lambda) = {(x, y) in N^2 : x < lambda_(y+1)} be its Ferrers set and I(lambda) = N^2 \ F(lambda) the exponent set of the monomial ideal it defines in K[x, y]. The partition is *concave* if I(lambda) is integrally closed (Definition 1 of the source), and pc(n) is the number of concave partitions of n, with pc(0) = 1 (the empty partition). The sequence is OEIS A084913.

**Target.** Find c = lim ln pc(n)/(n^(1/3) (ln n)^(2/3)), or show that the limit does not exist. Here ln is the natural logarithm.

**Claimed here (written proof, PROOF.md):** the limit exists and equals (9 zeta(3)/pi^2)^(1/3) = 1.03107... Checked by program: pc(n) for n <= 150 in two independent ways (verify.py), and the lemmas of PROOF.md on small cases (check_lemmas.py).

There is no Lean statement.

## Literature check

- **Searches** (2026-12-27):
  - `conjecture-lab prior --no-fetch` in the 27 repositories of prior-repos.toml, with the source's address and the words "concave partition", "concave partitions", "concave integer partition", "integrally closed monomial", "Snellman", "A084913", "9 zeta(3)/pi", "9\zeta(3)": nothing on pc(n). Matches were unrelated: integral closure and normality of monomial ideals (FlareZ123/sniper), other works of Snellman (the-omega-institute/trureturing), hashes containing "A084913" (lefttosolve2/open-math-agents), the phrase "concave partitions" of an edge set (openai/math), zeta(3) in other sums.
  - Repositories outside prior-repos.toml, cloned and searched as text for "concave partition", "concave integer", "Snellman": 73is37backwards/loose-ends and Saliodev/solved-conjectures (nothing); richcfno1/formal-math-studies (only `studies/concave-partition-growth`, commit f88d749 of 2026-12-27, read). aadrianvv/kiwi-math-slopdrop is in prior-repos.toml (searched above). The eight repositories of GitHub user Gh0stBlock (listed by GitHub repository search `user:Gh0stBlock`: apex, hager-quadrature-bound, gaussian-fermat-catalan, pierce-expansion-bound, kimberling-h357, prime-representation-counts, word-separation-bounds, fibonacci-squarefree): none is on partitions or monomial ideals.
  - Repeated 2026-12-28, before adding this folder: `conjecture-lab prior --source arXiv:math/0309065` with the terms "concave partition", "concave integer", "Snellman", "integrally closed monomial", "A084913" over the 29 repositories of prior-repos.toml (no match on the source; term hits read: halving-line chain partitions in openai/math, log-concave sequences elsewhere, and Jan Snellman's Kozlov-polytope questions in the-omega-institute/trureturing, a different paper); the 148 repositories of GitHub user dylanireland (names and descriptions listed by repository search, and code search `user:dylanireland` for "Snellman", "concave partitions", "concave integer", "integrally closed monomial": nothing); GitHub code search `"concave partitions"` (22 results) and `"concave integer partitions"` (16): only richcfno1, OEIS copies and the halving-line preprint; OpenAlex (five wordings, since 2004): concave compositions papers and Almkvist (above).
  - GitHub code search: `"concave partitions" growth` (6 results: richcfno1 and two unrelated), `"concave integer partitions"` (16: richcfno1 and copies of OEIS entries), `A084913`, `"Snellman" "concave"`, `"integrally closed monomial ideals" colength asymptotic`: no other work on the growth of pc(n).
  - OpenAlex: the works citing arXiv math/0309065 (6): T. Enkosky, B. Stone (Discrete Math. 2014), S. Corteel, C. Savage, H. Wilf (2005), G. Almkvist, "Asymptotics of various partitions" (arXiv math/0612446, 2006), S. Corteel, S. Lee, C. Savage (2006 and 2012), B. Talay (thesis, 2018). Almkvist's Section 7 treats the super-concave count (the product over triangular numbers), not pc(n) (read through WebFetch). A semantic search on the number of convex lattice chains and integrally closed monomial ideals of given colength found J. Bureaux, N. Enriquez, "On the number of lattice convex chains", Discrete Analysis 2016 (chains with fixed end points in a square, not this count; title and venue only).
  - Web search: "number of concave integer partitions asymptotic ... integrally closed monomial ideals colength" and `"concave partitions" OR "concave integer partitions" growth constant zeta(3) Snellman Paulsen conjecture disproved`: only the source, its arXiv versions and OEIS A084913.
  - OEIS A084913 (read 2026-12-27 through WebFetch): no FORMULA section and no comment on growth.
  - Not searched: Google Scholar, MathSciNet, zbMATH; Zenodo could not be reached from this machine.
- **Sources:**
  - J. Snellman, M. Paulsen, J. Integer Seq. 7 (2004), Article 04.1.3, opened 2026-12-27 (the conjecture on p. 9, Definition 1, the definition of pc(n)); arXiv math/0309065, read in an earlier session of this round.
  - richcfno1/formal-math-studies, `studies/concave-partition-growth`: README.md, notes/STATUS.md, writeup/main.md, metadata.json, opened 2026-12-27; README and STATUS.md read again 2026-12-28 at the same commit f88d749 ("The normalized leading constant is undetermined"). Read again the day this folder is added.
  - OEIS A084913 and its b-file (n <= 150, by V. Jovovic), opened 2026-12-27 and earlier this round.
  - G. Almkvist, arXiv math/0612446, opened 2026-12-27 through WebFetch (Section 7 only).
  - V. Crispin Quiñonez, "Integrally Closed Monomial Ideals and Powers of Ideals", Research Reports in Mathematics 7 (2002), Stockholm University, Theorem 3.8: not opened; cited by richcfno1 for the block decomposition and the colength formula.
  - I. Bárány, J. Pach, "On the number of convex lattice polygons", Combin. Probab. Comput. 1 (1992) 295-302, read in an earlier session of this round: polygons up to lattice equivalence, exp(O(A^(1/3))); V. I. Arnold (1980) as cited there.
- **What is known:** Snellman and Paulsen conjecture that ln pc(n) grows as n^(1/3). richcfno1/formal-math-studies (December 2026, unrefereed, Lean-checked) proves 2^(-41) n L^2 <= (ln pc(n))^3 <= 19^3 n L^2 for n >= 16, L = 1 + ln n, so the conjecture fails in its "grows as n^(1/3)" reading and holds for the exponent only; it leaves the constant open. The colength formula of a chain is older (Crispin Quiñonez 2002, as cited there).
- **Verdict:** the order is settled (richcfno1); the constant was open in every place searched. This folder adds a written proof that the constant is (9 zeta(3)/pi^2)^(1/3), reviewed for correctness by account D on another model (RESULT.md, Review).

## Target screen

- **Why this target:** a precise question that the latest work on the conjecture leaves open, with a clean answer.
- **Best known and the gap:** the two-sided bound with constants 2^(-41/3) and 19 (richcfno1); the limit, if any, was unknown.
- **What would count:** the exact constant; or a lower or upper constant better than the known ones.
- **First attack:** write the colength of a chain as (1/2) integral X_C^2 plus a perimeter term, linearise the square for an upper bound (Rankin), and use independent slope blocks with a tilted measure for the lower bound.

## Plan

verify.py recomputes pc(n) for n <= 150 by counting multisets of primitive vectors column by column, and for n <= 32 from the definition, and compares both with the recorded table (equal to the OEIS b-file). search.py builds the table row by row. check_lemmas.py tests every lemma of PROOF.md that a finite case reaches. The analytic estimates are in PROOF.md only.
