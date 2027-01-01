"""Find a certificate for verify_upper.py: no good colouring of the triples of n points.

    python problems/hypergraph_ramsey_k4e_k5/upper_search.py 15 upper15_certificate.json
    python ... upper_search.py 40 OUT.json --blocks 3-5,1-4 --rounds 1

Let x_u be the fraction of the 7-sets of a good colouring of T(n) that carry the u-th good
colouring of 7 points. Averaging the two inequalities in the docstring of verify_upper.py over
theta makes them linear in x: for each block a matrix M(x) = sum x_u A_u is positive
semidefinite, and for each integer vector a and integer q a "cut" c(x) >= 0. The program
maximises t with sum x = 1, M(x) >= t I (after a scaling), x_u >= t / U and c(x) >= t for the
cuts found so far, by a primal-dual interior point method in floating point. Then it looks for
integer vectors a whose cut is violated at the optimum, adds them, and solves again. Any dual
matrices X >= 0 and multipliers bound t from above; once that bound is negative, they are
rounded to integers, and the rounding is checked in the same way, so OUT.json is written only
if it looks right. The proof is the exact check by verify_upper.py, not this run.

Needs numpy, and gcc for upper_kernel.c. Threads change the last digits, so a second run gives
another certificate. For n = 15 it takes about half an hour on 4 cores.
"""

from __future__ import annotations

import argparse
import ctypes
import itertools
import json
import math
import subprocess
import sys
import tempfile
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
if __package__ in (None, ""):
    sys.path.insert(0, str(HERE))
    from verify_upper import M, flag_name, good_colourings, induced
else:
    from .verify_upper import M, flag_name, good_colourings, induced


def kernel() -> ctypes.CDLL:
    out = Path(tempfile.mkdtemp()) / "upper_kernel.so"
    subprocess.run(["gcc", "-O3", "-march=native", "-fopenmp", "-shared", "-fPIC", "-o", str(out),
                    str(HERE / "upper_kernel.c"), "-lm"], check=True)
    lib = ctypes.CDLL(str(out))
    pointer = np.ctypeslib.ndpointer
    real = pointer(np.float64, flags="C")
    lib.schur.argtypes = [ctypes.c_int, ctypes.c_int, pointer(np.int64), pointer(np.int32),
                          pointer(np.int32), real, real, real, real, real, ctypes.c_long]
    lib.schur.restype = None
    lib.cuts.argtypes = [ctypes.c_int, real, real, ctypes.c_int, ctypes.c_ulonglong,
                         ctypes.c_int, pointer(np.int8, flags="C"), real, ctypes.c_double]
    return lib


# ------------------------------------------------------------------ the matrices A_u

_orders: dict = {}
_names: dict = {}


def entries(job) -> list:
    """For one good colouring of 7 points: {(block, flag f, flag g): weight}, f <= g, where the
    weight sums 1 / C(n - t, 7 - t) over the triples (theta, A, B) as in verify_upper.py."""
    red, n, blocks = job
    red, out = frozenset(red), {}
    for s, m in blocks:
        for base in itertools.combinations(range(M), s):
            shape = induced(red, base)
            if (s, shape) not in _orders:
                forms = {p: induced(frozenset(shape), p) for p in itertools.permutations(range(s))}
                least = min(forms.values())
                _orders[s, shape] = least, [p for p, f in forms.items() if f == least]
            sigma, orders = _orders[s, shape]
            rest = [y for y in range(M) if y not in base]
            for p in orders:
                theta, row = tuple(base[i] for i in p), []
                for extra in itertools.combinations(rest, m - s):
                    key = (s, m, induced(red, theta + extra))
                    if key not in _names:
                        _names[key] = flag_name(key[2], s, m)
                    row.append((set(extra), _names[key]))
                for (a, f), (b, g) in itertools.product(row, repeat=2):
                    if f <= g:
                        t = s + len(a | b)
                        k = ((s, m, sigma), f, g)
                        out[k] = out.get(k, 0) + 1 / math.comb(n - t, M - t)
    return list(out.items())


class Block:
    """A_u for one block, scaled so that the average matrix has unit diagonal."""

    def __init__(self, key, n: int, U: int, rows, lib):
        self.s, self.m, self.sigma = key
        self.T, self.U, self.lib = math.comb(n - self.s, self.m - self.s), U, lib
        index: dict = {}
        u, i, j, w = [], [], [], []
        for a, f, g, v in rows:  # sorted by a
            u.append(a)
            i.append(index.setdefault(f, len(index)))
            j.append(index.setdefault(g, len(index)))
            w.append(v)
        self.flags, self.d = list(index), len(index)
        self.u, self.i, self.j, self.raw = (np.array(u), np.array(i, np.int32),
                                            np.array(j, np.int32), np.array(w))
        on = self.i == self.j
        self.twice = np.where(on, 1.0, 2.0)
        self.scale = 1 / np.sqrt(np.maximum(
            np.bincount(self.i[on], self.raw[on], self.d), 1e-12) / U)
        self.w = self.raw * self.scale[self.i] * self.scale[self.j]
        self.w2 = self.w * self.twice
        self.ptr = np.searchsorted(self.u, np.arange(U + 1)).astype(np.int64)

    def matrix(self, x, w=None):
        w = self.w if w is None else w
        A = np.bincount(self.i * self.d + self.j, w * x[self.u], self.d ** 2)
        A = A.reshape(self.d, self.d)
        return A + A.T - np.diag(np.diag(A))

    def adjoint(self, Y, w=None):
        """The vector of <A_u, Y>."""
        w = self.w if w is None else w
        return np.bincount(self.u, w * self.twice * Y[self.i, self.j], self.U)

    def add_schur(self, X, S, H):
        self.lib.schur(self.U, self.d, self.ptr, self.i, self.j, self.w, self.w2,
                       np.ascontiguousarray(S), np.ascontiguousarray(X), H, self.U + 1)
        G = symmetric(X @ S)
        H[:self.U, self.U] -= self.adjoint(G)
        H[self.U, self.U] += np.trace(G)

    def form(self, a, q: int):
        """The integer matrix Y of a cut: verify_upper.py, docstring, without its multiplier."""
        a, T = a.astype(float), self.T
        return 2 * T * T * np.outer(a, a) - (2 * q + 1) * T * np.add.outer(a, a) + 2 * q * (q + 1)

    def cut_row(self, a, q: int):
        return self.adjoint(self.form(a, q), self.raw) / (2 * self.T ** 2)


def symmetric(A):
    return (A + A.T) / 2


# ------------------------------------------------------------------ the interior point method

def solve(blocks, L, U: int, tol: float, limit: float):
    """max t with sum x = 1, block matrices >= t I, U x >= t, L x >= t (HKM direction, Mehrotra's
    corrector). Returns t, an upper bound for t from the dual, x, and the dual variables."""
    start, rows = time.time(), len(L)
    size = sum(b.d for b in blocks) + U + rows
    x = np.ones(U) / U
    t = min([np.linalg.eigvalsh(b.matrix(x))[0] for b in blocks]
            + [1.0, (L @ x).min() if rows else 0.0]) - 1
    X, px, pl = [np.eye(b.d) / size for b in blocks], np.ones(U) / size, np.ones(rows) / size

    def inner(A, B, a, b, c, d):
        return sum((p * q).sum() for p, q in zip(A, B)) + a @ b + c @ d

    def longest(A, dA, a, da, c, dc):
        """The largest step that keeps A + step dA >= 0, a + step da >= 0, c + step dc >= 0."""
        step = 1e9
        for p, d in zip(A, dA):
            inv = np.linalg.inv(np.linalg.cholesky(p))
            least = np.linalg.eigvalsh(inv @ d @ inv.T)[0]
            step = min(step, -1 / least if least < 0 else 1e9)
        for p, d in ((a, da), (c, dc)):
            if (d < 0).any():
                step = min(step, (-p[d < 0] / d[d < 0]).min())
        return step

    for _ in range(80):
        S = [b.matrix(x) - t * np.eye(b.d) for b in blocks]
        sx, sl = U * x - t, L @ x - t
        inv = [symmetric(np.linalg.inv(s)) for s in S]
        mu = inner(X, S, px, sx, pl, sl) / size
        value = sum(b.adjoint(a) for b, a in zip(blocks, X)) + U * px + L.T @ pl
        bound = value.max() / (sum(np.trace(a) for a in X) + px.sum() + pl.sum())
        if bound - t < tol or time.time() - start > limit:
            break
        H = np.zeros((U + 1, U + 1))
        for b, a, c in zip(blocks, X, inv):
            b.add_schur(a, c, H)
        H = np.triu(H)
        H = H + H.T - np.diag(np.diag(H))
        q = px / sx
        H[np.arange(U), np.arange(U)] += q * U * U
        H[:U, U] -= q * U
        H[U, :U] -= q * U
        H[U, U] += q.sum()
        q = pl / sl
        weighted = L * q[:, None]
        H[:U, :U] += L.T @ weighted
        H[:U, U] -= weighted.sum(0)
        H[U, :U] -= weighted.sum(0)
        H[U, U] += q.sum()
        unit = 1 / np.sqrt(np.diag(H))
        K = np.zeros((U + 2, U + 2))
        K[:U + 1, :U + 1] = H * unit[:, None] * unit + 1e-14 * np.eye(U + 1)
        K[:U, U + 1] = K[U + 1, :U] = unit[:U]
        solver = np.linalg.inv(K)

        def direction(goal, fix=None):
            Z = [goal * c for c in inv]
            zx, zl = goal / sx, goal / sl
            if fix:
                Z, zx, zl = [z - c for z, c in zip(Z, fix[0])], zx - fix[1], zl - fix[2]
            r = np.zeros(U + 2)
            r[:U] = sum(b.adjoint(z) for b, z in zip(blocks, Z)) + U * zx + L.T @ zl
            r[U] = 1 - sum(np.trace(z) for z in Z) - zx.sum() - zl.sum()
            r[:U + 1] *= unit
            r[U + 1] = 1 - x.sum()
            y = solver @ r
            y += solver @ (r - K @ y)
            dx, dt = y[:U] * unit[:U], y[U] * unit[U]
            dS = [b.matrix(dx) - dt * np.eye(b.d) for b in blocks]
            dsx, dsl = U * dx - dt, L @ dx - dt
            dX = [symmetric(z - a - a @ ds @ c) for z, a, ds, c in zip(Z, X, dS, inv)]
            return (dx, dt, dS, dsx, dsl, dX, zx - px - px * dsx / sx, zl - pl - pl * dsl / sl)

        def steps(d, share):
            return (min(1, share * longest(S, d[2], sx, d[3], sl, d[4])),
                    min(1, share * longest(X, d[5], px, d[6], pl, d[7])))

        d = direction(0.0)
        p, z = steps(d, .98)
        after = inner([a + z * da for a, da in zip(X, d[5])], [s + p * ds for s, ds in zip(S, d[2])],
                      px + z * d[6], sx + p * d[3], pl + z * d[7], sl + p * d[4]) / size
        sigma = min(1, max(1e-3, (after / mu) ** 2 if min(p, z) > .3 else .5))
        d = direction(sigma * mu, ([symmetric(da @ ds @ c) for da, ds, c in zip(d[5], d[2], inv)],
                                   d[6] * d[3] / sx, d[7] * d[4] / sl))
        p, z = steps(d, .93)
        x, t = x + p * d[0], t + p * d[1]
        X = [symmetric(a + z * da) for a, da in zip(X, d[5])]
        px, pl = px + z * d[6], pl + z * d[7]
    return t, bound, x, X, pl


# ------------------------------------------------------------------ cuts and rounding

def find_cuts(b: Block, x, seed: int, most: int = 30, limit: float = -2e-3) -> list:
    G = b.matrix(x, b.raw)
    mass = G.sum() / b.T ** 2  # the (weighted) number of theta that carry sigma
    if b.d < 3 or mass < 1e-9:
        return []
    out, vals = np.zeros((most, b.d), np.int8), np.zeros(most)
    mean = G.sum(1) / b.T / mass
    found = b.lib.cuts(b.d, np.ascontiguousarray(G / mass), np.ascontiguousarray(mean), 6000, seed,
                       most, out, vals, limit)
    return [(a.copy(), math.floor(a @ mean + 1e-12)) for a in out[:found]]


def rounded(n: int, blocks, cuts, X, weights, size: float):
    """The certificate with every dual variable multiplied by `size` and rounded, and the
    greatest value of F at it (floating point), over `size`."""
    total, out = 0, []
    for k, (b, dual) in enumerate(zip(blocks, X)):
        values, V = np.linalg.eigh(dual * np.outer(b.scale, b.scale) * size)
        R = np.rint(np.sqrt(np.maximum(values, 0))[:, None] * V.T)
        R = R[np.abs(R).max(1) > 0]
        Y, kept = R.T @ R, []
        for (where, a, q), weight in zip(cuts, weights):
            m = round(weight * size / (2 * b.T ** 2)) if where == k else 0
            if m > 0:
                kept.append([m, q, [int(v) for v in a]])
                Y = Y + m * b.form(a, q)
        total = total + b.adjoint(Y, b.raw)
        out.append({"s": b.s, "m": b.m, "sigma": b.sigma, "flags": b.flags,
                    "R": [[int(v) for v in row] for row in R], "cuts": kept})
    return {"n": n, "blocks": out}, total.max() / size


def search(n: int, sizes, rounds: int, tol: float, jobs: int = 4, verbose: bool = True):
    """A certificate (a dict), or None."""
    start, types, lib = time.time(), good_colourings(M), kernel()
    U, rows = len(types), {}
    with Pool(jobs) as pool:
        for u, found in enumerate(pool.imap(entries, [(r, n, sizes) for r in types], 50)):
            for (key, f, g), w in found:
                rows.setdefault(key, []).append((u, f, g, w))
    blocks = [Block(key, n, U, rows[key], lib) for key in sorted(rows)]

    def say(*words):
        if verbose:
            print(f"{time.time() - start:6.0f} s", *words, flush=True)
    say(U, "types, blocks of size", [b.d for b in blocks])
    cuts, raw = [], []
    for k in range(rounds):
        norms = [U / 50 / np.abs(r).max() for r in raw]
        L = np.array([r * c for r, c in zip(raw, norms)]).reshape(-1, U)
        t, bound, x, X, weights = solve(blocks, L, U, tol, 900)
        say(f"round {k}: {len(cuts)} cuts, t = {t:.5f}, upper bound {bound:.5f}")
        if bound < 0:
            weights = [w * c for w, c in zip(weights, norms)]
            size, (_, goal) = 1e8, rounded(n, blocks, cuts, X, weights, 1e15)
            while size < 1e15:
                certificate, top = rounded(n, blocks, cuts, X, weights, size)
                if top < goal / 2 < 0:
                    say(f"rounded with factor {size:.0e}: greatest value {top:.3g} of {goal:.3g}")
                    return certificate
                size *= 2
            say("the rounding failed")
            return None
        new = [(i, a, q) for i, b in enumerate(blocks) for a, q in find_cuts(b, x, 977 * k + 1)]
        if not new:
            break
        cuts += new
        raw += [blocks[i].cut_row(a, q) for i, a, q in new]
    say("no certificate found")
    return None


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("n", type=int)
    ap.add_argument("out")
    ap.add_argument("--blocks", default="5-6,3-5,1-4", help="s-m, ...: flags of m points on s")
    ap.add_argument("--rounds", type=int, default=12)
    ap.add_argument("--tol", type=float, default=4e-4)
    ap.add_argument("--jobs", type=int, default=4)
    a = ap.parse_args(argv)
    sizes = [tuple(map(int, p.split("-"))) for p in a.blocks.split(",")]
    certificate = search(a.n, sizes, a.rounds, a.tol, a.jobs)
    if certificate is None:
        return 1
    Path(a.out).write_text(json.dumps(certificate, separators=(",", ":")) + "\n")
    print("now check it: verify_upper.py", a.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
