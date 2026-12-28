"""Write the record for verify.py: a cyclic matrix that is far from the normal matrices, with a certificate.

Run from the repo root: uv run python problems/normal_matrix_distance/search.py [OUT]

For the weights w it looks for numbers y_i with a small sum and a positive definite G such that (sum y_i x_i^2)(sum x_i^2) - (sum w_i x_i x_(i+1))^2 is m^T G m
plus monomials with positive coefficients, m the vector of all x_i x_j (i <= j). This is a small semidefinite program, solved in floating point with a
barrier. Its interior point is rounded to integers over SCALE. Nothing here has to be right: verify.py checks the integers.
"""

from __future__ import annotations

import json
import sys
from collections import defaultdict
from itertools import combinations_with_replacement
from pathlib import Path

import numpy as np

WEIGHTS = [1, 1, 1, 1, 4]
BOUND = (3, 8)
SCALE = 10000
ROOM = 0.01  # how far below the largest allowed sum the search goes before it stops


def certificate(w: list[int], target: float) -> tuple[np.ndarray, np.ndarray]:
    """(y, G) with sum of y below `target`, in the interior of the constraints."""
    n = len(w)
    monomials = list(combinations_with_replacement(range(n), 2))
    at = {m: k for k, m in enumerate(monomials)}
    size = len(monomials)

    def place(a: int, b: int) -> np.ndarray:
        """The symmetric matrix of the product of the monomials a and b."""
        e = np.zeros((size, size))
        e[a, b] += 0.5
        e[b, a] += 0.5
        return e

    v = np.zeros(size)
    for i in range(n):
        v[at[tuple(sorted((i, (i + 1) % n)))]] = w[i]
    same = defaultdict(list)
    for a in range(size):
        for b in range(a, size):
            same[tuple(sorted(monomials[a] + monomials[b]))].append(place(a, b))
    # G = -v v^T + sum of y_i F_i + (moves between the ways of writing a monomial) - (its coefficient that is left over, > 0).
    basis = [sum(place(at[tuple(sorted((i, j)))], at[tuple(sorted((i, j)))]) for j in range(n)) for i in range(n)]
    left_over = []
    for places in same.values():
        basis += [e - places[0] for e in places[1:]]
        left_over.append(len(basis))
        basis.append(-places[0])
    f = np.array(basis)
    flat = f.reshape(len(f), -1)
    cost = np.zeros(len(f))
    cost[:n] = 1
    x = np.zeros(len(f))
    start = n * max(w) ** 2
    x[:n] = 2 * start
    x[left_over] = 0.01 * start / size

    def gram(x: np.ndarray) -> np.ndarray:
        return -np.outer(v, v) + np.tensordot(x, f, 1)

    def value(x: np.ndarray, t: float) -> float:
        if min(x[left_over]) <= 0:
            return np.inf
        try:
            root = np.linalg.cholesky(gram(x))
        except np.linalg.LinAlgError:
            return np.inf
        return t * cost @ x - 2 * np.log(np.diag(root)).sum() - np.log(x[left_over]).sum()

    t = 1 / start
    while cost @ x > target:
        if t > 1e9:
            raise ValueError("no certificate for this target")
        for _ in range(80):
            inverse = np.linalg.inv(gram(x))
            gradient = t * cost - flat @ inverse.ravel()
            hessian = (inverse @ f @ inverse).reshape(len(f), -1) @ flat.T
            gradient[left_over] -= 1 / x[left_over]
            hessian[left_over, left_over] += 1 / x[left_over] ** 2
            step = -np.linalg.solve(hessian, gradient)
            fall = -gradient @ step
            if fall < 1e-7:
                break
            length = 1.0
            while length > 1e-9 and value(x + length * step, t) > value(x, t) - 0.1 * length * fall:
                length /= 2
            x = x + length * step
        t *= 1.5
    return x[:n], gram(x)


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    out = Path(args[0]) if args else Path(__file__).with_name("result.json")
    n, b = len(WEIGHTS), BOUND[0] / BOUND[1]
    total, root = sum(w * w for w in WEIGHTS), float(np.prod(WEIGHTS)) ** (2 / n)
    y, gram = certificate(WEIGHTS, total - (1 - b) * (total - n * root) - ROOM)
    rows = [[round(SCALE * float((gram[i, j] + gram[j, i]) / 2)) for j in range(len(gram))] for i in range(len(gram))]
    parts = {"weights": WEIGHTS, "bound": list(BOUND), "scale": SCALE, "y": [round(SCALE * float(v)) for v in y]}
    text = "".join(f'"{key}": {json.dumps(value)},\n' for key, value in parts.items())
    out.write_text("{" + text + '"gram": [\n' + ",\n".join(json.dumps(row) for row in rows) + "\n]}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
