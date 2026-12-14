# Result: 5-chromatic unit-distance graphs in small disks

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

No record improved. Recorded: an explicit unit-distance graph on 1,649 points of
K = Q(√3, √5, √11), all strictly inside the closed disk of centre (1, 0) and radius 3/2, with
8,645 edges of exact length 1 and a proper 5-colouring (`result.json`, checked by verify.py).
It has no proper 4-colouring by a CaDiCaL 1.9.5 refutation whose trimmed LRAT proof (133 MB,
277,049 lemmas, SHA-256 `5815713f84dbead972f34aacdc592c8b5629232f3dc914e1d63767b65aa7b53a`)
verify.py's own RUP checker accepted in 17 s with `--proof`. The proof is too large to commit,
so in CI verify.py checks only the geometry and the 5-colouring, and the non-4-colourability
is computational evidence (checked by this repo's own checker on this machine, not by
drat-trim or cake_lpr, which are not available here).

This is a reproduction, not a record: the graph is a subgraph of Heule's
V1939 ∪ θ_4(V1939) (arXiv:1805.12181) cut to an off-centre disk, and arXiv:2611.06269
already gives a 773-vertex 5-chromatic unit-distance graph in a disk of radius 3/2 (and
11,725 was the record before it). Upper bound shown: m(3/2) ≤ 1,649, weaker than 773.

## How it was checked

- `uv run python problems/udg_five_chromatic_disks/verify.py` (CI): 1,649 distinct points,
  every point strictly inside the disk (exact sign of an element of K by integer square-root
  bounds), every listed edge of length exactly 1 (|p − q|^2 = 1 in K, integer arithmetic),
  the triangle (0, 41, 187) among the edges, the 5-colouring proper. Under 1 s.
- `uv run python problems/udg_five_chromatic_disks/verify.py --proof PROOF.lrat`: also builds
  the 4-colouring CNF from the edge list (triangle colours built in, no unit clauses) and
  checks the LRAT refutation step by step (RUP hints only). 17 s, under 1.5 GB.
- Regenerate the record and its proof (python-sat 1.9.dev27, CaDiCaL 1.9.5, one core, about
  20 minutes up to the time limit of the deletion pass, then 52 s for the proof):
  `/home/claude/tools-venv/bin/python problems/udg_five_chromatic_disks/search.py disk 1 1 3 2 0 OUT.json PROOF_DIR`.
  The recorded graph is the checkpoint of that run after 61 deletion tests (the run was
  stopped there by hand), finished with `write_record` (trimmed proof in PROOF_DIR/proof.lrat).
- Controls: `controls/verify/good` (Moser spindle in K, in two disks; no proof supplied) and
  `controls/verify/bad` (disk radius 1811/2000 just below the spindle's 0.90554, a moved
  coordinate, an added non-unit edge, an improper colouring, a float coordinate, a repeated
  point, a non-triangle, wrong claimed counts, a missing key, a committed fake proof with a
  matching hash, a proof hash mismatch). `make_controls.py` writes them.
- `test_problem.py`: Heule's sizes |V151| = 151 and |V1939| = 1,939 are reproduced; the
  rotations are unit; the exact sign test; the LRAT checker on a small CNF and two bad proofs.
- Also checked on this machine, not recorded in the repo: the whole of
  W = V1939 ∪ θ_4(V1939) (3,877 points, 26,814 unit edges, closed disk of radius 2 about the
  origin with 60 points on its boundary) has no 4-colouring (CaDiCaL, trimmed LRAT 53 MB,
  142,171 lemmas, SHA-256 `981cec61…aad025`, accepted by verify.py's checker in 7 s): a
  reproduction of Heule's statement that V1939 ∪ θ_4(V1939) has chromatic number 5.
  Regenerate with `search.py record OUT.json PROOF_DIR`; verify.py accepts that record.

## Review

None yet.

## Dead ends

All of these use W = V1939 ∪ θ_4(V1939) (search.py `candidate_set`); "4-colourable" means
CaDiCaL 1.9.5 found a 4-colouring (not re-checked by verify.py), "not" means UNSAT without a
checked proof unless stated.

- Disks about the origin: W cut to the open disk of radius 2 (3,817 points) and of radius
  19/10 (3,661 points) is 4-colourable, so every non-4-colourable subgraph of W uses a point
  at distance exactly 2 from the origin (the ring that θ_4 links, since |p| = 2 puts θ_4(p)
  at distance 1 from p).
- Off-centre disks (centre δ(cos φ, sin φ)): not 4-colourable for (φ, δ, r) = (0°, 0.5, 1.75),
  (0°, 0.75, 1.5), (0°, 1, 1.5), (30°, 0.75, 1.5). 4-colourable for (0°, 0.5, 1.5),
  (0°, δ, 3/2) with δ ∈ {1.1, 1.2, 1.3}, (30°, 1.1, 1.5), (0°, 1, 1.45), (0°, 1.1, 1.45),
  (0°, δ, 1.4) and (0°, δ, 1.33) for δ ∈ {0.8, 0.9, 1.0, 1.1}, every (φ, δ, 5/4) with
  φ ∈ {0°, 10°, ..., 50°} and δ ∈ {0.6, 0.8, 0.9, 1.0, 1.1, 1.2}, and (0°, 1, 1.15). So W
  gives nothing for radius 5/4 or 23/20.
- Adding θ_4^{-1}(V1939) to W (5,815 points): still 4-colourable at radius 5/4 for centres
  (1, 0), (0.9, 0), 1·(cos 30°, sin 30°) and at (1, 0) radius 1.4 and (1.1, 0) radius 1.33;
  not 4-colourable at (1, 0) radius 3/2 (2,883 points).
- Smaller candidate sets: (V31 ⊕ V31) ∪ θ_4(V31 ⊕ V31) (901 points), V1939 ∪ θ_4(ring of
  30 points at radius 2), V1939 ∪ θ_4(V151), V1939 ∪ θ_4({p ∈ V1939: |p| ≥ 1}) and
  V1939 ∪ θ_4({p: |p| ≥ √3}) are all 4-colourable.
- Minkowski pools (V31^⊕3 or V31^⊕4, union its θ_4 image) cut to radius 3/2 about the
  origin: 4-colourable (2,593 and 6,085 points).
- Shrinking: CaDiCaL failed-assumption cores barely shrink W (3,877 → 3,590); cores traced
  from LRAT hints shrink by 1–8% per round (W: 3,877 → 3,292 in 7 rounds; the radius 3/2 cut:
  1,925 → 1,699 in 4 rounds); deleting rotation orbits of W in blocks took 30–90 s per UNSAT
  test, too slow; block deletion of single vertices on the radius 3/2 cut went 1,699 → 1,649
  in 61 tests (16 minutes) before it was stopped. Below 773 was not reached. CaDiCaL option
  changes (no inprocessing, stabilize=0, another seed) gave trimmed proofs of W of 53–87 MB,
  so no committable proof for graphs of this size.
