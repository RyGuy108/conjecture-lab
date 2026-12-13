# Can two hidden ReLU layers compute the max of 6 numbers?

- **Field:** machine learning theory (expressivity of ReLU networks)
- **Source:** E. Bakaev, F. Brunck, C. Hertrich, J. Stade and A. Yehudayoff, "Better Neural
  Network Expressivity: Subdividing the Simplex", arXiv:2505.14338.
- **Added:** 2026-12-13

## Statement

A ReLU network with k hidden layers computes x ↦ A_{k+1} σ(A_k σ(... σ(A_1 x + b_1) ...) + b_k)
+ b_{k+1}, with σ(t) = max(t, 0) applied entrywise and real weights. MAX_n(x) = max(x_1, ..., x_n).
**Target:** decide whether some ReLU network with exactly two hidden layers computes MAX_6
exactly on all of ℝ^6. A positive answer by an explicit network with rational weights is the
computational target.

## Literature check

- **Searches (2026-12-13):**
  - WebSearch "ReLU neural network depth maximum of five numbers lower bound conjecture
    Hertrich resolved": found arXiv:2505.14338 (v1 to v3) and arXiv:2105.14835.
- **Sources opened (read 2026-12-13, through a fetch tool's summary):**
  - arXiv:2505.14338v3: disproves the conjecture that about ⌈log2 n⌉ hidden layers are
    needed; MAX_n needs at most ⌈log3(n−2)⌉ + 1 hidden layers for n ≥ 4; MAX_5 needs exactly
    two hidden layers. Calls MAX_6 with two hidden layers "intriguingly" open. Method:
    subdividing the simplex by hand; further progress may need finer subdivisions and
    rational weights with large denominators or irrational weights.
- **What is known:** MAX_n needs at least two hidden layers for n ≥ 3 (one hidden layer is not
  enough, from the earlier literature as cited there); two suffice for n ≤ 5.
- **Verdict:** open.

## Target screen

- **Why this target:** a named open question with a cheap exact check for any proposed
  network; agents can search a large space of subdivisions or network templates.
- **Best known and the gap:** two hidden layers for MAX_5, ⌈log3(4)⌉ + 1 = 3 for MAX_6.
- **What would count:** an explicit two-hidden-layer network for MAX_6 (or MAX_7) checked
  exactly. Partial: a computer search space that provably contains no such network
  (a restricted impossibility), stated precisely, or an exact reproduction of the MAX_5
  network.
- **First attack:** encode the paper's MAX_5 construction exactly and verify it, then search
  for MAX_6 by exact LP feasibility over symmetric network templates (first-layer neurons
  taken as max-type pieces on faces of the simplex), increasing the template size. A long
  shot.

## Plan

search.py proposes templates and solves exact (rational) LPs. A network goes to result.json
with rational weights. verify.py checks equality with MAX_6 exactly: enumerate the linear
regions of the network on a bounded box with rational arithmetic, or check on every cell of
the common refinement of the network's breakpoints and the arrangement of the hyperplanes
x_i = x_j, using Fractions.
