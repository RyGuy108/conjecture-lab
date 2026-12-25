# How the certificate in branch.json.gz was made

Programs that find the certificate for the ground states above the jump. Nothing here is trusted: `verify_branch.py` and
`check_branch.cpp` read only `branch.json.gz`, and the bounds for the field from `result.json`. NumPy, SciPy and python-flint
are not dependencies of this repository, so install them separately. Run in an empty folder with these files and
`../num.py`, `../sos.py` copied in, about 4 minutes in all:

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
for s in build system numsolve center pivots exact writecert; do python3 $s.py || exit 1; done
python3 record_branch.py cert_branch.json out.json.gz
```

- `build.py`: symmetry-adapted forms over Q(sqrt 5), and those combinations of them that vanish on the decagon states.
- `system.py`: the linear equations for the matrix entries, one for each class of monomials.
- `numsolve.py`, `center.py`: a numerical solution and the analytic center of the positive definite ones.
- `pivots.py`, `exact.py`: 1410 independent equations; the free entries are rounded to 40 bits, the others are solved exactly.
- `writecert.py`: one file with everything. `record_branch.py`: the format of the record, and the five relations.

A rerun on 2026-12-24 (Python 3.13, NumPy 2.5.3, SciPy 1.18.1, python-flint 0.9.0) with 36 bits in `exact.py` gave the certificate in
`controls/verify_branch/good/`, where the sites are also renamed and the bounds weaker.
