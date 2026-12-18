# Session: extremal-families (2026-12-18)

Problem: [Choice number of K_{8,n}: the 6-choosability threshold t_2(6)](../STATEMENT.md).

## Contract

- **Question:** Is the canonical family F_0 the only family of eight 6-lists attaining t_2(6) = 21038?
- **Hypotheses:** The structure theorems and the recorded sweeps and certificates of the 2026-12-17 session.
- **Why it matters:** The paper proves uniqueness at l = 3, 4, 5 and asks for the classification (Problem 8.4).
- **First experiment:** Exact covering numbers of the two non-canonical type C families whose certified bound is exactly 21038.
- **Falsified if:** Both have covering number above 21038 (then F_0 is unique).
- **Stop when:** Both covering numbers are settled.
- **Changed since earlier attempts:** The earlier session stopped at LP bounds; this one looks at the LP optimum itself and the structure of the families.

## Outcome

Not unique. Both tied families attain 21038: one through a 0/1 LP optimum, the other through a direct
construction around its isolated block (which gives exactly U_2(l) at every l). Exactly three extremal
families up to isomorphism; verify.py checks all three assignments.

## Next question

Does the isolated-block family have covering number exactly U_2(l) for l >= 7, or less (which would disprove Conjecture 8.1 at that l)?
