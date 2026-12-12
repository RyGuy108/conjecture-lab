# Schur number S(2) = 4

- **Field:** math (Ramsey theory on the integers)
- **Source:** I. Schur (1916); value tabulated in OEIS A045652
- **Added:** 2026-12-03

This is the pipeline's worked example: a known result, re-derived end to end so every stage
(literature check, search, independent verification, Lean proof, review) is exercised.

## Statement

A k-coloring of {1, …, n} is *Schur-free* if no color class contains integers x, y, z, not
necessarily distinct, with x + y = z. The Schur number S(k) is the largest n that admits a
Schur-free k-coloring.

**Claim:** S(2) = 4. That is:

1. some 2-coloring of {1, 2, 3, 4} is Schur-free, and
2. no 2-coloring of {1, …, n} is Schur-free for any n ≥ 5. It suffices to check n = 5,
   because restricting a Schur-free coloring of {1, …, n} to {1, …, 5} keeps it Schur-free.

Lean: `ConjectureLab.Problems.SchurNumberTwo.schurNumber_two` states
`IsGreatest {n | ∃ c : Fin n → Fin 2, SchurFree c} 4`, where `i : Fin n` stands for the
integer i + 1.

Convention: some sources call S(k) + 1 (the least n that forces a monochromatic solution)
the Schur number; this record uses the largest-n convention of OEIS A045652.

## Literature check

The result is classical. Rather than running search queries, I opened these pages directly on
2026-12-03 and checked the values and citations below against them:
https://oeis.org/A045652, https://oeis.org/A030126, https://arxiv.org/abs/1711.08076, and
https://mathworld.wolfram.com/SchurNumber.html. The Schur 1916 and Golomb–Baumert 1965
citations are as those pages give them; the original papers were not opened.

- I. Schur, "Über die Kongruenz x^m + y^m ≡ z^m (mod p)", *Jahresbericht der Deutschen
  Mathematiker-Vereinigung* 25 (1916), 114–116. Proves S(k) is finite for every k; the
  lower bound S(k) ≥ (3^k − 1)/2 from this work is sharp for k = 1, 2, 3.
- OEIS A045652, https://oeis.org/A045652: S(k) = 1, 4, 13, 44, 160 for k = 1, …, 5.
  OEIS A030126 lists the same values plus one.
- S. W. Golomb and L. D. Baumert, "Backtrack Programming", *Journal of the ACM* 12(4)
  (1965), 516–524: S(4) = 44.
- M. J. H. Heule, "Schur Number Five", *Proceedings of the AAAI Conference on Artificial
  Intelligence* 32(1) (2018), 6598–6606, arXiv:1711.08076: S(5) = 160, by SAT solving,
  with a proof of about two petabytes checked by a formally verified checker.
- E. W. Weisstein, "Schur Number", MathWorld,
  https://mathworld.wolfram.com/SchurNumber.html: the same values and both conventions.

Nothing new is claimed here; S(2) = 4 is the smallest nontrivial case.

## Target screen

- **Why this target:** a reproduction for practice. It is the pipeline's worked example, chosen
  because every stage can be exercised on a statement small enough to check by hand.
- **Best known and the gap:** settled since Schur (1916); S(1) through S(5) are all known (see
  the Literature check). Nothing is open here.
- **What would count:** an end-to-end re-derivation: a SAT search, an independent verify script,
  and a Lean proof of the frozen `Claim`. No new mathematics is claimed.
- **First attack:** SAT search for the witness and the n = 5 refutation, then `decide` in Lean
  with a restriction lemma for n ≥ 5.

## Plan

- `search.py`: SAT encoding with python-sat (CaDiCaL). Increase n until the instance is
  UNSAT. As a sanity check against the literature, the same code reproduces S(1) = 1 and
  S(3) = 13.
- `verify.py`: no solver and no shared code. Re-check the recorded witness and enumerate all
  32 colorings of {1, …, 5} directly.
- Lean: `decide` checks both finite facts in the kernel; a restriction lemma extends the
  n = 5 case to every n ≥ 5.
