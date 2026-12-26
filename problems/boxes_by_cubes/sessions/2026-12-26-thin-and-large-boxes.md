# Session: thin-and-large-boxes (2026-12-26)

Problem: [Boxes tiled by integer cubes of side at least 2](../STATEMENT.md). One session. This file was filled in at the end of the session, not before it.

## Contract

- **Question:** which boxes h × y × z are tileable for h = 5 and 6 (draft proofs from the list of candidates), for h = 7, and for all large y and z?
- **Hypotheses:** all sides are integers, the cubes are axis-parallel with integer sides at least 2, and any mixture of sides is allowed.
- **Why it matters:** the source asks for the boxes with one or more small sides.
- **First experiment:** the graph of slices for 7 × y, y = 7 to 13 (`strip.cpp`), against the 63 values that a SAT solver gave before for thickness 7.
- **Falsified if:** the slice graph disagrees with the solver, or a box breaks the conditions for thickness 5 or 6.
- **Stop when:** thickness 5 and 6 are written up and thickness 7 is settled, or its graphs become too large.
- **Changed since earlier attempts:** first session in this repository. Drafts for thickness 5 and 6 existed outside it and were checked and rewritten here.

## Outcome

- The drafts for 5 and 6 hold. Thickness 8 has a rule of the same kind (Theorem 1). `check_lemmas.py`.
- Looking for points where all cube polynomials vanish showed that thickness 2 to 6 and 8 are the only ones with an obstruction for all large faces; Theorem 4 confirms it with explicit tilings.
- The first guess for thickness 7, that the face must be tiled by squares of sides 6, 7 and 10, is false: 7 × 13 × 30 is tileable.
- The slice graphs are small for thin cross-sections (73 slices for 7 × 13), which gives exact lists for every z. They grow quickly after that: 7 × 36 has 6.2 million slices up to symmetry.
- Pinwheels lower the bound for all large boxes from 51 to 38.

## Next question

Is every tileable box of thickness 7 obtained from a finite list of small ones by gluing and pinwheels, and can the slice graph be replaced by a structure theorem for the face (37 ≤ y ≤ 99 is open)?
