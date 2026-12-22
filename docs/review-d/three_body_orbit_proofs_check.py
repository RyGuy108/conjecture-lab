"""Independent numerical cross-check of the three_body_orbit_proofs orbits (review D).

EVIDENCE ONLY, NOT A PROOF: a non-validated Taylor integration in fixed-point integers
(no error bounds). It shares no code with verify.py and works with all three bodies in the
original frame (body 1 at (x, y), bodies 2, 3 at (-1/2, 0), (1/2, 0), all at rest).

For each orbit it (1) integrates from the recorded (x0, y0) to T0/2 (brake) or T0/4
(reflection tests), (2) does one Newton step on three symmetry conditions (finite
differences in x, y, tau) and requires the correction to be below 2^-90 in each variable,
(3) from the corrected point integrates to the full period and requires return to the
initial state, at rest; it also prints the residual of the whole 12-component symmetry at
tau, the smallest squared pair distance seen at step ends, and at T/4 how far the nearest
body is from the midpoint of the other two (0 would mean a central-symmetry/Euler orbit).

Run: python3 docs/review-d/three_body_orbit_proofs_check.py [NAME ...] [--data PATH]
"""

import json
import sys
from fractions import Fraction
from math import isqrt
from pathlib import Path

P = 220  # fraction bits
ONE = 1 << P
ORDER = 30
TOL = 140  # local truncation target, bits
PAIRS = ((0, 1), (0, 2), (1, 2))


def fx(q):
    return (q.numerator << P) // q.denominator


def series(state, order):
    """state = [x1,y1,x2,y2,x3,y3,u1,v1,u2,v2,u3,v3]; returns Taylor coefficient lists."""
    pos = [[state[i]] for i in range(6)]
    vel = [[state[6 + i]] for i in range(6)]
    d = [([], []) for _ in PAIRS]
    s = [[] for _ in PAIRS]
    w = [[] for _ in PAIRS]  # w = s^(-3/2)
    for k in range(order):
        acc = [0] * 6
        for n, (i, j) in enumerate(PAIRS):
            dx, dy = d[n]
            dx.append(pos[2 * j][k] - pos[2 * i][k])
            dy.append(pos[2 * j + 1][k] - pos[2 * i + 1][k])
            s[n].append(sum(dx[a] * dx[k - a] + dy[a] * dy[k - a] for a in range(k + 1)) >> P)
            if k == 0:
                s0 = s[n][0]
                r = isqrt(s0 << P)
                w[n].append((ONE << P) // ((s0 * r) >> P))
            else:
                # s w' = -(3/2) s' w
                t = sum((2 * k + a) * s[n][a] * w[n][k - a] for a in range(1, k + 1)) >> P
                w[n].append(-((t << P) // (2 * k * s[n][0])))
            gx = sum(dx[a] * w[n][k - a] for a in range(k + 1)) >> P
            gy = sum(dy[a] * w[n][k - a] for a in range(k + 1)) >> P
            acc[2 * i] += gx
            acc[2 * i + 1] += gy
            acc[2 * j] -= gx
            acc[2 * j + 1] -= gy
        for c in range(6):
            pos[c].append(vel[c][k] // (k + 1))
            vel[c].append(acc[c] // (k + 1))
    return pos + vel


def min_sq(st):
    return min((st[2 * i] - st[2 * j]) ** 2 + (st[2 * i + 1] - st[2 * j + 1]) ** 2 for i, j in PAIRS) >> P


def advance(state, duration, track):
    """Integrate for `duration` (fixed point, >= 0)."""
    left = duration
    while left:
        c = series(state, ORDER)
        # largest h (in sixteenths of an octave) with |c_k| h^k <= 2^-TOL, k = N-1, N
        lg = 10**9
        for k in (ORDER - 1, ORDER):
            m = max(abs(row[k]) for row in c)
            if m:
                lg16 = (m**16).bit_length() - 16 * P
                lg = min(lg, (-16 * TOL - lg16) // k)
        e, frac = divmod(lg, 16)
        h = (16 + frac) << (P + e - 4) if P + e - 4 >= 0 else 0
        if h <= 0:
            raise ArithmeticError("step underflow")
        h = min(h, left)
        new = []
        for row in c:
            acc = row[-1]
            for a in reversed(row[:-1]):
                acc = ((acc * h) >> P) + a
            new.append(acc)
        state = new
        left -= h
        track[0] = min(track[0], min_sq(state))
        track[1] += 1
    return state


def start(x, y):
    return [x, y, -ONE // 2, 0, ONE // 2, 0, 0, 0, 0, 0, 0, 0]


def body(st, i):
    return (st[2 * i], st[2 * i + 1], st[6 + 2 * i], st[7 + 2 * i])


def centred(st):
    cx = sum(st[0:6:2]) // 3
    cy = sum(st[1:6:2]) // 3
    out = []
    for i in range(3):
        x, y, u, v = body(st, i)
        out.append((x - cx, y - cy, u, v))
    return out


def conditions(test, st):
    b = centred(st)
    if test == "brake":
        return [b[0][2], b[0][3], b[1][2]]
    if test == "syzygy":
        dx, dy = b[0][0] - b[1][0], b[0][1] - b[1][1]
        return [
            ((b[1][0] - b[0][0]) * (b[2][1] - b[0][1]) - (b[1][1] - b[0][1]) * (b[2][0] - b[0][0])) >> P,
            (b[0][2] * dx + b[0][3] * dy) >> P,
            (b[1][2] * dx + b[1][3] * dy) >> P,
        ]
    if test == "isosceles":  # body 1 on the axis, bodies 2 and 3 swapped
        q1, q2, q3 = b
        return [
            ((q2[0] - q1[0]) ** 2 + (q2[1] - q1[1]) ** 2 - (q3[0] - q1[0]) ** 2 - (q3[1] - q1[1]) ** 2) >> P,
            (q1[2] * q1[0] + q1[3] * q1[1]) >> P,
            (q1[0] * (q2[3] - q3[3]) - q1[1] * (q2[2] - q3[2])) >> P,
        ]
    raise ValueError(test)


def symmetry_residual(test, st):
    """max |component| of (state) - (claimed reversing symmetry applied to state)."""
    b = centred(st)
    if test == "brake":
        return max(abs(c) for q in b for c in q[2:])
    if test == "syzygy":
        ax, ay = max(
            ((b[j][0] - b[i][0], b[j][1] - b[i][1]) for i, j in PAIRS), key=lambda a: a[0] ** 2 + a[1] ** 2
        )
        perm = (0, 1, 2)
    else:
        ax, ay = b[0][0], b[0][1]
        perm = (0, 2, 1)
    n = ax * ax + ay * ay

    def refl(x, y):
        t = 2 * (x * ax + y * ay)
        return (t * ax) // n - x, (t * ay) // n - y

    worst = 0
    for i in range(3):
        x, y, u, v = b[perm[i]]
        rx, ry = refl(x, y)
        ru, rv = refl(u, v)
        worst = max(worst, abs(rx - b[i][0]), abs(ry - b[i][1]), abs(-ru - b[i][2]), abs(-rv - b[i][3]))
    return worst


def midpoint_gap_sq(st):
    best = None
    for k in range(3):
        i, j = [a for a in range(3) if a != k]
        g = (2 * st[2 * k] - st[2 * i] - st[2 * j]) ** 2 + (2 * st[2 * k + 1] - st[2 * i + 1] - st[2 * j + 1]) ** 2
        best = g if best is None else min(best, g)
    return best >> (P + 2)


def sci(n):
    """|n| * 2^-P as 'd.de-XX' using integers only."""
    n = abs(n)
    if not n:
        return "0"
    q = Fraction(n, ONE)
    e = len(str(q.numerator)) - len(str(q.denominator))
    if q < Fraction(10) ** e:
        e -= 1
    m = int(q / Fraction(10) ** e * 10)
    return f"{m // 10}.{m % 10}e{e}"


def solve3(m, v):
    def det(a):
        return (
            a[0][0] * (a[1][1] * a[2][2] - a[1][2] * a[2][1])
            - a[0][1] * (a[1][0] * a[2][2] - a[1][2] * a[2][0])
            + a[0][2] * (a[1][0] * a[2][1] - a[1][1] * a[2][0])
        )

    d = det(m)
    return [Fraction(det([[v[r] if c == i else m[r][c] for c in range(3)] for r in range(3)]), 1) / d for i in range(3)]


def check(orb):
    test = orb.get("test", "brake")
    div = 2 if test == "brake" else 4
    x = fx(Fraction(orb["x"]))
    y = fx(Fraction(orb["y"]))
    T = Fraction(orb["T"])
    tau = fx(T / div)
    track = [min_sq(start(x, y)), 0]
    delta = 1 << (P - 80)
    base = advance(start(x, y), tau, track)
    F = conditions(test, base)
    cols = []
    for dx, dy, dt in ((delta, 0, 0), (0, delta, 0), (0, 0, delta)):
        if dt:
            st = advance(base, delta, track)
        else:
            st = advance(start(x + dx, y + dy), tau, track)
        cols.append([a - b for a, b in zip(conditions(test, st), F)])
    J = [[Fraction(cols[c][r], delta) for c in range(3)] for r in range(3)]
    step = solve3(J, [Fraction(-f) for f in F])  # in fixed-point units
    corr = max(abs(s) for s in step)
    x1, y1, tau1 = x + round(step[0]), y + round(step[1]), tau + round(step[2])

    mid = advance(start(x1, y1), tau1, track)
    sym = symmetry_residual(test, mid)
    quarter = mid if div == 4 else advance(start(x1, y1), tau1 // 2, track)
    gap = isqrt(midpoint_gap_sq(quarter) << P)
    end = advance(mid, (div - 1) * tau1, track)
    ret = max(abs(a - b) for a, b in zip(end, start(x1, y1)))

    ok = corr < (1 << (P - 90)) and ret < (1 << (P - 60)) and sym < (1 << (P - 70))
    print(
        f"{orb['name']:12s} {test:9s} |F(w0)|={sci(max(abs(f) for f in F))} newton_corr={sci(round(corr))}"
        f" sym_resid={sci(sym)} return_err={sci(ret)} min_sq_dist~{sci(track[0])}"
        f" midpoint_gap(T/4)={sci(gap)} steps={track[1]} {'OK' if ok else 'FAIL'}",
        flush=True,
    )
    claimed = orb.get("min_sq_dist_at_least")
    if claimed and fx(Fraction(claimed)) > track[0]:
        print(f"  claimed min squared distance {claimed} exceeds observed value")
        ok = False
    return ok


def main(argv):
    path = Path(__file__).resolve().parents[2] / "problems/three_body_orbit_proofs/result.json"
    if "--data" in argv:
        i = argv.index("--data")
        path = Path(argv[i + 1])
        argv = argv[:i] + argv[i + 2 :]
    orbits = json.loads(path.read_text())["orbits"]
    todo = [o for o in orbits if not argv or o["name"] in argv]
    good = [check(o) for o in todo]
    print(f"{sum(good)}/{len(good)} OK")
    return 0 if good and all(good) else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
