# Result: Even-shift Rado numbers: R^e_0(a,b) = a(a+b)(a+b-1) + b for every 2 <= a <= b with a + b even

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, reviewed for correctness by account D on another model; Review below** (PROOF.md): for every 2 <= a <= b with a + b even,
  R^e_0(a, b) = a(a+b)(a+b-1) + b, the case Hopkins (INTEGERS 21A (2021) A16, p. 12) left open. In the stronger form
  proved there: no colouring of [1, N], N = a(a+b)(a+b-1) + b, with chi(1) = 0 and its first 1 at an odd position
  avoids monochromatic solutions of a x + b y = z; the even shift is used only through the parity of the first run.
- **By program, in CI:** R^e_0(a, b) = N for all 78 pairs with a + b <= 26, from the definitions (the colouring of
  [1, N-1] triple by triple, a complete search of [1, N]); the colouring for every pair with a + b <= 40.
  For example R^e_0(2,2) = 26, R^e_0(3,3) = 93, R^e_0(4,4) = 228, R^e_0(3,5) = 173, R^e_0(8,8) = 1928,
  R^e_0(13,13) = 8463.
- **Slip in the source:** Hopkins's Theorem 4 lists R^e_0(1,1) = 1; from the definitions it is 2 (PROOF.md,
  section 1). Found by the second reader.

Every claim is at novelty level `none`: Google Scholar, MathSciNet, zbMATH and Zenodo were not searched
(STATEMENT.md). The only work citing the source, P. Graham (Hexagon 2611.00866), treats the golden shift; GitHub
blakestone-x/math treats Conjecture 2 (golden shift), not this question.

**Credit.** The question is Hopkins's, and so is the case a = 1 (Theorem 4). In this round (31 Dec 2026 to
1 Jan 2027): the formula was found from SAT data, with the lower-bound colouring and the stronger form (first 1 at an
odd position); cases A, B and C (c > a, sections 4 and 5 of PROOF.md) were proved on 31 Dec and case D
(3 <= c <= a), using Guo and Sun's Claim 2.1 and the chain of their Section 2 (JCTA 115 (2008) 345-353,
arXiv:math/0601409), with a new argument (dichotomy D1 and the Coverage Lemma) in place of their Section 4, on 1 Jan 2027. A second reader
on the same model checked the whole proof line by line and with its own C and SAT programs (exact value for
a + b <= 26, stronger form for a + b <= 40) and found three slips in the notes, corrected in PROOF.md. All worked on
the same model as this folder's author, so none of this is a review.

## How it was checked

Python 3.13 with python-sat and numpy (search.py only) on a cloud machine, 2027-01-01, in a scratch copy of the
repository (commit 9c6b791 of main with this folder added).

| What | Command | Time |
| --- | --- | --- |
| R^e_0(a,b) = N for a + b <= 26: the recorded colouring of [1, N-1], a complete search of [1, N]; the colouring for a + b <= 40 | `uv run python problems/even_shift_rado_numbers/verify.py` | 9 s |
| Lower colouring (a + b <= 24), case tree (b <= 20, 116193 branches), Coverage Lemma (a <= 60, b <= 240), stronger form by search (a + b <= 14) | `uv run python problems/even_shift_rado_numbers/check_lemmas.py` | 14 s |
| The case tree for b <= 30 (982281 branches) | `... check_lemmas.py --wide` | 160 s |
| Nine wrong variants, all noticed | `... check_lemmas.py --self-test` | 4 s |
| Tests: record, 2 good and 21 bad controls, search.py (a + b <= 12) writes the start of the record, the three searches agree at N and N - 1 for a + b <= 10 | `uv run pytest problems/even_shift_rado_numbers -q` | 24 s |
| The record from scratch (SAT solver, one call per odd first 1) | `uv run python problems/even_shift_rado_numbers/search.py` | 6 s |

verify.py, search.py and check_lemmas.py share no code: verify.py's search branches on the least open position with
unit propagation over the triples and forces the parity of the first run; search.py asks CaDiCaL (python-sat) once for
each odd first 1; check_lemmas.py's search propagates from a fixed prefix 0^(c-1) 1 with its own stack. The SAT
answers are evidence only; the claims rest on verify.py's search.

Outside this folder (scripts in the round's working files, not repeated here): an earlier session replayed the case-D tree for
a <= 20, b <= 50 (1680 triples (a, b, c), 2.07 million branches, with negative controls); an earlier session replayed cases A-C
for a <= 20, b <= 50 (6043 chains); the second reader's DPLL program in C gave R^e_0(a,b) = N for all 78 pairs with
a + b <= 26 (its output file lists 78 pairs; its note says 77) and the stronger form for every odd c for a + b <= 40,
and a second SAT encoding agreed for a + b <= 16.

## Scratch-copy run

In /home/claude/scratch6-R, a detached copy of main at 9c6b791, with this folder in problems/ and its entry in
status.toml, on 2027-01-01:

- `uv run pytest problems/even_shift_rado_numbers -q`: 28 passed in 25 s.
- `uv run python problems/even_shift_rado_numbers/check_lemmas.py --self-test`: all 9 wrong variants noticed.
- `uv run conjecture-lab status --write` (README tables, docs/results.md, COLLAB.md board) and
  `uv run conjecture-lab time-checks even_shift_rado_numbers` (verify.py: 9.0 s).
- `uv run conjecture-lab check --part 32/146` (all structural, claim-file and control checks for every problem,
  with the claim probes; the verify scripts of this problem only): exit 0, "checked 146 problem(s), 0 settled: ok".
  The full `check` without `--part` was not run.

## Review

**PROOF.md changed after the review below (2027-01-01, account A), and the change is reviewed in the next paragraphs:** section 5 has the reasons for the ranges of L1 and L2', case B and the two transition rules name what they use, two slips of reference are corrected, and sections 0 and 7 say which steps of case II are steps of Section 4 of Guo and Sun. The references in verify.py, search.py and claims.toml now name section 2, and the third point of Dead ends below is corrected. No theorem changed.

**Review of this change by account D, 2027-01-01.** Reviewer: account D on `claude-fable-5-2`, without a helper; the author is account A on another model. Read: the branch `fm/a-proof-wording-6` at dad66794; the commit that last changed PROOF.md is 3e43a19209b588586981f625ced441e083e11a71. Only the change since the signed review was reviewed (`git diff origin/fm/d-review-proofs-14...HEAD`), with as much of the proof as the changed sentences use; it is a review of correctness and calls nothing new. **The changed text holds. No error and no gap; the theorem and its proof are as before.** *Derived again by hand:* the three ranges of section 5 (GS: s <= a(s-1); L1: a + b b' <= a b (s-1) + b, from a <= b and b' <= b <= a(s-1); L2': u <= b' + c - 1 <= 2b' - 1 <= b - 1 when g >= 2, and b - 1 <= a(s-1)); that every element from which cases B and C take a step is at most a(s-1) + 1; the new reason in case B (n - a - b is above a b - a - b); the values reached by ZB-down and ZA-down (least a^2 + a and a c in II.2, a s + a in II.3b, all at least 1); that the remark taken out of section 4 was false. *Computed again* (`even_shift_rado_numbers_change_fable_own.py`: whole numbers only, nothing from `problems/`, 1,549,851 checks, exit code 0, 49 s): the walks of cases B and C step by step for every pair with b <= 30 and every c in (a, b'], odd or even, each use of GS, L1 and L2' written as its two triples and all entries tested to lie in [1, N] (328,579 steps); the sentence of case B for coprime a <= b <= 40; 228,190 uses of the two transition rules for b <= 40; the rules as statements about 353,177 real colourings without a monochromatic triple. Six wrong variants fail, as they must. *Compared with Guo and Sun* (arXiv:math/0601409, the TeX source of the last version, which has the JCTA header; read: Lemma 2.1, Sections 2, 3 and 4): (4.1), (4.2), the line before (4.2), u_1 and u_2, Claim 4.1 and the last paragraph of Section 4 are what sections 0 and 7 now say they are. *Hopkins* (the PDF from the journal): Definition 1 is on p. 2, the even shift on p. 3, Definition 2 on p. 4, the open case on p. 12. *The other files:* verify.py and search.py differ from the signed versions in string constants only (compared as syntax trees): "section 1" became "section 2" and "pp. 2-3" became "pp. 2-4". verify.py accepts result.json (exit code 0, 37 s; its last CLAIM line is word for word the statement of `lower_range` in claims.toml) and the control `pairs_to_s8.json`, and refuses all 13 wrong records that the reviewer made from that control. The corrected third point of "Dead ends" was tested (`even_shift_rado_numbers_dead_ends_fable_own.py`, 84 checks): for a + b <= 12 and every c in (b', s-1] a colouring of [1, a s c + b - 1] with first 1 at c exists (79 cases, each colouring checked by plain loops; a solver finds none that is one longer), and (3,11) with c = 5 and (5,19) with c = 3 have a colouring of [1, a s c + b].

**Points for the author; none touches the theorem.** (1) *Credit: Section 3 of Guo and Sun is not named.* The rule GS of section 5 is their Lemma 2.1(ii) with k = u = a and l = b, with the same two triples, as they use it in the proof of Claim 3.1; the label "GS" is not explained. Case I (a, b in Z, 3 <= c <= a) is contained in their Claim 3.1 (colour 1 at a i + b j for all i, j in [1, a]) at i = j = c: the claim is stated for n >= a s^2 + b, but its proof needs only two ranges, and its whole walk fits into [1, N] for the smaller N (part 6 of the program: 380 pairs with 3 <= a <= b <= 40, 122,930 steps). Section 7 ends "The rest is from the working notes of this round". How to word this is for the author and the owner; the review judges no novelty. (2) Section 7, "a + 1 in Z ... (here with another proof, (A2))": (A2) uses the same two triples as their step, z = a u + b(a+1) = a(u+b) + b, at every multiple of b in turn instead of at u_1 alone; it is the same step read the other way round, not another proof. (3) The first descent of II.2, from s(a+1) to a^2 + a, is the step of the last paragraph of their Section 4 (Lemma 2.1(i) with k = b, l = a, w = a s + s), taken a + 1 times; section 7 names it for II.3b only. Section 6 does credit the rule to Lemma 2.1. (4) Small: the note at the head of this Review section does not say that "(equality throughout when a' = 1)" was taken out of section 4; section 7 has "+ b" and "; the classical" on two lines, which prints a space before the semicolon. **Not checked:** the parts of PROOF.md that did not change (not derived again); check_lemmas.py and test_problem.py (unchanged, not run); `conjecture-lab check` and `make check`; the printed journal version of Guo and Sun; the literature record. arXiv:math/0609823, which the task named for Guo and Sun, is another paper (on Dirac operators); math/0601409, as PROOF.md cites it, is the right one.

*How this review was run.* The session of account D that kept the branch was on `claude-opus-5-6`, the author's model family, when the review was ordered, so it did not review. A separate session on `claude-fable-5-2`, which reported that id itself, worked alone and wrote the two paragraphs above; its programs are in `docs/review-d/` (`even_shift_rado_numbers_*_fable_own.py`). The coordinating session ran both programs again (exit code 0) and set `reviewed_commit` to 3e43a19209b588586981f625ced441e083e11a71.

### Review by account D, 2027-01-01 (PROOF.md, every section)

Reviewer: account D on `claude-fable-5-2`, with one helper on `claude-fable-5-2` (RADO), who read the whole proof independently, opened both sources, and wrote six programs of his own. The reviewer derived every step of sections 2 to 6 again himself, wrote his own program, and checked each finding of the helper that is repeated below. The author is account A on another model.

Commit read: af4002ab87341be39b3a9d9302666baf7dbb6c02, which is the `reviewed_commit`. PROOF.md is unchanged by this review. No receipt: the status stays `partial`. The folder could not be claimed (`conjecture-lab claim` refuses while the branch fm/a-literature-notes changes its STATEMENT.md); the review touches RESULT.md and claims.toml only.

**Verdict: the proof holds.** No error and no gap that affects the theorem was found. Two range remarks and one arithmetic fact are used without a reason (points 2 and 3; all three are true and are derived below). One remark in "Dead ends" of this file is false (point 1). Point 9 is about the credit to Guo and Sun, for the author and the owner to word; the review judges no novelty and calls nothing new.

Compared with the sources (copies downloaded by the helper; the reviewer read the passages named here in the extracted text): Hopkins, INTEGERS 21A (2021) A16: the even shift (p. 3, "runs of zeros have even length with the possible exception of a terminal run of zeros"), Definition 2 (p. 4), and the sentence on p. 12, which STATEMENT.md quotes word for word. Guo and Sun, arXiv:math/0601409: Section 4 from (4.1) to its last paragraph (point 9). The helper compared the rest (Theorems 3 and 4 of Hopkins, Table 2, that repeats are allowed, Claim 2.1, Lemma 2.1 and Section 2 of Guo and Sun).

| Place in PROOF.md | By hand (reviewer) | By program (`even_shift_rado_numbers_fable_own.py`) | Helper RADO |
| --- | --- | --- | --- |
| Section 1: restriction keeps both properties; R^e_0(1,1) = 2 | derived again | part 1: R^e_0(1,1) = 2, and 15, 35, 63 for a = 1, b = 3, 5, 7 | own search and plain enumeration |
| Section 2: the colouring, its three steps, the even shift | derived again: s <= a x + b y <= s(s-2); z >= s(s-1); min(a s(s-1) + b, a + b s(s-1)) = N as b >= a | part 3: the colouring literally, every triple, 190 pairs with a + b <= 40 | the same range; fails for a > b in 36 of 36 swapped pairs |
| Section 3: s in O, c odd, 3 <= c <= s-1; the cases A, B/C, D cover every c | derived again (A and D overlap for b' < c <= a; harmless) | part 5: 14,440 cases | derived again |
| F-step | derived again: a(a p) + b(a p + 1) = a s p + b <= N | part 4 | computed |
| Section 4: L1, L2, the conductor, both ranges | derived again: a(a c + 1) + b c <= a s c + b as a - b <= b c (a-1) | part 4 | computed, b <= 120 |
| Section 5: GS and its range | derived again: the range is s <= a(s-1) | part 4 | computed |
| Section 5: ranges of L1 and L2' | derived (point 2) | part 4 | derived, computed |
| Case B: both sub-cases | derived again (point 3) | part 4 | replayed, b <= 56 |
| Case C: u, L2', p = c + b' <= 2b' <= b, a p - c >= (a'-1)(b'-1) | derived again | part 4 | replayed |
| Fact D0, E <= N | derived again | part 4 | computed; compared with Claim 2.1 of Guo and Sun |
| Case I: (Ia) largest z = a s(s-1); (Ib) domain and GS range | derived again | part 4 | replayed |
| Case II: (A1), (A2), (A3), ZB-down, ZA-down | derived again | part 4 | replayed |
| II.1: a X_i + b = E_(i-1), a X_i + b s = E_i, E_a = a b s + b | derived again | part 4, every pair with a dividing b(b-1) | computed |
| II.2: a^2 + a, both ranges, k <= a + c - 1 | derived again: b^2 - b - 2a >= 0 and (a-b)^2 + a b - a - b >= 0 | part 4 | replayed |
| II.3: (D1), T2, II.3c (b(c-1) <= a(b-1) <= T2), II.3b (T2 >= a s + 1) | derived again | part 4 | replayed |
| Coverage Lemma: r in [2, a-1], c = a-1, c = a-2, c <= a-3 | derived again, each sub-case | part 5: by residues, 88,581 cases with the hypothesis true, a <= 70, b <= 400 (no condition on parity) | a <= 90, b <= 500 |
| The theorem on small cases | | part 1: R^e_0(a, b) from the definition, all even-shift colourings, 28 pairs with a + b <= 16; part 2: the stronger form for every c, a + b <= 14 | 78 pairs with a + b <= 26 (45 with no formula used) |
| The whole upper-bound argument as a procedure that must end in a monochromatic triple | | | every odd c, all 2 <= a <= b <= 56, 54.0 million forced steps (his program p3; read by the reviewer in the report only) |
| The statement for all (a, b) | by hand only | no program can check it | by hand only |

**How the reviewer's program reads the definitions.** `even_shift_rado_numbers_fable_own.py` imports nothing from `problems/` and uses whole numbers only. Its search colours 1, 2, 3, ... with both colours at every position; when x and y get one colour, that colour is closed at a x + b y, and a branch is left only when a position with both colours closed shows that it cannot pass the longest colouring found so far. It prints R^e_0(a, b) = 26, 64, 93, 118, 173, 228, 188, 277, 366, 455, 274, 405, 536, 667, 798, 376, 557, 738, 919, 1100, 1281, 494, 733, 972, 1211, 1450, 1689, 1928 for the pairs with a + b <= 16, all equal to a(a+b)(a+b-1) + b. For a + b <= 14 and every c in [2, s] it finds the longest colouring with first 1 at c: shorter than N for every c <= s - 1, N - 1 at c = s - 1, and N only at c = s. Run: `uv run python docs/review-d/even_shift_rado_numbers_fable_own.py` (38,743,957 checks, exit code 0, about 7 minutes).

**verify.py against wrong records.** The reviewer wrote 30 wrong records of his own from result.json: N one more and one less, the classical value a s^2 + b, the first run made odd, the middle run one longer and one shorter, a colouring up to N, all zero, chi(1) = 1, a gap, an overlap, a pair dropped (in the middle and at the end), a and b swapped, b changed, N as a float and as `true`, a run bound as a float, s_max and lower_s_max changed, lower_s_max as a float, an extra key, a missing colouring, no pairs, a truncated file, a key twice, a colour 2, a run reversed, another equation, a pair with a = 1 added. verify.py refused all 30 with exit code 1 and a reason, and accepted the unchanged record. Two more records were accepted with exit code 0: `"source": 1.5` and another name in `problem` (point 10). The helper's 26 wrong records were refused as well.

**Points for the author (nothing in PROOF.md was changed).**

1. **False remark in this file, "Dead ends", third point.** "(as it is for c > a)" is not so. For (a, b) = (3, 11) and c = 5 the longest colouring with first 1 at 5 has length 274, not a s c + b - 1 = 220; for (3, 13) and c = 5 it is 279, not 252 (the reviewer's search; the helper found the same and also (3, 13), c = 7: 402, not 348). This fits the proof: in cases B and C the clash is at a s p + b with p > c. "As it is in case A (c > b')" would be right. No claim rests on it.
2. **Section 5, "All elements used below are at most a(s-1) + 1, so GS, L1 and L2' below apply to them."** Only the range of GS is shown. For L1: a u + b c <= a(a(s-1) + 1) + b b' <= N, because a + b b' <= a b (s-1) + b (as b' <= b <= a(s-1) and a <= b). For L2', where u <= b' + c - 1 <= b - 1: a u + b v <= a(b-1) + a b(s-1) + b <= N, because b - 1 <= a(s-1). Both hold; a sentence is missing.
3. **Case B, "hence every integer in (a b, a(s-1) + 1]".** This uses that for gcd(a, b) = 1 every n > a b is a X + b Y with X, Y >= 1 (n - a - b is above a b - a - b). True and standard; not said.
4. **ZB-down and ZA-down** need w - b >= 1 and w - a >= 1 for the second triple. It holds at every use (the values are at least a^2 + a + b, a c + a, and s(a+1)); not said.
5. **Section 4, "(equality throughout when a' = 1)".** With a' = 1 the two right-hand terms are 0 and (a-1) c > 0. Nothing depends on it.
6. **Section 7, last sentence,** names "section 0 of this file"; there is none.
7. **verify.py** (its header, the function for the colouring, and the printed CLAIM line) and `lower_range` in claims.toml say "PROOF.md, section 1" for the colouring; it is in section 2.
8. **"pp. 2-3" for the definitions** (PROOF.md section 1, STATEMENT.md, verify.py): the even shift is on p. 3 and Definition 2 on p. 4.
9. **Credit wording, section 7: "their Section 4 is not used: it needs n >= a s^2 + b".** Its result and its ranges are not used. But several steps of case II are steps of that Section 4, as the reviewer read it: "a s and b s in Z" is (4.1); u1 and u2 (a multiple of b, and of a, in O whose successor is in Z) are introduced after (4.1); "a + 1 in Z" and "s(a+1) in O" are the line before (4.2) and (4.2), here (A2) with another proof and (A3); the descent from a^2 + a through multiples of a in II.2 is Claim 4.1; and the last step of II.3b, from s(a+1) to a s + a by Lemma 2.1, is the last paragraph of Section 4. PROOF.md credits Claim 2.1, Lemma 2.1 and the Section 2 chain only. The first point of "Dead ends" in this file is nearer the truth ("an earlier session replaced it by the dichotomy D1 and the Coverage Lemma"). The reviewer did not find D1 or the Coverage Lemma in Section 4, and does not judge what that means.
10. **verify.py checks the keys `problem` and `source` but not their values** (two probes above, and a third by the helper). No claim is affected; a float there passes this script.
11. Small things: the statement **T** of section 5 is not used afterwards; case II.2 does not use "a does not divide b(b-1)"; line 3 of PROOF.md and the Verdict in STATEMENT.md still say "not yet reviewed by a different model" (PROOF.md is not changed by a review, and STATEMENT.md is being changed on another branch).
12. Remark, not an error: the oddness of c is used only to exclude c = s. The reviewer's search finds no colouring of [1, N] for any c in [2, s-1], even or odd, for a + b <= 14, so the argument shows a little more than the theorem says.

**Not checked.** The code of check_lemmas.py and search.py (the helper ran check_lemmas.py and its self-test, both as the folder says; the reviewer ran neither). The journal version of Guo and Sun (JCTA 115). The literature record and the other works it names. The helper's programs were read in his report only, apart from his findings 1 and 10, which the reviewer reproduced with his own code.

## Dead ends

- Guo and Sun's Section 4 (case delta = 1, a not dividing b(b-1)) needs n >= a s^2 + b, larger than N here; an earlier session
  replaced it by the dichotomy D1 and the Coverage Lemma.
- Symbolic propagation from the colours of a and b alone (this repository's first attempt) does not close the case
  a, b in O; the argument needs the least O element c.
- For c <= a the longest colouring with first 1 at c is not a s c + b - 1 (as it is in case A, for c > b'): e.g. (5,19), c = 3:
  2094 (this repository's data); so no single chain of the case-A kind works there.
- The stronger form fails without the parity of c: at c = s the classical colouring of [1, a s^2 + b - 1] exists
  (check_lemmas.py, self-test).
