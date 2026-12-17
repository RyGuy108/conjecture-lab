"""Burnside check (literature recheck, 2026-12-17): convert the fixed-animal counts (up to translation) of A378416 / A379178
into free counts (up to all isometries) and compare with A343398 / A344213.

free(n) = (1/12) * sum over the 12 linear parts g of the point group D6 of T_g(n), where
T_g(n) = number of translation classes of n-node animals A with g(A) = A + t for some
lattice translation t. T_identity = the fixed count. For g != identity every such class
contains animals fixed by an isometry h(x) = g x + tau (tau in the lattice L, the tilings
being symmorphic p6m with a 6-fold centre at a lattice vertex), h unique per animal; so
T_g(n) = sum over tau in L/(I-g)L (rotations), or over tau with g tau = -tau modulo
(I-g)L (reflections; other tau give glides, which fix no finite set), of the number of
animals fixed by h, counted up to the translations that commute with h (none for
rotations, the translations along the mirror for reflections). Those are counted by
symmetric_animals.c on the orbit graph of h, checking connectivity of each preimage.

A343398 (generalized polyforms on the trihexagonal tiling, the dual of the rhombille) and
A344213 (generalized polyforms on the truncated trihexagonal tiling, the dual of the
kisrhombille) count the same node sets up to all isometries (free), holes allowed. So the
fixed counts recorded here, and in particular the new terms, follow from those published
free counts plus the (much smaller) symmetric counts T_g. This script checks the identity
for every recorded n. A symmetric animal may be a ring around the rotation centre whose
orbit set is connected only through the ring; connectivity is tested on the full preimage,
so such animals are counted.

Run from the repo root:
    uv run python problems/tiling_site_animals/burnside.py              # all recorded n
    uv run python problems/tiling_site_animals/burnside.py --nmax 12    # quick
"""

import json
import math
import subprocess
import sys
import tempfile
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).parent

# Published free counts a(1..), read from the OEIS pages on 2026-12-17 (a(0) = 1 omitted).
FREE = {
    # A343398, P. Kagey; a(12)-a(15) John Mason (Mar 2022), a(16)-a(20) Bert Dobbelaere (Jun 2025).
    "A343398": [2, 1, 4, 9, 30, 97, 373, 1405, 5630, 22672, 93045, 384403, 1602156, 6712128,
                28268504, 119537113, 507375130, 2160476897, 9226446455, 39504435891],
    # A344213, P. Kagey; a(10)-a(16) Bert Dobbelaere (Jun 2025).
    "A344213": [3, 3, 14, 50, 261, 1397, 8364, 50643, 315512, 1984853, 12619579, 80802300,
                520724842, 3373646060, 21959949924, 143527242317],
}

CELL = {
    "dice": [((0, 0), 0), ((6, 2), 2), ((12, 4), 2)],
    "kisrhombille": [((0, 0), 0), ((6, 2), 2), ((12, 4), 2), ((6, 0), 1), ((3, 3), 1), ((9, 3), 1)],
}
ADJ = {"dice": {(0, 2, 48)}, "kisrhombille": {(0, 1, 36), (0, 2, 48), (1, 2, 12)}}
MAXD2 = 48  # largest squared edge length, in the metric a^2 + 3 b^2


def rot(p):  # rotation by 60 degrees about the origin, (a, b) -> (a/12, b sqrt3/12) coordinates
    a, b = p
    return ((a - 3 * b) // 2, (a + b) // 2)


def refl(p):
    return (p[0], -p[1])


def linear_parts():
    gs = []
    for k in range(6):
        def g(p, k=k):
            for _ in range(k):
                p = rot(p)
            return p
        gs.append((f"R{60 * k}", k, g))
        def gf(p, k=k):
            p = refl(p)
            for _ in range(k):
                p = rot(p)
            return p
        gs.append((f"F{k}", None, gf))
    return gs


def lat(i, j):
    return (12 * i + 6 * j, 6 * j)


def dot(p, q):
    return p[0] * q[0] + 3 * p[1] * q[1]


def add(p, q):
    return (p[0] + q[0], p[1] + q[1])


def sub(p, q):
    return (p[0] - q[0], p[1] - q[1])


def kind_of(L, p):
    for off, kd in CELL[L]:
        a, b = sub(p, off)
        if b % 6 == 0 and (a - b) % 12 == 0:
            return kd
    return None


def to_ij(p):
    j = Fraction(p[1], 6)
    return (Fraction(p[0]) - 6 * j) / 12, j


def in_image(g, d, refl_case):
    """Is d in (I - g) L ?  (I - g) in lattice coordinates is an integer matrix M."""
    c1, c2 = to_ij(sub(lat(1, 0), g(lat(1, 0)))), to_ij(sub(lat(0, 1), g(lat(0, 1))))
    di = to_ij(d)
    det = c1[0] * c2[1] - c2[0] * c1[1]
    if det != 0:  # rotation: unique rational solution, check integrality
        x = (di[0] * c2[1] - c2[0] * di[1]) / det
        y = (c1[0] * di[1] - di[0] * c1[1]) / det
        return x.denominator == 1 and y.denominator == 1
    for i in range(-40, 41):  # reflection: rank 1, search
        for j in range(-40, 41):
            if (i * c1[0] + j * c2[0], i * c1[1] + j * c2[1]) == di:
                return True
    return False


def tau_classes(g, is_rot):
    reps = []
    for i in range(-4, 5):
        for j in range(-4, 5):
            t = lat(i, j)
            if not is_rot and g(t) != (-t[0], -t[1]):
                continue
            if any(in_image(g, sub(t, r), not is_rot) for r in reps):
                continue
            reps.append(t)
    return reps


def build(L, g, tau, is_rot, theta_k, nmax):
    h = lambda p: add(g(p), tau)
    diam = (nmax - 1) * math.sqrt(MAXD2) + 1
    R = 30
    cand = [add(lat(i, j), off) for i in range(-R, R + 1) for j in range(-R, R + 1) for off, _ in CELL[L]]
    if is_rot:
        # centre c = fixed point of h, from c = g c + tau
        th = math.pi / 3 * theta_k
        ca, cb = math.cos(th), math.sin(th)
        # work in Euclidean (x, y) = (a, b*sqrt3)
        tx, ty = tau[0], tau[1] * math.sqrt(3)
        det = (1 - ca) ** 2 + cb ** 2
        cx = ((1 - ca) * tx - cb * ty) / det
        cy = (cb * tx + (1 - ca) * ty) / det
        rad = diam / (2 * math.sin(th / 2)) + 1
        nodes = [p for p in cand if (p[0] - cx) ** 2 + (3 ** .5 * p[1] - cy) ** 2 <= rad * rad]
        key = lambda orb: (min((p[0] - cx) ** 2 + (3 ** .5 * p[1] - cy) ** 2 for p in orb), min(orb))
        sigma = None
    else:
        sigma = None
        for i in range(-6, 7):
            for j in range(-6, 7):
                s = lat(i, j)
                if s != (0, 0) and g(s) == s and (sigma is None or dot(s, s) < dot(sigma, sigma)):
                    sigma = s
        P = lambda p: dot(add(p, h(p)), sigma)
        per = 2 * dot(sigma, sigma)
        span = 2 * diam * math.sqrt(dot(sigma, sigma)) + per
        nodes = [p for p in cand if 0 <= P(p) <= span and dot(sub(p, h(p)), sub(p, h(p))) <= diam * diam]
        key = lambda orb: (P(orb[0]), dot(sub(orb[0], h(orb[0])), sub(orb[0], h(orb[0]))))
    nodeset = set(nodes)
    orbits, seen = [], set()
    for p in nodes:
        if p in seen:
            continue
        orb, q = [p], h(p)
        assert kind_of(L, q) == kind_of(L, p)
        while q != p:
            orb.append(q)
            q = h(q)
        seen.update(orb)
        if all(q in nodeset for q in orb):
            orbits.append(orb)
    orbits.sort(key=key)
    if not is_rot:  # orbits are totally ordered by the key, translation-invariantly
        ks = [key(o) for o in orbits]
        assert len(set(ks)) == len(ks)
    idx = {}
    for oi, orb in enumerate(orbits):
        for p in orb:
            idx[p] = oi
    plist = [p for orb in orbits for p in orb]
    pid = {p: n for n, p in enumerate(plist)}
    def nbrs(p):
        kp = kind_of(L, p)
        out = []
        for db in range(-6, 7):
            for da in range(-12, 13):
                q = (p[0] + da, p[1] + db)
                if q in pid and q != p:
                    kq = kind_of(L, q)
                    lo, hi = min(kp, kq), max(kp, kq)
                    if (lo, hi, da * da + 3 * db * db) in ADJ[L]:
                        out.append(q)
        return out
    lines = [f"{len(plist)} {len(orbits)}"]
    oad = [set() for _ in orbits]
    for p in plist:
        ns = nbrs(p)
        lines.append(f"{idx[p]} {len(ns)} " + " ".join(str(pid[q]) for q in ns))
        for q in ns:
            if idx[q] != idx[p]:
                oad[idx[p]].add(idx[q])
    for oi, orb in enumerate(orbits):
        lines.append(f"{len(orb)} {len(oad[oi])} " + " ".join(map(str, sorted(oad[oi]))))
    if is_rot:
        roots = list(range(len(orbits)))
    else:
        per = 2 * dot(sigma, sigma)
        roots = [oi for oi, orb in enumerate(orbits) if 0 <= P(orb[0]) < per]
    lines.append(f"{len(roots)} " + " ".join(map(str, roots)))
    return "\n".join(lines) + "\n"


def free_counts(L, nmax, fixed, exe, log=None):
    total = [0] * (nmax + 1)
    for n in range(1, nmax + 1):
        total[n] = fixed[n - 1]
    for name, k, g in linear_parts():
        if name == "R0":
            continue
        is_rot = k is not None
        for tau in tau_classes(g, is_rot):
            spec = build(L, g, tau, is_rot, k if is_rot else 0, nmax)
            out = subprocess.run([str(exe), str(nmax)], input=spec,
                                 capture_output=True, text=True, check=True).stdout.split()
            c = [int(x) for x in out]
            if log is not None:
                log.append(f"{L} {name} tau={tau} {c}")
            for n in range(1, nmax + 1):
                total[n] += c[n - 1]
    free = []
    for n in range(1, nmax + 1):
        assert total[n] % 12 == 0, (n, total[n])
        free.append(total[n] // 12)
    return free


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    nmax_cap = int(argv[argv.index("--nmax") + 1]) if "--nmax" in argv else None
    seqs = json.loads((HERE / "result.json").read_text())["sequences"]
    ok = True
    with tempfile.TemporaryDirectory() as tmp:
        exe = Path(tmp) / "symmetric_animals"
        subprocess.run(["gcc", "-O2", "-w", "-o", str(exe), str(HERE / "symmetric_animals.c")], check=True)
        for anum, L, free_anum in (("A378416", "dice", "A343398"), ("A379178", "kisrhombille", "A344213")):
            terms = sorted(seqs[anum]["terms"], key=lambda t: t["n"])
            assert [t["n"] for t in terms] == list(range(1, len(terms) + 1))
            assert all(len(set(t["values"])) == 1 for t in terms)
            fixed = [t["values"][0] for t in terms]
            nmax = len(fixed) if nmax_cap is None else min(nmax_cap, len(fixed))
            log = []
            free = free_counts(L, nmax, fixed, exe, log)
            want = FREE[free_anum][:nmax]
            good = free == want
            ok &= good
            print(f"{anum} -> {free_anum}, n = 1..{nmax}: {'match' if good else 'MISMATCH'}")
            if not good:
                print("  got ", free)
                print("  want", want)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
