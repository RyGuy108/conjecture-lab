"""Re-check existence proofs for equal-mass planar three-body free-fall periodic orbits.

Run from the repo root:
    uv run python problems/three_body_orbit_proofs/verify.py            # part of the recorded result
    uv run python problems/three_body_orbit_proofs/verify.py PATH       # every orbit of PATH, e.g. a control;
                                              # its part only if PATH holds all the recorded orbits' names
    uv run python problems/three_body_orbit_proofs/verify.py PATH all   # every orbit of PATH, always
    uv run python problems/three_body_orbit_proofs/verify.py PATH NAME  # one orbit of PATH only

Exit 0 only if every orbit it was asked to check is certified; the output names each one.

Input rules: every orbit needs a name of a-z, 0-9 and _, and no name may occur twice. An orbit that has the
name of a recorded orbit must have the catalogue's seed for it (SEEDS below), so a record cannot pass one
orbit off as another. A distance bound, if given, must be positive. The full record must have radii 2^-90 and
a distance bound for every orbit.

The recorded result (result.json) is checked in parts so that each run stays well inside the per-run time limit
of `conjecture-lab check`. The seven other part scripts named in PARTS below are symbolic links to this file. A
run with no arguments, or with the path of a file that holds all the recorded orbits' names, checks in one
process (with a path: one process per orbit) the orbits that PARTS assigns to the name it was run under. Each
such run first checks that PARTS splits the recorded orbits exactly (every orbit in one part, every part script
present), so together the eight runs re-check every orbit. `verify.py result.json all` re-checks all of them in
one run. A part script other than verify.py refuses any other file that has an orbit outside its part, except the
control orbit selfdual_1 alone, for which it prints no CLAIM line.

What is proved for each orbit (Agekyan-Anosova coordinates, G = 1, unit masses, bodies 2 and
3 at rest at (-1/2, 0) and (1/2, 0), body 1 at rest at (x, y)): there are (x*, y*, T*) with
|x* - x0| <= rho, |y* - y0| <= rho and |T*/2 - T0/2| <= rho_T (test "brake", the default)
or |T*/4 - T0/4| <= rho_T (tests "syzygy", "isosceles", and "isosceles_12") such that the motion starting at
rest from (x*, y*) is collision-free for all time, is not constant, and is periodic with
period T* (not necessarily the least period). (x0, y0, T0) are the decimal strings in the
input, read as exact rationals; rho = 2^-radius_exp and rho_T = 2^-radius_T_exp.

The argument (RESULT.md has the full write-up):
  1. Brake lemma. Linear and angular momentum vanish for all time. If the motion is
     collision-free on [0, tau], three of the four velocity components (v1x, v1y, v2x, v2y)
     vanish at tau, and the coefficient of the fourth in the angular momentum is nonzero
     there, then all velocities vanish at tau. By time reversal q(tau + s) = q(tau - s), so
     the state at 2 tau equals the state at 0, and the motion is periodic with period 2 tau.
  1'. Reflection lemma (tests "syzygy", "isosceles", and "isosceles_12", tau near T0/4).
     Let S be the reflection in a line through the centre of mass, and let P be the identity
     (syzygy), the swap of bodies 2 and 3 (isosceles), or the swap of bodies 1 and 2
     (isosceles_12; the masses are equal). If the motion is collision-free on [0, tau] and
     its state at tau is fixed by the reversing symmetry (q, v) -> (P S q, -P S v), then by
     uniqueness q(t) = P S q(2 tau - t), so the motion extends collision-free to [0, 2 tau]
     and v(2 tau) = -P S v(0) = 0; by step 1's time reversal at 2 tau it is periodic with
     period 4 tau. The fixed-state conditions are three equations (see _sym_values):
     syzygy, q1 x q2 = 0, v1 . (q1 - q2) = 0, v2 . (q1 - q2) = 0 (bodies on a line through
     the origin, velocities perpendicular to it; q1 != q2 since collisions are excluded);
     isosceles, q1 . (q1 + 2 q2) = 0, v1 . q1 = 0, q1 x (v1 + 2 v2) = 0 with q1 != 0 checked
     (body 1 on the line, bodies 2 and 3 mirror images in it, v1 perpendicular to it,
     v3 = -S v2); isosceles_12, (q1 + q2) . (q1 - q2) = 0, (v1 + v2) . (q1 + q2) = 0,
     (q1 + q2) x (v1 - v2) = 0 with q3 = -(q1 + q2) != 0 checked (body 3 on the line,
     bodies 1 and 2 mirror images in it, v3 perpendicular to it, v2 = -S v1).
  2. Validated flow. A Taylor method in fixed-point interval arithmetic on Python integers
     (every rounding directed outward). Each step finds an a priori box W with
     X + [0, h] f(W) inside int(W), which proves the flow exists on [0, h] and stays in W;
     Lagrange remainders are evaluated on W. The states reached from all initial parameters
     u = (x, y) are kept as x(u) = c + C (u - u0) + B r(u) with r(u) in a box R (Lohner's
     QR method). The derivative of the step map over the hull is enclosed by a low-order
     Taylor expansion of the variational equation, with its remainder bounded through a
     Gronwall bound; by the mean value theorem each step holds pointwise in u.
  3. Brouwer test. With w = (x, y, tau), the three chosen velocity components (or the three
     reflection conditions, bounded by the mean value theorem on the box hull) satisfy
     F(w) = F0 + Cf (w - w0) + e(w), e(w) in a box E. For a rational matrix Q with
     det Q != 0, if -Q (F0 + E) + (I - Q Cf) [-rho_w, rho_w] lies in the open box
     (-rho_w, rho_w), then G(w) = w - Q F(w) maps the closed parameter box into itself, so
     it has a fixed point (Brouwer), which is a zero of F.
Only int and fractions.Fraction are used.
"""

from __future__ import annotations

import json
import os
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from math import isqrt
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
# Which recorded orbits a run with no arguments checks, by the script name it runs under.
PARTS = {
    "verify.py": ("selfdual_1", "table1_ic2", "table1_ic4"),
    "verify_selfdual_4.py": ("selfdual_4",),
    "verify_selfdual_5.py": ("selfdual_5",),
    "verify_selfdual_6.py": ("selfdual_6",),
    "verify_selfdual_7.py": ("selfdual_7",),
    "verify_sol_15_19.py": ("sol_15", "sol_17", "sol_19"),
    "verify_selfdual_15_29.py": ("selfdual_15", "selfdual_23", "selfdual_24", "selfdual_29"),
    "verify_selfdual_33_47.py": ("selfdual_33", "selfdual_43", "selfdual_47"),
}
# The catalogue seeds (x0, y0, T0) of the recorded orbits: arXiv:2308.16159, Tables 1 and 2 (35 digits), and its
# files sol_80.txt and sd_80.txt (80 digits). An input orbit that uses one of these names must have these seeds.
SEEDS = {
    "selfdual_1": (
        "0.26853656879186094505164950733431843e-2",
        "0.42051392341346323788698432377477461e0",
        "0.17803915330283836111234811629291376e1",
    ),
    "table1_ic2": (
        "0.20815094099721241496659892075009882e-4",
        "0.18872009777437048186293267026882646e0",
        "0.13906231911063024951694149536454744e1",
    ),
    "table1_ic4": (
        "0.61578935253763924971145321654327012e-3",
        "0.64969497713782767052402395395661754e-1",
        "0.14078864983457596220282927174180473e1",
    ),
    "selfdual_5": (
        "0.21274288450316301296609635701735616e0",
        "0.17736655380296837596730716436202892e0",
        "0.19915034464414970230624542166422446e1",
    ),
    "selfdual_4": (
        "0.19608584373815407759186511872283212e0",
        "0.12660087703751815111408497535170496e0",
        "0.19217736055334080320628254532331719e1",
    ),
    "selfdual_6": (
        "0.18896979078998075365597202763735798e0",
        "0.10009595939299847925976966044966423e0",
        "0.18986434607202684769707963605898842e1",
    ),
    "selfdual_7": (
        "0.15490107430442084270412195964824131e0",
        "0.64608703728749114087928822042577474e0",
        "0.47578526770531448171326235767256789e1",
    ),
    "sol_15": (
        "0.34660020617049181169839829636393202129617912509755199881663345135449609533211247e-2",
        "0.19096947523868273608878292772769918203684859042160344837934290812465800435823412e0",
        "0.19400186434700712471056008817557396894918963220639817064965505903316388514302555e1",
    ),
    "sol_17": (
        "0.25745286001536340842615521129700856402769196123832468833008932122314604644960584e-1",
        "0.33483586189281477326220451054628133475614363548200458640154133753804488296173772e0",
        "0.22232297669029611983911904709171111895106953700539877806511470438533443930958568e1",
    ),
    "sol_19": (
        "0.20706715448515975223234692754938183644015895013591855441514504016308692920259302e-1",
        "0.31335503608590291448747503630219876466117861941354514841200899167116066415810667e0",
        "0.2174096926387179579533945504809132861709480704409315574356268759630355594852581e1",
    ),
    "selfdual_15": (
        "0.45390280229228905829052868084839085507017275468994750414080104237529458152100773e-2",
        "0.71424419267634721906897442200414638948713994288833644521171902755124728981335294e0",
        "0.6229116974469051188909246735223174530683920359359583749312379856682060438712631e1",
    ),
    "selfdual_23": (
        "0.42748982312219212620910573152911904018658577787246281501579605422735888443310151e-2",
        "0.66915394496405774560979593723771005083051205494119153932670352784670709665115148e0",
        "0.66211304254419106944575698827125253277809658799252951305476290480701866310293634e1",
    ),
    "selfdual_24": (
        "0.30896930080886846260162905908880814005601635087259375780747785810703391944871151e0",
        "0.42367276918219153614504577646070969686321716906467475132442001520918915844289177e0",
        "0.48914942162439230999063792869004062073219091219890637636124057158323438201309514e1",
    ),
    "selfdual_29": (
        "0.39085244055106547811283419081538857654021970738328317372116296657064831725416246e-2",
        "0.6403324120162729479448832163766879859682216689380922050262614749100665810215816e0",
        "0.70538691406084320645628753735255237012651617735330188777293777168394835471431921e1",
    ),
    "selfdual_33": (
        "0.31944518177602355061395930670855742233943320989354835848844763188134751886491177e0",
        "0.41685018835692024480688207738763220090987699854766089898915965975736063058491345e0",
        "0.5306401044198511594563736707156305079114598726263691961226756654088951756787441e1",
    ),
    "selfdual_43": (
        "0.36057501383447364314624969708971776909545628437387456948563273619331871135061462e-2",
        "0.61993606522134892438402489224927661264851870120528146427193208387596635400104175e0",
        "0.75028490601544064541571537628956914397065129839168838926246519861640083359882055e1",
    ),
    "selfdual_47": (
        "0.32468639721337103881844665839362498741256807111460010651937217302046396949064695e0",
        "0.41573187860835474556632676885909676180853205535724128093536599849138603623276792e0",
        "0.57511914008921782213147889156168274763768683110283615151487561499098469480993535e1",
    ),
}
CONTROL = "selfdual_1"  # certified before by Takimoto (2026); every part script accepts it as a test input
RADIUS_EXP = 90  # the recorded result claims boxes of half-width 2^-90

# ---------------------------------------------------------------------------------------
# Fixed-point interval arithmetic. A number is an int n meaning n * 2^-P; an interval is a
# pair (lo, hi) of such ints with lo <= hi. Every operation rounds lo down and hi up.
# ---------------------------------------------------------------------------------------

P = 0  # set by configure()
ONE = 0


def configure(bits: int) -> None:
    global P, ONE
    if not 64 <= bits <= 4096:
        raise ValueError("bits out of range")
    P = bits
    ONE = 1 << bits


def cdiv(a: int, b: int) -> int:
    """Ceiling of a / b for b > 0."""
    return -((-a) // b)


def iv_frac(q: Fraction) -> tuple[int, int]:
    n = q.numerator << P
    return (n // q.denominator, cdiv(n, q.denominator))


def iv_int(k: int) -> tuple[int, int]:
    return (k << P, k << P)


def pt(n: int) -> tuple[int, int]:
    return (n, n)


def add(a, b):
    return (a[0] + b[0], a[1] + b[1])


def sub(a, b):
    return (a[0] - b[1], a[1] - b[0])


def neg(a):
    return (-a[1], -a[0])


def mul(a, b):
    a0, a1 = a
    b0, b1 = b
    if a0 >= 0:
        if b0 >= 0:
            lo, hi = a0 * b0, a1 * b1
        elif b1 <= 0:
            lo, hi = a1 * b0, a0 * b1
        else:
            lo, hi = a1 * b0, a1 * b1
    elif a1 <= 0:
        if b0 >= 0:
            lo, hi = a0 * b1, a1 * b0
        elif b1 <= 0:
            lo, hi = a1 * b1, a0 * b0
        else:
            lo, hi = a0 * b1, a0 * b0
    else:
        if b0 >= 0:
            lo, hi = a0 * b1, a1 * b1
        elif b1 <= 0:
            lo, hi = a1 * b0, a0 * b0
        else:
            p1, p2 = a0 * b1, a1 * b0
            lo = p1 if p1 < p2 else p2
            q1, q2 = a0 * b0, a1 * b1
            hi = q1 if q1 > q2 else q2
    return (lo >> P, -((-hi) >> P))


def _conv(xs, ys, k: int):
    """Enclose sum_{i=0..k} xs[i] * ys[k - i] with a single outward rounding."""
    p = P
    slo = 0
    shi = 0
    for i in range(k + 1):
        a0, a1 = xs[i]
        b0, b1 = ys[k - i]
        if b0 >= 0:
            slo += a0 * (b0 if a0 >= 0 else b1)
            shi += a1 * (b1 if a1 >= 0 else b0)
        elif b1 <= 0:
            slo += a1 * (b0 if a1 >= 0 else b1)
            shi += a0 * (b1 if a0 >= 0 else b0)
        elif a0 >= 0:
            slo += a1 * b0
            shi += a1 * b1
        elif a1 <= 0:
            slo += a0 * b1
            shi += a0 * b0
        else:
            p1 = a0 * b1
            p2 = a1 * b0
            slo += p1 if p1 < p2 else p2
            q1 = a0 * b0
            q2 = a1 * b1
            shi += q1 if q1 > q2 else q2
    return (slo >> p, -((-shi) >> p))


def _conv_rev(xs, yrev):
    """Enclose sum_{i=0..k} xs[i] * ys[k - i] where yrev holds (tag, b0, b1) for ys[k..0]."""
    p = P
    slo = 0
    shi = 0
    for (a0, a1), (bt, b0, b1) in zip(xs, yrev):
        if bt == 1:
            slo += a0 * (b0 if a0 >= 0 else b1)
            shi += a1 * (b1 if a1 >= 0 else b0)
        elif bt == -1:
            slo += a1 * (b0 if a1 >= 0 else b1)
            shi += a0 * (b1 if a0 >= 0 else b0)
        elif a0 >= 0:
            slo += a1 * b0
            shi += a1 * b1
        elif a1 <= 0:
            slo += a0 * b1
            shi += a0 * b0
        else:
            p1 = a0 * b1
            p2 = a1 * b0
            slo += p1 if p1 < p2 else p2
            q1 = a0 * b0
            q2 = a1 * b1
            shi += q1 if q1 > q2 else q2
    return (slo >> p, -((-shi) >> p))


def _conv2_rev(dxy, urev):
    """Fused (_conv(dxs, uj, k), _conv(dys, uj, k)) with pre-reversed tagged uj."""
    p = P
    xl = xh = yl = yh = 0
    for (x0, x1, y0, y1), (bt, u0, u1) in zip(dxy, urev):
        if bt == 1:
            xl += x0 * (u0 if x0 >= 0 else u1)
            xh += x1 * (u1 if x1 >= 0 else u0)
            yl += y0 * (u0 if y0 >= 0 else u1)
            yh += y1 * (u1 if y1 >= 0 else u0)
        elif bt == -1:
            xl += x1 * (u0 if x1 >= 0 else u1)
            xh += x0 * (u1 if x0 >= 0 else u0)
            yl += y1 * (u0 if y1 >= 0 else u1)
            yh += y0 * (u1 if y0 >= 0 else u0)
        else:
            if x0 >= 0:
                xl += x1 * u0
                xh += x1 * u1
            elif x1 <= 0:
                xl += x0 * u1
                xh += x0 * u0
            else:
                p1, p2 = x0 * u1, x1 * u0
                q1, q2 = x0 * u0, x1 * u1
                xl += p1 if p1 < p2 else p2
                xh += q1 if q1 > q2 else q2
            if y0 >= 0:
                yl += y1 * u0
                yh += y1 * u1
            elif y1 <= 0:
                yl += y0 * u1
                yh += y0 * u0
            else:
                p1, p2 = y0 * u1, y1 * u0
                q1, q2 = y0 * u0, y1 * u1
                yl += p1 if p1 < p2 else p2
                yh += q1 if q1 > q2 else q2
    return (xl >> p, -((-xh) >> p)), (yl >> p, -((-yh) >> p))


def _conv3_rev(u5_tagged, mrev):
    """Fused (_conv(u5, xx, k), _conv(u5, xy, k), _conv(u5, yy, k))."""
    p = P
    l1 = h1 = l2 = h2 = l3 = h3 = 0
    for (ut, u0, u1), (x0, x1, m0, m1, y0, y1) in zip(u5_tagged, mrev):
        if ut == 1:
            l1 += x0 * (u0 if x0 >= 0 else u1)
            h1 += x1 * (u1 if x1 >= 0 else u0)
            l2 += m0 * (u0 if m0 >= 0 else u1)
            h2 += m1 * (u1 if m1 >= 0 else u0)
            l3 += y0 * (u0 if y0 >= 0 else u1)
            h3 += y1 * (u1 if y1 >= 0 else u0)
        elif ut == -1:
            l1 += x1 * (u0 if x1 >= 0 else u1)
            h1 += x0 * (u1 if x0 >= 0 else u0)
            l2 += m1 * (u0 if m1 >= 0 else u1)
            h2 += m0 * (u1 if m0 >= 0 else u0)
            l3 += y1 * (u0 if y1 >= 0 else u1)
            h3 += y0 * (u1 if y0 >= 0 else u0)
        else:
            for idx, (a0, a1) in enumerate(((x0, x1), (m0, m1), (y0, y1))):
                if a0 >= 0:
                    dl, dh = a1 * u0, a1 * u1
                elif a1 <= 0:
                    dl, dh = a0 * u1, a0 * u0
                else:
                    p1, p2 = a0 * u1, a1 * u0
                    q1, q2 = a0 * u0, a1 * u1
                    dl = p1 if p1 < p2 else p2
                    dh = q1 if q1 > q2 else q2
                if idx == 0:
                    l1 += dl; h1 += dh
                elif idx == 1:
                    l2 += dl; h2 += dh
                else:
                    l3 += dl; h3 += dh
    return (l1 >> p, -((-h1) >> p)), (l2 >> p, -((-h2) >> p)), (l3 >> p, -((-h3) >> p))


def _self_conv(xs, k: int):
    """Enclose sum_{i=0..k} xs[i] * xs[k - i] using symmetry and a single outward rounding."""
    p = P
    slo = 0
    shi = 0
    for i in range((k + 1) >> 1):
        a0, a1 = xs[i]
        b0, b1 = xs[k - i]
        if b0 >= 0:
            slo += a0 * (b0 if a0 >= 0 else b1)
            shi += a1 * (b1 if a1 >= 0 else b0)
        elif b1 <= 0:
            slo += a1 * (b0 if a1 >= 0 else b1)
            shi += a0 * (b1 if a0 >= 0 else b0)
        elif a0 >= 0:
            slo += a1 * b0
            shi += a1 * b1
        elif a1 <= 0:
            slo += a0 * b1
            shi += a0 * b0
        else:
            p1 = a0 * b1
            p2 = a1 * b0
            slo += p1 if p1 < p2 else p2
            q1 = a0 * b0
            q2 = a1 * b1
            shi += q1 if q1 > q2 else q2
    slo <<= 1
    shi <<= 1
    if not (k & 1):
        a0, a1 = xs[k >> 1]
        if a0 >= 0:
            slo += a0 * a0
            shi += a1 * a1
        elif a1 <= 0:
            slo += a1 * a1
            shi += a0 * a0
        else:
            m = -a0 if -a0 > a1 else a1
            shi += m * m
    return (slo >> p, -((-shi) >> p))


def _self_conv2(dxy, dxy_rev, k: int):
    """Fused (_self_conv(dxs, k), _self_conv(dys, k))."""
    p = P
    xl = xh = yl = yh = 0
    half = (k + 1) >> 1
    for i in range(half):
        ax0, ax1, ay0, ay1 = dxy[i]
        bx0, bx1, by0, by1 = dxy_rev[i]
        if bx0 >= 0:
            xl += ax0 * (bx0 if ax0 >= 0 else bx1)
            xh += ax1 * (bx1 if ax1 >= 0 else bx0)
        elif bx1 <= 0:
            xl += ax1 * (bx0 if ax1 >= 0 else bx1)
            xh += ax0 * (bx1 if ax0 >= 0 else bx0)
        elif ax0 >= 0:
            xl += ax1 * bx0
            xh += ax1 * bx1
        elif ax1 <= 0:
            xl += ax0 * bx1
            xh += ax0 * bx0
        else:
            p1, p2 = ax0 * bx1, ax1 * bx0
            q1, q2 = ax0 * bx0, ax1 * bx1
            xl += p1 if p1 < p2 else p2
            xh += q1 if q1 > q2 else q2

        if by0 >= 0:
            yl += ay0 * (by0 if ay0 >= 0 else by1)
            yh += ay1 * (by1 if ay1 >= 0 else by0)
        elif by1 <= 0:
            yl += ay1 * (by0 if ay1 >= 0 else by1)
            yh += ay0 * (by1 if ay0 >= 0 else by0)
        elif ay0 >= 0:
            yl += ay1 * by0
            yh += ay1 * by1
        elif ay1 <= 0:
            yl += ay0 * by1
            yh += ay0 * by0
        else:
            p1, p2 = ay0 * by1, ay1 * by0
            q1, q2 = ay0 * by0, ay1 * by1
            yl += p1 if p1 < p2 else p2
            yh += q1 if q1 > q2 else q2

    xl <<= 1
    xh <<= 1
    yl <<= 1
    yh <<= 1
    if not (k & 1):
        ax0, ax1, ay0, ay1 = dxy[k >> 1]
        if ax0 >= 0:
            xl += ax0 * ax0
            xh += ax1 * ax1
        elif ax1 <= 0:
            xl += ax1 * ax1
            xh += ax0 * ax0
        else:
            m = -ax0 if -ax0 > ax1 else ax1
            xh += m * m
        if ay0 >= 0:
            yl += ay0 * ay0
            yh += ay1 * ay1
        elif ay1 <= 0:
            yl += ay1 * ay1
            yh += ay0 * ay0
        else:
            m = -ay0 if -ay0 > ay1 else ay1
            yh += m * m
    return (xl >> p, -((-xh) >> p)), (yl >> p, -((-yh) >> p))


def _wconv(s, u, k: int, ci: int, ck: int):
    """Enclose sum_{i=1..k} -(ci * i + ck * k) * s[i] * u[k - i] with one outward rounding."""
    p = P
    slo = 0
    shi = 0
    base = ck * k
    for i in range(1, k + 1):
        a0, a1 = s[i]
        b0, b1 = u[k - i]
        if b0 >= 0:
            lo = a0 * (b0 if a0 >= 0 else b1)
            hi = a1 * (b1 if a1 >= 0 else b0)
        elif b1 <= 0:
            lo = a1 * (b0 if a1 >= 0 else b1)
            hi = a0 * (b1 if a0 >= 0 else b0)
        elif a0 >= 0:
            lo, hi = a1 * b0, a1 * b1
        elif a1 <= 0:
            lo, hi = a0 * b1, a0 * b0
        else:
            p1, p2 = a0 * b1, a1 * b0
            lo = p1 if p1 < p2 else p2
            q1, q2 = a0 * b0, a1 * b1
            hi = q1 if q1 > q2 else q2
        w = ci * i + base
        slo -= w * hi
        shi -= w * lo
    return (slo >> p, -((-shi) >> p))


def _wconv_rev(s_pos, urev_prev, base: int, ci: int):
    """Enclose sum_{i=1..k} -(ci * i + base) * s[i] * u[k - i] using pre-reversed u[k-1..0]."""
    p = P
    slo = 0
    shi = 0
    w = base
    for (a0, a1), (bt, b0, b1) in zip(s_pos, urev_prev):
        w += ci
        if bt == 1:
            lo = a0 * (b0 if a0 >= 0 else b1)
            hi = a1 * (b1 if a1 >= 0 else b0)
        elif bt == -1:
            lo = a1 * (b0 if a1 >= 0 else b1)
            hi = a0 * (b1 if a0 >= 0 else b0)
        elif a0 >= 0:
            lo, hi = a1 * b0, a1 * b1
        elif a1 <= 0:
            lo, hi = a0 * b1, a0 * b0
        else:
            p1, p2 = a0 * b1, a1 * b0
            lo = p1 if p1 < p2 else p2
            q1, q2 = a0 * b0, a1 * b1
            hi = q1 if q1 > q2 else q2
        slo -= w * hi
        shi -= w * lo
    return (slo >> p, -((-shi) >> p))


def sqr(a):
    a0, a1 = a
    if a0 >= 0:
        lo, hi = a0 * a0, a1 * a1
    elif a1 <= 0:
        lo, hi = a1 * a1, a0 * a0
    else:
        lo, hi = 0, max(a0 * a0, a1 * a1)
    return (lo >> P, -((-hi) >> P))


def mul_int(a, k: int):
    if k >= 0:
        return (a[0] * k, a[1] * k)
    return (a[1] * k, a[0] * k)


def dot(xs, ys):
    """sum_i mul(xs[i], ys[i]): each product rounded outward exactly as mul does, then added."""
    p = P
    lo = 0
    hi = 0
    for (a0, a1), (b0, b1) in zip(xs, ys):
        if b0 >= 0:
            pl = a0 * (b0 if a0 >= 0 else b1)
            ph = a1 * (b1 if a1 >= 0 else b0)
        elif b1 <= 0:
            pl = a1 * (b0 if a1 >= 0 else b1)
            ph = a0 * (b1 if a0 >= 0 else b0)
        elif a0 >= 0:
            pl, ph = a1 * b0, a1 * b1
        elif a1 <= 0:
            pl, ph = a0 * b1, a0 * b0
        else:
            pl, ph = min(a0 * b1, a1 * b0), max(a0 * b0, a1 * b1)
        lo += pl >> p
        hi -= (-ph) >> p
    return (lo, hi)


def dot_w(xs, ys, ws):
    """sum_i mul_int(mul(xs[i], ys[i]), ws[i]), each term rounded exactly as those do."""
    p = P
    lo = 0
    hi = 0
    for (a0, a1), (b0, b1), w in zip(xs, ys, ws):
        if b0 >= 0:
            pl = a0 * (b0 if a0 >= 0 else b1)
            ph = a1 * (b1 if a1 >= 0 else b0)
        elif b1 <= 0:
            pl = a1 * (b0 if a1 >= 0 else b1)
            ph = a0 * (b1 if a0 >= 0 else b0)
        elif a0 >= 0:
            pl, ph = a1 * b0, a1 * b1
        elif a1 <= 0:
            pl, ph = a0 * b1, a0 * b0
        else:
            pl, ph = min(a0 * b1, a1 * b0), max(a0 * b0, a1 * b1)
        rl = pl >> p
        rh = -((-ph) >> p)
        if w >= 0:
            lo += rl * w
            hi += rh * w
        else:
            lo += rh * w
            hi += rl * w
    return (lo, hi)


def div_int(a, d: int):
    """a / d for an int d > 0."""
    return (a[0] // d, cdiv(a[1], d))


def recip(b):
    """1 / b for b > 0."""
    if b[0] <= 0:
        raise ArithmeticError("division by an interval that is not positive")
    n = 1 << (2 * P)
    return (n // b[1], cdiv(n, b[0]))


def sqrt_iv(a):
    if a[0] < 0:
        raise ArithmeticError("square root of a negative interval")
    lo = isqrt(a[0] << P)
    t = a[1] << P
    hi = isqrt(t)
    if hi * hi < t:
        hi += 1
    return (lo, hi)


def mag(a) -> int:
    return max(abs(a[0]), abs(a[1]))


def inside_open(a, b) -> bool:
    """a lies in the interior of b."""
    return b[0] < a[0] and a[1] < b[1]


def mid(a) -> int:
    return (a[0] + a[1]) >> 1


ZERO = (0, 0)


def matvec(M, v):
    return [dot(row, v) for row in M]


def matmul(A, B):
    m = len(B)
    cols = [[B[k][j] for k in range(m)] for j in range(len(B[0]))]
    return [[dot(row[:m], col) for col in cols] for row in A]


PAIR_AC = ((-1, 1), (-2, -1), (-1, -2))


def lin(a: int, x, c: int, z):
    return add(mul_int(x, a), mul_int(z, c))


def _assemble_H_step(b12, b13, b23):
    """Build one 4x4 block H_k from the three symmetric pair tensors (b_xx, b_xy, b_yy)."""
    # blk(-1, -2, 0): -b12 - 2*b13
    (a12_0, a12_1), (b12_0, b12_1), (c12_0, c12_1) = b12
    (a13_0, a13_1), (b13_0, b13_1), (c13_0, c13_1) = b13
    (a23_0, a23_1), (b23_0, b23_1), (c23_0, c23_1) = b23

    m00_0 = (-a12_1 - 2 * a13_1, -a12_0 - 2 * a13_0)
    m00_1 = (-b12_1 - 2 * b13_1, -b12_0 - 2 * b13_0)
    m00_2 = (-c12_1 - 2 * c13_1, -c12_0 - 2 * c13_0)

    m01_0 = (a12_0 - a13_1, a12_1 - a13_0)
    m01_1 = (b12_0 - b13_1, b12_1 - b13_0)
    m01_2 = (c12_0 - c13_1, c12_1 - c13_0)

    m10_0 = (a12_0 - a23_1, a12_1 - a23_0)
    m10_1 = (b12_0 - b23_1, b12_1 - b23_0)
    m10_2 = (c12_0 - c23_1, c12_1 - c23_0)

    m11_0 = (-a12_1 - 2 * a23_1, -a12_0 - 2 * a23_0)
    m11_1 = (-b12_1 - 2 * b23_1, -b12_0 - 2 * b23_0)
    m11_2 = (-c12_1 - 2 * c23_1, -c12_0 - 2 * c23_0)

    return [
        [m00_0, m00_1, m01_0, m01_1],
        [m00_1, m00_2, m01_1, m01_2],
        [m10_0, m10_1, m11_0, m11_1],
        [m10_1, m10_2, m11_1, m11_2],
    ]


def _w_k0_data(y):
    """Compute k = 0 pair quantities, H_0, and min_sq_dist on state y without series lists."""
    q0x, q0y, q2x, q2y = y[0], y[1], y[2], y[3]
    pairs = []
    b0s = []
    min_s = None
    for a, c in PAIR_AC:
        dx0 = lin(a, q0x, c, q2x)
        dy0 = lin(a, q0y, c, q2y)
        xx0 = sqr(dx0)
        yy0 = sqr(dy0)
        s0 = (xx0[0] + yy0[0], xx0[1] + yy0[1])
        if s0[0] <= 0:
            raise ArithmeticError("possible collision")
        min_s = s0[0] if min_s is None else (s0[0] if s0[0] < min_s else min_s)
        invs = recip(s0)
        u0 = recip(mul(s0, sqrt_iv(s0)))
        u5_0 = mul(u0, invs)
        xy0 = mul(dx0, dy0)
        t1 = mul(u5_0, xx0)
        t2 = mul(u5_0, xy0)
        t3 = mul(u5_0, yy0)
        b0 = (
            (u0[0] - 3 * t1[1], u0[1] - 3 * t1[0]),
            (-3 * t2[1], -3 * t2[0]),
            (u0[0] - 3 * t3[1], u0[1] - 3 * t3[0]),
        )
        b0s.append(b0)
        pairs.append((dx0, dy0, xx0, yy0, xy0, s0, invs, u0, u5_0, b0))
    return _assemble_H_step(b0s[0], b0s[1], b0s[2]), min_s, pairs


def taylor(y0, order: int, var_order: int = -1, _k0=None):
    """Taylor coefficients of the solution through the interval vector y0."""
    q = [[y0[i]] for i in range(4)]
    p = [[y0[4 + i]] for i in range(4)]
    pdx = [[], [], []]
    pdy = [[], [], []]
    pdxy = [[], [], []]
    pdxy_rev = [[], [], []]
    pxx = [[], [], []]
    pyy = [[], [], []]
    ps_pos = [[], [], []]
    pu = [[], [], []]
    pu_rev = [[], [], []]
    pgx = [[], [], []]
    pgy = [[], [], []]
    inv_s0 = [ZERO, ZERO, ZERO]
    need = max(order, var_order + 1)
    ext = max(order, var_order)
    need_f = order if var_order < 0 else max(order, var_order - 1)

    for k in range(need):
        q0k, q1k, q2k, q3k = q[0][k], q[1][k], q[2][k], q[3][k]
        for j, (a, c) in enumerate(PAIR_AC):
            if k == 0 and _k0 is not None:
                dxk, dyk, xx0, yy0, _, s0, invs, u0, _, _ = _k0[j]
                pdx[j].append(dxk)
                pdy[j].append(dyk)
                tup = (dxk[0], dxk[1], dyk[0], dyk[1])
                pdxy[j].append(tup)
                pdxy_rev[j].insert(0, tup)
                pxx[j].append(xx0)
                pyy[j].append(yy0)
                inv_s0[j] = invs
                pu[j].append(u0)
                utag = 1 if u0[0] >= 0 else (-1 if u0[1] <= 0 else 0)
                pu_rev[j].insert(0, (utag, u0[0], u0[1]))
            else:
                dxk = lin(a, q0k, c, q2k)
                dyk = lin(a, q1k, c, q3k)
                pdx[j].append(dxk)
                pdy[j].append(dyk)
                tup = (dxk[0], dxk[1], dyk[0], dyk[1])
                pdxy[j].append(tup)
                pdxy_rev[j].insert(0, tup)
                if k == 0:
                    xx0 = sqr(dxk)
                    yy0 = sqr(dyk)
                    s0 = (xx0[0] + yy0[0], xx0[1] + yy0[1])
                    if s0[0] <= 0:
                        raise ArithmeticError("possible collision")
                    pxx[j].append(xx0)
                    pyy[j].append(yy0)
                    inv_s0[j] = recip(s0)
                    u0 = recip(mul(s0, sqrt_iv(s0)))
                    pu[j].append(u0)
                    utag = 1 if u0[0] >= 0 else (-1 if u0[1] <= 0 else 0)
                    pu_rev[j].insert(0, (utag, u0[0], u0[1]))
                else:
                    xxk, yyk = _self_conv2(pdxy[j], pdxy_rev[j], k)
                    if var_order >= 0 and k <= var_order:
                        pxx[j].append(xxk)
                        pyy[j].append(yyk)
                    sk = (xxk[0] + yyk[0], xxk[1] + yyk[1])
                    ps_pos[j].append(sk)
                    wc = _wconv_rev(ps_pos[j], pu_rev[j], 2 * k, 1)
                    uk = div_int(mul(wc, inv_s0[j]), 2 * k)
                    pu[j].append(uk)
                    utag = 1 if uk[0] >= 0 else (-1 if uk[1] <= 0 else 0)
                    pu_rev[j].insert(0, (utag, uk[0], uk[1]))
            if k < need_f:
                gxk, gyk = _conv2_rev(pdxy[j], pu_rev[j])
                pgx[j].append(gxk)
                pgy[j].append(gyk)
        if k < ext:
            kp1 = k + 1
            for i in range(4):
                pi0, pi1 = p[i][k]
                q[i].append((pi0 // kp1, -((-pi1) // kp1)))
            if k < need_f:
                g0x, g1x, g2x = pgx[0][k], pgx[1][k], pgx[2][k]
                g0y, g1y, g2y = pgy[0][k], pgy[1][k], pgy[2][k]
                f00, f01 = g0x[0] + g1x[0], g0x[1] + g1x[1]
                f10, f11 = g0y[0] + g1y[0], g0y[1] + g1y[1]
                f20, f21 = g2x[0] - g0x[1], g2x[1] - g0x[0]
                f30, f31 = g2y[0] - g0y[1], g2y[1] - g0y[0]
                p[0].append((f00 // kp1, -((-f01) // kp1)))
                p[1].append((f10 // kp1, -((-f11) // kp1)))
                p[2].append((f20 // kp1, -((-f21) // kp1)))
                p[3].append((f30 // kp1, -((-f31) // kp1)))
    coef = [c[: order + 1] for c in q + p]
    if var_order < 0:
        return coef, None
    Bser = []
    for j in range(3):
        s_pos = ps_pos[j]
        dx = pdx[j]
        dy = pdy[j]
        xx = pxx[j]
        yy = pyy[j]
        if _k0 is not None:
            _, _, _, _, xy0, _, _, _, u5_0, b0 = _k0[j]
        else:
            u5_0 = mul(pu[j][0], inv_s0[j])
            xy0 = mul(dx[0], dy[0])
            t1 = mul(u5_0, xx[0])
            t2 = mul(u5_0, xy0)
            t3 = mul(u5_0, yy[0])
            u3_0 = pu[j][0]
            b0 = (
                (u3_0[0] - 3 * t1[1], u3_0[1] - 3 * t1[0]),
                (-3 * t2[1], -3 * t2[0]),
                (u3_0[0] - 3 * t3[1], u3_0[1] - 3 * t3[0]),
            )
        ut0 = 1 if u5_0[0] >= 0 else (-1 if u5_0[1] <= 0 else 0)
        u5_tagged = [(ut0, u5_0[0], u5_0[1])]
        u5_rev = [(ut0, u5_0[0], u5_0[1])]
        dy_rev = [( (1 if dy[0][0] >= 0 else (-1 if dy[0][1] <= 0 else 0)), dy[0][0], dy[0][1] )]
        mrev = [(xx[0][0], xx[0][1], xy0[0], xy0[1], yy[0][0], yy[0][1])]
        Bj = [b0]
        for k in range(1, var_order + 1):
            wc5 = _wconv_rev(s_pos, u5_rev, 2 * k, 3)
            u5_k = div_int(mul(wc5, inv_s0[j]), 2 * k)
            utk = 1 if u5_k[0] >= 0 else (-1 if u5_k[1] <= 0 else 0)
            tup5 = (utk, u5_k[0], u5_k[1])
            u5_tagged.append(tup5)
            u5_rev.insert(0, tup5)

            dyk = dy[k]
            dyt = 1 if dyk[0] >= 0 else (-1 if dyk[1] <= 0 else 0)
            dy_rev.insert(0, (dyt, dyk[0], dyk[1]))
            xyk = _conv_rev(dx, dy_rev)
            xxk = xx[k]
            yyk = yy[k]
            mrev.insert(0, (xxk[0], xxk[1], xyk[0], xyk[1], yyk[0], yyk[1]))

            t1, t2, t3 = _conv3_rev(u5_tagged, mrev)
            u3 = pu[j][k]
            Bj.append((
                (u3[0] - 3 * t1[1], u3[1] - 3 * t1[0]),
                (-3 * t2[1], -3 * t2[0]),
                (u3[0] - 3 * t3[1], u3[1] - 3 * t3[0]),
            ))
        Bser.append(Bj)
    H = [_assemble_H_step(Bser[0][k], Bser[1][k], Bser[2][k]) for k in range(var_order + 1)]
    return coef, H


def force(y):
    """f(y) on an interval vector."""
    q0x, q0y, q2x, q2y = y[0], y[1], y[2], y[3]
    dx0 = (-q0x[1] + q2x[0], -q0x[0] + q2x[1])
    dy0 = (-q0y[1] + q2y[0], -q0y[0] + q2y[1])
    s0 = add(sqr(dx0), sqr(dy0))
    if s0[0] <= 0:
        raise ArithmeticError("possible collision")
    u0 = recip(mul(s0, sqrt_iv(s0)))
    gx0 = mul(dx0, u0)
    gy0 = mul(dy0, u0)

    dx1 = (-2 * q0x[1] - q2x[1], -2 * q0x[0] - q2x[0])
    dy1 = (-2 * q0y[1] - q2y[1], -2 * q0y[0] - q2y[0])
    s1 = add(sqr(dx1), sqr(dy1))
    if s1[0] <= 0:
        raise ArithmeticError("possible collision")
    u1 = recip(mul(s1, sqrt_iv(s1)))
    gx1 = mul(dx1, u1)
    gy1 = mul(dy1, u1)

    dx2 = (-q0x[1] - 2 * q2x[1], -q0x[0] - 2 * q2x[0])
    dy2 = (-q0y[1] - 2 * q2y[1], -q0y[0] - 2 * q2y[0])
    s2 = add(sqr(dx2), sqr(dy2))
    if s2[0] <= 0:
        raise ArithmeticError("possible collision")
    u2 = recip(mul(s2, sqrt_iv(s2)))
    gx2 = mul(dx2, u2)
    gy2 = mul(dy2, u2)

    return [
        (y[4][0], y[4][1]),
        (y[5][0], y[5][1]),
        (y[6][0], y[6][1]),
        (y[7][0], y[7][1]),
        (gx0[0] + gx1[0], gx0[1] + gx1[1]),
        (gy0[0] + gy1[0], gy0[1] + gy1[1]),
        (gx2[0] - gx0[1], gx2[1] - gx0[0]),
        (gy2[0] - gy0[1], gy2[1] - gy0[0]),
    ]


def fundamental(H, K: int, _last_only: bool = False):
    """Taylor coefficients P_0..P_K of M with M' = A(y(t)) M, M(0) = I,
    A = [[0, I], [H, 0]]: P_{k+1} = (A P)_k / (k + 1)."""
    p = P
    one_iv = (ONE, ONE)
    z = ZERO
    Q = [[[one_iv if i == c else z for c in range(8)] for i in range(4)]]
    V = [[[one_iv if 4 + i == c else z for c in range(8)] for i in range(4)]]
    Q_cls = [None, None]
    for k in range(K):
        kp1 = k + 1
        d = kp1 << p
        Vk = V[k]
        if k == 0:
            Qm = [row[:] for row in Vk]
        else:
            Qm = [[(b0 // kp1, -((-b1) // kp1)) for b0, b1 in Vk[i]] for i in range(4)]
        Q.append(Qm)
        if 2 <= kp1 < K:
            cls_rows = []
            for row in Qm:
                pos = []
                neg = []
                strad = []
                for c, (b0, b1) in enumerate(row):
                    if b0 or b1:
                        if b0 >= 0:
                            pos.append((c, b0, b1))
                        elif b1 <= 0:
                            neg.append((c, b0, b1))
                        else:
                            strad.append((c, b0, b1))
                cls_rows.append((tuple(pos), tuple(neg), tuple(strad)))
            Q_cls.append(tuple(cls_rows))

        Vk1 = []
        Hk = H[k]
        Hkm1 = H[k - 1] if k >= 1 else None
        for i in range(4):
            Hki = Hk[i]
            a00, a01 = Hki[0]
            a10, a11 = Hki[1]
            a20, a21 = Hki[2]
            a30, a31 = Hki[3]
            if Hkm1 is not None:
                Hmi = Hkm1[i]
                b00, b01 = Hmi[0]
                b10, b11 = Hmi[1]
                b20, b21 = Hmi[2]
                b30, b31 = Hmi[3]
                slo = [a00 << p, a10 << p, a20 << p, a30 << p, b00 << p, b10 << p, b20 << p, b30 << p]
                shi = [a01 << p, a11 << p, a21 << p, a31 << p, b01 << p, b11 << p, b21 << p, b31 << p]
            else:
                slo = [a00 << p, a10 << p, a20 << p, a30 << p, 0, 0, 0, 0]
                shi = [a01 << p, a11 << p, a21 << p, a31 << p, 0, 0, 0, 0]
            for j in range(k - 1):
                Hji = H[j][i]
                qcls = Q_cls[k - j]
                for l in range(4):
                    a0, a1 = Hji[l]
                    if not (a0 or a1):
                        continue
                    qpos, qneg, qstrad = qcls[l]
                    if a0 >= 0:
                        for c, b0, b1 in qpos:
                            slo[c] += a0 * b0
                            shi[c] += a1 * b1
                        for c, b0, b1 in qneg:
                            slo[c] += a1 * b0
                            shi[c] += a0 * b1
                        for c, b0, b1 in qstrad:
                            slo[c] += a1 * b0
                            shi[c] += a1 * b1
                    elif a1 <= 0:
                        for c, b0, b1 in qpos:
                            slo[c] += a0 * b1
                            shi[c] += a1 * b0
                        for c, b0, b1 in qneg:
                            slo[c] += a1 * b1
                            shi[c] += a0 * b0
                        for c, b0, b1 in qstrad:
                            slo[c] += a0 * b1
                            shi[c] += a0 * b0
                    else:
                        for c, b0, b1 in qpos:
                            slo[c] += a0 * b1
                            shi[c] += a1 * b1
                        for c, b0, b1 in qneg:
                            slo[c] += a1 * b0
                            shi[c] += a0 * b0
                        for c, b0, b1 in qstrad:
                            p1 = a0 * b1
                            p2 = a1 * b0
                            slo[c] += p1 if p1 < p2 else p2
                            q1 = a0 * b0
                            q2 = a1 * b1
                            shi[c] += q1 if q1 > q2 else q2
            Vk1.append([(slo[c] // d, -((-shi[c]) // d)) for c in range(8)])
        V.append(Vk1)
    if _last_only:
        return Q[K] + V[K]
    return [Q[k] + V[k] for k in range(K + 1)]


def mul_frac(a, q: Fraction):
    """a * q for an exact rational q >= 0."""
    n, d = q.numerator, q.denominator
    return ((a[0] * n) // d, cdiv(a[1] * n, d))


def poly_eval(coefs, h):
    acc = coefs[-1]
    for c in reversed(coefs[:-1]):
        acc = add(mul(acc, h), c)
    return acc


def _poly_eval_h(coefs, h, dyadic_ms):
    """Exact poly_eval(coefs, h), using shift arithmetic when h = m_num * 2^-s is an exact dyadic."""
    if dyadic_ms is not None:
        m_num, s = dyadic_ms
        lo, hi = coefs[-1]
        for k in range(len(coefs) - 2, -1, -1):
            c0, c1 = coefs[k]
            lo = ((lo * m_num) >> s) + c0
            hi = -((-(hi * m_num)) >> s) + c1
        return (lo, hi)
    h0, h1 = h
    if h0 >= 0:
        p = P
        lo, hi = coefs[-1]
        for k in range(len(coefs) - 2, -1, -1):
            c0, c1 = coefs[k]
            pl = lo * (h0 if lo >= 0 else h1)
            ph = hi * (h1 if hi >= 0 else h0)
            lo = (pl >> p) + c0
            hi = -((-ph) >> p) + c1
        return (lo, hi)
    return poly_eval(coefs, h)


def _matmul_pw_mb(Pw, eb: int, m: int):
    """Exact matmul(Pw, Mb) utilizing the zero-centred block structure of Mb."""
    p = P
    d_lo = ONE - eb
    d_hi = ONE + eb
    b_qp = cdiv(eb, 1 << m)
    b_pq = eb << m
    out = []
    for row in Pw:
        mags = [-a0 if -a0 > a1 else a1 for a0, a1 in row]
        r_eb = [-((-(mx * eb)) >> p) for mx in mags]
        s0_eb = r_eb[0] + r_eb[1] + r_eb[2] + r_eb[3]
        s1_eb = r_eb[4] + r_eb[5] + r_eb[6] + r_eb[7]
        s1_pq = sum(-((-(mags[k] * b_pq)) >> p) for k in range(4, 8))
        s0_qp = sum(-((-(mags[k] * b_qp)) >> p) for k in range(4))
        orow = []
        for j in range(8):
            a0, a1 = row[j]
            pl = a0 * (d_lo if a0 >= 0 else d_hi)
            ph = a1 * (d_hi if a1 >= 0 else d_lo)
            diag_lo = pl >> p
            diag_hi = -((-ph) >> p)
            off = (s0_eb - r_eb[j] + s1_pq) if j < 4 else (s0_qp + s1_eb - r_eb[j])
            orow.append((diag_lo - off, diag_hi + off))
        out.append(orow)
    return out


def min_sq_dist(y) -> int:
    best = None
    for a, c in PAIR_AC:
        dx = lin(a, y[0], c, y[2])
        dy = lin(a, y[1], c, y[3])
        s = add(sqr(dx), sqr(dy))
        best = s[0] if best is None else min(best, s[0])
    return best


def enclose(X, t):
    """A box W with X + t f(W) inside int(W), t an interval of times containing 0, or None."""
    try:
        fx = force(X)
    except ArithmeticError:
        return None
    W = [add(X[i], mul(t, fx[i])) for i in range(8)]
    W = [(w[0] - (w[1] - w[0]) - 1, w[1] + (w[1] - w[0]) + 1) for w in W]
    for _ in range(8):
        try:
            fw = force(W)
        except ArithmeticError:
            return None
        Wn = [add(X[i], mul(t, fw[i])) for i in range(8)]
        if all(inside_open(Wn[i], W[i]) for i in range(8)):
            for _ in range(2):
                try:
                    fw = force(Wn)
                except ArithmeticError:
                    return Wn
                Wn = [add(X[i], mul(t, fw[i])) for i in range(8)]
            return Wn
        W = [
            (min(W[i][0], Wn[i][0]) - (Wn[i][1] - Wn[i][0]) - 1, max(W[i][1], Wn[i][1]) + (Wn[i][1] - Wn[i][0]) + 1)
            for i in range(8)
        ]
    return None


def orthonormal(cols: list[list[int]]) -> list[list[int]]:
    """Gram-Schmidt (two passes) on fixed-point column vectors; an approximation only."""
    out: list[list[int]] = []
    for v in cols:
        w = list(v)
        for _ in range(2):
            for e in out:
                d = sum(a * b for a, b in zip(w, e)) >> P
                w = [a - ((d * b) >> P) for a, b in zip(w, e)]
        nn = sum(a * a for a in w)
        if nn == 0:
            raise ArithmeticError("degenerate basis")
        norm = isqrt(nn)
        out.append([(a << P) // norm for a in w])
    return out


def inverse_bound(Bm: list[list[int]]):
    """Interval matrix containing B^-1 for a dyadic B (rows) with ||I - B^T B|| < 1/2."""
    n = len(Bm)
    norm2 = 0
    two_p = 1 << (2 * P)
    for i in range(n):
        row = 0
        for j in range(n):
            s = sum(Bm[k][i] * Bm[k][j] for k in range(n))
            row += abs((two_p if i == j else 0) - s)
        if row > norm2:
            norm2 = row
    enorm = cdiv(norm2, ONE)
    if 2 * enorm >= ONE:
        raise ArithmeticError("basis not close to orthogonal")
    eta = cdiv(enorm << P, ONE - enorm)
    colsums = [sum(abs(v) for v in Bm[j]) for j in range(n)]
    extras = [cdiv(eta * cs, ONE) for cs in colsums]
    return [[(Bm[j][i] - extras[j], Bm[j][i] + extras[j]) for j in range(n)] for i in range(n)]


class Fail(Exception):
    pass


def _hull_state(xh, C, Bm, R, U0):
    X = []
    for i in range(8):
        v = pt(xh[i])
        for j in range(2):
            v = add(v, mul(pt(C[i][j]), U0))
        for j in range(8):
            v = add(v, mul(pt(Bm[i][j]), R[j]))
        X.append(v)
    return X


def certify(orb: dict) -> dict:
    configure(int(orb["bits"]))
    N = int(orb["order"])
    K = int(orb["var_order"])
    tol = int(orb["step_tol_bits"])
    if not (4 <= N <= 200 and 1 <= K <= 40 and 8 <= tol <= 4 * P):
        raise Fail("parameters out of range")
    x0 = Fraction(orb["x"])
    y0 = Fraction(orb["y"])
    T0 = Fraction(orb["T"])
    rho = Fraction(1, 2 ** int(orb["radius_exp"]))
    rho_t = Fraction(1, 2 ** int(orb["radius_T_exp"]))
    test = orb.get("test", "brake")
    if test == "brake":
        comps = [int(c) for c in orb["components"]]
        if len(set(comps)) != 3 or not all(0 <= c < 4 for c in comps):
            raise Fail("components must be three distinct indices among 0..3 (v1x, v1y, v2x, v2y)")
        tau0 = T0 * Fraction(1, 2)
    elif test in ("syzygy", "isosceles", "isosceles_12"):
        if "components" in orb:
            raise Fail("components belong to the brake test only")
        tau0 = T0 * Fraction(1, 4)
    else:
        raise Fail("test must be brake, syzygy, isosceles or isosceles_12")
    if int(orb["radius_exp"]) < 2 or int(orb["radius_T_exp"]) < 2:
        raise Fail("radii must be at most 1/4")
    if not (tau0 > rho_t > 0 and rho > 0):
        raise Fail("bad period or radius")

    Cex = [[Fraction(2, 3), Fraction(0)], [Fraction(0), Fraction(2, 3)], [Fraction(-1, 3), Fraction(0)],
           [Fraction(0), Fraction(-1, 3)]] + [[Fraction(0), Fraction(0)] for _ in range(4)]
    q0 = [Cex[i][0] * x0 + Cex[i][1] * y0 for i in range(8)]
    q0[2] += Fraction(-1, 2)
    xc = [iv_frac(v) for v in q0]
    xh = [mid(v) for v in xc]
    C = [[mid(iv_frac(c)) for c in row] for row in Cex]
    rho_iv = iv_frac(rho)
    U0 = (-rho_iv[1], rho_iv[1])
    Bm = [[ONE if i == j else 0 for j in range(8)] for i in range(8)]
    R = []
    for i in range(8):
        e = sub(xc[i], pt(xh[i]))
        for j in range(2):
            e = add(e, mul(sub(iv_frac(Cex[i][j]), pt(C[i][j])), U0))
        R.append(e)

    a0 = force(_hull_state(xh, C, Bm, R, U0))
    if all(a0[i][0] <= 0 <= a0[i][1] for i in range(4, 8)):
        raise Fail("cannot exclude zero initial acceleration")

    t_done = Fraction(0)
    steps = 0
    min_s = None
    p_bits = P
    while t_done < tau0:
        X = _hull_state(xh, C, Bm, R, U0)
        pser, _ = taylor([pt(v) for v in xh], N)
        lastmag = max(mag(pser[i][N]) for i in range(8))
        prevmag = max(mag(pser[i][N - 1]) for i in range(8))
        e = 0
        while lastmag.bit_length() - p_bits - e * N > -tol or prevmag.bit_length() - p_bits - e * (N - 1) > -tol:
            e += 1
            if e > 80:
                raise Fail("step size underflow")
        h_frac = Fraction(1, 1 << e)
        if e > 0:
            limN = p_bits - tol + (e + 2) * N
            limN1 = p_bits - tol + (e + 2) * (N - 1)
            for m_num in (7, 6, 5):
                if (lastmag == 0 or (lastmag * (m_num**N) - 1).bit_length() <= limN) and (
                    prevmag == 0 or (prevmag * (m_num ** (N - 1)) - 1).bit_length() <= limN1
                ):
                    h_frac = Fraction(m_num, 1 << (e + 2))
                    break
        while True:
            last = h_frac >= tau0 - t_done
            if last:
                h_frac = tau0 - t_done
            h = iv_frac(h_frac)
            W = enclose(X, (0, h[1]))
            if W is not None:
                H0_0, ms, w_k0 = _w_k0_data(W)
                hn = ONE
                for i in range(4):
                    srow = sum(mag(H0_0[i][j]) for j in range(4))
                    if srow > hn:
                        hn = srow
                m = max(0, ((hn >> p_bits).bit_length() + 1) // 2)
                aD = max(ONE << m, cdiv(hn, 1 << m))
                ah = cdiv(aD * h[1], ONE)
                if 4 * ah < ONE:
                    break
            h_frac = h_frac * Fraction(1, 2)
            if h_frac < Fraction(1, 1 << 90):
                raise Fail("no a priori enclosure")
        if ms <= 0:
            raise Fail("collision not excluded")
        min_s = ms if min_s is None else min(min_s, ms)

        hd = h_frac.denominator
        dyadic_ms = None
        if hd & (hd - 1) == 0:
            s_shift = hd.bit_length() - 1
            if s_shift <= p_bits:
                dyadic_ms = (h_frac.numerator, s_shift)

        wser, H_w = taylor(W, N + 1, K, _k0=w_k0)
        hN1 = h_frac ** (N + 1)
        Phi = [add(_poly_eval_h(pser[i][: N + 1], h, dyadic_ms), mul_frac(wser[i][N + 1], hN1)) for i in range(8)]
        _, H_x = taylor(X, 0, K - 1)
        Px = fundamental(H_x, K)
        Pw = fundamental(H_w, K + 1, _last_only=True)
        eb = cdiv(ah << p_bits, ONE - ah)
        remJ = _matmul_pw_mb(Pw, eb, m)
        hK1 = h_frac ** (K + 1)
        if dyadic_ms is not None:
            mn_d, sh_d = dyadic_ms
            J = []
            for i in range(8):
                jrow = []
                rem_i = remJ[i]
                for j in range(8):
                    lo, hi = Px[K][i][j]
                    for k in range(K - 1, -1, -1):
                        c0, c1 = Px[k][i][j]
                        lo = ((lo * mn_d) >> sh_d) + c0
                        hi = -((-(hi * mn_d)) >> sh_d) + c1
                    rl, rh = mul_frac(rem_i[j], hK1)
                    jrow.append((lo + rl, hi + rh))
                J.append(jrow)
        else:
            J = [
                [add(_poly_eval_h([Px[k][i][j] for k in range(K + 1)], h, None), mul_frac(remJ[i][j], hK1)) for j in range(8)]
                for i in range(8)
            ]
        Jm = [[mid(J[i][j]) for j in range(8)] for i in range(8)]
        dJ = [[sub(J[i][j], pt(Jm[i][j])) for j in range(8)] for i in range(8)]
        xh_new = [mid(v) for v in Phi]
        delta = [sub(Phi[i], pt(xh_new[i])) for i in range(8)]
        C_new = [[sum(Jm[i][k] * C[k][j] for k in range(8)) >> p_bits for j in range(2)] for i in range(8)]
        Bm_cols = [[Bm[k][j] for k in range(8)] for j in range(8)]
        JB = [[sum(a * b for a, b in zip(Jm[i], Bm_cols[j])) for j in range(8)] for i in range(8)]
        JBr = [[(v >> p_bits, -((-v) >> p_bits)) for v in row] for row in JB]
        cols = [[JB[i][j] >> p_bits for i in range(8)] for j in range(8)]
        order_cols = sorted(range(8), key=lambda j: -(sum(abs(v) for v in cols[j]) * max(mag(R[j]), 1)))
        Qc = orthonormal([cols[j] for j in order_cols])
        B_new = [[Qc[j][i] for j in range(8)] for i in range(8)]
        Binv = inverse_bound(B_new)
        CU = [add(mul(pt(C[i][0]), U0), mul(pt(C[i][1]), U0)) for i in range(8)]
        BR = matvec([[pt(v) for v in row] for row in Bm], R)
        rest = matvec(dJ, [add(CU[i], BR[i]) for i in range(8)])
        rest = [add(add(rest[i], delta[i]), (-1, 1)) for i in range(8)]
        R = [add(a, b) for a, b in zip(matvec(matmul(Binv, JBr), R), matvec(Binv, rest))]
        xh, C, Bm = xh_new, C_new, B_new
        t_done += h_frac
        steps += 1
        if last:
            break
    if t_done != tau0:
        raise Fail("did not reach tau0")

    X = _hull_state(xh, C, Bm, R, U0)
    rt = iv_frac(rho_t)
    tt = (-rt[1], rt[1])
    W = enclose(X, tt)
    if W is None:
        raise Fail("no enclosure near tau0")
    ms = min_sq_dist(W)
    if ms <= 0:
        raise Fail("collision not excluded near tau0")
    min_s = min(min_s, ms)
    if test == "brake":
        Cf, Fbox = _brake_system(comps, W, xh, C, Bm, R, tt)
    else:
        Cf, Fbox = _symmetry_system(test, W, xh, C, Bm, R, tt)
    inv = _inv3(Cf)
    if inv is None:
        raise Fail("singular derivative")
    Q = [[Fraction(round(v * ONE), ONE) for v in row] for row in inv]
    if _det3(Q) == 0:
        raise Fail("Q singular")
    rw = [rho, rho, rho_t]
    worst = Fraction(0)
    for i in range(3):
        lo = Fraction(0)
        hi = Fraction(0)
        for k in range(3):
            c = -Q[i][k]
            a, b = Fbox[k]
            lo += min(c * a, c * b)
            hi += max(c * a, c * b)
        for j in range(3):
            m = abs((1 if i == j else 0) - sum(Q[i][k] * Cf[k][j] for k in range(3))) * rw[j]
            lo -= m
            hi += m
        ratio = max(-lo, hi) * Fraction(rw[i].denominator, rw[i].numerator)
        if not (-rw[i] < lo and hi < rw[i]):
            raise Fail(f"Brouwer inclusion fails in coordinate {i} (ratio {_dec(ratio, False)})")
        worst = max(worst, ratio)
    return {"steps": steps, "min_sq_dist": Fraction(min_s, ONE), "inclusion_ratio": worst}


def _brake_system(comps, W, xh, C, Bm, R, tt):
    """F = the three chosen velocity components at time tau, as F0 + Cf (w - w0) + E."""
    accel = force(W)
    # Angular momentum L = (q1 - q3) x v1 + (q2 - q3) x v2 (q3 = -q1 - q2); the coefficient
    # of the free component: v1x: -(q1y - q3y), v1y: q1x - q3x, v2x: -(q2y - q3y), v2y: q2x - q3x.
    free = ({0, 1, 2, 3} - set(comps)).pop()
    q3x = neg(add(W[0], W[2]))
    q3y = neg(add(W[1], W[3]))
    coeff = {0: sub(W[1], q3y), 1: sub(W[0], q3x), 2: sub(W[3], q3y), 3: sub(W[2], q3x)}[free]
    if coeff[0] <= 0 <= coeff[1]:
        raise Fail("nondegeneracy not shown")
    sel = [4 + c for c in comps]
    a_mid = [mid(accel[i]) for i in sel]
    Cf = [[Fraction(C[i][0], ONE), Fraction(C[i][1], ONE), Fraction(am, ONE)] for i, am in zip(sel, a_mid)]
    Fbox = []
    for r, i in enumerate(sel):
        v = pt(xh[i])
        for j in range(8):
            v = add(v, mul(pt(Bm[i][j]), R[j]))
        v = add(v, mul(tt, sub(accel[i], pt(a_mid[r]))))
        Fbox.append((Fraction(v[0], ONE), Fraction(v[1], ONE)))
    return Cf, Fbox


def _sym_values(test, Z):
    """G(Z) and its gradient (rows of length 8) on an interval state Z.

    syzygy: G = (q1 x q2, v1 . d, v2 . d), d = q1 - q2. G = 0 means the bodies are collinear
    and every velocity is perpendicular to their line.
    isosceles: G = (q1 . (q1 + 2 q2), v1 . q1, q1 x (v1 + 2 v2)). With q1 != 0, G = 0 means
    q3 is the mirror image of q2 in the line through q1, v1 is perpendicular to that line,
    and v2, v3 are mirror images up to sign (-R v2 = v3).
    isosceles_12: G = (|q1|^2 - |q2|^2, (v1 + v2) . (q1 + q2), (q1 + q2) x (v1 - v2)).
    With q3 = -(q1 + q2) != 0, G = 0 means q2 is the mirror image of q1 in the line through
    q3, v3 is perpendicular to that line, and v1, v2 are mirror images up to sign (-S v1 = v2).
    """
    q1x, q1y, q2x, q2y, v1x, v1y, v2x, v2y = Z
    z = ZERO
    if test == "syzygy":
        dx, dy = sub(q1x, q2x), sub(q1y, q2y)
        g = [sub(mul(q1x, q2y), mul(q1y, q2x)), add(mul(v1x, dx), mul(v1y, dy)), add(mul(v2x, dx), mul(v2y, dy))]
        dg = [
            [q2y, neg(q2x), neg(q1y), q1x, z, z, z, z],
            [v1x, v1y, neg(v1x), neg(v1y), dx, dy, z, z],
            [v2x, v2y, neg(v2x), neg(v2y), z, z, dx, dy],
        ]
    elif test == "isosceles":
        wx = add(v1x, mul_int(v2x, 2))
        wy = add(v1y, mul_int(v2y, 2))
        g = [
            add(mul(q1x, add(q1x, mul_int(q2x, 2))), mul(q1y, add(q1y, mul_int(q2y, 2)))),
            add(mul(v1x, q1x), mul(v1y, q1y)),
            sub(mul(q1x, wy), mul(q1y, wx)),
        ]
        dg = [
            [mul_int(add(q1x, q2x), 2), mul_int(add(q1y, q2y), 2), mul_int(q1x, 2), mul_int(q1y, 2), z, z, z, z],
            [v1x, v1y, z, z, q1x, q1y, z, z],
            [wy, neg(wx), z, z, neg(q1y), q1x, mul_int(neg(q1y), 2), mul_int(q1x, 2)],
        ]
    else:
        sx, sy = add(q1x, q2x), add(q1y, q2y)
        wx, wy = add(v1x, v2x), add(v1y, v2y)
        ux, uy = sub(v1x, v2x), sub(v1y, v2y)
        g = [
            sub(add(sqr(q1x), sqr(q1y)), add(sqr(q2x), sqr(q2y))),
            add(mul(wx, sx), mul(wy, sy)),
            sub(mul(sx, uy), mul(sy, ux)),
        ]
        dg = [
            [mul_int(q1x, 2), mul_int(q1y, 2), mul_int(neg(q2x), 2), mul_int(neg(q2y), 2), z, z, z, z],
            [wx, wy, wx, wy, sx, sy, sx, sy],
            [uy, neg(ux), uy, neg(ux), neg(sy), sx, sy, neg(sx)],
        ]
    return g, dg


def _symmetry_system(test, W, xh, C, Bm, R, tt):
    """F(w) = G(state at time tau) as F0 + Cf (w - w0) + E, by the mean value theorem on W.

    The state at tau is X(tau, u) = xh + C (u - u0) + B r + (tau - tau0) phi with r in R and
    phi in f(W) (componentwise mean value theorem in time; the solution stays in W for
    |tau - tau0| <= rho_t). Every such state lies in W; Wx, the box hull of W and xh, is
    convex, so G(X) - G(xh) = DG(xi) (X - xh) with xi in Wx, row by row. Split
    DG(Wx) = DGm + (DG(Wx) - DGm), DGm dyadic: then
    F(w) in G(xh) + DGm C (u - u0) + DGm phim (tau - tau0) + DGm B R + DGm (phi - phim) tt
    + (DG(Wx) - DGm) (Wx - xh).
    """
    if test == "isosceles":
        s1 = add(sqr(W[0]), sqr(W[1]))
        if s1[0] <= 0:
            raise Fail("nondegeneracy not shown (q1 may vanish)")
    elif test == "isosceles_12":
        s3 = add(sqr(add(W[0], W[2])), sqr(add(W[1], W[3])))
        if s3[0] <= 0:
            raise Fail("nondegeneracy not shown (q3 may vanish)")
    phi = force(W)
    phim = [mid(v) for v in phi]
    g0, _ = _sym_values(test, [pt(v) for v in xh])
    Wx = [(min(W[k][0], xh[k]), max(W[k][1], xh[k])) for k in range(8)]
    _, dgw = _sym_values(test, Wx)
    BR = [ZERO] * 8
    for k in range(8):
        acc = ZERO
        for j in range(8):
            acc = add(acc, mul(pt(Bm[k][j]), R[j]))
        BR[k] = acc
    Cf = []
    Fbox = []
    for r in range(3):
        dgm = [mid(dgw[r][k]) for k in range(8)]
        Cf.append([
            Fraction(sum(dgm[k] * C[k][0] for k in range(8)), ONE * ONE),
            Fraction(sum(dgm[k] * C[k][1] for k in range(8)), ONE * ONE),
            Fraction(sum(dgm[k] * phim[k] for k in range(8)), ONE * ONE),
        ])
        v = g0[r]
        for k in range(8):
            v = add(v, mul(pt(dgm[k]), BR[k]))
            v = add(v, mul(pt(dgm[k]), mul(tt, sub(phi[k], pt(phim[k])))))
            v = add(v, mul(sub(dgw[r][k], pt(dgm[k])), sub(Wx[k], pt(xh[k]))))
        Fbox.append((Fraction(v[0], ONE), Fraction(v[1], ONE)))
    return Cf, Fbox


def _det3(m):
    return (
        m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1])
        - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
        + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0])
    )


def _inv3(m):
    d = _det3(m)
    if d == 0:
        return None
    dinv = Fraction(d.denominator, d.numerator)
    out = [[Fraction(0)] * 3 for _ in range(3)]
    for i in range(3):
        for j in range(3):
            a = [[m[r][s] for s in range(3) if s != j] for r in range(3) if r != i]
            out[j][i] = (1 if (i + j) % 2 == 0 else -1) * (a[0][0] * a[1][1] - a[0][1] * a[1][0]) * dinv
    return out


def _pow10(e: int) -> Fraction:
    if e >= 0:
        return Fraction(10**e)
    ne = 0 - e
    return Fraction(1, 10**ne)


def _dec(q: Fraction, up: bool) -> str:
    """q > 0 to four significant digits, rounded down (or up), without floating point."""
    if q <= 0:
        return "0"
    e = 0
    while q * _pow10(e) < 1000:
        e += 1
    while q * _pow10(e) >= 10000:
        e -= 1
    v = q * _pow10(e)
    n = v.numerator // v.denominator
    if up and n * v.denominator != v.numerator:
        n += 1
    return f"{n}e{-e}"


def _no_float(s: str):
    raise ValueError(f"float literal {s} in input")


def _run_one(orb) -> tuple[str, bool, str]:
    name = orb.get("name", "?") if isinstance(orb, dict) else "?"
    try:
        if not isinstance(name, str) or not re.fullmatch(r"[a-z0-9_]{1,40}", name):
            return "?", False, "FAIL (every orbit needs a name of a-z, 0-9, _)"
        if name in SEEDS and [Fraction(orb[key]) for key in "xyT"] != [Fraction(v) for v in SEEDS[name]]:
            raise Fail("not the catalogue's seed for this name")
        claimed = orb.get("min_sq_dist_at_least")
        if claimed is not None and Fraction(claimed) <= 0:
            raise Fail("a claimed distance bound must be positive")
        res = certify(orb)
        if claimed is not None and Fraction(claimed) > res["min_sq_dist"]:
            raise Fail(f"claimed distance bound {claimed} not re-derived")
    except (Fail, ArithmeticError, KeyError, ValueError, TypeError, ZeroDivisionError, AttributeError) as exc:
        return name, False, f"{name}: FAIL ({exc})"
    return name, True, (
        f"{name}: certified in {res['steps']} steps; squared pair distances >= "
        f"{_dec(res['min_sq_dist'], False)}; inclusion ratio <= {_dec(res['inclusion_ratio'], True)}"
    )


def _part(orbits: list, script: str) -> list:
    """The recorded orbits that a run with no arguments under the name `script` checks."""
    if script not in PARTS:
        raise ValueError(f"{script} is not a part script")
    names = [o.get("name") if isinstance(o, dict) else None for o in orbits]
    assigned = [n for part in PARTS.values() for n in part]
    if len(set(names)) != len(names) or sorted(assigned) != sorted(names):
        raise ValueError("PARTS does not split the recorded orbits exactly")
    for o in orbits:
        if (o.get("radius_exp"), o.get("radius_T_exp")) != (RADIUS_EXP, RADIUS_EXP) or "min_sq_dist_at_least" not in o:
            raise ValueError(f"{o['name']}: the record needs radii 2^-{RADIUS_EXP} and a distance bound")
    here = Path(__file__).parent
    missing = [s for s in PARTS if not here.joinpath(s).is_file()]
    if missing:
        raise ValueError(f"part scripts missing: {', '.join(missing)}")
    return [o for o in orbits if o["name"] in PARTS[script]]


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    only = args[1] if len(args) > 1 else None
    try:
        data = json.loads(path.read_text(), parse_float=_no_float)
    except (OSError, ValueError) as exc:
        print(f"verify.py: cannot read {path}: {exc}", file=sys.stderr)
        return 1
    orbits = data.get("orbits") if isinstance(data, dict) else None
    if not isinstance(orbits, list) or not orbits:
        print("verify.py: no orbits", file=sys.stderr)
        return 1
    names = {o.get("name") for o in orbits if isinstance(o, dict) and isinstance(o.get("name"), str)}
    whole = names == {n for part in PARTS.values() for n in part}
    script = Path(__file__).name
    control_only = False
    if only == "all" or (args and not only and not whole):
        todo = orbits
        if not only and script != "verify.py":
            # A part script answers for its own orbits. Of other inputs it takes only the control orbit, and then
            # it claims nothing: exit 0 on some other orbit would look like a proof of this script's orbits.
            control_only = len(orbits) == 1 and names == {CONTROL}
            if not control_only and not (names and names <= set(PARTS.get(script, ()))):
                print(f"{script}: the input has orbits this script does not answer for; use verify.py", file=sys.stderr)
                return 1
    elif only:
        todo = [o for o in orbits if isinstance(o, dict) and o.get("name") == only]
    else:
        try:
            todo = _part(orbits, script)
        except (TypeError, ValueError) as exc:  # TypeError: an entry or a name of the wrong type
            print(f"verify.py: {exc}", file=sys.stderr)
            return 1
    if len({str(o.get("name")) if isinstance(o, dict) else "" for o in todo}) != len(todo):
        print("verify.py: two orbits have the same name", file=sys.stderr)
        return 1
    if not todo:
        print("verify.py: no such orbit", file=sys.stderr)
        return 1
    workers = min(len(todo), os.cpu_count() or 1) if args else 1
    if workers > 1:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            results = list(pool.map(_run_one, todo))
    else:
        results = [_run_one(o) for o in todo]
    for _, _, line in results:
        print(line)
    if not all(ok for _, ok, _ in results):
        return 1
    if control_only:
        print(f"{script}: control orbit only; none of this script's orbits is in the input, so nothing is claimed for them")
        return 0
    _print_claims(todo)
    return 0


def _print_claims(orbits: list) -> None:
    """One CLAIM line for the certified brake-test orbits, one for the reflection-test orbits."""
    for brake, part, how in ((True, 2, "brake"), (False, 4, "reflection")):
        group = [o for o in orbits if (o.get("test", "brake") == "brake") is brake]
        if not group:
            continue
        rho = min(int(o["radius_exp"]) for o in group)
        rho_t = min(int(o["radius_T_exp"]) for o in group)
        named = ", ".join(str(o.get("name")) for o in group)
        print(
            f"CLAIM: for {'each of the orbits' if len(group) > 1 else 'the orbit'} {named} of the record "
            f"there is a collision-free, non-constant periodic free fall of three unit masses (bodies 2 and 3 "
            f"at rest at (-1/2, 0) and (1/2, 0), body 1 at rest at (x, y)) with x and y within 2^-{rho} of "
            f"the recorded x0 and y0 and T/{part} within 2^-{rho_t} of the recorded T0/{part}, T a period "
            f"({how} test)"
        )


if __name__ == "__main__":
    raise SystemExit(main())
