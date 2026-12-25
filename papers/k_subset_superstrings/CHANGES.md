# Changes since the version of 21 December 2026

Section and theorem numbers are those of the new version. Entry ids are those of the fix list of 22 December 2026.

- **Title and scope.** Was "New explicit constructions: sorting and majority circuits, k-subset superstrings and a mixed
  orthogonal array"; now "Explicit universal cycles and short superstrings for k-subsets". The sections on circuits and on the
  orthogonal array are removed. Section 3 lists what is withdrawn, and why: the circuits (57, 81, 41 gates against public 56,
  79, 39), m(10,5) <= 264 (the value is 260) and OA(80; 5^1 2^11; 3) (5^1 2^12 follows from a 2006 array).
- **m(12,4) <= 507** (Theorem 2.5) replaces 508. The string is printed in Table 5. Its novelty has not been reviewed, and the
  abstract and Section 1 say so.
- **"The method is exhausted at 508"** was wrong and is removed. Proposition 2.7 now proves the right statement: with this
  permutation and a block of 46 symbols, no cut is shorter than 507.
- **"Ten pairs open in a 2026 table"** was wrong: six are listed as open, four are marked as attained.
- **Earlier work on universal cycles** (Section 2.1, Remark 2.4): Jackson's and Hurlbert's theorems, the paper of Curtis et al.,
  the condition k = n - 2 of Stevens et al. and the 2026 paper of Campbell et al. are described. Jackson 1993, Hurlbert 1994, Lanius 2012
  and Debski-Lonc 2016 were read in full on 23 December 2026: four of the ten pairs are theorems of Jackson, Hurlbert reports three more
  as computer finds of Jackson, and a cycle for (11,4) was printed in 2012. The abstract and Section 1 now say plainly which cycles
  Jackson had already found, by theorem or by computer, and that Lanius printed one for (11,4). Section 1 names the sources we have
  not read. The 1983 paper of Lonc, Traczyk and Truszczynski is cited as not read, with the exact values as reported by Weissenfels,
  Iurlano and Raidl (p. 11), and with the note that Debski and Lonc report only an asymptotic length from it.
- **Ancillary files** were never public. The paper now names the checkers in the repository and says which run in CI.
- **Use of AI**: the statement says that AI agents wrote and ran the code, searched the literature, and drafted and corrected
  the text, under the author's direction, and that no independent novelty review has passed yet.
- "Improved", "new" and "first" are removed as claims about our results.
- Not changed: the ten universal cycles, their blocks and the proof of the lower bound.
