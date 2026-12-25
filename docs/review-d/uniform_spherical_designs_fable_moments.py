"""Floating-point cross-check of the spherical design certificates (account D, claude-fable-5-2, 2026-12-25).

EVIDENCE ONLY, NOT A PROOF. It says that the recorded centre points are t-designs to double precision and that the
records name what the claim says; the existence proof is the Krawczyk test of verify.py, which this does not repeat.

    uv run python docs/review-d/uniform_spherical_designs_fable_moments.py FOLDER [RECORD.json]

FOLDER is problems/uniform_spherical_designs or problems/uniform_spherical_designs_high. Written from the certificate
format in the docstring of verify.py (group, stereographic coordinates, special orbits on the rotation axes). It
loads no code from problems/. The groups are built here: T and O as signed permutation matrices, I from the turn by
one fifth about (0, phi, 1) and the cyclic change of coordinates.

For each certificate: the N points are built (generic orbits and the named special orbits), their number and their
least distance are computed, and sum_x P_l(<x, y>) is evaluated for 16 random directions y and every l from 1 to
t + 1 (P_l the Legendre polynomial). X is a t-design exactly when these sums vanish for all y and all l <= t. Two
controls show that the test can fail: one orbit moved by 1e-6, and one orbit left out.
"""

import json
import sys
from pathlib import Path

import numpy as np

PHI = (1 + 5**0.5) / 2
ORDER = {"T": 12, "O": 24, "I": 60}
AXES = {
    "T": (((1, 1, 1), 4), ((-1, -1, -1), 4), ((1, 0, 0), 6)),
    "O": (((1, 0, 0), 6), ((1, 1, 1), 8), ((1, 1, 0), 12)),
    "I": (((0, PHI, 1), 12), ((1, 1, 1), 20), ((1, 0, 0), 30)),
}


def turn(axis, angle):
    a = np.array(axis, dtype=float)
    a /= np.linalg.norm(a)
    k = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + np.sin(angle) * k + (1 - np.cos(angle)) * (k @ k)


def group(name):
    cyc = np.array([[0, 0, 1], [1, 0, 0], [0, 1, 0]], dtype=float)
    second = {"T": np.diag([-1.0, -1.0, 1.0]), "O": turn((0, 0, 1), np.pi / 2), "I": turn((0, PHI, 1), 2 * np.pi / 5)}[name]
    found = {tuple(np.round(np.eye(3), 9).ravel() + 0.0): np.eye(3)}
    todo = [np.eye(3)]
    while todo:
        g = todo.pop()
        for h in (cyc, second):
            new = g @ h
            key = tuple(np.round(new, 9).ravel() + 0.0)
            if key not in found:
                found[key] = new
                todo.append(new)
    elems = np.array(list(found.values()))
    assert len(elems) == ORDER[name], (name, len(elems))
    assert all(abs(np.linalg.det(g) - 1) < 1e-12 and np.allclose(g @ g.T, np.eye(3)) for g in elems)
    return elems


def distinct(points):
    keep = {}
    for p in points:
        keep.setdefault(tuple(np.round(p, 9) + 0.0), p)
    return np.array(list(keep.values()))


def centres(cert):
    den = 2 ** cert["den_log2"]
    uv = [n / den if abs(n) < 2**1000 else float(n // (den >> 60)) / 2**60 for n in cert["uv_num"]]
    out = []
    for u, v in zip(uv[0::2], uv[1::2]):
        d = 1 + u * u + v * v
        out.append((2 * u / d, 2 * v / d, (1 - u * u - v * v) / d))
    return np.array(out)


def design(cert, elems, moved=None, dropped=None):
    p = centres(cert)
    assert len(p) == cert["k"]
    if moved is not None:
        p[moved] += (1e-6, -2e-6, 1.5e-6)
        p[moved] /= np.linalg.norm(p[moved])
    if dropped is not None:
        p = np.delete(p, dropped, axis=0)
    parts = [np.einsum("gij,kj->gki", elems, p).reshape(-1, 3)]
    for (axis, size), on in zip(AXES[cert["group"]], cert["special"]):
        if on:
            a = np.array(axis, dtype=float) / np.linalg.norm(axis)
            orbit = distinct(elems @ a)
            assert len(orbit) == size
            parts.append(orbit)
    return np.concatenate(parts)


def moments(points, degree, rng):
    """max over 16 directions of |sum_x P_l(<x, y>)| / N, for l = 1 .. degree."""
    y = rng.normal(size=(16, 3))
    y /= np.linalg.norm(y, axis=1)[:, None]
    z = points @ y.T
    before, now = np.ones_like(z), z.copy()
    out = [np.abs(now.sum(axis=0)).max() / len(points)]
    for l in range(1, degree):
        before, now = now, ((2 * l + 1) * z * now - l * before) / (l + 1)
        out.append(np.abs(now.sum(axis=0)).max() / len(points))
    return out


def least_distance(points):
    best = 4.0
    for start in range(0, len(points), 500):
        d = np.linalg.norm(points[start : start + 500, None, :] - points[None, :, :], axis=2)
        d[np.arange(len(d)), np.arange(start, start + len(d))] = 4.0
        best = min(best, d.min())
    return best


def main():
    folder = Path(sys.argv[1])
    record = json.loads((Path(sys.argv[2]) if len(sys.argv) > 2 else folder / "result.json").read_text())
    rng = np.random.default_rng(20261225)
    groups = {name: group(name) for name in ORDER}
    worst, next_least, closest, bad, seen = 0.0, 1.0, 4.0, 0, {}
    caught = [0, 0, 0]
    for row in record["designs"]:
        t, name, n = row["t"], row["design"], row["N"]
        path = folder / "certificates" / name
        if not name.endswith(".json") or not path.is_file():
            print(f"t = {t}: {name}, N = {n}: a named small design, not tested here")
            continue
        cert = json.loads(path.read_text())
        ok = cert["N"] == n and cert["t"] >= t and 2 * n <= (t + 1) ** 2 + (72 if "high" in folder.name and "half" not in str(sys.argv[2:]) else 0)
        if name not in seen:
            points = design(cert, groups[cert["group"]])
            m = moments(points, cert["t"] + 1, rng)
            seen[name] = (len(points), max(m[: cert["t"]]), m[cert["t"]], least_distance(points))
            caught[0] += 1
            caught[1] += max(moments(design(cert, groups[cert["group"]], moved=0), cert["t"], rng)) > 1e-9
            if cert["k"] > 1:
                caught[2] += max(moments(design(cert, groups[cert["group"]], dropped=0), cert["t"], rng)) > 1e-9
            else:
                caught[2] += 1
        count, low, after, apart = seen[name]
        ok = ok and count == n and low < 1e-12 and apart > 1e-6
        worst, next_least, closest, bad = max(worst, low), min(next_least, after), min(closest, apart), bad + (not ok)
        if not ok:
            print(f"FAIL t = {t}: {name}: points {count} (record {n}), largest moment {low:.2e}, least distance {apart:.2e}")
    print(f"{len(record['designs'])} rows, {len(seen)} certificates, {bad} failures")
    print(f"largest |sum P_l| / N over l <= t, all certificates: {worst:.2e}")
    print(f"least value at l = t + 1 (not asked to vanish): {next_least:.2e}")
    print(f"least distance between two points of one design: {closest:.3e}")
    print(f"controls: one orbit moved by 1e-6 caught in {caught[1]} of {caught[0]}, one orbit left out caught in {caught[2]} of {caught[0]}")
    return 1 if bad or caught[1] != caught[0] or caught[2] != caught[0] else 0


if __name__ == "__main__":
    sys.exit(main())
