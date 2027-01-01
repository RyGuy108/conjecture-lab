"""Audit driver (account D, 2027-01-01) for the four C programs of a083753_palindrome_divisors.

Own code. Reads the folder's data files and C sources, writes only into this output folder.
    python3 a083753_palindrome_divisors_audit_fable_own.py STEP CHECKOUT
Steps:
    brute      palindromic K-th powers by plain enumeration of every root (the definition)
    own        own exact C search (runs/own_*.txt) against brute force and the folder's data
    tau        divisor counts of every recorded square: a(75) and the 13 open odd n
    clip       the two end windows that palsq2.c's clip to double could lose (see AUDIT)
    palsq | palsq2 | palpow   the folder's programs compiled here against brute force / own lists
    near       K = 6 with relaxed objects (own program and a relaxed copy of palpow.c)
    palmod     the folder's palmod against a plain enumeration of every palindrome
    plant      wrong variants that must be caught
"""

from __future__ import annotations

import itertools
import math
import os
import subprocess
import sys
import time
from pathlib import Path

OUT = Path(__file__).resolve().parent
RUNS = OUT / "runs"
OPEN_ODD = [49, 51, 55, 57, 65, 69, 77, 85, 87, 91, 93, 95, 99]
A75 = 12321224243244944234242212321


def ispal(v: int) -> bool:
    s = str(v)
    return s == s[::-1]


def brute_powers(k: int, lmax: int) -> dict[int, list[int]]:
    """Every x >= 1 with x^k a palindrome of at most lmax digits, by trying every x."""
    out: dict[int, list[int]] = {}
    x = 1
    while True:
        v = x**k
        s = str(v)
        if len(s) > lmax:
            break
        if s == s[::-1]:
            out.setdefault(len(s), []).append(x)
        x += 1
    return out


def read_own(pattern: str, k: int) -> tuple[dict[int, list[int]], dict[int, list[int]]]:
    """Candidates of the own C program, filtered by the full test; and its stat lines."""
    found: dict[int, list[int]] = {}
    stats: dict[int, list[int]] = {}
    for f in sorted(RUNS.glob(pattern)):
        for line in f.read_text().split("\n"):
            w = line.split()
            if not w:
                continue
            if w[0] == "c":
                L, x = int(w[1]), int(w[2])
                v = x**k
                if ispal(v):
                    assert len(str(v)) == L, line
                    found.setdefault(L, []).append(x)
            elif w[0] == "stat":
                stats[int(w[1])] = [int(t) for t in w[2:]]
    return {L: sorted(set(v)) for L, v in found.items()}, stats


def read_folder_squares(co: Path) -> tuple[dict[int, list[int]], dict[int, int], dict[int, int]]:
    d = co / "problems/a083753_palindrome_divisors/data"
    sq: dict[int, list[int]] = {}
    cnt: dict[int, int] = {}
    ctau: dict[int, int] = {}
    for name in ("palsq_L1_32.txt", "palsq2_L33_40.txt"):
        for line in (d / name).read_text().split("\n"):
            w = line.split()
            if not w:
                continue
            if w[0] == "sq":
                L, x, P = int(w[1]), int(w[2]), int(w[3])
                assert x * x == P and len(str(P)) == L and ispal(P), line
                sq.setdefault(L, []).append(x)
                if len(w) > 4:
                    ctau[x] = int(w[4])
            elif w[0] == "count":
                assert int(w[1]) not in cnt
                cnt[int(w[1])] = int(w[2])
    return {L: sorted(v) for L, v in sq.items()}, cnt, ctau


def step_brute() -> None:
    t = time.time()
    for k, lmax in ((2, 13), (3, 18), (4, 24), (5, 25), (6, 36), (7, 35), (8, 40), (9, 45)):
        b = brute_powers(k, lmax)
        n = sum(len(v) for v in b.values())
        print(f"brute k={k} L<={lmax}: {n} palindromic powers; per L {[(L, len(v)) for L, v in sorted(b.items())]}")
    print(f"time {time.time() - t:.1f} s")


def step_own(co: Path) -> None:
    # squares
    mine, stats = read_own("own_sq_*.txt", 2)
    b = brute_powers(2, 13)
    for L in range(2, 14):
        assert mine.get(L, []) == b.get(L, []), f"own vs brute, squares L={L}"
    print(f"own squares = brute force for L = 2..13 ({sum(len(b.get(L, [])) for L in range(2, 14))} squares)")
    sq, cnt, _ = read_folder_squares(co)
    lens = sorted(stats)
    print(f"own square runs cover L = {lens[0]}..{lens[-1]} (stat lines for {len(lens)} lengths)")
    assert sorted(cnt) == list(range(1, 41)), "folder count lines"
    bad = []
    for L in lens:
        if mine.get(L, []) != sq.get(L, []) or len(sq.get(L, [])) != cnt[L]:
            bad.append(L)
    tot_m = sum(len(mine.get(L, [])) for L in lens)
    tot_f = sum(len(sq.get(L, [])) for L in lens)
    print(f"own exact list vs folder data, L = {lens[0]}..{lens[-1]}: own {tot_m}, folder {tot_f}, lengths that differ: {bad}")
    print("  per length (own):", [(L, len(mine.get(L, []))) for L in lens if L >= 33])
    print("  nodes:", sum(s[0] for s in stats.values()), "max fix-up steps:", max(s[4] for s in stats.values()))
    assert b.get(1, []) == sq.get(1, []) == [1, 2, 3]
    # sixth powers
    mine6, stats6 = read_own("own_pw6_*.txt", 6)
    if stats6:
        b6 = brute_powers(6, 36)
        lens6 = sorted(stats6)
        print(f"own 6th powers: L = {lens6[0]}..{lens6[-1]}, found {mine6}; brute force to 36 digits: {b6}; nodes {sum(s[0] for s in stats6.values())}")
        assert mine6 == {} and b6 == {1: [1]}
        rec = (co / "problems/a083753_palindrome_divisors/data/palpow_k6_L1_96.txt").read_text().split("\n")
        hits = [ln for ln in rec if ln.startswith("pow")]
        counts = {int(ln.split()[1]): int(ln.split()[2]) for ln in rec if ln.startswith("count")}
        assert hits == ["pow 6 1 1"] and sorted(counts) == list(range(1, 97)) and sum(counts.values()) == 1
        print("folder palpow k=6 record: one hit (x = 1), count lines for L = 1..96: agrees")
    for k in (3, 4, 5):
        mk, sk = read_own(f"own_pw{k}_*.txt", k)
        if sk:
            print(f"own k={k}: L = {min(sk)}..{max(sk)}: {sum(len(v) for v in mk.values())} palindromic powers, per L {[(L, len(v)) for L, v in sorted(mk.items())]}")


def step_tau(co: Path) -> None:
    from sympy import factorint

    sq, _, ctau = read_folder_squares(co)
    t = time.time()
    taus: dict[int, list[int]] = {}
    n = 0
    for L in sorted(sq):
        for x in sq[L]:
            tv = 1
            for e in factorint(x).values():
                tv *= 2 * e + 1
            taus.setdefault(tv, []).append(x * x)
            if x in ctau:
                assert ctau[x] == tv, f"palsq.c tau of {x}^2"
            n += 1
    print(f"{n} recorded squares (1..40 digits) factored with sympy in {time.time() - t:.1f} s; palsq.c's tau agrees on all {len(ctau)} of its lines")
    print("tau = 75:", taus.get(75), "; equals a(75):", taus.get(75) == [A75])
    below = [P for P in taus.get(75, []) if P < A75]
    print("palindromic squares below a(75) with 75 divisors:", below)
    print("open odd n with a recorded square:", {m: taus[m] for m in OPEN_ODD if m in taus})
    print("also 21, 33, 35, 39:", {m: taus[m] for m in (21, 33, 35, 39) if m in taus})


def step_clip() -> None:
    """palsq2.c holds xmin_f = sqrt(10^(L-1)) - 2 and xmax_f = sqrt(10^L) + 2 as long double but
    assigns them to double variables (lo, hi) when it clips an interval. Above 2^53 a double is not
    every integer, so that assignment can move the lower end up past the true end, or the upper
    end down. Here: (1) the nearest double to the exact value, and how many admissible roots lie
    outside it; (2) every root within a generous window (2048 + one double step) of each end is
    tested directly, so no palindromic square can have been lost there whatever the rounding."""
    from fractions import Fraction

    def nearest_double(fr: Fraction) -> int:
        return int(float(fr))          # Fraction -> float is correctly rounded; these values are integers

    def dbl_step(v: int) -> int:
        return max(1, 2 ** (v.bit_length() - 53))

    for L in range(30, 45):
        lo_true = math.isqrt(10 ** (L - 1) - 1) + 1       # least x with x^2 >= 10^(L-1)
        hi_true = math.isqrt(10**L - 1)                   # largest x with x^2 < 10^L
        prec = 10**30
        s_lo = Fraction(math.isqrt(10 ** (L - 1) * prec * prec), prec)
        s_hi = Fraction(math.isqrt(10**L * prec * prec), prec)
        dlo, dhi = nearest_double(s_lo - 2), nearest_double(s_hi + 2)
        cut_lo, cut_hi = max(0, dlo - lo_true), max(0, hi_true - dhi)
        w = 2048 + 2 * dbl_step(hi_true)
        tested = list(range(lo_true, lo_true + w)) + list(range(hi_true - w, hi_true + 1))
        hits = [x for x in tested if ispal(x * x)]
        print(f"L={L}: admissible roots outside the clipped double ends: {cut_lo} below, {cut_hi} above; "
              f"{len(tested)} roots next to the two ends tested, palindromic squares among them: {hits}")


def cc(src: Path, exe: Path, arch: str | None = None, defs: tuple[str, ...] = ()) -> Path:
    cmd = ["cc", "-O2"] + (["-arch", arch] if arch else []) + list(defs) + ["-o", str(exe), str(src), "-lm"]
    subprocess.run(cmd, check=True)
    return exe


def run(exe: Path, *args: str, env: dict[str, str] | None = None) -> list[str]:
    e = dict(os.environ)
    e.update(env or {})
    t = time.time()
    out = subprocess.run([str(exe), *args], check=True, capture_output=True, text=True, env=e).stdout.split("\n")
    run.last = time.time() - t  # type: ignore[attr-defined]
    return out


def parse_sq(lines: list[str]) -> dict[int, list[int]]:
    d: dict[int, list[int]] = {}
    for ln in lines:
        w = ln.split()
        if w and w[0] == "sq":
            d.setdefault(int(w[1]), []).append(int(w[2]))
        if w and w[0] == "count":
            d.setdefault(int(w[1]), [])
            assert len(d[int(w[1])]) == int(w[2]), ln
    return {L: sorted(v) for L, v in d.items()}


def parse_pow(lines: list[str]) -> dict[int, list[int]]:
    d: dict[int, list[int]] = {}
    for ln in lines:
        w = ln.split()
        if w and w[0] == "pow":
            d.setdefault(int(w[2]), []).append(int(w[3]))
        if w and w[0] == "count":
            d.setdefault(int(w[1]), [])
            assert len(d[int(w[1])]) == int(w[2]), ln
    return {L: sorted(v) for L, v in d.items()}


def step_folder(co: Path, what: str) -> None:
    src = co / "problems/a083753_palindrome_divisors"
    own, stats = read_own("own_sq_*.txt", 2)
    b2 = brute_powers(2, 13)
    ref = {L: (b2.get(L, []) if L <= 13 else own.get(L, [])) for L in range(1, 41) if L <= 13 or L in stats}
    if what == "palsq":
        exe = cc(src / "palsq.c", OUT / "bin_palsq")
        got = parse_sq(run(exe, "1", "26"))
        print(f"palsq (arm64) L=1..26: {run.last:.1f} s; equal to brute force (L<=13) / own exact list (14..26): {got == {L: ref[L] for L in range(1, 27)}}")
        g2 = parse_sq(run(exe, "14", "16", env={"PALSQ_BRUTE": "1"}))
        print(f"palsq root scan (PALSQ_BRUTE) L=14..16: {run.last:.1f} s; equal: {g2 == {L: ref[L] for L in range(14, 17)}}")
    if what == "palsq2":
        for arch in ("x86_64", "arm64"):
            exe = cc(src / "palsq2.c", OUT / f"bin_palsq2_{arch}", arch)
            hi = 31 if arch == "x86_64" else 36     # the x86_64 build runs under emulation here and is slow
            got = parse_sq(run(exe, "1", str(hi)))
            diff = [L for L in range(1, hi + 1) if got[L] != ref[L]]
            miss = sum(len(set(ref[L]) - set(got[L])) for L in range(1, hi + 1))
            extra = sum(len(set(got[L]) - set(ref[L])) for L in range(1, hi + 1))
            print(f"palsq2 ({arch}) L=1..{hi}: {run.last:.1f} s; {sum(len(v) for v in got.values())} squares; lengths that differ from the reference: {diff}; missed {miss}, extra {extra}")
    if what == "palpow":
        for arch in ("x86_64", "arm64"):
            exe = cc(src / "palpow.c", OUT / f"bin_palpow_{arch}", arch)
            for k, lb, lo in ((3, 18, 39), (4, 24, 52), (5, 25, 55), (6, 36, 66), (7, 35, 63), (8, 40, 64), (9, 45, 63)):
                b = brute_powers(k, lb)
                got = parse_pow(run(exe, str(k), "1", str(lo)))
                okb = all(got[L] == b.get(L, []) for L in range(1, lb + 1))
                mk, sk = read_own(f"own_pw{k}_*.txt", k)
                oko = all(got[L] == mk.get(L, []) for L in sk if L <= lo) if sk else None
                print(f"palpow ({arch}) k={k} L=1..{lo}: {run.last:.1f} s; {sum(len(v) for v in got.values())} powers; = brute force to {lb} digits: {okb}; = own exact list (L in {min(sk) if sk else '-'}..{min(lo, max(sk)) if sk else '-'}): {oko}")


def step_near(co: Path) -> None:
    """K = 6 has no palindromic power to find, so a test on palindromes could not fail there.
    Test mode: objects are the x whose 6th power has its first 3 digits equal to its last 3
    reversed. Own program (MF=3) and a copy of the folder's palpow.c whose final test is relaxed
    in the same way (its search routine node() unchanged) against plain enumeration of every x."""
    k, mf, lmin, lmax = 6, 3, 13, 31
    want: dict[int, list[int]] = {}
    x = 1
    while True:
        s = str(x**k)
        if len(s) > lmax:
            break
        if len(s) >= lmin and s[:mf] == s[-mf:][::-1]:
            want.setdefault(len(s), []).append(x)
        x += 1
    nobj = sum(len(v) for v in want.values())
    me = OUT / "a083753_palindrome_divisors_audit_fable_own.c"
    exe = cc(me, OUT / "bin_own_near", None, ("-DNL=6", "-DCHECK"))
    got: dict[int, list[int]] = {}
    for ln in run(exe, str(k), str(lmin), str(lmax), env={"MF": str(mf)}):
        w = ln.split()
        if w and w[0] == "c":
            got.setdefault(int(w[1]), []).append(int(w[2]))
    got = {L: sorted(v) for L, v in got.items()}
    print(f"near-palindromic 6th powers (first {mf} digits mirror the last {mf}), {lmin}..{lmax} digits: {nobj} by enumeration of all x < {x}; own program equal: {got == want}")
    src = co / "problems/a083753_palindrome_divisors/palpow.c"
    text = src.read_text()
    reps = [
        ("for (int i = 0; i < n / 2; i++) if (d[i] != d[n - 1 - i]) return;", f"for (int i = 0; i < {mf}; i++) if (d[i] != d[n - 1 - i]) return;"),
        ("JMAX = L / 2 < 17 ? L / 2 : 17;", f"JMAX = L / 2 < 17 ? L / 2 : 17; if (JMAX > {mf}) JMAX = {mf};"),
        ("if (L < 24 || quick_ok(x)) test(x);", "test(x);"),
    ]
    for old, new in reps:
        assert text.count(old) == 1, old
        text = text.replace(old, new)
    vp = OUT / "near_palpow.c"
    vp.write_text(text)
    for arch in ("x86_64", "arm64"):
        exe = cc(vp, OUT / f"bin_near_palpow_{arch}", arch)
        g = parse_pow(run(exe, str(k), str(lmin), str(lmax)))
        g = {L: v for L, v in g.items() if v}
        print(f"  folder palpow.c with the final test relaxed ({arch}): equal to the enumeration: {g == want}")
    # a wrong variant of that copy: the K r^(K-1) d term of the digit recurrence dropped
    old = "u64 dig = j == 0 ? powmod(d, K, 10) : (dj + c * d) % 10;"
    assert text.count(old) == 1
    vp.write_text(text.replace(old, "u64 dig = j == 0 ? powmod(d, K, 10) : dj % 10;"))
    exe = cc(vp, OUT / "bin_variant", "x86_64")
    g = parse_pow(run(exe, str(k), str(lmin), str(lmax)))
    miss = sum(len(set(want[L]) - set(g.get(L, []))) for L in want)
    print(f"  wrong variant (digit recurrence without the K r^(K-1) d term): misses {miss} of {nobj} (must be > 0)")
    vp.write_text(text)


def pal_list(L: int) -> list[int]:
    h = (L + 1) // 2
    out = []
    for f in range(10 ** (h - 1), 10**h):
        s = str(f)
        out.append(int(s + s[::-1][L % 2:]))
    return out


def tau_small(n: int) -> int:
    t, p = 1, 2
    while p * p <= n:
        if n % p == 0:
            e = 0
            while n % p == 0:
                n //= p
                e += 1
            t *= e + 1
        p += 1 if p == 2 else 2
    return t * 2 if n > 1 else t


def step_palmod(co: Path) -> None:
    from sympy import divisor_count

    src = co / "problems/a083753_palindrome_divisors"
    exe = cc(src / "palmod.c", OUT / "bin_palmod")
    targets = [str(t) for t in range(2, 61)]     # palmod.c holds at most 64 targets (tg[64], no bounds check)
    LB = 11
    pals = {L: pal_list(L) for L in range(1, LB + 1)}
    t0 = time.time()
    taus = {P: int(divisor_count(P)) for L in pals for P in pals[L]}
    for P in list(taus)[:3000]:
        assert taus[P] == tau_small(P)          # sympy against plain trial division on a sample
    print(f"palmod: {len(taus)} palindromes of 1..{LB} digits listed and their divisor counts computed (sympy; {time.time() - t0:.0f} s)")
    ncmp = nbad = 0
    for q, e in ((2, 1), (2, 3), (2, 6), (2, 10), (2, 14), (5, 1), (5, 2), (5, 4), (5, 7), (3, 1), (3, 4), (3, 9), (7, 2), (7, 5), (11, 3), (13, 1)):
        M = q**e
        want_cnt, want_hit = {}, {}
        for L in range(1, LB + 1):
            ms = [P for P in pals[L] if P % M == 0]
            want_cnt[L] = len(ms)
            for P in ms:
                t = taus[P]
                if 2 <= t <= 60 and (L, t) not in want_hit:
                    want_hit[(L, t)] = P      # pals are increasing, so the first is the least
        # the plain scan of multiples (PALMOD_MULT) only up to the length where it has <= 2*10^8 steps
        lm = max(L for L in range(1, LB + 1) if 10**L // M <= 2 * 10**8)
        modes = [({}, LB), ({"PALMOD_BRUTE": "1"}, LB), ({"PALMOD_MITM": "1"}, LB), ({"PALMOD_MULT": "1"}, lm)]
        for env, lmax in modes:
            cnt, hit = {}, {}
            for ln in run(exe, str(q), str(e), "1", str(lmax), *targets, env=env):
                w = ln.split()
                if w and w[0] == "count":
                    cnt[int(w[1])] = int(w[2])
                    assert w[3] == "0", ln
                if w and w[0] == "hit":
                    hit[(int(w[1]), int(w[2]))] = int(w[3])
                assert not ln.startswith("unresolved"), ln
            ok = cnt == {L: c for L, c in want_cnt.items() if L <= lmax} and hit == {k: v for k, v in want_hit.items() if k[0] <= lmax}
            ncmp += 1
            if not ok:
                nbad += 1
                print(f"DIFFERENCE palmod q={q} e={e} env={env}")
    print(f"palmod: {ncmp} runs (16 moduli x 4 modes, L = 1..{LB}, targets 2..60) compared with a plain enumeration of all palindromes: runs that differ: {nbad}")
    # the recorded runs again
    d = src / "data"
    same = 0
    t0 = time.time()
    for f in sorted(d.glob("palmod_q*.txt")):
        parts = f.stem.split("_")
        q, e, a, b = parts[1][1:], parts[2][1:], parts[3][1:], parts[4]
        got = run(exe, q, e, a, b, *[str(n) for n in range(46, 101)])
        same += "\n".join(got) == f.read_text()
        print(f"  {f.name}: {run.last:.1f} s, identical to the record: {'\n'.join(got) == f.read_text()}")
    print(f"recorded palmod files reproduced byte for byte: {same} of {len(list(d.glob('palmod_q*.txt')))} ({time.time() - t0:.0f} s)")
    # long lengths by a plain scan of multiples (own code), where that is cheap
    for q, e, L in ((3, 14, 14), (7, 8, 14), (2, 22, 14), (5, 9, 14), (11, 6, 13), (2, 24, 15), (3, 15, 15), (2, 40, 19), (3, 40, 26), (3, 46, 29), (2, 30, 15), (3, 36, 23)):
        M = q**e
        k0, k1 = -(-(10 ** (L - 1)) // M), (10**L - 1) // M
        want = sum(1 for k in range(k0, k1 + 1) if ispal(k * M))
        got = [ln.split()[2] for ln in run(exe, str(q), str(e), str(L), str(L), "46") if ln.startswith("count")]
        got2 = [ln.split()[2] for ln in run(exe, str(q), str(e), str(L), str(L), "46", env={"PALMOD_MITM": "1"}) if ln.startswith("count")]
        print(f"  multiples of {q}^{e} with {L} digits ({k1 - k0 + 1} multiples, plain scan here): {want} palindromes; palmod default: {got[0]}, meet in the middle: {got2[0]}")


def step_plant(co: Path) -> None:
    src = co / "problems/a083753_palindrome_divisors"
    b2 = brute_powers(2, 13)
    own, stats = read_own("own_sq_*.txt", 2)
    ref = {L: (b2.get(L, []) if L <= 13 else own.get(L, [])) for L in range(2, 27)}
    me = OUT / "a083753_palindrome_divisors_audit_fable_own.c"
    for plant in ("1", "2"):
        exe = cc(me, OUT / f"bin_own_plant{plant}", None, ("-DNL=3", f"-DPLANT={plant}"))
        found: dict[int, list[int]] = {}
        for ln in run(exe, "2", "2", "26"):
            w = ln.split()
            if w and w[0] == "c" and ispal(int(w[2]) ** 2):
                found.setdefault(int(w[1]), []).append(int(w[2]))
        miss = sum(len(set(ref[L]) - set(found.get(L, []))) for L in range(2, 27))
        print(f"own program with PLANT={plant}: misses {miss} of {sum(len(v) for v in ref.values())} squares with 2..26 digits (must be > 0)")
    # wrong variants of the folder's programs (copies in this folder; the folder is not touched)
    variants = [
        ("palsq2.c", "for (u64 d = (j == 0 ? 1 : 0); d < 10; d++) {", "for (u64 d = (j == 0 ? 1 : 0); d < 9; d++) {", "digit 9 dropped"),
        ("palsq2.c", "u64 v = C + 2 * r * d + d * d * M;", "u64 v = C + 2 * r * d;", "d^2 term dropped from the digit recurrence"),
        ("palsq2.c", "lo -= marg; hi += marg;", "lo += 40 * marg; hi -= 40 * marg;", "interval shrunk instead of widened"),
        ("palsq.c", "if (!(d0 == 1 || d0 == 4 || d0 == 5 || d0 == 6 || d0 == 9))", "if (!(d0 == 1 || d0 == 4 || d0 == 5 || d0 == 9))", "leading digit 6 dropped"),
        ("palsq.c", "u64 xlo = isqrt128(plo - 1) + 1, xhi = isqrt128(phi);\n                if (xlo > xhi) continue;", "u64 xlo = isqrt128(plo - 1) + 2, xhi = isqrt128(phi);\n                if (xlo > xhi) continue;", "lower end of the root interval off by one"),
    ]
    for name, old, new, what in variants:
        text = (src / name).read_text()
        assert text.count(old) == 1, (name, old)
        p = OUT / f"variant_{name}"
        p.write_text(text.replace(old, new))
        exe = cc(p, OUT / "bin_variant", "x86_64")
        got = parse_sq(run(exe, "14", "26") if name == "palsq.c" else run(exe, "3", "26"))
        rng = range(14, 27) if name == "palsq.c" else range(3, 27)
        miss = sum(len(set(ref[L]) - set(got[L])) for L in rng)
        print(f"wrong variant of {name} ({what}): misses {miss} squares (must be > 0)")
        p.unlink()


def step_plant_palmod(co: Path) -> None:
    src = co / "problems/a083753_palindrome_divisors"
    text = (src / "palmod.c").read_text()
    variants = [
        ("prefix scan: the reversal of the prefix forgotten", "u64 k0 = (u64)((u128)R * minv % mod);", "u64 k0 = (u64)((u128)A * minv % mod);", 7, 5, {}),
        ("meet in the middle: sign of the target residue", "u64 tk = (u64)((M - O[s] % M) % M);", "u64 tk = (u64)(O[s] % M);", 2, 6, {"PALMOD_MITM": "1"}),
        ("digit pruning one power too strict", "O[j + 1] % qp[j + 1] != 0) continue;", "O[j + 1] % (qp[j + 1] * q) != 0) continue;", 2, 6, {"PALMOD_MITM": "1"}),
    ]
    for what, old, new, q, e, env in variants:
        assert text.count(old) == 1, old
        p = OUT / "variant_palmod.c"
        p.write_text(text.replace(old, new))
        exe = cc(p, OUT / "bin_variant")
        got = {int(ln.split()[1]): int(ln.split()[2]) for ln in run(exe, str(q), str(e), "1", "10", "46", env=env) if ln.startswith("count")}
        want = {L: sum(1 for P in pal_list(L) if P % q**e == 0) for L in range(1, 11)}
        print(f"wrong variant of palmod.c ({what}), q={q} e={e}: lengths 1..10 with a wrong count: {sum(1 for L in want if got.get(L) != want[L])} (must be > 0)")
        p.unlink()


def main() -> int:
    step = sys.argv[1]
    co = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(".")
    if step == "brute":
        step_brute()
    elif step == "own":
        step_own(co)
    elif step == "tau":
        step_tau(co)
    elif step == "clip":
        step_clip()
    elif step in ("palsq", "palsq2", "palpow"):
        step_folder(co, step)
    elif step == "near":
        step_near(co)
    elif step == "palmod":
        step_palmod(co)
    elif step == "plant":
        step_plant(co)
        step_plant_palmod(co)
    elif step == "plantmod":
        step_plant_palmod(co)
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
