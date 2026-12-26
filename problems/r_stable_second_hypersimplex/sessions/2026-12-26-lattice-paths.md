# Session: lattice-paths (2026-12-26)

Problem: [Log-concavity of the h\*-polynomials of the r-stable second hypersimplices](../STATEMENT.md). One session.

## Contract

The searches and the first experiment were done before the folder existed; the contract was typed in afterwards.

- **Question:** are the h\*-polynomials of the r-stable second hypersimplices unimodal for all n and r (Conjecture 4.16), and the polynomials I(G_{n,r,l}; x) (Conjecture 4.17)?
- **Hypotheses:** r >= 1, n >= 2r + 1.
- **Why it matters:** both are open conjectures of the source for general r.
- **First experiment:** compare h\*_i with the number of 2i-subsets of Z_n with at most i elements in each window of r + 1 elements, for n <= 13.
- **Falsified if:** one of these numbers differs, or a sequence is not unimodal.
- **Stop when:** all parameters are proved, or the formula fails.
- **Changed since earlier attempts:** first session in this repository. Earlier computations of h\* for r = 2, 3, 4 were at hand, and the remark that h\*_i = C(n, 2i) for i > r.

## Outcome

- Theorems A to D of PROOF.md, for all parameters. The programs in this folder confirm them on small cases.
- Two printed formulas of the source (Corollary 4.15) are wrong; the right ones are in STATEMENT.md.

## Next question

Is there a formula like Theorem A for the r-stable (n, k)-hypersimplices with k >= 3?
