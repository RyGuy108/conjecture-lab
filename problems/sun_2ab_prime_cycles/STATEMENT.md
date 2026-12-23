# Cycles of 1..n with every 2ab-1 (or 2ab+1) prime, finite check

- **Field:** math (combinatorial number theory, computation)
- **Source:** Z.-W. Sun, "Some new problems in additive combinatorics", arXiv:1309.1679,
  Conjecture 3.18 (dated 2013-09-17 in the text; v7 of 31 Oct 2013 and v9 both carry it under that
  number), second sentence. Formalized in google-deepmind/formal-conjectures (clone `fcc65ae`),
  `FormalConjectures/OEIS/229232.lean`, `OeisA229232.conjecture_2` and `conjecture_3`
  (`@[category research open]`).
- **Added:** 2026-12-13

## Statement

A *cycle* for n is a cyclic arrangement (i_1, ..., i_n) of 1, ..., n (a permutation, read
cyclically, so i_{n+1} = i_1). Sun's Conjecture 3.18, second sentence:

- **(minus)** for every n > 1 there is a cycle with 2 i_k i_{k+1} - 1 prime for all k = 1..n;
- **(plus)** for every n >= 1, n != 4, there is a cycle with 2 i_k i_{k+1} + 1 prime for all k.

Edge cases as in the Lean statements: n = 1 uses the pair (1, 1) (plus: 3 is prime; minus: 1 is not,
hence n > 1); n = 2 uses the pair (1, 2) twice. Equivalently, for n >= 3, the graph G-(n) (resp.
G+(n)) on {1..n} with an edge ab when 2ab - 1 (resp. 2ab + 1) is prime is Hamiltonian. The Lean
`conjecture_2`/`conjecture_3` say exactly this (π : Perm (Fin n), neighbour index (i+1) % n).
n = 4 (plus) fails: 4's only neighbour is 2 (2*4*1+1 = 9, 2*4*3+1 = 25).

This problem's target is the finite statement: **(minus) holds for 2 <= n <= N- and (plus) holds for
1 <= n <= N+, n != 4**, each n with an explicit cycle. It does not settle the conjecture.
(Sun's first sentence, about i_k i_{k+1} - 1 and OEIS A229232, is a different statement; not
treated here.)

## Literature check

- **Searches (all 2026-12-13):**
  - WebSearch `Sun arXiv 1309.1679 "2i_k i_{k+1}-1" prime cyclic arrangement conjecture` -> the
    arXiv versions, ar5iv, OEIS A228917.
  - WebSearch `OEIS circular permutations "2*i_1*i_2-1" OR "2i_1i_2-1" prime Sun` -> OEIS A229232,
    A228956, A229141, A229005, arXiv 2610.06289.
  - WebSearch `"circular permutation" "2i_ki_{k+1}" OR "2ab-1" OR "2xy-1" prime Hamiltonian cycle
    Sun conjecture verified` -> 2610.06289, 2609.19114, 2003.00729, 1811.10503; nothing on products.
  - WebSearch `mathoverflow Sun conjecture circular permutation product "2ij-1" OR "2ij+1" prime
    Hamiltonian` -> no MathOverflow hit; same arXiv papers.
  - `gh search code "1309.1679"`, `"OeisA229232"`, `"2*i*j-1" circular` -> formal-conjectures file;
    lefttosolve2/open-math-agents reductions for conjecture_2/3; oneski/left-to-solve-dossiers
    (no computation); unrelated Sun repos (unit residue cycles, finite-field variants).
  - grep of the local formal-conjectures clone for `229232` -> only the file above.
  - DataCite API and oeis.org search pages: blocked by this environment's proxy (not searched).
- **Sources (opened 2026-12-13):**
  - Z.-W. Sun, Some new problems in additive combinatorics, arXiv:1309.1679 v7 and v9 (published as
    Nanjing Univ. J. Math. Biquarterly 36 (2019) 134-155, per citing repos): Conjecture 3.18; Remark
    3.18 gives only an n = 23 example for the ij - 1 version; no verification range for the 2ab-1
    part.
  - OEIS A229232 (via WebFetch): counts the ij - 1 version (a(n), n <= 21, von Brömssen 2025); its
    comments repeat the 2ab -/+ 1 conjecture with no data for it.
  - formal-conjectures `OEIS/229232.lean` (local clone `fcc65ae`).
  - lefttosolve2/open-math-agents, `reductions/OeisA229232.conjecture_{2,3}.R1.lean` (raw GitHub):
    split into H1 = "n <= 16" (Lean proofs `proofs/...R1.H1.lean`, by explicit cycles + decide;
    unreviewed) and the open part n > 16; a parity split of n > 16 with no content.
  - Z.-W. Sun, On permutations of {1,...,n} and related topics, arXiv:1811.10503 (J. Algebraic
    Combin.): Conj. 4.3 (k*sigma(k) +/- 1 prime, linear permutations), not this statement.
  - X.-Q. Luo, Y.-F. She, arXiv:2610.06289, and Y.-F. She, arXiv:2609.19114: finite-field
    primitive-element analogues and prime circles (sums), not products of integers.
- **What is known:** No proof or disproof. Best computational range found: n <= 16 for both
  versions (open-math-agents, unreviewed Lean). Related counting entries (A229232 etc.) are for
  ij - 1. Nothing on density heuristics for this graph.
- **Verdict:** open. No earlier source for a certified range beyond n = 16 was found (searches of 2026-12-13; DataCite and
  the oeis.org search pages not searched); the n <= 16 bracket is re-checked here,
  not assumed.

## Target screen

- **Why this target:** a `research open` formal-conjectures statement where each n has a small exact
  witness (a cycle), so a large finite range is cheap and fully checkable.
- **Best known and the gap:** n <= 16 (unreviewed Lean). Gap: n > 16.
- **What would count:** full: a construction proved for all n (unlikely, see Plan) or a
  counterexample n. Partial: explicit certified cycles for every n up to N for both versions,
  N >= 3000; plus a stated heuristic for why the conjecture should hold.
- **First attack:** grow cycles by insertion: given a valid cycle C(n-1), put n between consecutive
  a, b of C(n-1) with 2an -/+ 1 and 2bn -/+ 1 prime. One integer (a) per n is a certificate, and
  validity follows by induction. Fall back to a Posa-rotation Hamiltonian-cycle search where
  insertion fails (small n), storing those cycles in full.

## Plan

search.py drives a C helper that keeps the cycle as a successor array, inserts n after the least
valid a, and otherwise runs a randomized Posa rotation search for a fresh cycle. Certificates go to
`result.json.gz`: per version, full "base" cycles and then one insertion point per n. verify.py
(independent) replays the insertions with exact integer primality (trial division below 10^6,
otherwise Miller-Rabin with the first 13 primes as bases, proven deterministic below 3.3 * 10^24 by
Sorenson-Webster 2015), checks each base cycle in full, and re-traverses the final cycle in full.
It also confirms n = 4 (plus) is impossible by brute force over all 24 orders.
A proof for all n is out of reach: the conjecture implies that vertex n has two neighbours, i.e.
two primes p = -/+1 (mod 2n) with p < 2n^2, a least-prime-in-progression statement (modulus q = 2n,
bound about q^2/2) beyond Linnik-type results; RESULT.md records this.
