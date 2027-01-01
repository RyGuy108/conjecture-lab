"""Reviewer's program for the CHANGED sentences of problems/even_shift_rado_numbers/PROOF.md (review of a change).

Imports nothing from problems/. Whole numbers only. Prints a count of checks; exit code 1 on any failure.

What the changed text says, and how each part is tested here (equation a x + b y = z, s = a + b,
N = a s (s-1) + b, g = gcd(a, b), a = g a', b = g b'; Z = colour 0, O = colour 1, c = least element of O):

 part 1  Section 5, the new ranges.  The walks of cases B and C are carried out step by step.  At every use of
         GS, L1 and L2' the two triples of the rule are written down and it is tested from them (not from the
         proof's inequalities) that all entries are in [1, N], and that the element the rule starts from is at
         most a(s-1) + 1.  Then the proof's own chain of inequalities is compared with that.
 part 2  Case B: for gcd(a, b) = 1 every n > a b is a X + b Y with X, Y >= 1 (and n = a b is not).
 part 3  Section 4: (a-1) c >= (a'-1)(b'+1) >= (a'-1)(b'-1) = conductor of <a', b'>; the dropped remark
         "(equality throughout when a' = 1)" was false.
 part 4  Section 6: at every use of ZB-down and ZA-down the values reached (w - b, w - a) are >= 1, and the three
         least values are a^2 + a, a c, a s + a.
 part 5  The rules GS, L1, L2, L2', ZB-down, ZA-down as implications about real colourings: every colouring of
         [1, n] without a monochromatic triple and with chi(1) = 0 is listed for small (a, b) and n, and each
         rule is tested on it with n in place of N.
 part 6  Case I against Claim 3.1 of Guo and Sun (arXiv:math/0601409, Section 3): its walk, step by step, fits
         into [1, N] for the smaller N of this problem and gives s c in O for every 3 <= c <= a.
 wrong variants (must fail, and the program checks that they do): GS at w = a(s-1) + 1 for a = 1; L2' with v far
         above the bound; "every n >= a b is a X + b Y"; one ZB-down step more than the proof takes; GS with
         w + a + 1 in place of w + a; ZB-down without "u + a in Z".
"""

import sys
from math import gcd

CHECKS = 0
FAIL = []


def ok(cond: bool, what: str) -> None:
    global CHECKS
    CHECKS += 1
    if not cond:
        FAIL.append(what)
        if len(FAIL) <= 20:
            print("FAIL:", what)


def pairs(bmax: int):
    for b in range(2, bmax + 1):
        for a in range(2, b + 1):
            if (a + b) % 2 == 0:
                yield a, b


def in_range(n: int, *entries: int) -> bool:
    return all(1 <= e <= n for e in entries)


# ---------------------------------------------------------------- part 1
def gs_step(a, b, s, n, w):
    """GS: w in O -> w + a in O, from the triples (s, w, z) and (a, w + a, z). Returns True if all entries fit."""
    z = a * s + b * w
    return a * a + b * (w + a) == z and in_range(n, s, w, z, a, w + a)


def l1_step(a, b, a1, b1, n, c, u):
    """L1: u in O -> u + b' in O, from (u, c, z) and (u + b', c - a', z)."""
    z = a * u + b * c
    return a * (u + b1) + b * (c - a1) == z and in_range(n, u, c, z, u + b1, c - a1)


def l2p_step(a, b, a1, b1, n, uc, v):
    """L2': v in O -> v + a' in O, from (uc, v, z) and (uc - b', v + a', z)."""
    z = a * uc + b * v
    return a * (uc - b1) + b * (v + a1) == z and in_range(n, uc, v, z, uc - b1, v + a1)


def part1(bmax: int) -> dict:
    stats = {"caseB": 0, "caseC": 0, "steps": 0, "wrong_bound_hits": 0, "wrong_lift_hits": 0}
    for a, b in pairs(bmax):
        s = a + b
        n = a * s * (s - 1) + b
        g = gcd(a, b)
        a1, b1 = a // g, b // g
        top = a * (s - 1) + 1
        # the proof's chain of inequalities, as printed
        ok(n == a * a * (s - 1) + a * b * (s - 1) + b, f"N identity {a},{b}")
        ok(a <= b and b1 <= b <= a * (s - 1), f"b' <= b <= a(s-1) {a},{b}")
        ok(a * a * (s - 1) + a + b * b1 <= n, f"L1 chain {a},{b}")
        ok(a * (b - 1) + a * b * (s - 1) + b <= n and b - 1 <= a * (s - 1), f"L2' chain {a},{b}")
        ok(s <= a * (s - 1) and a * s + b * top <= n, f"GS range {a},{b}")
        # wrong variant: the reason given, s <= a(s-1), is false for a = 1, and there GS does not fit at
        # w = a(s-1) + 1 (the theorem is for a >= 2 only)
        s_1 = 1 + b
        n_1 = s_1 * (s_1 - 1) + b
        if not gs_step(1, b, s_1, n_1, (s_1 - 1) + 1):
            stats["wrong_bound_hits"] += 1
        for c in range(a + 1, b1 + 1):  # cases B and C: a < c <= b' (all c, odd or even)
            if c > s - 1:
                continue
            # --- GS from c: c, c + a, c + 2a, ... (used to reach p, u, b)
            if g == 1:
                stats["caseB"] += 1
                ok(a1 <= c - 1, "L1 hypothesis a' <= c-1")
                # closure from s by steps a (GS) and b (L1), every start <= top, target <= top
                reach = [False] * (top + 1)
                reach[s] = True
                for u in range(s, top + 1):
                    if not reach[u]:
                        continue
                    if u + a <= top:
                        ok(gs_step(a, b, s, n, u), f"GS step fits {a},{b},c={c},u={u}")
                        stats["steps"] += 1
                        reach[u + a] = True
                    if u + b <= top:
                        ok(l1_step(a, b, a1, b1, n, c, u), f"L1 step fits {a},{b},c={c},u={u}")
                        stats["steps"] += 1
                        reach[u + b] = True
                for x in range(a * b + 1, top + 1):
                    ok(reach[x], f"(ab, a(s-1)+1] in O: {a},{b},c={c},x={x}")
                if (c - b) % a != 0:
                    cand = [p for p in range(b + 1, b + a) if (p - c) % a == 0]
                    ok(len(cand) == 1, "one p in [b+1, b+a-1]")
                    p = cand[0]
                    k = (p - c) // a
                    ok(k >= 1 and p <= s - 1, "k >= 1 and p <= s-1")
                    for w in range(c, p, a):
                        ok(w <= top and gs_step(a, b, s, n, w), f"GS from c {a},{b},c={c},w={w}")
                        stats["steps"] += 1
                    ok(a * b < a * p <= top and a * p + 1 <= top, "a p, a p + 1 in (ab, top]")
                    # F-step entries
                    ok(a * (a * p) + b * (a * p + 1) == a * s * p + b <= n and s * p <= n, "F-step")
                else:
                    k = (b - c) // a
                    ok(k >= 0, "k >= 0")
                    for w in range(c, b, a):
                        ok(w <= top and gs_step(a, b, s, n, w), "GS from c to b")
                        stats["steps"] += 1
                    for u in range(b, a * b, b):
                        ok(u <= top and l1_step(a, b, a1, b1, n, c, u), f"L1 b -> ab {a},{b},c={c},u={u}")
                        stats["steps"] += 1
                    ok(a * b + 1 <= top and b <= s - 1, "ab + 1 <= top, p = b <= s-1")
                    ok(a * (a * b) + b * (a * b + 1) == a * s * b + b <= n, "F-step p = b")
            else:
                stats["caseC"] += 1
                cand = [u for u in range(b1 + 1, b1 + c) if (u - c) % a == 0]
                ok(len(cand) >= 1, "u = c + k a exists in [b'+1, b'+c-1]")
                p = c + b1
                ok(p <= 2 * b1 <= b <= s - 1, "p <= 2b' <= b <= s-1")
                ok(a * p - c == (a - 1) * c + a * b1 >= (a1 - 1) * (b1 - 1), "a p - c >= conductor")
                for uc in cand:  # every admissible u, not only one
                    ok((uc - c) // a >= 1 and 1 <= uc - b1 <= c - 1, "k >= 1, u - b' in [1, c-1]")
                    ok(uc <= b1 + c - 1 <= 2 * b1 - 1 <= b - 1, "u <= b'+c-1 <= 2b'-1 <= b-1")
                    for w in range(c, uc, a):
                        ok(w <= top and gs_step(a, b, s, n, w), "GS from c to u")
                        stats["steps"] += 1
                    # closure from c by steps a' (L2') and b' (L1) up to a p + 1
                    lim = a * p + 1
                    ok(lim <= top, "a p + 1 <= a(s-1) + 1")
                    reach = [False] * (lim + 1)
                    reach[c] = True
                    for v in range(c, lim + 1):
                        if not reach[v]:
                            continue
                        if v + a1 <= lim:
                            ok(l2p_step(a, b, a1, b1, n, uc, v), f"L2' fits {a},{b},c={c},u={uc},v={v}")
                            stats["steps"] += 1
                            reach[v + a1] = True
                        if v + b1 <= lim:
                            ok(l1_step(a, b, a1, b1, n, c, v), f"L1 fits {a},{b},c={c},v={v}")
                            stats["steps"] += 1
                            reach[v + b1] = True
                    ok(reach[p] and reach[a * p] and reach[a * p + 1], f"p, ap, ap+1 reached {a},{b},c={c}")
                    # wrong variant: L2' with an element above the bound used as v
                    if not l2p_step(a, b, a1, b1, n, uc, top + a * (s - 1)):
                        stats["wrong_lift_hits"] += 1
                ok(a * (a * p) + b * (a * p + 1) == a * s * p + b <= n, "F-step p = c + b'")
    return stats


# ---------------------------------------------------------------- part 2
def part2(amax: int) -> int:
    bad_at_ab = 0
    for a in range(2, amax + 1):
        for b in range(a, amax + 1):
            if gcd(a, b) != 1:
                continue
            lim = 2 * a * b + a + b
            rep = [False] * (lim + 1)
            for x in range(1, lim // a + 1):
                for y in range(1, (lim - a * x) // b + 1):
                    rep[a * x + b * y] = True
            for m in range(a * b + 1, lim + 1):
                ok(rep[m], f"{m} = {a}X + {b}Y with X, Y >= 1")
            if not rep[a * b]:
                bad_at_ab += 1  # the wrong variant "every n >= ab" fails here
    return bad_at_ab


# ---------------------------------------------------------------- part 3
def part3(bmax: int) -> int:
    strict = 0
    for a, b in pairs(bmax):
        g = gcd(a, b)
        a1, b1 = a // g, b // g
        cond = (a1 - 1) * (b1 - 1)
        lim = cond + a1 * b1 + 2
        rep = [False] * (lim + 1)
        for x in range(0, lim // a1 + 1):
            for y in range(0, (lim - a1 * x) // b1 + 1):
                rep[a1 * x + b1 * y] = True
        ok(all(rep[cond:]), f"every m >= (a'-1)(b'-1) is in <a',b'> {a},{b}")
        ok(cond == 0 or not rep[cond - 1], "conductor is sharp")
        for c in range(b1 + 1, a + b):  # case A: c > b'
            ok((a - 1) * c >= (a1 - 1) * (b1 + 1) >= cond, f"section 4 chain {a},{b},c={c}")
            if a1 == 1 and (a - 1) * c > (a1 - 1) * (b1 + 1):
                strict += 1  # "equality throughout when a' = 1" would be false here
    return strict


# ---------------------------------------------------------------- part 4
def part4(bmax: int) -> dict:
    st = {"uses": 0, "one_more_step_nonpositive": 0}
    for a, b in pairs(bmax):
        if a < 3:
            continue
        s = a + b
        n = a * s * (s - 1) + b
        for c in range(3, a + 1):
            # II.2: ZB-down from s(a+1), a + 1 times, with u2 = (c-1) a
            w = s * (a + 1)
            u2 = (c - 1) * a
            low = w
            for _ in range(a + 1):
                ok(a * w + b * u2 <= n, f"II.2 ZB range {a},{b},c={c},w={w}")
                ok(w - b >= 1, "II.2 ZB w - b >= 1")
                # the two triples of ZB-down
                z = a * w + b * u2
                ok(a * (w - b) + b * (u2 + a) == z and in_range(n, w, u2, z, w - b, u2 + a), "ZB triples")
                w -= b
                low = min(low, w)
                st["uses"] += 1
            ok(w == a * a + a and low == a * a + a, "least value reached by ZB-down in II.2 is a^2 + a")
            if w - b < 1:
                st["one_more_step_nonpositive"] += 1
            # II.2: ZA-down from a^2 + a down to a c, with u1 = k b, 1 <= k <= a + c - 1
            for k in (1, a + c - 1):
                u1 = k * b
                w = a * a + a
                low = w
                for _ in range(a + 1 - c):
                    ok(a * u1 + b * w <= n, f"II.2 ZA range {a},{b},c={c},k={k},w={w}")
                    ok(w - a >= 1, "II.2 ZA w - a >= 1")
                    z = a * u1 + b * w
                    ok(a * (u1 + b) + b * (w - a) == z and in_range(n, u1, w, z, u1 + b, w - a), "ZA triples")
                    w -= a
                    low = min(low, w)
                    st["uses"] += 1
                ok(w == a * c and low == a * c, "least value reached by ZA-down is a c")
            ok(a + 1 - c >= 1, "a + 1 - c >= 1 steps")
            # II.3b: one ZB-down step from s(a+1); the value reached is a s + a
            ok(s * (a + 1) - b == a * s + a >= 1, "II.3b value a s + a")
            st["uses"] += 1
    return st


# ---------------------------------------------------------------- part 5
def part5(cases, node_cap: int) -> dict:
    st = {"colourings": 0, "rule_uses": 0, "zb_guard_needed": 0, "za_guard_needed": 0, "gs_wrong_fails": 0, "zb_wrong_fails": 0}
    for a, b, nmax in cases:
        s = a + b
        g = gcd(a, b)
        a1, b1 = a // g, b // g
        chi = [None] * (nmax + 1)
        nodes = 0

        def mono_at(z: int) -> bool:
            # is there a monochromatic triple whose largest entry is z (all entries <= z coloured)?
            for x in range(1, (z - b) // a + 1):
                r = z - a * x
                if r % b == 0:
                    y = r // b
                    if chi[x] == chi[y] == chi[z]:
                        return True
            return False

        def test_rules(n: int) -> None:
            o = [i for i in range(1, n + 1) if chi[i] == 1]
            if not o:
                return
            c = o[0]
            oset = set(o)
            a_in_z = a <= n and chi[a] == 0
            for u in o:
                # L1
                if a1 <= c - 1 and a * u + b * c <= n:
                    ok(chi[u + b1] == 1, f"L1 on a colouring {a},{b},n={n}")
                    st["rule_uses"] += 1
                # L2
                if b1 <= c - 1 and a * c + b * u <= n:
                    ok(chi[u + a1] == 1, f"L2 on a colouring {a},{b},n={n}")
                    st["rule_uses"] += 1
                # GS
                if a * s + b * u <= n:
                    if a_in_z:
                        ok(chi[u + a] == 1, f"GS on a colouring {a},{b},n={n}")
                        st["rule_uses"] += 1
                    if u + a + 1 <= n and chi[u + a + 1] != 1:
                        st["gs_wrong_fails"] += 1  # wrong variant: "w + a + 1 in O" is false
                # step b of Claim 3.1 (Lemma 2.1(ii) with k = u = b, l = a): b in Z, u in O -> u + b in O
                if b <= n and chi[b] == 0 and a * u + b * s <= n:
                    ok(chi[u + b] == 1, f"step b on a colouring {a},{b},n={n}")
                    st["rule_uses"] += 1
                # L2': u with u - b' in [1, c-1]
                if 1 <= u - b1 <= c - 1:
                    for v in o:
                        if a * u + b * v <= n:
                            ok(chi[v + a1] == 1, f"L2' on a colouring {a},{b},n={n}")
                            st["rule_uses"] += 1
                # ZB-down and ZA-down
                if u + a <= n and chi[u + a] == 1:
                    for w in o:  # wrong variant: ZB-down without "u + a in Z"
                        if a * w + b * u <= n and w - b >= 1 and (w - b) not in oset:
                            st["zb_wrong_fails"] += 1
                if u + a <= n and chi[u + a] == 0:
                    for w in o:
                        if a * w + b * u <= n:
                            if w - b >= 1:
                                ok((w - b) in oset, f"ZB-down on a colouring {a},{b},n={n}")
                                st["rule_uses"] += 1
                            else:
                                st["zb_guard_needed"] += 1
                if u + b <= n and chi[u + b] == 0:
                    for w in o:
                        if a * u + b * w <= n:
                            if w - a >= 1:
                                ok((w - a) in oset, f"ZA-down on a colouring {a},{b},n={n}")
                                st["rule_uses"] += 1
                            else:
                                st["za_guard_needed"] += 1

        def rec(z: int) -> None:
            nonlocal nodes
            if nodes >= node_cap:
                return
            for col in (0, 1):
                if z == 1 and col == 1:
                    continue
                chi[z] = col
                if not mono_at(z):
                    nodes += 1
                    st["colourings"] += 1
                    test_rules(z)
                    if z < nmax:
                        rec(z + 1)
                chi[z] = None

        rec(1)
    return st


# ---------------------------------------------------------------- part 6
def part6(bmax: int) -> dict:
    """Case I of the proof (a, b in Z, 3 <= c <= a) against Claim 3.1 of Guo and Sun: chi(a i + b j) = 1 for all
    i, j in [1, a].  Their proof walks from s by steps a (Lemma 2.1(ii) with k = u = a, l = b; this is the rule GS
    of PROOF.md, section 5) and then by steps b (Lemma 2.1(ii) with k = u = b, l = a).  Here each step is written
    as its two triples and it is tested that all entries fit into [1, N] for N = a s (s-1) + b."""
    st = {"pairs": 0, "steps": 0, "c": 0}
    for a, b in pairs(bmax):
        if a < 3:
            continue
        s = a + b
        n = a * s * (s - 1) + b
        st["pairs"] += 1
        for i in range(1, a + 1):
            w = a * i + b  # reached from s by i - 1 steps a
            if i < a:
                ok(gs_step(a, b, s, n, w), f"Claim 3.1 step a {a},{b},w={w}")
                st["steps"] += 1
            for j in range(1, a):
                u = a * i + b * j  # in O; step b: (u, s, z) in Z, then (u + b, b, z) with b in Z
                z = a * u + b * s
                ok(a * (u + b) + b * b == z and in_range(n, u, s, z, u + b, b), f"Claim 3.1 step b {a},{b},u={u}")
                st["steps"] += 1
        # the two ranges as Guo and Sun state them, with N in place of n
        ok(b * (a * a + b) + a * a <= n, "v + (i-1)a <= a^2 + b <= (N - a^2)/b")
        ok(a * (a * a + a * b) + b * b <= n, "a i + b j <= a^2 + a b <= (N - b^2)/a")
        for c in range(3, a + 1):
            # i = j = c gives s c in O, and (c, c, s c) gives s c in Z when c is the least element of O
            ok(a * c + b * c == s * c <= n, "s c = a c + b c is in [1, N]")
            st["c"] += 1
    return st


def main() -> int:
    fast = "--wide" not in sys.argv  # the default run is the short one; --wide takes much longer
    bmax = 30 if fast else 44
    s1 = part1(bmax)
    print(f"part 1: cases B {s1['caseB']}, cases C {s1['caseC']}, rule steps replayed {s1['steps']} (b <= {bmax})")
    ok(s1["caseB"] > 0 and s1["caseC"] > 0 and s1["steps"] > 0, "part 1 reached both cases")
    ok(s1["wrong_bound_hits"] > 0, "wrong variant (GS at a(s-1)+1 for a = 1) must fail somewhere")
    ok(s1["wrong_lift_hits"] > 0, "wrong variant (L2' far beyond the bound) must fail somewhere")
    print(f"        wrong variants refused: GS at a(s-1)+1 with a = 1 in {s1['wrong_bound_hits']} pairs, "
          f"L2' beyond the bound in {s1['wrong_lift_hits']} cases")
    w2 = part2(40 if fast else 60)
    ok(w2 > 0, "wrong variant (n = ab representable) must fail")
    print(f"part 2: every n in (ab, 2ab + a + b] is aX + bY with X, Y >= 1; n = ab is not, in {w2} coprime pairs")
    w3 = part3(40)
    ok(w3 > 0, "the dropped remark must be false somewhere")
    print(f"part 3: section 4 chain holds; 'equality throughout when a' = 1' is false in {w3} cases")
    s4 = part4(40 if fast else 60)
    ok(s4["one_more_step_nonpositive"] > 0, "one more ZB-down step would leave [1, N] for some pair")
    print(f"part 4: {s4['uses']} uses of ZB-down and ZA-down, every value reached >= 1; one step more would be "
          f"<= 0 in {s4['one_more_step_nonpositive']} cases")
    cases = [(2, 2, 26), (2, 4, 40), (3, 3, 40), (2, 6, 40), (3, 5, 44), (4, 4, 44), (3, 7, 44), (4, 6, 44)]
    s5 = part5(cases, 50_000 if fast else 400_000)
    ok(s5["rule_uses"] > 0, "part 5 used the rules")
    ok(s5["gs_wrong_fails"] > 0, "wrong variant (GS with w + a + 1 in place of w + a) must fail")
    ok(s5["zb_wrong_fails"] > 0, "wrong variant (ZB-down without u + a in Z) must fail")
    ok(s5["zb_guard_needed"] + s5["za_guard_needed"] > 0, "the guard w - b >= 1 / w - a >= 1 is met in general")
    print(f"part 5: {s5['colourings']} colourings without monochromatic triple, {s5['rule_uses']} rule uses; "
          f"wrong GS (w + a + 1) fails {s5['gs_wrong_fails']} times, ZB-down without 'u + a in Z' fails {s5['zb_wrong_fails']} times; guard w-b>=1 needed {s5['zb_guard_needed']} "
          f"times, w-a>=1 needed {s5['za_guard_needed']} times")
    s6 = part6(40 if fast else 60)
    ok(s6["steps"] > 0 and s6["c"] > 0, "part 6 ran")
    print(f"part 6: Claim 3.1 of Guo and Sun replayed for N: {s6['pairs']} pairs, {s6['steps']} steps, all inside "
          f"[1, N]; it gives s c in O for each of the {s6['c']} cases 3 <= c <= a (Case I)")
    print(f"checks: {CHECKS}, failures: {len(FAIL)}")
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main())
