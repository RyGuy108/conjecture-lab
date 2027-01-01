# Sets of distances that come back after two steps

- **Field:** graph theory (graph operators, the n-cube)
- **Source:** I. Havel, B. Zelinka, "On 2-periodic graphs of a certain graph operator", Discuss. Math. Graph Theory 21 (2001) 13-30, doi:10.7151/dmgt.1130, Conjecture on p. 29:
  "If S is an R(n)-fixed point for certain n >= 1 then S ⊆ [n]_o (i.e., S contains no even number)."
- **Added:** 2027-01-01
- **Other AI projects on this source:** no match in the repositories of prior-repos.toml (searched 2026-12-27 and 2027-01-01).

## Statement

Let S be a set of numbers from 1 to n. Join two 0-1 vectors of length n if the number of places in which they differ is in S. Let T(S) be the set of the numbers of places in which two vectors differ that are at distance more than 2 in this graph. S is an R(n)-fixed point if T(T(S)) = S and S is neither empty nor the set of all numbers from 1 to n.

**Target.** Show that an R(n)-fixed point contains no even number.

There is no Lean statement.

## Literature check

- **Searches** (2026-12-27, repeated 2027-01-01 where marked):
  - The AI repositories of prior-repos.toml: "Havel", "Zelinka", "2-periodic", "periodic distance set", and on 2027-01-01 also the DOI of the source: other problems, not this one.
  - OpenAlex: two works cite the source; both looked at, neither treats the conjecture.
  - GitHub code search, two web search engines: nothing on the conjecture. Web search and alphaXiv repeated 2027-01-01: nothing.
  - Not searched: Google Scholar, MathSciNet, zbMATH.
- **Sources:**
  - The source, opened 2026-12-27 and again 2026-12-28, read.
  - Related, about graphs that are isomorphic to the complement of their square ("square-complementary" graphs): arXiv:1808.01313 and arXiv:2609.28702, opened 2027-01-01; neither cites the source or treats distance sets of the cube. M. Milanic, A. S. Pedersen, D. Pellicer, G. Verret, Discrete Math. 327 (2014) 62-75, not opened.
- **What is known:** the operator assigns to a graph the graph of all pairs of vertices at distance more than 2. The source describes graphs that come back after two steps, and gives many R(n)-fixed points made of odd numbers. For the conjecture it shows that a fixed point has neither only even numbers nor all of them (Proposition 4). On p. 29 it takes a fixed point A, with B the set of distances at most 2 for A, C the rest of B, and D the set of distances at most 2 for C, and splits into three cases: I, B and D both contain all even numbers, which is what the conjecture says; II, exactly one of them does, which it excludes; III, neither does, which it leaves open.
- **Verdict:** open in the source; no answer found in the places above. This folder adds a written proof.

## Target screen

- **Why this target:** a statement on finite sets of numbers that a program can test for small n.
- **Best known and the gap:** case III of the source is left. The proof here does not use this division; it excludes even numbers directly.
- **What would count:** a proof for all n, or one fixed point with an even number.
- **First attack:** look at the least even number in S and in T(S).

## Plan

Translate the operator into conditions on triples of numbers, and follow the least even number of S and T(S). verify.py lists all fixed points for small n.
