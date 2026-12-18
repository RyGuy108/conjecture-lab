# Session: free-fall-proofs (2026-12-18)

Problem: [Existence proofs for numerically found three-body periodic orbits](../STATEMENT.md). One bounded session, about four hours of a 4-core machine.

## Contract

- **Question:** Can an exact-integer validated integrator plus a Brouwer test on the brake conditions prove existence for free-fall orbits of arXiv:2308.16159 that no published certification covers, within the lab's 10-minute verify limit?
- **Hypotheses:** planar equal-mass problem, G = 1; free fall from (x, y), (-1/2, 0), (1/2, 0); seeds from Tables 1 and 2 of arXiv:2308.16159 read as exact decimals; existence only (no uniqueness, no least period).
- **Why it matters:** only seven free-fall orbits (self-dual 1, 2, 3, 8, 9, 27, 28) are certified (Takimoto 2026); the rest of the catalogue is numerical only.
- **First experiment:** re-prove self-dual 1 (already certified) as a control, then Table 1 i.c. 2 and i.c. 4 and self-dual 4-7.
- **Falsified if:** the control fails, or no new orbit can be proved in under 10 minutes.
- **Stop when:** the control and at least one new orbit pass verify.py within the CI limit, or about four hours.
- **Changed since earlier attempts:** first attempt; the 2026-12-13 plan (CAPD in C++) was replaced by pure-integer Python so that verify.py checks the flow enclosure itself.

## Outcome

- Control self-dual 1: certified, about 30 s.
- New as far as checked: Table 1 i.c. 2 (orbit of i.c. 1 and 2), Table 1 i.c. 4 (orbit of i.c. 3 and 4), self-dual 5: certified in 2 to 5 minutes each. Reproduce: `search.py selfdual_1 table1_ic2 table1_ic4 selfdual_5`, then `verify.py`.
- Self-dual 4: certified only with 256 bits and Taylor order 32 (about 70 minutes, 18,865 steps), too slow for CI, so not in the claim.
- Self-dual 6 and 7: the Brouwer test failed at 192 bits (ratios 83 and 31); 224-bit runs passed 13 minutes without finishing.

## Next question

Can a cheaper treatment of the close binary encounters (Levi-Civita regularisation, or a larger step order near the encounter) bring self-dual 4, 6 and 7 under 10 minutes?
