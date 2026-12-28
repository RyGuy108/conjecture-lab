# Pairs of points joined by monotone sequences

- **Field:** combinatorics (ordered point sets)
- **Source:** T. Nakamigawa, M. Watanabe, "Separating pairs of points in the plane by monotone subsequences", Australas. J. Combin. 30 (2004) 223-227, https://ajc.maths.uq.edu.au/pdf/30/ajc_v30_p223.pdf, p. 224:
  "Conjecture 1. Let n and k be positive integers. Then f(n, k) = t(n, k)."
  "Conjecture 2. Let n = mk + 1 with m ≥ k ≥ 1. Then every n-set S ⊂ R^2 contains a point v such that n_k(v) ≥ m − k + 1."
- **Added:** 2026-12-27
- **Other AI projects on this source:** no match in the repositories of prior-repos.toml (searched 2026-12-27).

## Statement

S is a set of n points in the plane. Two points of S are k-linked if there is a sequence of k + 1 points of S, weakly monotone in both coordinates, whose ends they are. n_k(v) is the number of points k-linked with v, and f(n, k) is the least number of k-linked pairs in a set of n points. Put n_i = floor((n + i - 1)/k) for i = 1, ..., k, and t(n, k) = sum of (n_i - k + 1)(n_i - k)/2 for n > k^2, and 0 for n <= k^2.

**Target.** Conjectures 1 and 2. Conjecture 2 implies Conjecture 1 (source, p. 224).

There is no Lean statement.

## Literature check

- **Searches** (2026-12-27):
  - The AI repositories of prior-repos.toml: the authors, "k-linked pairs", "monotone subsequence", "separating pairs of points": nothing on this question.
  - OpenAlex: no work is listed as citing the source. The 26 works that cite the paper of Alon, Füredi and Katchalski, by title: nothing. Works on the Erdős-Szekeres theorem and on numbers of monotone subsequences: a different count (all sequences, not pairs of ends).
  - GitHub code search and two web search engines: nothing.
  - Not searched: Google Scholar, MathSciNet, zbMATH.
- **Sources:**
  - The source, opened 2026-12-27, read in full.
  - Not read: N. Alon, Z. Füredi, M. Katchalski, "Separating pairs of points by standard boxes", European J. Combin. 6 (1985) 205-210, quoted from the source for k = 2.
- **What is known** (from the source): f(n, k) = 0 exactly for n <= k^2 (Erdős and Szekeres 1935); f(n, 2) = t(n, 2) (Alon, Füredi and Katchalski 1985); Conjecture 2 for m >= (k - 1)^2, and so f(n, 3) = t(n, 3); and t(n, k) - c_k <= f(n, k) <= t(n, k) for k >= 4.
- **Verdict:** open in the source for k >= 4; no solution found in the places above. This folder adds a written proof of both conjectures.

## Target screen

- **Why this target:** two clean conjectures from a paper with no recorded follow-up, close to the Erdős-Szekeres theorem.
- **Best known and the gap:** both conjectures for k <= 3, and up to a constant for each k >= 4.
- **What would count:** a proof for all k, or a point set with fewer pairs.
- **First attack:** all permutations of few points; then look for a small set of points that is linked to every right end.

## Plan

Show that k points are enough to be linked to all right ends (Theorem 1 of PROOF.md); a count then gives Conjecture 2. verify.py goes through all permutations of up to 7 points from the definition.
