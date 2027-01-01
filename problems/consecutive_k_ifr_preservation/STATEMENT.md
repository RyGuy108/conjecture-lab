# Which consecutive-type systems preserve an increasing failure rate

- **Field:** probability (reliability theory)
- **Source:** L. Cui, A. G. Hawkes, A. Jalali, "The increasing failure rate property of consecutive-k-out-of-n systems", Probab. Engrg. Inform. Sci. 9 (1995) 217-225, doi:10.1017/S0269964800003818, read in full on 2026-12-31. The five conjectures are on p. 225, in section 5; they are quoted in short under "Target" below.
- **Further source for the same system:** L. Cui, "The IFR property for consecutive-k-out-of-n:F systems", Statist. Probab. Lett. 59 (2002) 405-414, doi:10.1016/S0167-7152(02)00240-7. From the abstract:
  "it is difficult to obtain an analytical expression for n_k although it is useful to know the range of values for which the IFR property is preserved. In this paper, we present a bound for n_k."
  From the introduction: "the interesting question is how large the system size can be before the IFR property is lost."
  Both were read in the publisher's preview on 2026-12-28, which shows no page numbers for them.
- **Source for the second system:** I. S. Triantafyllou, M. V. Koutras, "Signature and IFR preservation of 2-within-consecutive-k-out-of-n:F systems", IEEE Trans. Reliability 60 (2011) 315-322, doi:10.1109/TR.2011.2105000. From the abstract:
  "we investigate the IFR property preservation under the formulation of 2-within-consecutive-k-out-of-n: F systems, and deduce simple conditions under which the IFR property is not preserved."
- **Added:** 2026-12-28

## Statement

A system has n parts in a line or in a circle, and 2 <= k <= n. The consecutive-k-out-of-n:F system fails as soon as some k neighbouring parts have all failed. The 2-within-consecutive-k-out-of-n:F system fails as soon as some k neighbouring parts contain two failed ones.

The lives of the parts are independent and have the same law, on continuous time from 0, and a failed part stays failed. A life with the survival function S(t) = P(life > t) is IFR (it has an increasing failure rate) if -log S is a convex function on [0, infinity), where the value infinity is allowed. For a life with a density f this says that the failure rate f/S does not decrease. A system preserves IFR if its life is IFR whenever the life of its parts is IFR.

**Target.** For which n and k does the consecutive-k-out-of-n:F system preserve IFR, and what is the largest such n for each k? In particular, the five conjectures of the paper of 1995. Write n = kq + r in a line and n = kq - r in a circle, 0 <= r < k. The proof of Theorem 3 of that paper (p. 221) shows that for each k and r there is a number q(k,r) such that IFR is lost for all q >= q(k,r); here q(k,r) is the least one. N(i) is the number of sets of i failed parts with which the system still works, and Delta = N(n-q-1) - (n-q) N(n-q). The conjectures, p. 225, in short:

1. "q(k,r) <= 4 for all k >= 3 and all r", in a line.
2. "q(k,r) <= 6 for all k >= 3 and all r", in a circle, "being <= 4 for all k >= 13".
3. In a line: if IFR is lost for some q and r, it is lost for all larger or equal q and r; if it is preserved, it is preserved for all smaller or equal q and r.
4. In a circle: the same with "smaller" and "larger" exchanged for r.
5. "IFR is not preserved if and only if Delta > 0."

The same question is asked for the 2-within-consecutive-k-out-of-n:F system: for which n and k, and up to which n?

(The papers write n_k for a bound on the sizes that lose IFR; that of 1995 takes n >= n_k on pp. 218 and 220, the abstract of 2002 n > n_k. This folder gives the largest n that preserves IFR, so its numbers may differ by 1 from an n_k in a paper.)

**Answer given here.** Let N_i = N(i), and let d be the largest i with N_i > 0; then d = n - q for the first system. Each of these systems preserves IFR if and only if N_(d-1) <= d N_d. For the first system this is Conjecture 5. PROOF.md turns it into explicit lists, and Corollary 3 there settles the five conjectures:

- 1, 3, 4 and 5 are true.
- 2 is true in its first half. The second half is false as printed: for every k >= 13 the circle with n = 3k + 1, that is q = 4 and r = k - 1, preserves IFR, so q(k, k-1) = 5. The smallest such circle has n = 40 and k = 13. With 5 in place of 4 the second half is true.

In a line the largest n for the first system is 8 for k = 2, 3k for 3 <= k <= 14, and about 3.054k for large k; in a circle it is 11 for k = 2, 4k + 1 for 3 <= k <= 12, and about 3.184k for large k.

**Whose the rule is.** The rule N_(d-1) <= d N_d was printed as a conjecture in 1995, and the credit for it belongs to Cui, Hawkes and Jalali. One direction was proved by Hwang and Yao (Theorem 2 in the paper of 1995). What this folder adds is the proof of the other direction for all n and k, and the lists that follow.

There is no Lean statement.

## Literature check

- **Searches** (2026-12-28):
  - Works citing the papers of 1990 (6), 1995 (6), 2002 (14) and 2011 (36), and Eryilmaz and Navarro 2012 (21), in OpenAlex: all titles, and the abstracts where there are any. For the 1995 paper the list on the publisher's page agrees.
  - OpenAlex by words: IFR with consecutive, signature or coherent systems, since 1990; "within-consecutive" with IFR, unimodal failure rate or signature.
  - alphaXiv (arXiv); web search, once in Chinese; Zenodo and Hexagon by web search: nothing on the question.
  - GitHub: "Hwang and Yao" with IFR gives nothing; "within-consecutive" with IFR gives one data file with the record of the 2011 paper. `conjecture-lab prior` in 34 repositories (copies of 26 to 28 December): only unrelated matches.
  - Google Scholar (2026-12-28): the titles of the works that cite the paper of 1995 (9) and that of 2011 (48). MathSciNet: the reviews MR1357850 (1995; only the abstract) and MR1935675 (2002), and the citing works in its reference index. No complete answer among them; not all could be classified by title.
  - Repeated on 2027-01-01, just before the folder went in: `conjecture-lab prior` with the four DOIs, "consecutive-k", "k-out-of-n" and "increasing failure rate" in 35 repositories (aadrianvv/kiwi-math-slopdrop and lefttosolve2/open-math-agents as older copies, the others in their state of that day); four web searches on the rule of 1995, its conjectures and the second family; alphaXiv. No match on this question. Two papers of I. S. Triantafyllou from 2026 on consecutive-type systems (doi:10.3934/math.2026749 and doi:10.3390/stats9040080) say nothing on the preservation of IFR. The publisher's page of the 1995 paper still lists the same 6 citing works. OpenAlex now counts 7, 16 and 39 for the papers of 1995, 2002 and 2011, one, two and three more than on 2026-12-28; its list could not be opened that day, so the added ones were not read.
  - Not searched: Google Scholar and MathSciNet by words, zbMATH, SSRN.
- **Sources and what was read of them:**
  - F. K. Hwang, Y.-C. Yao, "On the failure rates of consecutive-k-out-of-n systems", Probab. Engrg. Inform. Sci. 4 (1990) 57-71, doi:10.1017/S0269964800001455: abstract only. Some of its results are quoted in the paper of 1995.
  - L. Cui, A. G. Hawkes, A. Jalali 1995 (above): all nine pages, on 2026-12-31; the last page also as an image, because its text layer does not tell < from <=.
  - L. Cui 2002 (above): abstract and the part of the text in the publisher's preview.
  - I. S. Triantafyllou, M. V. Koutras 2011 (above): abstract only.
  - J. Navarro, Y. del Aguila, M. A. Sordo, A. Suarez-Llorens, "Preservation of reliability classes under the formation of coherent systems", Appl. Stoch. Models Bus. Ind. (2013), doi:10.1002/asmb.1985: cited for the known criterion that IFR is preserved if and only if p h'(p)/h(p) does not increase, where h(p) is the chance that the system works. PROOF.md proves it again.
  - L. Zhou, thesis, Tokyo Metropolitan University 2020, text searched: only systems of the other type (G systems); nothing on n_k.
  - Not read: the full texts of the papers of 1990, 2002 and 2011; C. Derman, G. J. Lieberman, S. M. Ross, IEEE Trans. Reliability 31 (1982), where the question comes from; G. J. Chang, L. Cui, F. K. Hwang, "Reliabilities of Consecutive-k Systems" (Kluwer 2000), above all section 4.3; I. S. Triantafyllou, M. V. Koutras, Probab. Engrg. Inform. Sci. 22 (2008); S. Eryilmaz 2010 (a survey); S. Eryilmaz, J. Navarro, J. Korean Statist. Soc. 41 (2012); I. S. Triantafyllou 2015 (an overview, doi:10.1155/2015/212303) and 2021; N. Torrado 2015, doi:10.1016/j.apm.2014.12.042; the survey of Cui and Dong 2019, doi:10.1007/978-981-15-0864-6_1.
- **What is known** (from the paper of 1995, the abstracts, the preview, and later papers that quote the older ones):
  - Hwang and Yao (1990) settled k = 2 and 3, and the line with n <= (3k - 1)/2, where IFR is preserved. They conjectured that for each k IFR is lost from some n_k on, and proved that for a fixed n - k it is preserved for all large n.
  - Cui, Hawkes and Jalali (1995) proved that IFR is lost from some n_k on (Theorem 3, p. 220). They gave the complete lists for k = 4 and 5 (Theorem 4, p. 221, and Theorem 5, p. 224). Our lists agree with both; check_lemmas.py compares them. On p. 225 they state the five conjectures above, on the basis of "some extensive calculations".
  - Theorem 2 of that paper (p. 219), from Hwang and Yao: IFR is lost if Delta > 0. This is one direction of Theorem 1 here. The converse is their Conjecture 5.
  - Cui (2002) gave a bound for n_k and says "The bounds are rough". In the part that was read it quotes the same test in one direction, from the earlier work.
  - Triantafyllou and Koutras (2011) gave conditions under which the second system loses IFR.
- **Verdict:** the rule for the first system was conjectured in 1995 and is not ours. No proof of it and no counterexample to the other four conjectures was found in the places above, and no complete answer for the second system. The likeliest places for an earlier proof are the full paper of 2002 and section 4.3 of the book of 2000, and both are unread. This folder adds written proofs for all n and k and corrects the second half of Conjecture 2. Nothing in it is claimed as new.

## Target screen

- **Why this target:** a yes or no for each pair (n, k), asked since 1982 and settled for k <= 5 by the sources; and five printed conjectures, each with a clear yes or no.
- **Best known and the gap:** a rough bound for n_k (2002), a test in one direction, and its converse as a conjecture (1995).
- **What would count:** a proof or a counterexample for one of the five conjectures; a rule for all n and k; or the exact largest n for each k.
- **First attack:** compute the answer for small n and k and compare it with the one-directional test. The test seemed to decide every case.

## Plan

Express the failure rate through the mean number b_i of critical parts among i failed ones. Show that this sequence does not decrease as soon as its last step does not decrease. For the first system use a recursion that relates n to n - k; for the second one an explicit formula and convexity.
