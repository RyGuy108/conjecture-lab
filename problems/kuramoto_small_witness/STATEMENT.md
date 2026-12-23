# Small dense Kuramoto networks with a stable unsynchronized state

- **Field:** math
- **Source:** K. P. O'Keeffe, arXiv:2610.21271 (asks whether stable split states exist on graphs of modest order); public record repo `ssiddhantsood/kuramoto-11-16-witness`.
- **Added:** 2026-12-12

## Statement

Let G be a finite simple graph on vertex set V, |V| = N >= 2, minimum degree delta, and
mu(G) = delta/(N-1). For theta in R^V let E(theta) = -sum_{uv in E(G)} cos(theta_u - theta_v)
(homogeneous Kuramoto potential; the flow d theta_u/dt = sum_{v~u} sin(theta_v - theta_u) is -grad E).

A **witness** is a pair (G, theta) such that
1. theta is an equilibrium: for every u, sum_{v~u} sin(theta_v - theta_u) = 0;
2. theta is not synchronized: theta_u - theta_v is not a multiple of 2 pi for some u, v;
3. theta is strictly stable modulo rotation: the Hessian H of E at theta is positive
   semidefinite with kernel exactly span(1). Then theta is a strict local minimum of E on
   R^V / R1 (the record repo's notion: "strict local minimum of the Kuramoto potential modulo
   global rotation", nonsynchronous).

**Target T(r).** For a rational threshold r, give a witness with mu(G) > r (strict) and N as
small as possible. Main case r = 11/16; side cases r = 2/3, 17/25 (0.68), 69/100. Each recorded
witness is a finite example (an upper bound on the minimum order), not the minimum.

**Encoding used here.** Phases are rational points (c_u, s_u) on the unit circle
(c^2 + s^2 = 1), so cos and sin of every phase difference are rational and conditions 1-3
are checked in exact rational arithmetic.

## Literature check

- **Searches:**
  - 2026-12-12, web search: `Canale 11/16 Kuramoto critical connectivity dense networks do not synchronize` -> O'Keeffe arXiv:2610.21271, arXiv:2611.40684, TSS arXiv:1906.10627, KST arXiv:2105.11406.
  - 2026-12-12, web search: `O'Keeffe "Beyond 11/16" dense Kuramoto networks that resist synchrony arXiv` -> same set plus arXiv:1911.12336, arXiv:2511.12646.
  - 2026-12-12, GitHub `gh search repos "kuramoto 11/16"` and `"kuramoto witness"` -> only ssiddhantsood/kuramoto-11-16-witness.
  - 2026-12-12, DataCite `kuramoto critical connectivity` -> not reachable (proxy 403); not searched.
  - 2026-12-13, web search: `smallest Cayley graph stable twisted state Kuramoto minimum degree 0.68 abelian group` -> Medvedev-Tang, "Stability of twisted states in the Kuramoto model on Cayley and random graphs", arXiv:1407.3990 (title only; arxiv.org blocked by proxy, not opened), plus sources above. No table of least orders for homomorphic Cayley states found.
  - 2026-12-21, web search: `"kuramoto" "global synchronization" "11/16" OR "0.6875" OR "0.6818" OR "15/22" OR "Canale" 2024 OR 2025 OR 2026`, `"dense" "kuramoto" "stable" "unsynchronized" OR "twisted" "connectivity threshold" 2024 OR 2025 OR 2026`, `site:hexagonmath.org "kuramoto"`, and `"kuramoto" "witness" "11/16" OR "0.6875" "github" OR "arxiv" 2026` -> confirmed O'Keeffe arXiv:2610.21271 (mu_0 = 0.6929077...), and found late-2026 upper-bound preprints on hexagonmath.org (I. Besevic, `hexagon:2612.00700v1`, mu <= 0.702, and `hexagon:2612.00800v1`, mu_c <= mu_g <= 0.699, Lean 4 verified; search summaries only, full PDFs not opened). No smaller finite witness below N = 80,002 for mu > 11/16, nor smaller finite-order tables for mu > 2/3 or 17/25, turned up.
- **Sources (opened 2026-12-12; refreshed 2026-12-21):**
  - K. P. O'Keeffe, "Beyond 11/16: dense Kuramoto networks that resist synchrony", arXiv:2610.21271 (2026). Split state S7(s), mu_0 = 0.6929077...; certified member has n > 9e84; no small order given.
  - K. P. O'Keeffe, "Below 3/4: the critical connectivity of Kuramoto networks is at most 0.717", arXiv:2611.40684 (2026). No explicit small graphs.
  - E. A. Canale, "From weighted to unweighted graphs in synchronizing graph theory", arXiv:2209.06362 (2022), abstract page only; the 11/16 eight-cluster state is known to us via O'Keeffe's description.
  - A. Townsend, M. Stillman, S. H. Strogatz, "Dense networks that do not synchronize and sparse ones that do", arXiv:1906.10627 (Chaos 30, 083142, 2020), abstract: mu_c >= 0.6828 via circulants.
  - Y. Yoneda, T. Tatsukawa, J. Teramae, arXiv:2104.05954 (found in the review of 2026-12-22): Theorem 1 gives the orders and ratios recorded here.
  - M. Kassabov, S. H. Strogatz, A. Townsend, arXiv:2105.11406 (Chaos 31, 073135, 2021): only as cited by O'Keeffe and the search result.
  - ssiddhantsood/kuramoto-11-16-witness: README.md, records/README.md, records/n80002/README.md, KURAMOTO_SYSTEM_CONTRACT.md (raw files).
- **What is known:** mu_c in [0.6929077..., 0.717] (O'Keeffe; late-2026 hexagonmath.org preprints `2612.00700v1` / `2612.00800v1` claim Lean-verified upper bounds 0.702 and 0.699). Finite witnesses with mu > 11/16: first N = 460,800, current public record N = 80,002 with mu = 55018/80001 (record repo; six clique fibers, transcendental phases certified by interval arithmetic). No smaller witness above 11/16 found in the sources above.
- **Verdict:** open as a finite-record question. A witness with mu > 11/16 and N < 80,002 would be new relative to the record repo; side thresholds are recorded as finite examples.

## Target screen

- **Why this target:** O'Keeffe's modest-order question; an exactly checkable small witness is a clean finite result.
- **Best known and the gap:** N = 80,002 (record repo, mu = 0.687716). Anything smaller with exact verification counts.
- **What would count:** a witness with mu > 11/16 and N < 80,002 (new); smaller-N witnesses for 2/3, 17/25, 69/100 (finite examples).
- **First attack:** clique blow-up of O'Keeffe's split state S7 with q inside (13/21, q*), a moderate split s, and phases chosen as rational points on the circle, so the equilibrium equations are linear in the integer block degrees; solve them exactly and check stability by the quotient/transverse split.

## Plan

Equitable blow-up: classes a with clique fibers of size n_a; each block between classes is
complete, empty, or biregular by the residue rule `(v-u-start) mod gcd(n_a,n_b) < count`.
Then H preserves class-constant vectors, so spec(H) = spec(quotient Laplacian with weights
e_ab cos_ab, e_ab = n_a d_ab) together with the transverse (fiber-zero-sum) part. verify.py
rebuilds the graph, counts each vertex's neighbours per class, checks per-vertex torque = 0
exactly, mu > r exactly, reduced quotient Laplacian PD by exact LDL^T, and the transverse
part by an exact diagonal-dominance bound on the comparison matrix (diagonal
n_a + sum_b d_ab cos_ab, off-diagonal |cos_ab| sqrt(d_ab d_ba) for partial blocks, the square
root bounded above by an integer square root). search.py uses numpy floats only.
