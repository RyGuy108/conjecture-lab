# Result: Two-dimensional Ducci sequences: which sizes always vanish

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, reviewed for correctness by account D on another model (Review below)** (PROOF.md, Theorem 1): all D2-sequences on n1 x n2 integer arrays vanish if and only if min(n1, n2) <= 2. For every n >= 3 an explicit 4 x n array has an unbounded D2-sequence, so the computational suggestion of Breuer (INTEGERS 7 (2007) A24, p. 11) that all D2-sequences vanish when n1 or n2 equals 4 is false.
- **Same standing** (Theorem 2): if n1 or n2 is a power of 2, every D2-sequence vanishes or is unbounded. (Theorem 3): if 4 divides n1 and n2 >= 3, or the reverse, some D2-sequence is unbounded.
- **By program, in CI, exact:** the cylinder identity D2^4(P) = 4 S(P) with the column windows of Lemma 4; the torus identity D2^4(P_n) = 4 S(P_n) for every n from 4 to 120, computed directly on each torus; D2^3(A) = 2A for the 4 x 3 array; D2^2 = 0 on 12 recorded arrays with a side of at most 2.
- **Not ours:** the reduction mod 2 and the descent (Lemmas 2 and 3 and the proof of Theorem 2) are arguments of the source, in its Theorem 10 (1) and the proof of its Theorem 15. The 4 x n arrays and Theorem 3 are not in it.

Every claim is at novelty level `none` (STATEMENT.md). Not claimed: Breuer's 3 x 3 divergence (attributed by him to Chamberland), and the sizes where 4 divides neither side and gcd(n1, n2) has no factor 4 (3 x 5, 3 x 7, 5 x 7, ...).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27, in a scratch copy of the repository at commit 31eae37 (main) with this folder and its status.toml entry added.

| What | Command | Time |
| --- | --- | --- |
| The record: cylinder, tori n = 4..120, 4 x 3, short sides | `uv run python problems/ducci_two_dimensional_vanishing/verify.py` | 0.05 s |
| Lemmas 1, 2, 3, 4, 5, 6, 7, Lemma A, (F3) and Theorem 2 on small cases | `uv run python problems/ducci_two_dimensional_vanishing/check_lemmas.py` | 3 s |
| Eight wrong variants, all noticed | `... check_lemmas.py --self-test` | 2 s |
| Tests (record, 3 good and 19 bad controls, search writes the record, lemma checks) | `uv run pytest problems/ducci_two_dimensional_vanishing -q` | 26 passed, 6 s |
| Records, claims, controls | `uv run conjecture-lab check --part 28/117` | see below |

`conjecture-lab check --part 28/117` runs the record checks for every problem and the verify script of this one only. In the scratch copy its only remaining errors were the `reviewed_commit` lines of 28 other problems, which come from the scratch copy's shallow git history (one commit), not from this folder. To get there the scratch copy also needed `uv run conjecture-lab status --write`, `uv run conjecture-lab paper-data` and a row on COLLAB.md's claims board; the full `conjecture-lab check` did not finish within 30 minutes on this machine, so it was not run to the end.

Random starts (`search.py --survey`, 300 starts with entries 0..3): 4 x 4: 285 vanish, 15 grow by a factor at a repeat; 4 x 5: 297 and 3; 3 x 5: all 300 end in a non-zero cycle; 3 x 7: 298 end in a non-zero cycle, 2 undecided after 3000 steps. This is why random computation suggests that 4 x n always vanishes: unbounded starts are rare. It is evidence only.

The proof was written by the search task and re-derived from the start for this folder by account A, on one model. Changes made on the way: the old check script d2proof.py compared the cylinder iterate with a shift of +4 columns instead of -4 and so printed `False`; the identity itself holds with -4 (and D2^4 with rows +2, columns -2), as d2b.py, d2c.py and verify.py show. PROOF.md now spells out the projection lemma, the mod-2 ring homomorphism and the descent of Theorem 2.

## Review

**PROOF.md changed after the review below (2026-12-28, account A), and the change was reviewed by account D on 2026-12-31 (next paragraph):** the projection of Lemma 5 is defined as a sum, so that Lemma 6 can use the windows of Lemma 4; section 2 says which arguments are in the source; section 5 says which program checks what. No theorem changed.

**Review of this change by account D, 2026-12-31.** Reviewer: account D, on the model Claude Fable 5.2 (`claude-fable-5-2`), which is not the author's model, with one helper on the same model that worked from the files on its own; the reviewer read every changed sentence as well, ran the helper's program again and looked up its quotations in the source. The review is for correctness only and does not judge novelty. Commit read: `d8430e16cf665434d4f5c8dbd0ac33ed9859593f`, which is the `reviewed_commit` again. Read: the difference between PROOF.md at that commit and the PROOF.md of the review below, and the text around each changed place; the rest of the file was not read a second time. **The change holds.** Derived again by hand: with pi_n defined as the sum over a residue class, a window of width w <= n has w different residues, so each sum has at most one term that is not 0 and the array does not depend on the window; in Lemma 5 the bound n >= w + 1 is used at exactly one place, the columns l - 1 and l + w, where another column of the same residue is at least w + 1 away; the four uses of Lemma 5 in Lemma 6 with the windows of Lemma 4 (widths 4, 5, 4, 5) need n >= 6, while the windows that Lemma 5 gives one after the other would need n >= 8, so the sentence that the windows need not be those is the point of the change and is right; pi_n commutes with S and with multiplication by 4 for every n, because both only move or scale the terms of each sum. By the helper's program, with integers (`docs/review-d/ducci_two_dimensional_vanishing_fable_change.py`): the two definitions of pi_n agree on 29,520 windows; Lemma 5 on 16,000 random arrays and on all 42,516 small ones; at n = w it fails for 3,094 of 4,000 random arrays, so the bound cannot be lowered; D2^k(P_n) = pi_n(D2^k(P)) for k = 1 to 4 and D2^4(P_n) = 4 S(P_n) for n = 4 to 200, with P typed in from PROOF.md. Compared with the source (Breuer, INTEGERS 7 (2007) A24, pp. 5 to 12, opened by the helper; the reviewer read Definition 14 and Example 2 in the helper's copy): Lemmas 2 and 3 are the two halves of its Theorem 10 (1), and its Theorem 15 is stated for a bounded operator and uses boundedness only to get a cycle. The sentences on what `verify.py` and `check_lemmas.py` compute are true; the helper read both programs and ran them (exit 0). Two remarks on wording, neither touches a theorem. (1) Section 2, "and D2 is not one": in the source a Ducci operator is bounded or not on one size n1 x n2 (Definition 14), and its sentence "so D2 is not a bounded Ducci operator" (p. 11) rests on diverging examples. On the sizes with a side of at most 2, D2 is bounded by Lemma 1. So the sentence holds for the sizes of Theorem 3 and not for every size. (2) Proof of Lemma 5, "For a column of B in l..l + w - 1 this is the definition": after the change the definition is the sum, and what is meant is the remark after it.

### Review by account D, 2026-12-28 (PROOF.md, every section)

Reviewer: account D on `claude-fable-5-2`, with one helper on the same model. The author is account A on another model. The reviewer re-derived every fact, lemma and theorem by hand, read the whole source (13 pages), wrote a program of his own, read `verify.py` line by line and fed it 14 records of his own. The helper re-derived the proof separately, wrote a second program and made 56 records; the reviewer ran both again and checked each of the helper's findings against the text before taking it over. This is a review of correctness, not of novelty.

Commit read: 60de8a0dff34968da23c3c15ac694f2b3a3e0f0e, which is the `reviewed_commit`. PROOF.md is unchanged by this review. No receipt: the status stays `partial`.

**Verdict: the proof holds.** No error was found in (F1) to (F3), Lemma A, Lemmas 1 to 7 or Theorems 1 to 3. Item 3 below is a small step that Lemma 6 leaves out; items 1 and 2 concern what the records say about the source.

| Statement | By hand | By the two programs, whole numbers only, nothing taken from this folder |
| --- | --- | --- |
| The map D2 against the source | Example 2 on p. 11 of the source has the same formula, with indices mod n_j by its Definition 7 | the five 3 x 3 arrays of Figure 5 of the source, typed in from the page, follow each other under D2; without the absolute value, and with the source's D_1, they do not |
| (F1), (F2), (F3) | yes; in (F1) a bounded sequence of arrays with non-negative entries takes finitely many values | shifts, transposition, multiples; D2 mod 2 against multiplication by (1 + X^-1)(1 + Y^-1); the same with (1 + X)(1 + Y) fails |
| Lemma A | yes | lifted arrays; a number of rows that is not a multiple of n1 fails |
| Lemma 1 | yes: for n2 = 2 the two columns of D2(a) are equal, and an array with equal columns goes to 0; for n2 = 1 one step gives 0 | 505,205 arrays by listing and 3,000 random ones; a shortest side 3 fails |
| Lemma 2 | each step: roots of unity of the odd orders d1 and d2 exist, the map is a ring homomorphism because zeta^n1 = eta^n2 = 1, and the image of L^m is not 0 | the single 1 mod 2 on all sizes up to 24 x 24: never all even exactly when neither side is a power of 2 (361 and 215 sizes) |
| Lemma 3 | yes | all 0-1 arrays of the small sizes with a side 1, 2, 4 or 8, and L^n1 = 0 for n1 up to 64 |
| Lemma 4 | the bound on the columns of D2(B); the identity is a finite computation | recomputed by both programs from the pattern as PROOF.md prints it, with the four windows; ten changed patterns and a shift by +2 columns fail |
| Lemma 5, with n = w + 1 | each step: a second column with the same residue is at least n >= w + 1 away, so it lies outside the window; for a column c that is hit by none of l - 1, ..., l + w - 1 neither c nor c + 1 is the residue of a column of the window | all 0-1 cylinder arrays of the small widths at n = w + 1 and n = w + 2; at n = w the statement fails, as it should |
| Lemma 6 | n >= 6 from Lemmas 4 and 5 (item 3); S and the projection commute; n = 4 and n = 5 are a computation | D2^4(P_n) = 4 S(P_n) on the torus for n = 4, ..., 300, and D2^(4k) for k <= 5; for n >= 6 the four projections agree with the cylinder |
| Lemma 7 | computed by hand: D2(A), D2^2(A), D2^3(A) = 2A | D2^(3k)(A) = 2^k A for k <= 10 |
| Theorem 2, the descent | each step: every array of the cycle is D2^n1 of an array of the cycle, so all its entries are even by Lemma 3; halving gives a cycle again by (F2); the largest entry cannot be halved for ever | followed round by round on all 0-1 arrays with n1 n2 <= 12 and on all 4 x 3 arrays with entries 0, 1, 2; on 3 x 5, where no side is a power of 2, the halving stops at odd entries; of the sequences from all 0-1 arrays of the sizes 4 x 3 and 2 x 6 and from random arrays of other sizes with a side 4 or 8, 10,573 reach 0, 19 pass 10^6 and none repeats a non-zero array |
| Theorem 3 | yes | the lifted arrays on every size from 3 x 3 to 24 x 24 in which 4 divides a side |
| Theorem 1 | yes: min >= 3 and a side that is a power of 2 means that 4 divides that side | the three cases on every size up to 16 x 16; on 3 x 5 all 200 random sequences end in a non-zero cycle |

Errors and gaps. None of them changes a theorem.

1. What is in the source. Its Theorem 10 (1) says that every array over F_2 vanishes if and only if one side is a power of two, and the proof of its Theorem 15 has both arguments of section 2 of PROOF.md: "Since we may divide out by common factors, we may assume that at least one entry of U is odd. But U mod 2 must also be in a cycle ... which vanishes by Theorem 10", and "if none of the n_i's are powers of 2, then there are D-sequences which do not vanish modulo 2, hence do not vanish". Theorem 15 is stated for bounded Ducci operators, and D2 is not one, but the second sentence uses no bound, and the first is the descent of Theorem 2 with a bounded sequence in place of a bounded operator. STATEMENT.md ("What is known") does not name Theorems 10 and 15, and claims.toml gives "not stated in the source" for Theorem 2 and "the 'if' direction is stated without proof" for Theorem 1. Lemma 2, Lemma 3 and the descent should be credited to the source. The 4 x n arrays of Lemmas 4 to 7 and Theorem 3 are not in it.
2. STATEMENT.md, Target screen: "Nothing for other sizes." Table 1 of the source (p. 12) marks 3 x 6 with the sign for sequences "known ... to diverge", and its text says that computations suggest "that some 3 × 5 and 5 × 5 D2-sequences diverge, whereas all 3 × 7 sequences seem to be bounded".
3. Lemma 6, "apply Lemma 5 four times". Lemma 5 defines pi_n through a window, and the window it gives for D2(B) is one column wider than that of B. Chained four times from -1..2 this gives windows of the widths 4, 5, 6, 7, and the last step would need n >= 8. The proof takes the narrower windows of Lemma 4 instead. For that one needs that pi_n(B) does not depend on the window, as long as the columns of the window have different residues: pi_n(B)_(i,c) is the sum of B_(i,j) over all j = c mod n. This is true and is not said; the sentence in brackets says it for S(P) only. Also P_4 = pi_4(P) is used although Lemma 5 defines pi_n for n >= w + 1 = 5; the definition makes sense for n = 4, where the four columns have different residues.
4. Section 5, "Lemma 4 ... again in check_lemmas.py for n = 4..40": the function of check_lemmas.py that is named for Lemma 4 computes the identity on the tori, which is Lemma 6, and the four widths. The identity on the cylinder is computed by verify.py.
5. STATEMENT.md: "nothing is shown for sizes such as 3 x 5, 3 x 7 or 5 x 7". Lemma 2 shows a sequence that never vanishes there. What is not shown is whether a sequence is unbounded.
6. STATEMENT.md, "**Question (Breuer).** ... In particular, is it true that all D2-sequences vanish when n1 or n2 equals 4?" The source does not ask this. It says "Computations suggest that all D2-sequences vanish if n1 or n2 equals 4" and asks "What about other values of n1 and n2?".

`verify.py`: read line by line. It computes D2 on the cylinder from the recorded pattern, compares the four windows and the identity, computes the identity on every torus from n = 4 to n_to directly, and checks the 4 x 3 array and the arrays with a short side. Sound. It accepts records that say the same thing in another way (rows moved, the row shift 6 for 2, six steps with the factor 4 for the 4 x 3 array, the pattern doubled) and a record with fewer short arrays.

The source was read whole by the reviewer, in the copy at the address in STATEMENT.md: Example 2 and the quoted sentences (p. 11) are as STATEMENT.md gives them, apart from items 1, 2 and 6. Not opened: Chamberland's paper, which the source cites for the 3 x 3, 8 x 8 and 16 x 16 sequences, and the other works named in STATEMENT.md. None is used in the proof.

| What | Command | Result |
| --- | --- | --- |
| The reviewer's program | `uv run python docs/review-d/ducci_two_dimensional_vanishing_fable_lemmas.py` | 52,455 checks, 0 failures, 4 s |
| The helper's program, with 20 wrong variants that must fail | `uv run python docs/review-d/ducci_two_dimensional_vanishing_fable_check.py` | 9,161,115 checks, 0 failures, 49 s; all 20 noticed |
| `verify.py` on 12 wrong records of the reviewer: a 2 of the pattern made 1; the columns shifted to the other side; no row shift; the factor 2; eight steps with four windows; a window too narrow; n_from = 5; one entry of the 4 x 3 array; the zero array; a 3 x 3 array among the short ones; the pattern without a row; the mirror image | `uv run python problems/ducci_two_dimensional_vanishing/verify.py <record>` | exit 1 each |
| `verify.py` on an unchanged copy and on the pattern with its rows moved by one | the same | exit 0 each |
| `verify.py` on the helper's 56 records | the same | 48 wrong ones exit 1; 8 true ones exit 0 |

Read in part: `check_lemmas.py`. Not read: `search.py`, `test_problem.py`, the controls. Not checked: the statements for all sizes rest on the hand derivation; the programs cover the sizes named above. The claim of the source about 3 x 3, 8 x 8 and 16 x 16 was not checked.

## Dead ends

- A first search listed the 3 x 3 array (3,3,6),(3,6,3),(6,3,3) as unbounded; it has period 3 (scripts/d2_3.py of the search task).
- No certificate was found for 3 x 3 divergence: random 3 x 3 starts grow to 2^55 within about 170 steps, but no self-similar iterate turned up.
