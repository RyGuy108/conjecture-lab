# Two-dimensional Ducci sequences: which sizes always vanish

- **Field:** combinatorics, discrete dynamical systems (Ducci sequences)
- **Source:** F. Breuer, "Ducci sequences in higher dimensions", INTEGERS 7 (2007) #A24, https://math.colgate.edu/~integers/h24/h24.pdf, Example 2 and the paragraph after it, p. 11 (read 2026-12-27 through a fetch tool, which quoted the lines below). Zenodo copy 10.5281/zenodo.8281177.
  "It is easy to show that all D2-sequences vanish if min(n1, n2) ≤ 2, and it follows from [11] and the above argument that there exist diverging 3 × 3, 8 × 8 and 16 × 16 D2-sequences. Computations suggest that all D2-sequences vanish if n1 or n2 equals 4, and that some 3 × 5 and 5 × 5 D2-sequences diverge, whereas all 3 × 7 sequences seem to be bounded. What about other values of n1 and n2?"
- **Added:** 2026-12-27 (draft; not yet a lab folder)
- **Other AI projects on this source:** eliottcassidy2000/math cites the paper in five research notes on the one-dimensional Ducci and Gilbreath maps (binary dynamics, shift polynomials); none treats D2 or two-dimensional arrays (read 2026-12-27).

## Statement

For integers n1, n2 >= 1 let M = M_{n1 x n2}(Z), indices i mod n1 and j mod n2. The map D2: M -> M is

    D2(a)_{i,j} = |a_{i,j} + a_{i+1,j+1} - a_{i+1,j} - a_{i,j+1}|.

The D2-sequence of a is a, D2(a), D2^2(a), .... It *vanishes* if some D2^m(a) is the zero array, is *bounded* if its entries are bounded, and is *unbounded* (Breuer: diverges) otherwise. A bounded sequence of integer arrays takes finitely many values, so it is eventually periodic.

**Question.** For which (n1, n2) do all D2-sequences vanish? In the source this is the question "What about other values of n1 and n2?" after the sentences quoted above. That they all vanish when n1 or n2 equals 4 is a suggestion from computations there, not a question.

**What this folder states** (PROOF.md):

- **Theorem 1.** All D2-sequences on n1 x n2 arrays vanish if and only if min(n1, n2) <= 2. In particular the suggestion for n1 or n2 = 4 is false: for every n >= 3 there is an unbounded D2-sequence on 4 x n arrays.
- **Theorem 2.** If n1 or n2 is a power of 2, every D2-sequence vanishes or is unbounded; none ends in a non-zero cycle.
- **Theorem 3.** If 4 divides n1 and n2 >= 3 (or the same with the roles exchanged), there is an unbounded D2-sequence on n1 x n2 arrays.

Not claimed: the claim of Breuer (citing Chamberland) that 3 x 3 has diverging sequences was not rechecked, and for sizes such as 3 x 5, 3 x 7 or 5 x 7, where 4 divides neither side, it is shown only that some sequence does not vanish, not whether one is unbounded.

There is no Lean statement.

## Literature check

- **Searches** (2026-12-27; earlier ones by the search task on the same day are in round4-2026-12-27/partitions-sequences/work/harvest2/notes.md):
  - `uv run conjecture-lab prior --no-fetch --source https://math.colgate.edu/~integers/h24/h24.pdf --term "Ducci sequences in higher dimensions" --term "Breuer" --term "D2-sequence" --term "two-dimensional Ducci" --term "Ducci"` over the 27 repositories of prior-repos.toml: matches only for one-dimensional Ducci sequences (blakestone-x/math, eliottcassidy2000/math, the-omega-institute/trureturing) and for other people named Breuer. Nothing on D2.
  - Clones (depth 1, 2026-12-27) of aadrianvv/kiwi-math-slopdrop, 73is37backwards/loose-ends, richcfno1/formal-math-studies, Saliodev/solved-conjectures, Gh0stBlock/open-math-agents and Gh0stBlock/kimberling-h357, text search for "ducci": one hit, an OEIS entry on one-dimensional Ducci cycles mod 2 (A138004) in Gh0stBlock/open-math-agents. The list of all Gh0stBlock repositories could not be read (the GitHub API is limited to set repositories here and the profile page is closed to the fetch tool); Gh0stBlock/CubeJerry could not be cloned.
  - GitHub code search: `"Ducci sequences in higher dimensions"` (24 files: reference lists, Wikipedia copies, Breuer's own home page, one-dimensional Ducci notes); `"D2-sequences"` (nothing on Ducci); `Ducci "4 x n" OR "4x5" D2 Breuer` (0).
  - OpenAlex: the paper (W2140072061) and its 9 citing works, titles and abstracts read: circulant matrices from Ducci sequences, Ducci sequences with primes, function-field Ducci, a catalog of "dynamical structural laws" (Tsiokos, Zenodo 2026), Horadam and Jacobsthal tuples, a tensor abstract. None is about D2. Full-text search "Ducci matrix two-dimensional diverge": nothing on D2 (a 2007 thesis on three-dimensional weighted Ducci maps of 3-tuples).
  - Web search for the operator: Breuer's paper, one-dimensional papers, and A. Clausing, "Ducci matrices", Amer. Math. Monthly 125 (2018) 901-921, doi 10.1080/00029890.2018.1523661. arXiv:2503.04182 ("Ducci matrices in p-adic context", read through a fetch tool): one-dimensional maps x -> |Ax|, does not cite Breuer. Wikipedia "Ducci sequence": only one-dimensional tuples.
  - Not searched or not read: Google Scholar, MathSciNet, zbMATH; Clausing's Monthly paper (paywalled; D2 is a map of the form x -> |Ax| on Z^{n1 n2}, so that paper may hold general facts that apply); the Tsiokos supplement PDF (Zenodo 23187548, not readable here).
- **Sources:**
  - F. Breuer, INTEGERS 7 (2007) #A24, opened 2026-12-27 (PDF through a fetch tool; p. 11 and the caption of Table 1, p. 12, quoted). Table 1 marks 3 x 5 and 5 x 5 divergence as suspected only.
  - M. Chamberland, "Unbounded Ducci sequences", J. Difference Equ. Appl. 9 (2003) 887-895: not opened; cited from Breuer as [11].
- **What is known:** Breuer states, without proof, that all D2-sequences vanish if min(n1, n2) <= 2 and, from Chamberland's work, that diverging 3 x 3, 8 x 8 and 16 x 16 D2-sequences exist. His Table 1 (p. 12) also marks 3 x 6 as known to diverge. **Theorems 10 and 15 of the source contain the arguments of section 2 of PROOF.md:** all arrays over F2 vanish if and only if one side is a power of 2 (Theorem 10 (1); Lemmas 2 and 3 here), and the proof of Theorem 15 has the step from there to integers and the descent by halving used for Theorem 2 here. Theorem 15 itself is for bounded operators, and D2 is not one. So for sizes where no side is a power of 2, "not all vanish" is in the source. The rest is computational suggestion, including "all D2-sequences vanish if n1 or n2 equals 4".
- **Verdict:** open in the source, a question rather than a numbered conjecture; no later work on D2 was found in the places above. This folder adds Theorems 1 to 3, which settle which sizes always vanish and show that the suggestion for n1 or n2 = 4 is false.

## Target screen

- **Why this target:** an explicit question with a computational suggestion in a 2007 paper, with no follow-up found. An obscure variant of a classical problem.
- **Best known and the gap:** min(n1, n2) <= 2 vanish (stated, not proved, by Breuer); divergence for 3 x 3, 8 x 8, 16 x 16 (Breuer from Chamberland) and, by his Table 1, 3 x 6; a sequence that does not vanish if no side is a power of 2 (his Theorem 10 (1)). For a side divisible by 4 nothing but 8 x 8 and 16 x 16.
- **What would count:** the exact list of sizes on which all sequences vanish (full); a disproof of the suggestion for n1 or n2 = 4 (partial); the sizes with unbounded sequences (beyond this folder).
- **First attack:** reduce mod 2, where D2 is linear, to get non-vanishing (as the source does); look for self-similar starts D2^k(a) = c (a shifted) on 4 x n.

## Plan

PROOF.md proves the three theorems. verify.py rechecks the exact identities that the proof needs, from the record, with its own code: the cylinder identity, the torus identity for each n from 4 to 120, the 4 x 3 identity, and two-step vanishing on recorded arrays with a side at most 2. check_lemmas.py tests the lemmas on small cases.
