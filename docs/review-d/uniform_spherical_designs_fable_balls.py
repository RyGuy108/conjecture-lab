"""The ball routines of the spherical design checker against exact rational arithmetic (account D, claude-fable-5-2, 2026-12-25).

    uv run python docs/review-d/uniform_spherical_designs_fable_balls.py PATH_TO_verify.py SEED RUNS [mutant]

Unlike the other review programs this one loads the authors' verify.py, because its subject is their code: bmul, ball,
binvsqrt and cheb_balls (the Chebyshev values and derivatives on a ball, by the mean value theorem). For random balls
it picks rational points inside (the two ends, the centre, a random point) and tests that the exact value lies in the
ball returned. The three mutants replace one routine by a plausible wrong one (the value without the mean value
term; the derivative at the centre only; a product without its rounding allowance) and must be caught.
"""
import importlib.util, random, sys
from fractions import Fraction as Fr
from math import isqrt

spec = importlib.util.spec_from_file_location("v", sys.argv[1]); v = importlib.util.module_from_spec(spec); sys.modules["v"] = v; spec.loader.exec_module(v)
rng = random.Random(int(sys.argv[2])); RUNS = int(sys.argv[3]); mutant = sys.argv[4] if len(sys.argv) > 4 else ""
P, ONE = v.P, v.ONE

if mutant == "nodelta":      # value without the mean value term: must be caught
    def cb(x, n):
        val, der, _ = v._cheb((x[0], 0), n, False); return val, der
    v.cheb_balls = cb
if mutant == "plainder":     # derivative taken at the centre only: must be caught
    orig = v.cheb_balls
    def cb(x, n):
        val, _ = orig(x, n); _, der, _ = v._cheb((x[0], 0), n, False); return val, der
    v.cheb_balls = cb
if mutant == "mul1":         # product with too small a rounding allowance
    def bm(a, b):
        return ((a[0] * b[0]) >> P, ((abs(a[0]) * b[1] + abs(b[0]) * a[1] + a[1] * b[1]) >> P))
    v.bmul = bm

def inside(ball, val):       # val a Fraction, ball in units of 2^-P
    return abs(val * ONE - ball[0]) <= ball[1]

def cheb_exact(y, n):
    T, D = [Fr(1), y], [Fr(0), Fr(1)]
    for _ in range(1, n):
        D.append(2 * T[-1] + 2 * y * D[-1] - D[-2]); T.append(2 * y * T[-1] - T[-2])
    return T[: n + 1], D[: n + 1]

def rnd_ball(scale_bits, rad_bits):
    m = rng.randint(-(1 << scale_bits), 1 << scale_bits); r = rng.randint(0, 1 << rad_bits) if rad_bits >= 0 else 0
    return (m, r)

def point_in(b):
    k = rng.choice([-1, 1, 0, 2])
    if k == -1: num = b[0] - b[1]
    elif k == 1: num = b[0] + b[1]
    elif k == 0: num = b[0]
    else: num = Fr(b[0]) + Fr(rng.randint(-10**6, 10**6), 10**6) * b[1]
    return Fr(num) / ONE

fails = {"bmul": 0, "cheb value": 0, "cheb derivative": 0, "binvsqrt": 0, "ball": 0}
count = dict.fromkeys(fails, 0)
widest = 0
for _ in range(RUNS):
    a, b = rnd_ball(rng.choice([200, 256, 262]), rng.choice([-1, 0, 5, 100, 160, 200])), rnd_ball(rng.choice([200, 256, 262]), rng.choice([-1, 0, 5, 100, 160, 200]))
    c = v.bmul(a, b)
    for _ in range(4):
        count["bmul"] += 1; fails["bmul"] += not inside(c, point_in(a) * point_in(b))
    # Chebyshev: |x| up to a little above 1 (invariants on the sphere lie in a bounded range), radii as in step 4 and tiny
    x = rnd_ball(rng.choice([250, 256, 257]), rng.choice([-1, 0, 3, 150, 158, 165, 200]))
    n = rng.choice([0, 1, 2, 3, 7, 20, 55, 110])
    val, der = v.cheb_balls(x, n)
    assert len(val) == len(der) == n + 1
    for _ in range(3):
        y = point_in(x); T, D = cheb_exact(y, n)
        for i in range(n + 1):
            count["cheb value"] += 1; fails["cheb value"] += not inside(val[i], T[i])
            count["cheb derivative"] += 1; fails["cheb derivative"] += not inside(der[i], D[i])
    widest = max(widest, max(r for _, r in val))
    q = Fr(rng.randint(1, 10**9), rng.randint(1, 10**9)); bq = v.ball(q)
    count["ball"] += 1; fails["ball"] += not inside(bq, q)
    nn = v.r5(Fr(rng.randint(1, 50), rng.randint(1, 7)))
    s = v.binvsqrt(nn); lo, hi = s[0] - s[1], s[0] + s[1]          # need lo^2 n <= 2^(2P) <= hi^2 n
    count["binvsqrt"] += 1; fails["binvsqrt"] += not (Fr(lo * lo) * nn.p <= ONE * ONE <= Fr(hi * hi) * nn.p) if lo > 0 else True
for k in fails:
    print(f"{k}: {count[k]} cases, {fails[k]} outside")
print("OK" if not any(fails.values()) else "FAIL")
