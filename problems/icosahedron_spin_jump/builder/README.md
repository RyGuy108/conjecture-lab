# How the certificates in result.json were made

Floating point programs (NumPy, SciPy) that find the certificates. Nothing here is trusted: `verify.py` and
`check2.cpp` read only `result.json`. SciPy is not a dependency of this repository, so install it separately.
Run in an empty folder with these files copied in, about 2 minutes in all, under 1 GB of memory:

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 BITS=52
python3 mk.py tri 2938069/1000000 59/5000 4911/1000 -10033831/500000 cert_window.json 0
python3 mk.py tri 2938069/1000000 0 0 -20068083/1000000 cert_energy.json 0
python3 mkstates.py            # states.json: two local minima, rounded to rational unit vectors
python3 record.py out.json     # the format of result.json
```

- `num.py`: the graph and a local minimizer. `sos.py`: monomials, pair orbits, symmetry-adapted blocks.
- `ipm.py`: a dense primal-dual interior point method, stopped early at a strictly feasible dual point.
- `mk.py`: averages the dual point over pair orbits, corrects it by least squares, rounds to multiples of
  2^-52 and repairs each coefficient exactly.
- `tri` is the basis: all monomials of degree at most 2, and those of degree 3 whose sites are one vertex, an
  edge or a triangle.

A rerun gives slightly different numbers in the last digits, which depend on the linear algebra library. One such
rerun (2026-12-24, Python 3.13, NumPy 2.5.3, SciPy 1.18.1) is the certificate in
`controls/verify/good/other_certificate_weaker_statement.json.gz`; it verifies too.
