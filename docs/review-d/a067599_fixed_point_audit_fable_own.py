"""Audit program (account D, 2027-01-01), own code, for the reduction used by
problems/a067599_fixed_point/search.py.

    python3 -I a067599_fixed_point_audit_fable_own.py CHECKOUT [M0]

It loads the folder's search.py (read only) and compares it with computations made here from the
definition. Because no fixed point exists in any range one can reach, a test on fixed points alone
could not fail. So the tests use PSEUDO fixed points: triples (m, P, e) with P ANY integer above the
largest prime of m (not necessarily prime) for which
    m * P^e  ==  int(str(a(m)) + str(P) + str(e))          (m >= 2)
    P^e      ==  int(str(P) + str(e))                      (m = 1).
The folder's scan finds exactly these when its primality test is replaced by "always true", and they
exist (m = 32, P = 9, e = 2; m = 2401 with P of 136 and of 335 digits).

Parts: 1 the definition; 2 the reduction identity for every n <= N1; 3 pseudo fixed points in a box
by plain enumeration; 4 the e >= 2 solver on planted equations; 5 the whole scan against an own
solver; 6 the primality test; 7 wrong variants of search.py that must be caught.
"""

from __future__ import annotations

import importlib.util
import random
import sys
import time
from pathlib import Path


def load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def own_factor(n: int) -> list[tuple[int, int]]:
    out = []
    p = 2
    while p * p <= n:
        if n % p == 0:
            e = 0
            while n % p == 0:
                n //= p
                e += 1
            out.append((p, e))
        p += 1
    if n > 1:
        out.append((n, 1))
    return out


def own_a(n: int) -> int:
    return int("".join(str(p) + str(e) for p, e in own_factor(n)))


def iroot(n: int, k: int) -> int:
    """floor of the k-th root, integers only."""
    if n < 2:
        return n
    x = 1 << -(-n.bit_length() // k)
    while True:
        y = ((k - 1) * x + n // x ** (k - 1)) // k
        if y >= x:
            break
        x = y
    while x**k > n:
        x -= 1
    while (x + 1) ** k <= n:
        x += 1
    return x


def own_solve_ge2(m: int, c: int, q: int, e: int) -> list[int]:
    """Every integer P > q with m*P^e == int(str(c)+str(P)+str(e)). Own method: plain enumeration
    for P <= 1000; above that, for each digit length the only integers near the real root."""
    l = len(str(e))
    sols = set()
    for P in range(q + 1, 1001):
        if m * P**e == int(f"{c}{P}{e}"):
            sols.add(P)
    L = 4
    while True:
        X = 10 ** (L + l)
        # no solution with L or more digits once m*10^((L-1)e) > (c+2)*X  (left side gains 10^e per
        # step, the right side 10); a solution has m*P^e < (c+2)*X and P >= 10^(L-1)
        if m * 10 ** ((L - 1) * e) > (c + 2) * X:
            break
        R = c * X + e
        r0 = iroot(R // m, e)                       # P^e >= R/m, so P >= r0
        P = max(r0 - 1, 1001, q + 1, 10 ** (L - 1))
        # h(P) = m*P^e - P*10^l increases for P > 1000 (m*e*P^(e-1) > 10^l as l <= 3 here)
        while P < 10**L and m * P**e - P * 10**l <= R:
            if m * P**e == int(f"{c}{P}{e}"):
                sols.add(P)
            P += 1
        L += 1
    return sorted(sols)


def own_pseudo(M0: int, lmax: int) -> set[tuple[int, int, int]]:
    out = set()
    for e in range(1, 400):                          # m = 1: P^e == int(str(P)+str(e)); P | e, so P <= e
        for P in range(2, e + 1):
            if P**e == int(f"{P}{e}"):
                out.add((1, P, e))
    for m in range(2, M0 + 1):
        fac = own_factor(m)
        c = int("".join(str(p) + str(e) for p, e in fac))
        q = fac[-1][0]
        # e = 1: P*(m-10) = c*10^(L+1) + 1, every L, no window and no shortcut
        if m > 10:
            D = m - 10
            for L in range(1, lmax + 1):
                num = c * 10 ** (L + 1) + 1
                if num % D == 0:
                    P = num // D
                    if len(str(P)) == L and P > q:
                        assert m * P == int(f"{c}{P}1")
                        out.add((m, P, 1))
        # e >= 2: a solution has m*2^(e-1) <= m*P^(e-1) < (10c+2)*10^l
        e = 2
        while e < 1000:
            if m * 2 ** (e - 1) < (10 * c + 2) * 10 ** len(str(e)):
                for P in own_solve_ge2(m, c, q, e):
                    out.add((m, P, e))
            elif e > 40:
                break
            e += 1
    return out


def folder_pseudo(S, M0: int, lmax: int) -> tuple[set[tuple[int, int, int]], dict]:
    keep = S.is_prime
    S.is_prime = lambda n: True
    try:
        res = S.scan(M0, lmax)
    finally:
        S.is_prime = keep
    return {(w["m"], w["P"], w["e"]) for w in res["witnesses"]}, res


def _mr_composite(S, n: int) -> str:
    try:
        return "prime?" if S.is_prime(n) else "proved composite"
    except ValueError:
        return "probable prime (the run would stop)"


def main() -> int:
    co = Path(sys.argv[1])
    M0 = int(sys.argv[2]) if len(sys.argv) > 2 else 3000
    src = co / "problems/a067599_fixed_point/search.py"
    S = load(src, "folder_search")
    ok = True
    if len(sys.argv) > 3 and sys.argv[3] == "scanonly":
        # the folder's scan over m <= M0 with the primality test off: every integer solution it meets
        t = time.time()
        fp, res = folder_pseudo(S, M0, 400)
        print(f"scan({M0}, 400) with primality off: {len(fp)} integer solutions ({time.time() - t:.0f} s); e1_candidates {res['e1_candidates']}, e2_pairs {res['e2_pairs']}")
        for w in sorted(fp):
            c = own_a(w[0]) if w[0] > 1 else 0
            good = w[0] * w[1] ** w[2] == int(f"{c}{w[1]}{w[2]}") if w[0] > 1 else w[1] ** w[2] == int(f"{w[1]}{w[2]}")
            print(f"  m = {w[0]}, e = {w[2]}, P has {len(str(w[1]))} digits, equation holds: {good}, P passes the folder's is_prime: {S.is_prime(w[1]) if w[1] < S.MR_LIMIT else 'above the limit: ' + str(_mr_composite(S, w[1]))}")
        return 0

    # 1. the definition
    vals = {2: 21, 6: 2131, 24: 2331, 31: 311, 177147: 311, 2401: 74, 32: 25, 2592: 2534}
    p1 = all(own_a(n) == v and S.a(n) == v for n, v in vals.items())
    print(f"1. a(n) own and folder on {len(vals)} hand values: {p1}")
    ok &= p1

    # 2. the reduction identity, every n <= N1; and no fixed point there; m <= n/3 when m >= 2
    t = time.time()
    N1 = 200000
    bad = fixed = 0
    for n in range(2, N1 + 1):
        fac = own_factor(n)
        P, e = fac[-1]
        m = n // P**e
        L, l = len(str(P)), len(str(e))
        an = int("".join(str(p) + str(x) for p, x in fac))
        if m == 1:
            rhs = P * 10**l + e
        else:
            rhs = own_a(m) * 10 ** (L + l) + P * 10**l + e
            if 3 * m > n:
                bad += 1
        if an != rhs:
            bad += 1
        if an == n:
            fixed += 1
    print(f"2. a(n) = c*10^(L+l) + P*10^l + e (or P*10^l + e) for every n in 2..{N1}: failures {bad}; fixed points {fixed} ({time.time() - t:.0f} s)")
    ok &= bad == 0 and fixed == 0

    # 3. pseudo fixed points in a box by plain enumeration from the strings
    t = time.time()
    MB, PB = min(M0, 1500), 1500
    box = set()
    for m in range(1, MB + 1):
        if m == 1:
            cs, q = "", 1
        else:
            fac = own_factor(m)
            cs, q = "".join(str(p) + str(e) for p, e in fac), fac[-1][0]
        for P in range(q + 1, PB + 1):
            lim = 10 ** (len(cs) + len(str(P)) + 3)   # the right side is below this for e <= 999
            v, e = m * P, 1
            while v < lim and e <= 999:
                if v == int(f"{cs}{P}{e}"):
                    box.add((m, P, e))
                v *= P
                e += 1
    fp, res = folder_pseudo(S, M0, 400)
    fbox = {w for w in fp if w[0] <= MB and w[1] <= PB}
    print(f"3. pseudo fixed points with m <= {MB}, P <= {PB} by enumeration: {sorted(box)}; folder scan (primality off) in the box: {sorted(fbox)}; equal: {box == fbox} ({time.time() - t:.0f} s)")
    ok &= box == fbox and len(box) > 0

    # 4. the e >= 2 solver on planted equations m*P^e = c*10^(L+l) + P*10^l + e
    t = time.time()
    rnd = random.Random(67599)
    n4 = bad4 = edge = 0
    for _ in range(4000):
        e = rnd.choice([2, 2, 2, 3, 3, 4, 5, 7, 10, 11, 13])
        L = rnd.randint(1, 14)
        P = rnd.randint(max(2, 10 ** (L - 1)), 10**L - 1)
        while P % 2 == 0 or P % 5 == 0:      # P prime to 10, so that m can be solved for
            P += 1
        if P >= 10**L:
            continue
        l = len(str(e))
        X = 10 ** (L + l)
        m = (P * 10**l + e) * pow(P**e, -1, X) % X + rnd.randint(0, 3) * X
        if m < 2:
            m += X
        c = (m * P**e - P * 10**l - e) // X
        assert c * X + P * 10**l + e == m * P**e and c >= 0
        if c < 1:
            continue
        for q in (1, P - 1, rnd.randint(1, P - 1), P, P + rnd.randint(1, 50)):   # q >= P: P must not be returned
            got = S.solve_e_ge2(m, c, q, e)
            want = own_solve_ge2(m, c, q, e)
            n4 += 1
            edge += q == P - 1
            if got != want or (P in got) != (q < P):
                bad4 += 1
    print(f"4. solve_e_ge2 on {n4} planted equations ({edge} with the root at the lower end q + 1): differences from the own solver {bad4} ({time.time() - t:.0f} s)")
    ok &= bad4 == 0 and n4 > 1000

    # 5. the whole scan (primality off) against the own solver
    t = time.time()
    op = own_pseudo(M0, 400)
    print(f"5. scan({M0}, 400) with primality off: {len(fp)} pseudo fixed points; own solver: {len(op)}; equal: {fp == op}")
    for w in sorted(op):
        print(f"     m = {w[0]}, e = {w[2]}, P has {len(str(w[1]))} digits" + (f" (P = {w[1]})" if w[1] < 10**12 else ""))
    res2 = S.scan(M0, 400)
    print(f"   scan({M0}, 400) as it is: witnesses {res2['witnesses']}, e1_candidates {res2['e1_candidates']}, e2_pairs {res2['e2_pairs']} ({time.time() - t:.0f} s)")
    ok &= fp == op and res2["witnesses"] == []

    # 6. the primality test
    from sympy import isprime

    bad6 = sum(1 for n in range(0, 200000) if S.is_prime(n) != isprime(n))
    for _ in range(3000):
        n = rnd.randrange(10**6, S.MR_LIMIT) | 1
        bad6 += S.is_prime(n) != isprime(n)
    big_prime = 2**89 - 1
    try:
        S.is_prime(big_prime)
        raised = False
    except ValueError:
        raised = True
    comp = S.is_prime((2**89 - 1) * (2**61 - 1))      # composite, no small factor: a base must prove it
    print(f"6. is_prime against sympy on 0..199999 and 3000 random odd numbers below the limit: differences {bad6}; a prime above the limit raises: {raised}; a large composite returns {comp}")
    ok &= bad6 == 0 and raised and comp is False

    # 7. wrong variants of search.py must be caught by parts 3 to 5
    text = src.read_text()
    variants = [
        ("the e = 1 window cut to D <= 30c", "if 10 * c < D <= 100 * c + 1 and D % 2 and D % 5:", "if 10 * c < D <= 30 * c and D % 2 and D % 5:"),
        ("the stop rule for e made too strict", "while m * (q + 1) ** (e - 1) <= (10 * c + 2) * 10 * e:", "while m * (q + 1) ** (e - 1) <= (c + 2) * e:"),
        ("a root at an end of the range dropped", "if lo <= hi and g(lo) <= 0 <= g(hi):", "if lo <= hi and g(lo) < 0 < g(hi):"),
        ("the first digit length skipped", "L = len(str(q + 1))\n", "L = len(str(q + 1)) + 1\n"),
        ("the residue 10^(L+1) mod D not advanced", "                t = t * 10 % D\n", "                t = t * 1 % D\n"),
    ]
    for what, old, new in variants:
        assert text.count(old) == 1, old
        vp = Path(__file__).with_name("variant_search.py")
        vp.write_text(text.replace(old, new))
        V = load(vp, "variant_search")
        vfp, _ = folder_pseudo(V, M0, 400)
        caught = vfp != op
        if not caught:
            for q, m, c, e, P in ((8, 32, 25, 2, 9), (2, 32, 25, 2, 9)):
                if V.solve_e_ge2(m, c, q, e) != own_solve_ge2(m, c, q, e):
                    caught = True
        print(f"7. wrong variant ({what}): caught {caught}")
        ok &= caught
        vp.unlink()
    print("RESULT:", "all parts passed" if ok else "A PART FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
