# Magnetization jump of the classical Heisenberg antiferromagnet on the icosahedron

- **Field:** math (mathematical physics, polynomial optimization)
- **Source:** C. Schroeder, H.-J. Schmidt, J. Schnack, M. Luban, "Metamagnetic phase transition of the
  antiferromagnetic Heisenberg icosahedron", Phys. Rev. Lett. 94, 207203 (2005), arXiv:cond-mat/0501558
- **Added:** 2026-12-24

## Statement

Let G be the graph of the regular icosahedron, with 12 vertices and 30 edges. A state gives each vertex v a unit vector
s_v in R^3. For real h let

    H_h(s) = sum over edges uv of s_u.s_v - h M(s),    M(s) = sum over v of s_v^z,    E(h) = min over all states of H_h.

A ground state at h is a state with H_h(s) = E(h). M is the magnetization along the field, with its sign.

**Theorem.**
(a) For no real h does a ground state have 4.7228 <= M <= 5.0992.
(b) There is exactly one field h* such that every ground state at every h < h* has M < 4.7228 and every ground state at
every h > h* has M > 5.0992. It satisfies 2.93806 < h* < 2.93808.
(c) At h* there are ground states of both kinds. The magnetization jumps there by more than 0.3764, and so does -E'.

In units of the saturation field 5 + sqrt 5 this is 0.40602 < h*/h_sat < 0.40604. The paper counts every edge twice, so
its field is B = 2h: 5.87612 < B_c < 5.87616. PROOF.md has the proof and the conversion.

Not claimed: that h* is the only field with a jump, the shape of the ground states, or the exact value of h*. There is
no Lean challenge.

## Literature check

Two passes, both on 2026-12-24: the one that chose the target and one while this record was written.

**Searches of the second pass (queries as typed):**

- alphaXiv, "rigorous proof of the magnetization jump (metamagnetic transition) of the classical Heisenberg antiferromagnet
  on the icosahedron in a magnetic field", keywords classical Heisenberg, icosahedron, magnetization jump, proof: numerical
  papers only (1410.3444, 1604.05206, 2511.06004, 2311.17205, 2505.09934, 2401.01678 and others). No proof.
- alphaXiv, "exact rational sum of squares certificates for ground states of finite classical spin clusters in a magnetic
  field, proof of a first order transition or magnetization jump", since 2025-10-01: nearest 2612.32124 (a lattice model
  of projective spins). Nothing on the icosahedron.
- Web: "classical Heisenberg antiferromagnet icosahedron magnetic field magnetization jump rigorous proof sum of squares
  certificate ground state 2026", and "icosahedron" "metamagnetic" classical spins ground state proof semidefinite OR
  "computer-assisted" single transition 2.938: the source and the numerical papers above. No proof.
- GitHub code search: "icosahedron metamagnetic", "icosahedron magnetisation jump", "metamagnetic icosahedron certificate",
  "heisenberg-icosahedron-single-metamagnetic-transition": one relevant hit, the problem board below. GitHub repository
  search: "icosahedron heisenberg", "classical spin sum of squares certificate": nothing.

**Searches of the first pass** (notes of the scout and of the reviewer who tried to refute the target; topics as noted there,
not always the exact strings): alphaXiv on a jump proof for the icosahedron, on sum-of-squares and semidefinite certificates
for classical spins, on H.-J. Schmidt's series on classical ground states, on computer-assisted proofs of magnetization
curves since 2025-10, on follow-ups of 2605.06784 and on spin polygons; five web searches with the same subjects; the 67 papers citing the PRL in Semantic Scholar, read by title;
6 repository, 7 code, 2 commit and about 30 issue and pull request queries on GitHub. No proof found.

**Could not be read or searched:** zbMATH, Crossref, OpenCitations (blocked by the network here); Google
Scholar and MathSciNet (not tried); the PhD thesis of C. Schroeder and his movies page (not found); reference [9] of the
source, "unpublished". Zenodo's search page (no match) and DataCite (26 records on icosahedra and Heisenberg from 2026, none relevant) were
searched on 2026-12-24.

**Sources opened for this record (2026-12-24):**

- Schroeder, Schmidt, Schnack, Luban, arXiv:cond-mat/0501558v1, read in full. The published version was not opened. The
  statements about the ground states are given as ones "we are confident ... are correct [9]", with "strong numerical
  evidence that the minimum of the two curves provides the absolute minimum", [9] being unpublished. Table I: B_c = 5.87614
  = 0.40603 B_sat, B_sat = 2(5 + sqrt 5), M_1 = 4.71461, M_2 = 5.10784.
- N. P. Konstantinidis, "The Icosahedral Symmetry Antiferromagnetic Heisenberg Model", arXiv:cond-mat/0610218, read in full:
  numerical jumps on fullerene clusters; cites the PRL for the icosahedron. No proof.
- github.com/lefttosolve2/open-math-agents, content/chemistry/problems.json, entry
  heisenberg-icosahedron-single-metamagnetic-transition, read through code search. It asks for a Lean 4 proof that E is
  differentiable at every h > 0 except at exactly one h_c, with 2.938 < h_c < 2.939. It says that the energy minima "are only
  supported by numerical search". According to the first pass it was put there on 2026-12-24. No solution was found.

**Sources opened in the first pass only**, repeated here on its word: arXiv:1410.3444 (Konstantinidis; high-field
formula), 1710.00318 (Schmidt, part IV of a series on classical ground states; read in part; contains the monotonicity of the magnetization, our Lemma 4,
and says that the icosahedron "would deserve a separate treatment"), 2401.01678, 2511.06004 (planar spins, numerical),
2605.06784 (moment relaxations for lattices), cond-mat/0209157 (Schmidt and Luban, zero field). Only abstracts:
2611.06315 (rounding of certificates), 2612.32124, 2506.05838.

**Not opened:** Coffey and Trugman, Phys. Rev. Lett. 69, 176 (1992) (jumps on the dodecahedron and C60, as cited by
Konstantinidis); Brouwer, Cohen, Neumaier, Distance-Regular Graphs (used only by check2.cpp to recognize the graph; verify.py
exhibits an isomorphism instead).

**What is known:** the zero-field ground state (Schmidt and Luban 2003, according to the source); the jump and its position
numerically since 2005. The certificate method, sums of squares after rounding a semidefinite program, is standard.

**Verdict:** no proof of the jump was found in these searches. This problem adds one, with a certified interval for the field
of the jump. The novelty level is "none" because no complete novelty record exists yet. The question on the problem
board, "exactly one jump", stays open.

## Target screen

- **Why this target:** the simplest molecule-sized classical magnet with a field-induced first-order transition although all
  couplings are isotropic. The claim is a statement of the 2005 paper that it supports by numerical minimization.
- **Best known and the gap:** B_c = 0.40603 B_sat and the jump 4.71461 to 5.10784, found by numerical minimization. The gap is
  a lower bound for the energy over all states that is sharp enough to exclude the values of M in between.
- **What would count:** full: that E is not differentiable at exactly one h > 0, with the location. Partial: that a jump
  exists, with a certified interval for the field and a lower bound for its size. The second is what is recorded here.
- **First attack:** one sum-of-squares certificate at one field close to h* excludes a window of M at all fields at once
  (PROOF.md, Lemma 3), so finitely many exact identities are enough.

## Plan

`builder/` solves the semidefinite program and rounds it. `verify.py` checks the result exactly, `check2.cpp` checks it again in
another language with other methods, and PROOF.md contains the argument from the certificates to the theorem.
