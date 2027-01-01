# Changes since the version of 21 December 2026

Section, table and theorem numbers are those of the new version, unless a line says otherwise.
Entry ids are those of the fix list of 22 December 2026.

## Scope, title and results

- The paper is now about the cube only. Its title was "New lower bounds for no-three-in-line sets in the cube and for halving
  lines"; it is now "Lower bounds for no-three-in-line sets in the 12^3 and 13^3 grids".
- a(12) >= 194 and a(13) >= 222 are unchanged.
- **B-01, B-02**: the bounds h(36) >= 87 and h(34) >= 81 for halving lines, called new, are withdrawn. A public 38-point set of
  R. Chappell gives h(36) >= 90 and h(34) >= 82 when two and four of its points are deleted. Section 5 says so in one
  paragraph, credits the set to Chappell and claims no result. The old Section 4 on halving lines, its tables and its open
  problem are gone, and with them the entries B-04, B-10, B-11, B-13, B-14, B-19, B-24 and B-26 of the fix list.

## Novelty and the use of AI

- "Improved", "both lower bounds are new" and "had not been searched before" are removed. Section 1 says once that
  no earlier source was found, with the dates of the searches and what was not searched or opened.
- **B-25** (Section 2.4): "not yet reviewed" is replaced by what the review of 22 December 2026 did, and by the
  statement that no independent novelty review has passed yet.
- The statement on tools is now "Use of AI and computational resources". It says that AI agents wrote and ran the code,
  searched the literature, and drafted and corrected the text, under the author's direction. "Arranged independent novelty
  checks" is removed.
- The same statement now says that the author reviewed the paper.

## Corrections

- **B-03** (Section 3.1): said 2n^2 is attained only for n <= 2. Now: at n = 2, not for n = 1 or 3 to 6; for n = 7 and
  9 to 11 only by reported upper bounds that we have not checked; not known for n = 8 and n >= 12.
- **B-05** (Section 2.1): the search times were 300 s and 360 s, from the superseded 179- and 205-point runs. Now
  1.9 s and 127.5 s, and the method is tabu search over orbits.
- **B-06** (Section 2.1): the score was called the number of collinear triples, for a set of fixed size. Now it is
  the score of Section 3.6, with one orbit added or removed per step.
- **B-07** (Sections 2.2 and 3.7): three different check times (2.5 s, 1.3 s, 3.3 s). Now one: 16 s for the nineteen recorded sets at the commit
  now cited, on the machine named there.
- **B-08** (Section 3.2): "needs less symmetry" is now "needs a set outside that class".
- **B-09** (Sections 2.3, 3.4, 3.6): "the published lower bounds" for 8 <= n <= 11 are now those of Kudriashov, with
  the 117 at n = 9 of Usta named.
- **B-20** (Theorem 3.4, proof): "comparisons of integer vectors" is now "reduced vectors are pairwise distinct
  within each of 20 and 22 lists".
- **B-21** (Proposition 3.3, proof): the last step now says a = b = 0 mod p, against (a,b) primitive.
- **B-22** (Section 2.1): the open question about 194 now names the group H of Section 3.4.
- **B-23** (Section 3.6): "the program uses only integer arithmetic" is now "the search uses".

## Sources

- **B-12** (Sections 1, 3.1, Table 2): "DRAT-certified" for a(1) to a(6) is limited to the instances decided in one
  call; the split instances for n = 6 carry no stored certificates.
- **B-15** (Sections 1, 3.1): the planar background is dated February 2026, with two later preprints; "every n <= 60"
  is now "2 <= n <= 60".
- **B-16** (Sections 1, 3.2, Table 2): Nishida and Zhuang are credited for a(7) >= 74, three upper bounds for a(7)
  are named, and Kudriashov's lower bounds start at n = 7.
- **B-17** (bibliography): authors, titles and identifiers corrected; entries added for the new citations.

## Files and checks

- **B-18** (abstract, Sections 2.2, 2.3, 3.4, 3.7, Data availability): the ancillary files were never public. All
  claims that rest on them (standalone checkers, `negative_tests.py`, a third and a fourth cube check, the syntax scan,
  SHA-256 sums) are removed. The paper now names files in the repository, among them a second checker, and says which
  checks run in CI and which were run by hand.
- Cited commit: was efb611de; the new one is printed under Data availability.
- `numbers.py` prints the counts of Section 2.3 and of the remark in Section 5.
- The check time of Sections 2.2 and 3.7 is now said to be measured on the machine named, not in CI.

## Not changed

- **B-15**, second part ("under a rotational symmetry"): the full text of arXiv:2602.07751 supports the phrase, so it stays.
- **B-17**, [Usta]: a possible arXiv number is not confirmed and not added.
- **B-12**, optional citation of a later certificate for a(6) = 64: not added, because it was not read.
