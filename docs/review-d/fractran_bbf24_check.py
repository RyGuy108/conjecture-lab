"""Separate check for problems/fractran_bbf24 (review by account D).

Own code, exact integers only, nothing imported from problems/.  Reads the record
(result.json, or the path given as the first argument) as DATA only.

Program P = [14/15, 1/66, 9/2, 121/3, 5/7, 10/11]; registers (a, b, c, d, e) are the
exponents of (2, 3, 5, 7, 11); S(n, e) = 2 * 5^n * 11^e = (1, 0, n, 0, e).

What is checked, and by which method:
 1. SEMANTICS  integer simulator (first fraction whose product is an integer) against an
    exponent-vector simulator, step by step.
 2. MY MAP     a closed form F(n, e), T(n, e) written from my own hand derivation
    (parity; A0, E0; R = min(A0 // 3, E0 // 2); six tail shapes), against plain
    simulation on a full box 0 <= n, e < BOX (end state and exact step count).
 3. MY CASES   15 parametric cases generated here from that derivation; each trace is
    proved for ALL parameter values by my own symbolic engine.  Method (differs from the
    record's two-endpoint substitution): inside a block repeated K times every register
    moves by a constant per iteration, so each guard is checked at the one end where it
    is tightest, and "f >= 0 whenever params >= 0 and K >= 1" is certified by a Farkas
    multiplier: f = c + sum(mu_p * p) + lam * (K - 1) with c, mu_p, lam >= 0 (exact
    rationals).  The induction that turns "the block fires at v + j*D for 0 <= j < K"
    into "K repeats take v to v + K*D" is the loop lemma written out in the review.
 4. RECORD     the record's cases are run through the same engine, and are shown to be
    the same 15 sets with the same end forms, step forms and expanded rule sequences as
    mine (affine forms that agree on a grid 0..3 in each parameter are identical).
 5. COVERAGE   (a) my own argument: (R, A, E) -> (A + 3R, E + 2R) is a bijection from
    {A <= 2 or E <= 1} onto N^2 (proof in the review); the code checks on the box that
    the case given by that formula is the only one of the 15 containing (n, e).
    (b) the record's split tree is re-walked: split kinds exhaustive by construction,
    leaf count, every leaf inside a case by an explicit nonnegative substitution.
 6. HALTING    the two halting cases are exactly {(3y+1, y+1)} = {3e = n+2}.
 7. MOD 7      q(n, e) = e - n(n+2) mod 7 is CONSERVED by every non-halting case (all
    residues of the parameters; stronger than the record's "the zero set is preserved"),
    so on the orbit of (1, 3) a halt needs n = 5 mod 7.
 8. WIKI       the bbchallenge wiki rules for this machine (page "Fractran", section
    "Size 24: Time Vampire", read 2026-12-22), in W(d, e) = 7^d 11^e, are the same map
    for n >= 1: S(n, e) corresponds to W(n-1, e+1).  Proved per case with the same
    engine, and compared on the box.  The wiki's simulated configuration is tested
    against the mod 7 quantity.
 9. RUN FROM 2 plain vector simulation from the start state 2, compared at every firing
    of 10/11 with F, T, the record's cases and the wiki rules, for MACRO macro steps.
10. ORBIT      F iterated from (1, 3): the record's orbit entry (iterations, final n, e
    and step count) is recomputed.

Usage:  python3 docs/review-d/fractran_bbf24_check.py [result.json] [--box B] [--macro N]
Exit 0 only if every check passes.
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from itertools import product
from pathlib import Path

PROGRAM_TEXT = "[14/15, 1/66, 9/2, 121/3, 5/7, 10/11]"
FRACTIONS = [(14, 15), (1, 66), (9, 2), (121, 3), (5, 7), (10, 11)]
BASE = (2, 3, 5, 7, 11)


def vp(x: int, p: int) -> int:
    k = 0
    while x % p == 0:
        x //= p
        k += 1
    return k


DEN = [tuple(vp(q, p) for p in BASE) for _, q in FRACTIONS]
NUM = [tuple(vp(a, p) for p in BASE) for a, _ in FRACTIONS]
NET = [tuple(x - y for x, y in zip(nu, de)) for nu, de in zip(NUM, DEN)]


class Fail(Exception):
    pass


def need(cond: bool, msg: str) -> None:
    if not cond:
        raise Fail(msg)


# ---------------------------------------------------------------------------- 1. semantics
def step_int(s: int):
    for i, (a, b) in enumerate(FRACTIONS):
        if (s * a) % b == 0:
            return i, s * a // b
    return None


def step_vec(v: tuple):
    for i in range(6):
        de = DEN[i]
        if v[0] >= de[0] and v[1] >= de[1] and v[2] >= de[2] and v[3] >= de[3] and v[4] >= de[4]:
            ne = NET[i]
            return i, (v[0] + ne[0], v[1] + ne[1], v[2] + ne[2], v[3] + ne[3], v[4] + ne[4])
    return None


def check_semantics() -> str:
    from math import gcd, prod
    for (a, b), nu, de in zip(FRACTIONS, NUM, DEN):
        need(gcd(a, b) == 1, "fraction not reduced")
        need(a == prod(p**k for p, k in zip(BASE, nu)), "numerator has a prime > 11")
        need(b == prod(p**k for p, k in zip(BASE, de)), "denominator has a prime > 11")
    s, v = 2, (1, 0, 0, 0, 0)
    for t in range(20000):
        ri, rv = step_int(s), step_vec(v)
        need(ri is not None and rv is not None and ri[0] == rv[0], f"simulators differ at step {t}")
        s, v = ri[1], rv[1]
        need(s == 2**v[0] * 3**v[1] * 5**v[2] * 7**v[3] * 11**v[4], "vector/integer mismatch")
    return "integer and vector simulators agree for 20000 steps from 2"


# ------------------------------------------------------------------------ 2. my closed form
def shape(n: int, e: int):
    """My derivation: (kind, R, A, E).  kind 'O0' has R = A = E = None."""
    if n % 2 == 0:
        a0, e0 = n // 2 + 1, e
    elif e >= 1:
        a0, e0 = (n - 1) // 2, e - 1
    else:
        return "O0", None, None, None
    r = min(a0 // 3, e0 // 2)
    return ("E" if n % 2 == 0 else "O"), r, a0 - 3 * r, e0 - 2 * r


def my_map(n: int, e: int):
    """(e', steps) with e' = None for a halt; steps = number of rule firings up to and
    including the next 10/11 (or up to the halt)."""
    kind, r, a, s = shape(n, e)
    m = n // 2
    if kind == "O0":
        # A m-times, 9/2, 14/15, then 9/2 (m+1) times, 121/3 (2m+3) times, 5/7 n times, 10/11
        return 4 * m + 5, 3 * m + 2 + (m + 1) + (2 * m + 3) + n + 1
    t = 3 * m + (3 if kind == "O" else 0) + 3 * r
    if a == 0:
        if s == 0:
            return None, t + n
        return s - 1, t + n + 1
    if a == 1:
        return s + 3, t + 3 + n + 1
    if a == 2:
        if s == 0:
            return 7, t + 6 + n + 1
        return s, t + 3 + n + 1
    if s == 0:
        return 4 * a - 1, t + a + 2 * a + n + 1
    return 4 * a - 7, t + 2 + (a - 2) + (2 * a - 3) + n + 1


def simulate_macro(n: int, e: int):
    """Plain simulation from S(n, e) to the next firing of rule 5 or to the halt."""
    v, t = (1, 0, n, 0, e), 0
    while True:
        r = step_vec(v)
        if r is None:
            return None, t, v
        t += 1
        v = r[1]
        if r[0] == 5:
            return v, t, v


def check_box(box: int) -> str:
    halts = 0
    for n in range(box):
        for e in range(box):
            got, t, last = simulate_macro(n, e)
            e2, steps = my_map(n, e)
            need(t == steps, f"step count differs at {(n, e)}: sim {t}, formula {steps}")
            if e2 is None:
                need(got is None, f"formula says halt at {(n, e)}, simulation does not")
                need(last == (0, 0, n, 0, 0), f"halting state at {(n, e)} is {last}")
                need(n % 3 == 1 and 3 * e == n + 2, "halt off the line")
                halts += 1
            else:
                need(got == (1, 0, n + 1, 0, e2), f"end state differs at {(n, e)}")
                need(not (3 * e == n + 2), "non-halt on the line")
    return f"closed form F, T equals plain simulation on 0 <= n, e < {box} ({halts} halting points, all on 3e = n+2)"


# ------------------------------------------------------------------- 3. symbolic engine
# affine form: dict param -> int, constant under key "".
def A(text_or_dict) -> dict:
    if isinstance(text_or_dict, dict):
        out = {}
        for k, v in text_or_dict.items():
            need(isinstance(k, str) and type(v) is int, "bad affine form in record")
            out["" if k == "1" else k] = v
        return {k: v for k, v in out.items() if v}
    need(type(text_or_dict) is int, "bad constant")
    return {"": text_or_dict} if text_or_dict else {}


def lin(*terms) -> dict:
    """lin((coef, form), ...) = sum coef * form."""
    out: dict = {}
    for c, f in terms:
        for k, v in f.items():
            out[k] = out.get(k, 0) + c * v
    return {k: v for k, v in out.items() if v}


def nonneg_given(f: dict, K: dict | None) -> bool:
    """Certificate that f >= 0 for all params >= 0 (and K >= 1 if K is given)."""
    c0 = f.get("", 0)
    if K is None or K.get("", 0) >= 1:
        return c0 >= 0 and all(v >= 0 for k, v in f.items() if k)
    # K has constant 0: f - lam*(K-1) must have constant c0 + lam >= 0 and coefficients
    # f_p - lam*K_p >= 0, with lam >= 0.
    lam_lo = Fraction(max(0, -c0))
    lam_hi = None
    for p in set(f) | set(K):
        if not p:
            continue
        kp, fp = K.get(p, 0), f.get(p, 0)
        if kp == 0:
            if fp < 0:
                return False
        else:
            bound = Fraction(fp, kp)
            lam_hi = bound if lam_hi is None else min(lam_hi, bound)
    if lam_hi is None:          # K is identically 0: the hypothesis K >= 1 never holds
        return True
    return lam_lo <= lam_hi


def run_symbolic(n: dict, e: dict, trace: list):
    """Prove the trace is the exact run from S(n, e) for all parameter values.
    Returns (final state forms, step count form).  Raises Fail otherwise."""
    for f in (n, e):
        need(nonneg_given(f, None), "n or e form can be negative")
    state = [A(1), A(0), dict(n), A(0), dict(e)]
    steps: dict = {}
    for blk, kraw in trace:
        K = A(kraw)
        need(isinstance(blk, list) and blk and all(type(r) is int and 0 <= r < 6 for r in blk),
             "bad block")
        need(all(v >= 0 for v in K.values()), "repeat count can be negative")
        D = [sum(NET[r][x] for r in blk) for x in range(5)]
        off = [0, 0, 0, 0, 0]
        for r in blk:
            # value of register x before this step in iteration j: state[x] + off[x] + j*D[x]
            def at(x: int, tight_low: bool) -> dict:
                """The form at the iteration where the register is smallest (tight_low)
                or largest."""
                first = lin((1, state[x]), (1, A(off[x])))
                last = lin((1, first), (D[x], K), (-D[x], A(1)))
                if D[x] == 0:
                    return first
                smallest_first = D[x] > 0
                return first if smallest_first == tight_low else last

            for x in range(5):          # the named rule applies
                if DEN[r][x]:
                    need(nonneg_given(lin((1, at(x, True)), (-1, A(DEN[r][x]))), K),
                         f"rule {r} not proved applicable (register {x})")
            for k in range(r):          # no earlier rule applies: one register too small
                ok = any(DEN[k][x] and nonneg_given(lin((1, A(DEN[k][x] - 1)), (-1, at(x, False))), K)
                         for x in range(5))
                need(ok, f"rule {k} not excluded before rule {r}")
            off = [off[x] + NET[r][x] for x in range(5)]
        need(off == D, "internal")
        state = [lin((1, state[x]), (D[x], K)) for x in range(5)]
        steps = lin((1, steps), (len(blk), K))
    return state, steps


def check_case_symbolic(case: dict) -> None:
    n, e = A(case["n"]), A(case["e"])
    trace = case["trace"]
    state, steps = run_symbolic(n, e, trace)
    need(steps == A(case["steps"]), "step form differs")
    used = {p for _, k in trace for p in A(k) if p}
    need(used <= ({p for p in n if p} | {p for p in e if p}), "repeat count uses a free parameter")
    fives = [i for i, (blk, _) in enumerate(trace) if 5 in blk]
    if case["end"] == "halt":
        need(not fives, "halting trace fires 10/11")
        for k in range(6):              # no rule applies at the final state
            need(any(DEN[k][x] and nonneg_given(lin((1, A(DEN[k][x] - 1)), (-1, state[x])), None)
                     for x in range(5)), f"rule {k} may apply at the claimed halting state")
    else:
        need(fives == [len(trace) - 1] and trace[-1][0] == [5] and A(trace[-1][1]) == A(1),
             "10/11 must fire exactly once, last")
        n2, e2 = A(case["end"][0]), A(case["end"][1])
        need(n2 == lin((1, n), (1, A(1))), "end n is not n + 1")
        need(state == [A(1), A(0), n2, A(0), e2], "end state is not S(n+1, e')")


def F(text: str) -> dict:
    """Parse '6R+2c+4'."""
    out: dict = {}
    for term in text.replace(" ", "").replace("-", "+-").split("+"):
        if not term:
            continue
        sign = -1 if term[0] == "-" else 1
        term = term.lstrip("-")
        digits = "".join(ch for ch in term if ch.isdigit())
        name = term[len(digits):]
        out[name] = out.get(name, 0) + sign * (int(digits) if digits else 1)
    return {("1" if k == "" else k): v for k, v in out.items() if v}


def my_cases() -> list[dict]:
    """15 cases from my derivation.  Even n = 2m: A0 = m+1, E0 = e.  Odd n = 2m+1, e >= 1:
    A0 = m, E0 = e-1.  A0 = A + 3R, E0 = E + 2R.  Tail shapes: (A=0,E=0) halt; (A=0,E=t+1);
    (A=1,E=s); (A=2,E=0); (A=2,E=t+1); (A=c+3,E=0); (A=c+3,E=1)."""
    out = []
    PH_A, ROUND = [2, 0, 0], [2, 1, 1]
    for odd in (False, True):
        for tag, a_form, e_form, tail, e_end in [
            ("A0E0", "0", "0", [], None),
            ("A0E+", "0", "t+1", [], "t"),
            ("A1", "1", "s", [([2], "1"), ([3], "2")], "s+3"),
            ("A2E0", "2", "0", [([2], "2"), ([3], "4")], "7"),
            ("A2E+", "2", "t+1", [([2], "1"), ([1], "1"), ([3], "1")], "t+1"),
            ("A3E0", "c+3", "0", [([2], "c+3"), ([3], "2c+6")], "4c+11"),
            ("A3E1", "c+3", "1", [([2], "1"), ([1], "1"), ([2], "c+1"), ([3], "2c+3")], "4c+5"),
        ]:
            a, s = A(F(a_form)), A(F(e_form))
            rounds = A(F("R"))
            if not odd and tag.startswith("A0"):
                rounds = A(F("R+1"))        # even n needs A0 = m+1 >= 1, so A = 0 forces R >= 1
            a0 = lin((1, a), (3, rounds))
            e0 = lin((1, s), (2, rounds))
            if odd:
                m = a0
                n = lin((2, m), (1, A(1)))
                e = lin((1, e0), (1, A(1)))
                pre = [([2], 1), ([0], 1), ([1], 1)]
            else:
                m = lin((1, a0), (-1, A(1)))
                n = lin((2, m))
                e = e0
                pre = []
            trace = [(PH_A, m)] + pre + [(ROUND, rounds)] + [(b, A(F(k))) for b, k in tail] + [([4], n)]
            end = "halt"
            if e_end is not None:
                trace.append(([5], 1))
                end = [lin((1, n), (1, A(1))), A(F(e_end))]
            steps: dict = {}
            for b, k in trace:
                steps = lin((1, steps), (len(b), k if isinstance(k, dict) else A(k)))
            out.append({"name": ("O" if odd else "E") + tag, "n": n, "e": e,
                        "trace": [(b, k if isinstance(k, dict) else A(k)) for b, k in trace],
                        "steps": steps, "end": end})
    m = A(F("m"))
    n = lin((2, m), (1, A(1)))
    trace = [(PH_A, m), ([2], A(1)), ([0], A(1)), ([2], lin((1, m), (1, A(1)))),
             ([3], lin((2, m), (3, A(1)))), ([4], n), ([5], A(1))]
    steps = {}
    for b, k in trace:
        steps = lin((1, steps), (len(b), k))
    out.append({"name": "O0", "n": n, "e": {}, "trace": trace, "steps": steps,
                "end": [lin((1, n), (1, A(1))), lin((4, m), (5, A(1)))]})
    return out


def internal(case: dict) -> dict:
    """A record case (JSON) in the internal representation (constant key "")."""
    return {"name": case.get("name", "?"), "n": A(case["n"]), "e": A(case["e"]),
            "trace": [(blk, A(k)) for blk, k in case["trace"]], "steps": A(case["steps"]),
            "end": "halt" if case["end"] == "halt" else [A(case["end"][0]), A(case["end"][1])]}


def to_json_like(case: dict) -> dict:
    """An internal case in the shape check_case_symbolic expects (forms with key "1")."""
    j = lambda f: {("1" if k == "" else k): v for k, v in f.items()}
    return {"name": case["name"], "n": j(case["n"]), "e": j(case["e"]),
            "trace": [[blk, j(k)] for blk, k in case["trace"]], "steps": j(case["steps"]),
            "end": "halt" if case["end"] == "halt" else [j(case["end"][0]), j(case["end"][1])]}


def pnames(case: dict) -> list[str]:
    return sorted({p for f in (case["n"], case["e"]) for p in f if p})


def ev(f: dict, val: dict) -> int:
    return sum(v * (val[k] if k else 1) for k, v in f.items())


def solve_point(case: dict, n: int, e: int):
    """Nonnegative integer parameter values with case(n, e) forms = (n, e), or None."""
    ps = pnames(case)
    rows = [(case["n"], n), (case["e"], e)]
    if not ps:
        val = {}
    elif len(ps) == 1:
        p = ps[0]
        row = next((r for r in rows if r[0].get(p, 0)), None)
        if row is None:
            return None
        q = Fraction(row[1] - row[0].get("", 0), row[0][p])
        if q.denominator != 1:
            return None
        val = {p: int(q)}
    else:
        need(len(ps) == 2, "more than two parameters")
        p, q = ps
        a, b, c, d = rows[0][0].get(p, 0), rows[0][0].get(q, 0), rows[1][0].get(p, 0), rows[1][0].get(q, 0)
        det = a * d - b * c
        need(det != 0, "singular parametrisation")
        r1, r2 = n - rows[0][0].get("", 0), e - rows[1][0].get("", 0)
        x, y = Fraction(r1 * d - b * r2, det), Fraction(a * r2 - c * r1, det)
        if x.denominator != 1 or y.denominator != 1:
            return None
        val = {p: int(x), q: int(y)}
    if any(v < 0 for v in val.values()) or ev(case["n"], val) != n or ev(case["e"], val) != e:
        return None
    return val


def expand(case: dict, val: dict) -> list[int]:
    seq: list[int] = []
    for blk, k in case["trace"]:
        seq += list(blk) * ev(k, val)
    return seq


def check_cases(record_cases: list) -> tuple[str, list, list]:
    mine = my_cases()
    for c in mine:
        try:
            check_case_symbolic(to_json_like(c))
        except Fail as exc:
            raise Fail(f"my case {c['name']}: {exc}")
    for c in record_cases:
        try:
            check_case_symbolic(c)
        except Fail as exc:
            raise Fail(f"record case {c.get('name')}: {exc}")
    rec = [internal(c) for c in record_cases]
    need(len(rec) == len(mine) == 15, f"{len(rec)} record cases, {len(mine)} of mine")
    # same sets, ends, steps and rule sequences: compare on the grid 0..3 of my parameters
    matched = set()
    for c in mine:
        ps = pnames(c)
        partner = None
        for vals in product(range(4), repeat=len(ps)):
            val = dict(zip(ps, vals))
            n, e = ev(c["n"], val), ev(c["e"], val)
            hits = [(i, solve_point(r, n, e)) for i, r in enumerate(rec)]
            hits = [(i, v) for i, v in hits if v is not None]
            need(len(hits) == 1, f"point {(n, e)} of my case {c['name']} lies in {len(hits)} record cases")
            i, rv = hits[0]
            need(partner in (None, i), f"my case {c['name']} is split over several record cases")
            partner = i
            r = rec[i]
            need((r["end"] == "halt") == (c["end"] == "halt"), "halt/non-halt differs")
            if c["end"] != "halt":
                need([ev(f, rv) for f in r["end"]] == [ev(f, val) for f in c["end"]], "end differs")
            need(ev(r["steps"], rv) == ev(c["steps"], val), "steps differ")
            need(expand(r, rv) == expand(c, val), f"rule sequence differs at {(n, e)}")
            e2, t = my_map(n, e)
            need(t == ev(c["steps"], val), "case steps differ from closed form")
            need((e2 is None) == (c["end"] == "halt") and
                 (e2 is None or e2 == ev(c["end"][1], val)), "case end differs from closed form")
        need(partner not in matched, "two of my cases map to one record case")
        matched.add(partner)
        r = rec[partner]
        # equal as sets, for all parameter values: explicit nonnegative affine substitutions
        # both ways.  The record's forms composed with that substitution are affine in my
        # parameters, so agreement on the grid above is identity.
        need(family_in_case((c["n"], c["e"]), r), f"my case {c['name']} is not inside {r['name']}")
        need(family_in_case((r["n"], r["e"]), c), f"record case {r['name']} is not inside {c['name']}")
    need(len(matched) == 15, "cases not in bijection")
    return ("15 cases of mine and the record's 15 cases all pass my symbolic engine; they are the "
            "same sets with the same ends, step counts and rule sequences"), mine, rec


# ------------------------------------------------------------------------------ 5. coverage
def formula_case(n: int, e: int) -> str:
    kind, r, a, s = shape(n, e)
    if kind == "O0":
        return "O0"
    if a == 0:
        return kind + ("A0E0" if s == 0 else "A0E+")
    if a == 1:
        return kind + "A1"
    if a == 2:
        return kind + ("A2E0" if s == 0 else "A2E+")
    need(s in (0, 1), "shape lemma violated")
    return kind + ("A3E0" if s == 0 else "A3E1")


def check_partition(mine: list, rec: list, box: int) -> str:
    for n in range(box):
        for e in range(box):
            want = formula_case(n, e)
            hits = [c["name"] for c in mine if solve_point(c, n, e) is not None]
            need(hits == [want], f"{(n, e)}: formula says {want}, cases containing it: {hits}")
            need(sum(solve_point(c, n, e) is not None for c in rec) == 1,
                 f"{(n, e)} is not in exactly one record case")
    return f"every (n, e) with n, e < {box} lies in exactly one case, the one the R = min formula names"


def subst(f: dict, sub: dict) -> dict:
    out: dict = {}
    for k, v in f.items():
        g = sub.get(k, {k: 1}) if k else {"": 1}
        for kk, vv in g.items():
            out[kk] = out.get(kk, 0) + v * vv
    return {k: v for k, v in out.items() if v}


def family_in_case(fam, case: dict) -> bool:
    """Explicit nonnegative affine substitution for the case parameters giving the family."""
    ps = pnames(case)
    rhs = [lin((1, fam[0]), (-1, A(case["n"].get("", 0)))), lin((1, fam[1]), (-1, A(case["e"].get("", 0))))]
    sub: dict = {}
    if len(ps) == 1:
        p = ps[0]
        idx = 0 if case["n"].get(p, 0) else 1
        a = (case["n"], case["e"])[idx].get(p, 0)
        if a == 0 or any(v % a for v in rhs[idx].values()):
            return False
        sub[p] = {k: v // a for k, v in rhs[idx].items()}
    elif len(ps) == 2:
        p, q = ps
        a, b, c, d = case["n"].get(p, 0), case["n"].get(q, 0), case["e"].get(p, 0), case["e"].get(q, 0)
        det = a * d - b * c
        if det == 0:
            return False
        x, y = lin((d, rhs[0]), (-b, rhs[1])), lin((-c, rhs[0]), (a, rhs[1]))
        if any(v % det for v in list(x.values()) + list(y.values())):
            return False
        sub[p], sub[q] = {k: v // det for k, v in x.items()}, {k: v // det for k, v in y.items()}
    elif ps:
        return False
    if not all(all(v >= 0 for v in g.values()) for g in sub.values()):
        return False
    return subst(case["n"], sub) == fam[0] and subst(case["e"], sub) == fam[1]


def check_tree(tree, rec: list) -> str:
    leaves = [0]
    kinds: dict = {}

    def walk(fam, node) -> None:
        if node == "leaf":
            leaves[0] += 1
            need(any(family_in_case(fam, c) for c in rec), f"leaf {fam} is in no case")
            return
        need(isinstance(node, dict) and set(node) == {"split", "kids"}, "bad tree node")
        op = node["split"]
        need(isinstance(op, list) and len(op) == 3 and isinstance(op[1], str) and op[1] not in ("", "1"),
             "bad split")
        kind, p = op[0], op[1]
        kinds[kind] = kinds.get(kind, 0) + 1
        need(p in fam[0] or p in fam[1], "split on a parameter the family does not have")
        if kind == "mod":            # p = k*p' + r, r = 0..k-1: every p >= 0 is one of these
            need(type(op[2]) is int and op[2] >= 2, "bad mod split")
            subs = [{p: {p: op[2], "": r}} for r in range(op[2])]
        elif kind == "low":          # p = 0, ..., k-1, or p = p' + k
            need(type(op[2]) is int and op[2] >= 1, "bad low split")
            subs = [{p: A(j)} for j in range(op[2])] + [{p: {p: 1, "": op[2]}}]
        elif kind == "cmp":          # p >= q: p = q + p';  q > p: q = p + q' + 1
            q = op[2]
            need(isinstance(q, str) and q not in ("", "1") and q != p, "bad cmp split")
            subs = [{p: {q: 1, p: 1}}, {q: {p: 1, q: 1, "": 1}}]
        else:
            raise Fail(f"unknown split {kind}")
        need(len(subs) == len(node["kids"]), "a split is missing a child")
        for s, kid in zip(subs, node["kids"]):
            walk((subst(fam[0], s), subst(fam[1], s)), kid)

    walk(({"x": 1}, {"y": 1}), tree)
    return f"record split tree re-walked: {leaves[0]} leaves, splits {kinds}, every leaf inside a case"


# ------------------------------------------------------------------------- 6, 7. line, mod 7
def check_line(mine: list) -> str:
    halts = [c for c in mine if c["end"] == "halt"]
    need(len(halts) == 2, "expected two halting cases")
    for c in halts:
        need(lin((3, c["e"]), (-1, c["n"]), (-1, A(2))) == {}, "halting case off the line 3e = n+2")
    # the line is {(3y+1, y+1): y >= 0}; y = 2R and y = 2R+1
    for y_form in ({"R": 2}, {"R": 2, "": 1}):
        fam = (lin((3, y_form), (1, A(1))), lin((1, y_form), (1, A(1))))
        need(any(family_in_case(fam, c) for c in halts), "part of the line is not a halting case")
    return "halting cases are exactly {(3y+1, y+1)} = {3e = n+2, n, e >= 0}"


def check_mod7(mine: list) -> str:
    q = lambda n, e: (e - n * (n + 2)) % 7
    need(q(1, 3) == 0 and q(0, 0) == 0, "start values")
    halt_res = set()
    for c in mine:
        ps = pnames(c)
        for vals in product(range(7), repeat=len(ps)):
            val = dict(zip(ps, vals))
            n, e = ev(c["n"], val), ev(c["e"], val)
            if c["end"] == "halt":
                if q(n, e) == 0:
                    halt_res.add(n % 7)
                continue
            need(q(ev(c["end"][0], val), ev(c["end"][1], val)) == q(n, e),
                 f"q not conserved in case {c['name']} at {val}")
    need(halt_res == {5}, f"halting residues with q = 0: {sorted(halt_res)}")
    return ("q = e - n(n+2) mod 7 is conserved by all 13 non-halting cases (every residue of the "
            "parameters); q = 0 at (1,3); a halt with q = 0 needs n = 5 mod 7")


# ---------------------------------------------------------------------------------- 8. wiki
def wiki_map(d: int, e: int):
    """Rules of the wiki section 'Size 24: Time Vampire' on W(d, e) = 7^d 11^e.
    Returns e' (the next configuration is W(d+1, e')), or 'halt' at e = 0."""
    if e == 0:
        return "halt"
    if 3 * e <= d + 3:                       # 1 <= e <= d/3 + 1
        return 2 * d - 6 * e + 12
    k, r = divmod(d, 3)
    need(e >= k + 2, "wiki rules do not cover this configuration")
    return (e - k - 2, e - k, e - k + 2)[r]


WIKI_CONFIG = (328049602068474, 354891313199578)


def check_wiki(mine: list, box: int) -> str:
    # per case, for all parameter values (n >= 1): W(d, ew) with d = n-1, ew = e+1
    for c in mine:
        n, e = c["n"], c["e"]
        variants = [({}, "")]
        if n.get("", 0) == 0:                # n can be 0: outside the wiki's states; shift
            ps = [p for p in n if p]
            need(len(ps) == 1, "unexpected n form")
            variants = [({ps[0]: {ps[0]: 1, "": 1}}, " (n >= 1 part)")]
        for sub, _ in variants:
            n1, e1 = subst(n, sub), subst(e, sub)
            d, ew = lin((1, n1), (-1, A(1))), lin((1, e1), (1, A(1)))
            need(nonneg_given(d, None), "d can be negative")
            fast_ok = nonneg_given(lin((1, d), (1, A(3)), (-3, ew)), None) and \
                nonneg_given(lin((1, ew), (-1, A(1))), None)
            if all(v % 3 == 0 for kk, v in d.items() if kk):
                r = d.get("", 0) % 3             # d = 3k + r with k an affine form
                k = {kk: v // 3 for kk, v in d.items() if kk}
                if (d.get("", 0) - r) // 3:
                    k[""] = (d.get("", 0) - r) // 3
                need(lin((3, k), (1, A(r))) == d, "internal")
                slow_ok = nonneg_given(lin((1, ew), (-1, k), (-1, A(2))), None)
            else:
                slow_ok, k, r = False, None, None
            need(fast_ok != slow_ok, f"case {c['name']} is not inside exactly one wiki rule")
            if fast_ok:
                w = lin((2, d), (-6, ew), (1, A(12)))
            else:
                w = lin((1, ew), (-1, k), (1, A((-2, 0, 2)[r])))
            if c["end"] == "halt":
                need(w == {}, f"case {c['name']}: wiki rule does not give e' = 0")
            else:
                e2 = subst(c["end"][1], sub)
                need(w == lin((1, e2), (1, A(1))), f"case {c['name']}: wiki rule differs")
                need(nonneg_given(lin((1, w), (-1, A(1))), None), "wiki e' can be 0 in a non-halting case")
    for n in range(1, box):
        for e in range(box):
            e2, _ = my_map(n, e)
            w = wiki_map(n - 1, e + 1)
            need(w != "halt", "internal")
            need((w == 0) == (e2 is None) and (e2 is None or w == e2 + 1), f"wiki differs at {(n, e)}")
    d, e = WIKI_CONFIG
    need((e - (d + 2) ** 2) % 7 == 0, "wiki's simulated configuration violates the mod 7 quantity")
    return ("wiki rules = record's map under S(n,e) <-> W(n-1,e+1), per case for all parameters "
            f"and on the box n < {box}; wiki configuration W{WIKI_CONFIG} has e = (d+2)^2 mod 7")


# ------------------------------------------------------------------------- 9. run from 2
def check_run(rec: list, macro: int) -> str:
    v, t = (1, 0, 0, 0, 0), 0
    prev = None           # (n, e, t) at the previous firing of rule 5
    count = 0
    first = None
    need(my_map(0, 0) == (3, 4), "the start state 2 = S(0,0) should reach S(1,3) in 4 steps")
    while count < macro:
        r = step_vec(v)
        need(r is not None, f"halt at step {t}")
        t += 1
        v = r[1]
        if r[0] != 5:
            continue
        need(v[0] == 1 and v[1] == 0 and v[3] == 0, f"state after 10/11 is not S(n, e): {v}")
        n, e = v[2], v[4]
        if prev is None:
            first = (t, n, e)
            need(first == (4, 1, 3), f"first macro state {first}")
        else:
            pn, pe, pt = prev
            e2, steps = my_map(pn, pe)
            need((n, e) == (pn + 1, e2) and t - pt == steps, f"closed form differs at {(pn, pe)}")
            hits = [(c, solve_point(c, pn, pe)) for c in rec]
            hits = [(c, val) for c, val in hits if val is not None]
            need(len(hits) == 1, "orbit point not in exactly one record case")
            c, val = hits[0]
            need(c["end"] != "halt" and [ev(f, val) for f in c["end"]] == [n, e]
                 and ev(c["steps"], val) == steps, "record case differs on the orbit")
            need(wiki_map(pn - 1, pe + 1) == e + 1, "wiki rule differs on the orbit")
            need((e - n * (n + 2)) % 7 == 0, "mod 7 quantity not 0 on the orbit")
        prev = (n, e, t)
        count += 1
    return (f"plain simulation from 2: first S(n,e) is S(1,3) at step 4; {macro} firings of 10/11, "
            f"last S({prev[0]},{prev[1]}) at step {prev[2]}; closed form, record cases, wiki rules and "
            "step counts agree at every one")


# -------------------------------------------------------------------------------- 10. orbit
def check_orbit(orb: dict, macro_check: dict, ob: dict) -> str:
    its = orb["iterations"]
    need(type(its) is int and 1 <= its <= 10**7, "bad iteration count")
    top, ob_its = ob["max_modulus"], ob["iterations"]
    need(type(top) is int and type(ob_its) is int and 2 <= top <= 5000 and 1 <= ob_its <= its,
         "bad obstruction entry")
    n, e, t = 1, 3, 4
    seen_last = None
    todo = set(range(2, top + 1))      # moduli M with no orbit point 3e - n = 2 (mod M) yet
    for i in range(its):
        if i + 1 == macro_check["iterations"]:
            seen_last = [t, n, e]
        if i < ob_its and todo:
            g = 3 * e - n - 2
            todo -= {m for m in todo if g % m == 0}
        e2, steps = my_map(n, e)
        need(e2 is not None, f"halt at macro step {i}, S({n},{e})")
        n, e, t = n + 1, e2, t + steps
    need([n, e, t] == orb["final"], f"orbit end {[n, e, t]} differs from the record {orb['final']}")
    need(macro_check["first"] == [4, 1, 3] and seen_last == macro_check["last"],
         f"macro_check last {macro_check['last']} differs from {seen_last}")
    need(not todo, f"moduli with no orbit point on 3e - n = 2 (mod M): {sorted(todo)[:10]}")
    return (f"F iterated {its} times from (1,3): S({n},{e}) at step {t}, no halt; equals the record; "
            f"for every 2 <= M <= {top} one of the first {ob_its} orbit points has 3e - n = 2 (mod M)")


def main(argv: list[str]) -> int:
    box, macro, path = 150, 1500, None
    it = iter(argv)
    for a in it:
        if a == "--box":
            box = int(next(it))
        elif a == "--macro":
            macro = int(next(it))
        else:
            path = Path(a)
    if path is None:
        path = Path(__file__).resolve().parents[2] / "problems" / "fractran_bbf24" / "result.json"

    def no_float(text):
        raise ValueError(f"float in record: {text}")

    try:
        data = json.loads(path.read_text(), parse_float=no_float)
        lem = data["macro_lemma"]
        need(lem["program"] == PROGRAM_TEXT and data["macro_check"]["program"] == PROGRAM_TEXT,
             "record is about another program")
        need(data["decided"] == [], "this checker knows no certificate type for decided programs")
        print("1.", check_semantics())
        print("2.", check_box(box))
        msg, mine, rec = check_cases(lem["cases"])
        print("3-4.", msg)
        print("5a.", check_partition(mine, rec, box))
        print("5b.", check_tree(lem["coverage"], rec))
        print("6.", check_line(rec))
        print("7.", check_mod7(rec))
        need(lem["invariant"] == {"modulus": 7, "poly": [0, 2, 1], "halt_residues": [5]},
             "record's invariant entry is not e = n(n+2) mod 7 with halting residue 5")
        print("8.", check_wiki(rec, box))
        print("9.", check_run(rec, macro))
        print("10.", check_orbit(lem["orbit"], data["macro_check"], lem["obstruction"]))
    except Fail as exc:
        print(f"fractran_bbf24_check: FAIL: {exc}", file=sys.stderr)
        return 1
    except (OSError, ValueError, KeyError, TypeError, AttributeError, StopIteration) as exc:
        print(f"fractran_bbf24_check: bad record: {exc!r}", file=sys.stderr)
        return 1
    print("fractran_bbf24_check: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
