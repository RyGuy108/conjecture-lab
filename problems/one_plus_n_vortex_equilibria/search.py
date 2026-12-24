"""Find the three classes of critical points of the limit potential V for each N and record them.

Run from the repo root:
    uv run python problems/one_plus_n_vortex_equilibria/search.py [N_MAX]     # writes result.json
    uv run python problems/one_plus_n_vortex_equilibria/search.py --random    # evidence only, prints

The first form uses the tridiagonal eigenvalue problem of PROOF.md, section 2: in each parity
sector it finds every a > 0 at which a^2 is an eigenvalue, and the zeros on the unit circle of the
eigenpolynomial for the largest such a. mpmath at 90 digits; nothing here is a proof. verify.py
re-checks the numbers with integer arithmetic of its own.

The second form never uses the eigenvalue problem: Newton's method on grad V from random starts,
N = 3..10, in double precision. It prints the values of |S| and the numbers of negative Hessian
eigenvalues that it met.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import mpmath as mp
import numpy as np

OUT = Path(__file__).with_name("result.json")
BITS = 40


def size(n: int, s: int) -> int:
    """Largest index r of the folded sector s = +1 or -1."""
    return n // 2 if n % 2 == 0 and s == 1 else (n // 2 - 1 if n % 2 == 0 else (n - 1) // 2)


def coefficients(n: int, s: int, a: mp.mpf) -> tuple[list[mp.mpf], mp.mpf]:
    """p_0..p_r with p_0 = 1 from rows 0..r-1 at c = a^2, and the residual of row r."""
    r = size(n, s)
    p = [mp.mpf(1)]
    for k in range(r):
        below = p[k - 1] if k else mp.mpf(0)
        p.append(-((a * a + k * (n - k)) * p[k] + a * (n - k + 1) * below) / (a * (k + 1)))
    after = p[r - 1] if n % 2 == 0 and s == 1 else (s * p[r] if n % 2 else mp.mpf(0))
    residual = a * (n - r + 1) * p[r - 1] + (a * a + r * (n - r)) * p[r] + a * (r + 1) * after
    return p, residual


def profile(n: int, s: int, p: list[mp.mpf], t: mp.mpf) -> mp.mpf:
    """The real function u(t) = z^(-N/2) P(z), z = e^(it), up to a constant factor."""
    f = mp.cos if s == 1 else mp.sin
    r = size(n, s)
    half = mp.mpf(n) / 2
    total = mp.fsum(p[k] * f((half - k) * t) for k in range(r + 1))
    if n % 2 == 0 and s == 1:
        total -= p[r] / 2
    return total


def bisect(f, lo, hi, steps: int = 80):
    flo = f(lo)
    for _ in range(steps):
        mid = (lo + hi) / 2
        fm = f(mid)
        if (fm > 0) == (flo > 0):
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def positive_levels(n: int, s: int) -> list[mp.mpf]:
    """All a > 0 with a^2 an eigenvalue in sector s, ascending."""
    r = size(n, s)
    k = np.arange(r + 1)
    diag0 = -1.0 * k * (n - k)
    off = -np.sqrt((k[:-1] + 1.0) * (n - k[:-1]))
    if n % 2 == 0 and s == 1:
        off[-1] *= np.sqrt(2.0)

    def eigenvalues(a: float) -> np.ndarray:
        d = diag0.copy()
        if n % 2:
            d[-1] -= s * a * (r + 1)
        return np.linalg.eigvalsh(np.diag(d) + np.diag(a * off, 1) + np.diag(a * off, -1))

    grid = np.linspace(1e-2, n + 1.0, 60 * n)
    gaps = np.array([eigenvalues(a) - a * a for a in grid])
    out = []
    for j in range(r + 1):
        for i in np.nonzero(np.sign(gaps[1:, j]) != np.sign(gaps[:-1, j]))[0]:
            out.append(bisect(lambda a: coefficients(n, s, a)[1], mp.mpf(grid[i]), mp.mpf(grid[i + 1]), 200))
    return sorted(out)


def circle_zeros(n: int, s: int, p: list[mp.mpf]) -> list[mp.mpf]:
    """Zeros t of the profile in the open interval (0, pi), by a sign scan and bisection."""
    m = 8 * n
    ts = [mp.pi * (2 * i + 1) / (2 * m) for i in range(m)]
    vals = [profile(n, s, p, t) for t in ts]
    return [bisect(lambda t: profile(n, s, p, t), ts[i], ts[i + 1], 60)
            for i in range(m - 1) if (vals[i] > 0) != (vals[i + 1] > 0)]


def scaled(x: mp.mpf) -> int:
    return int(mp.nint(mp.ldexp(x, BITS)))


def record(n_max: int) -> dict:
    mp.mp.dps = 90
    cases = []
    for n in range(3, n_max + 1):
        classes, rejected = [], []
        for name, s in (("A", (-1) ** n), ("B", -((-1) ** n))):
            levels = positive_levels(n, s)
            a = levels[-1]
            p, _ = coefficients(n, s, a)
            zeros = circle_zeros(n, s, p)
            if len(zeros) != size(n, s):
                raise RuntimeError(f"N = {n}, class {name}: {len(zeros)} zeros in (0, pi)")
            classes.append({"class": name, "sector": s, "a": scaled(a),
                            "cos": [scaled(mp.cos(t)) for t in zeros], "index": 0 if name == "A" else 1})
            rejected += [{"sector": s, "a": scaled(b)} for b in levels[:-1]]
        r = size(n, 1)
        polygon = [scaled(mp.cos(mp.pi * (2 * j + 1) / n)) for j in range(r)]
        classes.append({"class": "polygon", "sector": 1, "a": 0, "cos": polygon, "index": 2})
        cases.append({"n": n, "classes": classes, "not_on_circle": rejected})
    return {"problem": "one_plus_n_vortex_equilibria", "n_min": 3, "n_max": n_max, "scale_bits": BITS,
            "cases": cases}


def random_search(n_values=range(3, 11), starts: int = 1500, seed: int = 20261224) -> dict[int, dict]:
    """Newton on grad V from random starts; {N: {(|S| to 5 places, negative eigenvalues): hits}}."""
    rng = np.random.default_rng(seed)
    found: dict[int, dict] = {}
    for n in n_values:
        seen: dict = {}
        for _ in range(starts):
            t = np.sort(rng.random(n)) * 2 * np.pi * (1.0 if rng.random() < 0.5 else rng.random())
            for _ in range(300):
                d = t[:, None] - t[None, :] + np.eye(n)
                g = np.sin(d) - 0.5 / np.tan(d / 2)
                np.fill_diagonal(g, 0.0)
                w = np.cos(d) + 0.25 / np.sin(d / 2) ** 2
                np.fill_diagonal(w, 0.0)
                grad, hess = g.sum(1), np.diag(w.sum(1)) - w
                if np.max(np.abs(grad)) < 1e-11:
                    values = np.linalg.eigvalsh(hess)
                    key = (round(float(abs(np.exp(1j * t).sum())), 5), int((values < -1e-7).sum()))
                    seen[key] = seen.get(key, 0) + 1
                    break
                step = np.linalg.solve(hess + 1.0 / n, grad)
                order = np.sort(t % (2 * np.pi))
                gap = np.min(np.diff(np.append(order, order[0] + 2 * np.pi)))
                t = t - step * min(1.0, 0.4 * gap / np.max(np.abs(step)))
        found[n] = dict(sorted(seen.items()))
    return found


def main() -> int:
    args = sys.argv[1:]
    if args == ["--random"]:
        for n, seen in random_search().items():
            print(f"N = {n}: (|S|, negative eigenvalues): hits = {seen}")
        return 0
    n_max = int(args[0]) if args else 100
    data = record(n_max)
    OUT.write_text(json.dumps(data, separators=(",", ":")).replace('{"n":', '\n{"n":') + "\n")
    print(f"wrote {OUT.name}: N = 3..{n_max}, {OUT.stat().st_size} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
