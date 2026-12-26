# Result: Boxes tiled by integer cubes of side at least 2

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Written `h × y × z`, with h the thickness, "tileable" meaning tiled by integer cubes of side at least 2.

**By written proof (PROOF.md), not reviewed yet:**

1. Thickness 2 and 4: tileable exactly when y and z are even. Thickness 3: exactly when 3 divides both.
2. Thickness 5, 6, 8: tileable exactly when the face y × z is tiled by squares of sides 5 and 6; 2 and 3; 2 and 15. In numbers: for sides p, q this means p | y, z, or q | y, z, or pq divides one side and the other is pa + qb.
3. If 2 ∤ x, 3 ∤ y and 5 ∤ z, every tiling has a cube of side at least 7. So cubes of sides 2, 3 and 5 miss boxes of any size, which is different from rectangles.

**By written proof and a finite construction that CI checks:**

4. Every box with all three sides at least 38 is tileable, and with all three sides at least 40 it is tiled by cubes of sides 2, 3, 5 and 7.
5. For a thickness h ≥ 2, all large enough faces work exactly when h = 7 or h ≥ 9. The bounds N_h are in `result.json`; N_7 = 100.

**By computer, for every length z:**

6. The exact lists of z for 80 cross-sections h × y (`result.json`, "strips"). CI proves 29 of them: thickness 7 for 7 ≤ y ≤ 22, and some of thickness 9, 10 and 11. The others, among them thickness 7 for 23 ≤ y ≤ 36, come from `strip.cpp`. Eight of these (7 × 23, 24, 25 and 28, 9 × 15 and 16, 11 × 11, 12 × 12) were also proved once with the code of `verify.py`, outside CI; the rest rest on one program.

The table gives the least generators of the possible z: z is possible exactly when it is a sum of them. Entries in *italics* were computed off CI only.

| h | y: generators of z |
| --- | --- |
| 7 | 7: 7; 8: none; 9: none; 10: 10; 11: none; 12: 6; 13: 30, 42; 14: 7; 15: none; 16: 30; 17: 70; 18: 6; 19: 30, 42; 20: 10, 42; 21: 7; 22: 30; *23: 30*; *24: 6, 70*; *25: 30, 42*; *26: 30, 34, 42*; *27: 42, 70, 72, 80, 110, 146, 176, 178*; *28: 7, 30*; *29: 30*; *30: 6, 10, 13*; *31: 30, 42, 70*; *32: 30, 42, 58*; *33: 30, 42, 94, 98, 110, 118*; *34: 26, 30, 38, 42, 70*; *35: 7, 30*; *36: 6, 110, 160* |
| 9 | 9: 3; 10: 10; 11: none; 12: 3; 13: 30; 14: 14; *15: 3*; *16: 30*; 17: 42; *18: 3*; *19: 30, 70*; *20: 10, 42*; *21: 3*; *22: 30* |
| 10 | 10: 2, 5; 11: 10; 12: 2; 13: 10; *14: 2*; *15: 5*; *16: 2*; *17: 10*; *18: 2*; *19: 10*; *20: 2, 5*; *21: 10, 21* |
| 11 | *11: 11, 30*; *12: 6*; 13: 30, 42; 14: 14, 30; *15: 15*; *16: 30, 156, 282, 408, 534*; *17: 30, 42, 66*; *18: 6*; *19: 30, 42*; *20: 10, 42, 73* |
| 12 | *12: 2, 3*; *13: 6*; *14: 2*; *15: 3*; *16: 2*; *17: 6* |
| 13 | *13: 13, 30, 42*; *14: 14, 30*; *15: 15*; *17: 30, 42, 105, 110, 160* |
| 14 | *14: 2, 7*; *15: 14, 15*; *16: 2* |
| 15 | *15: 3, 5* |

A consequence: 14 × 15 × 181 is not tileable (181 is the largest number that is no sum of 14 and 15), so the least n in item 4 lies between 15 and 38. The lower end rests on an off-CI list.

**Left open:** thickness 7 with 37 ≤ y ≤ 99 (the construction gives many boxes there, but nothing shows that the others fail); the same for each h ≥ 9; the least n in item 4.

## How it was checked

```sh
uv run python problems/boxes_by_cubes/verify.py          # about 12 seconds: items 4 and 5, and the 29 lists marked "ci"
uv run python problems/boxes_by_cubes/check_lemmas.py    # about 30 seconds: the lemmas of PROOF.md on small boxes
uv run python problems/boxes_by_cubes/search.py closure  # about 15 seconds: finds the bounds and the pinwheels again
uv run python problems/boxes_by_cubes/search.py strips 7 13 9 19   # exact lists for 7 x 13 and 9 x 19
```

- `verify.py` builds the boxes again from the cubes alone, by gluing and the recorded pinwheels, and checks each pinwheel's geometry. It explores the slice graph with code of its own, without the symmetries that `strip.cpp` uses.
- `check_lemmas.py` compares Theorem 1 with a SAT solver on 278 boxes, reads the regions and row counts of the proof off tilings that the solver found, and compares the slice graph with the solver on 111 boxes. The solver's "no tiling" answers have no certificate; they are tests and no part of a claim.
- Off CI (gcc, 4 cores, 26 Dec 2026): the largest graphs were 7 × 36 (6.2 million slices up to symmetry), 14 × 16 (5.4 million) and 14 × 15 (4.3 million), about one to three minutes each. 13 × 16 and 11 × 21 passed the limit of 9 million slices and gave no result.

## Review

Not reviewed by a person or by a different model. The first drafts of the proofs for thickness 5 and 6 came from an earlier session of the same family of model. A reviewer should start with PROOF.md, section 2, thickness 8, then Lemma 3 and `verify.py`.

## Dead ends

- Gluing alone, without pinwheels, reaches only "all sides at least 51" from the same cubes.
- With gluing and pinwheels, 37 is not reached: nine boxes with smallest side 37, the largest of them 37 × 43 × 47, are not built. They may be tileable in another way.
- For thickness 7, tilings of the face by squares of sides 6, 7 and 10 and 13 × 30 rectangles do not explain everything by gluing: 7 × 26 × 34 is a pinwheel, and 7 × 33 × 94 is neither glued nor a pinwheel of smaller boxes.
- Signed tilings (points of the complex torus where all cubes vanish) give no condition at all for h = 7 and h ≥ 9 when both other sides vary. For fixed cross-sections they are weaker than the truth: 7 × 12 × z needs 6 | z, and signed tilings do not show it (a calculation modulo 2^61 − 1 that was not kept).
