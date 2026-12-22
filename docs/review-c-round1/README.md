# Separate checkers used for the 2026-12-22 review of account C's round-1 results

Written for the review without reading the problems' verify scripts. Run from the repo root.

- `oa_check.py problems/mixed_oa_strength3/result.json`: strength-3 triple counts.
- `ident_check.py problems/hypercube_identifying_codes/result.json`: r-identification over all of F_2^n.
- `ucycle_check.py problems/k_subset_superstrings/result.json`: covers, and cycles read cyclically.
- `sortnet_check.py problems/sorting_network_depth/controls/verify/good/<file>.json`: 0-1 principle, bit-parallel.
- `tb_sym.py problems/three_body_orbit_proofs/result.json selfdual_1 selfdual_15 ...`: float (mpmath,
  30 digits) integration to T/4, evidence only. Tells reflection-type orbits from central-symmetry
  (Euler-configuration) ones.

The three-body proofs were also re-run with `git show f063078:problems/three_body_orbit_proofs/verify.py`
(the verifier before C's changes) on the current result.json, one orbit at a time: `python3 verify_old.py result.json <name>`.
