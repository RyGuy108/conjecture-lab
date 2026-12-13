# Session: range-and-structure (2026-12-13)

Problem: [Nonzero determinants of square-sum and cube-sum 0/1 Hankel matrices (A228624), finite check](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** for which n <= N (N >= 3000) is det S_n = 0 / det C_n = 0, exactly; and is there a structural reason (mod 4 / mod 8 block structure) behind nonvanishing?
- **Hypotheses:** one-based i, j in {1..n}; squares/cubes of nonnegative integers; nonzero mod a prime p implies nonzero over Z.
- **Why it matters:** gives a certified finite range for Sun's two conjectures (n > 21, n > 176) and the exact zero sets.
- **First experiment:** BM mod p = 2^31-1 on s_k = [k+2 square], k < 2N, compared with Sun's b-file zeros (n <= 400) and with direct elimination for n <= 400.
- **Falsified if:** some n > 21 (squares) or n > 176 (cubes) has det = 0 (would need an integer kernel vector), or BM disagrees with direct elimination.
- **Stop when:** both ranges certified to N >= 3000 and verify.py passes, or 60 minutes.
- **Changed since earlier attempts:** first attempt in this repo.

## Outcome

- C helper (`hankel_minors.c`): BM and a generic bordered-inverse method agree on all n <= 6000
  (both families, p = 2^31-1); BM mod 2^31-1 finds singular n only at the true zeros up to 200000.
- `python3 problems/hankel_square_cube_det/search.py 10000` then `verify.py`: exit 0. Zeros:
  squares {1,2,4,6,7,11,14,15,21}; cubes 126 values, max 176; all with integer kernel vectors.
- Lemma "H_n nonsingular iff L_{2n-1} = n" proved in RESULT.md; tested against elimination mod
  2, 3, 5, 7 (n <= 90) and in verify.py mod 2^31-1 (n <= 120).
- Structure: mod-4 reduction re-derived (not new); a(m)^3 does not divide a(n) (dead end);
  mod-p singular densities match the exact random-Hankel value 1/p and are independent across p.

## Next question

Is the mod-4 Schur complement T (order n - 3m) itself close to a Hankel or block-Hankel matrix
in the class-2 indices, so that the same BM lemma applies to it and could be attacked 2-adically?
