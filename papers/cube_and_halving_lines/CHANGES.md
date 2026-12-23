# Changes since the version of 21 December 2026

Section, table and theorem numbers are those of the new version, unless a line says otherwise.
Entry ids are those of the fix list of 22 December 2026.

## Results

- **B-01** (abstract, Tables 1, 10, 12, 13, 14, Sections 1, 4, 5): said h(36) >= 87, called new. Now says
  h(36) >= 90, by deleting two points from a public 38-point set of R. Chappell, and says that 87 also
  follows from an older 38-point set of Aichholzer. The two deleted points are printed.
- **B-02** (same places, Table 11): said h(34) >= 81, called new. Now says h(34) >= 82, by deleting two more
  points from the same set; these are printed too.
- **B-01, B-02** (Section 4.3): new text shows that the deletion is the whole step and which lines of the
  38-point set become halving lines. "Matches" and "still below" the pseudoline bounds 81 and 88 now read "above".
- **B-01** (Problem 5.2): asked whether h(36) >= 88, which is answered yes. Now asks whether h(36) >= 91 and
  h(34) >= 83.
- **B-01, B-02** (Sections 4.4 to 4.7): k-edge vectors, crossing numbers (16,629 and 21,180; were 16,774 and
  21,197), convex layers and degree sequences recomputed for the new sets. The comparison with the seeds of the old
  search is gone, and the old search is one paragraph.
- a(12) >= 194 and a(13) >= 222 are unchanged.

## Title, date and claims of novelty

- Title: "New lower bounds for ..." is now "Lower bounds for ...". The date line adds "corrected 23 December 2026".
- "Improved", "both lower bounds are new" and "had not been searched before" are removed. Section 1 says once that
  no earlier source was found, with the dates of the searches and what was not searched or opened.
- The subsections "The new bounds" are now "The bounds for n = ...".

## Corrections

- **B-03** (Section 3.1): said 2n^2 is attained only for n <= 2. Now: at n = 2, not for n = 1 or 3 to 6; for n = 7 and
  9 to 11 only by reported upper bounds that we have not checked; not known for n = 8 and n >= 12.
- **B-04** (Section 4.4): the wrong range "k <= 13" for E_k = 3(k+1) at n = 36 went with the old set. The new text
  gives k <= 10 (n = 34) and k <= 11 (n = 36), and the later values in Table 13.
- **B-05** (Table 2): cube search times were 300 s and 360 s, from the superseded 179- and 205-point runs. Now
  1.9 s and 127.5 s, and the method is "one-flip tabu search over orbits".
- **B-06** (Section 2.1): the score was called the number of collinear triples, for a set of fixed size. Now it is
  the score of Section 3.6, with one orbit added or removed per step.
- **B-07** (Table 2, Sections 2.2 and 3.7): three different check times (2.5 s, 1.3 s, 3.3 s). Now one: 16 s for the
  nineteen recorded sets at the commit now cited, on the machine named there.
- **B-08** (Section 3.2): "needs less symmetry" is now "needs a set outside that class".
- **B-09** (Sections 2.3, 3.4, 3.6): "the published lower bounds" for 8 <= n <= 11 are now those of Kudriashov, with
  the 117 at n = 9 of Usta named.
- **B-20** (Theorem 3.4, proof): "comparisons of integer vectors" is now "reduced vectors are pairwise distinct
  within each of 20 and 22 lists".
- **B-21** (Proposition 3.3, proof): the last step now says a = b = 0 mod p, against (a,b) primitive.
- **B-22** (Section 2.1): the open question about 194 now names the group H of Section 3.4.
- **B-23** (Section 3.6): "the program uses only integer arithmetic" is now "the search uses". The sentence about
  the cooling step went with the old halving-line search.
- **B-24** (Section 4.4): the cited theorem gives degree 1 for hull vertices; that no other point has degree 1 is now
  stated as an observation.
- **B-25** (Section 2.4): "not yet reviewed" is replaced by what the review of 22 December 2026 did, and by the
  statement that the novelty review has not been done.

## Sources

- **B-10** (Sections 1, 4.2, 4.7, 5, Tables 10 and 14): the upper bounds 86 and 94 were credited to Bereg and
  Haghpanah. Now to Ábrego et al., as listed by Bereg and Haghpanah.
- **B-11** (Section 4.2, Table 10): the "Prev" column is described as in its source.
- **B-12** (Sections 1, 3.1, Table 3): "DRAT-certified" for a(1) to a(6) is limited to the instances decided in one
  call; the split instances for n = 6 carry no stored certificates.
- **B-13** (Sections 1, 4.1): "best general bounds" is now "best published"; two unrefereed claims of 2026 are cited
  as claims.
- **B-14** (Sections 1, 4.2): "Patel proves" is now "reports a Lean-checked proof (native evaluation; unrefereed)";
  the sets are credited to Chappell and Aichholzer.
- **B-15** (Sections 1, 3.1): the planar background is dated February 2026, with two later preprints; "every n <= 60"
  is now "2 <= n <= 60".
- **B-16** (Sections 1, 3.2, Table 3): Nishida and Zhuang are credited for a(7) >= 74, three upper bounds for a(7)
  are named, and Kudriashov's lower bounds start at n = 7.
- **B-17** (bibliography): authors, titles, identifiers and one page range corrected; entries added for the new citations.
- **B-19** (Section 4.2): says that the 36-point set with 84 halving lines is Aichholzer's older one.
- Section 4.3 adds that the README of Chappell's repository already uses deletion from larger sets.

## Files and checks

- **B-18** (abstract, Sections 2.2, 2.3, 3.4, 3.7, 4.6, Data availability): the ancillary files were never public. All
  claims that rest on them (standalone checkers, `negative_tests.py`, a third and a fourth cube check, the syntax
  scan, SHA-256 sums) are removed. The paper now names files in the repository, among them a second checker for each
  result, and says which checks run in CI and which were run by hand.
- In the disclosure section, "given in the ancillary files" is now "recorded in the repository", "each checker is shown
  to reject near misses" is now said of `verify.py` only, and "each search run" is now "each cube search run".
- The commit cited is c140f8e66fb8877c9227350730220dab37d473de (was efb611de9853ff0887e32ed1c59f0c2cb7c515ea).
- `numbers.py` prints the recomputed numbers and the two halving-line tables.

## Not changed

- **B-26** (rate of proposals of the old halving-line search): not confirmed. The sentence is removed with the
  description of that search.
- **B-15**, second part ("under a rotational symmetry"): the full text of arXiv:2602.07751 supports the phrase, so it stays.
- **B-17**, [Usta]: a possible arXiv number is not confirmed and not added. [Bereg and Haghpanah]: the optional
  reference to the journal version is not added; Section 1 says that only its abstract was read.
- **B-12**, optional citation of a later certificate for a(6) = 64: not added, because it was not read.
- **B-07**: the times 3.3 s and 1.3 s proposed in the list belong to the fourteen sets of the old commit, so they are
  not used.
