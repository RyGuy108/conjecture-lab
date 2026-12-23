"""Independently re-check result.json for the size-24 Fractran holdouts (see STATEMENT.md).

Run from the repo root:
    python3 problems/fractran_bbf24/verify.py            # the recorded result
    python3 problems/fractran_bbf24/verify.py PATH       # another input, e.g. a control

Checks, with plain integer Fractran (state s; rule p/q applies iff q divides s*p, i.e. s*p % q
== 0; the first applicable rule fires; halt iff none applies):
1. the holdout list file matches its recorded sha256;
2. every entry of "decided" is a program on that list with a certificate this script can
   check. Only {"type": "halt", "program", "steps", "final"} is accepted: the run from 2 must
   reach the integer `final` after exactly `steps` steps (steps <= 10**7) and halt there.
   No non-halting certificate type is accepted yet;
3. "macro_check": run the program from 2 and, at each firing of its sixth rule, compare the
   state 2*5^n*11^e with the macro map restated below, for exactly `iterations` firings;
4. "macro_lemma" (optional key): every case's rule trace is checked SYMBOLICALLY, for all
   nonnegative parameter values (see check_case and the comment above it); plus finite
   cross-checks (direct simulation for parameters 0..4; the cases cover each (n, e) in a
   box exactly once and agree with next_ne there; halting cases are exactly n = 1 mod 3,
   3e = n + 2 in the box) and an exact iteration of the case map from S(1,3).
   Also checked symbolically: the cases cover ALL (n, e) (check_cover: an exhaustive split
   tree of N^2 whose every leaf lies inside a case), the halting cases are exactly the line
   3e = n + 2 (check_halt_line), and e = n(n+2) (mod 7) is preserved by every non-halting
   case (check_invariant), so on the orbit of S(1,3) a halt needs n = 5 (mod 7). Finite:
   for every modulus M <= max_modulus the orbit meets 3e - n = 2 (mod M)
   (check_obstruction), so no set of residue classes mod M is a non-halting certificate.
   Not checked by code: the induction principle behind loop checks (stated in the comment).
Exit 0 only if every check passes. Exact integer arithmetic only.
"""

from __future__ import annotations

import hashlib
import json
import math
import sys
from itertools import product
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
MAX_STEPS = 10**7


def _no_float(text: str) -> int:
    raise ValueError(f"float in record: {text}")


def rules(text: str) -> list[tuple[int, int]]:
    out = []
    for part in text.strip()[1:-1].split(","):
        p, q = part.strip().split("/")
        out.append((int(p), int(q)))
    return out


def fire(s: int, prog: list[tuple[int, int]]) -> tuple[int, int] | None:
    for i, (p, q) in enumerate(prog):
        if (s * p) % q == 0:
            return i, (s * p) // q
    return None


def check_halt(cert: dict) -> bool:
    steps, final = cert["steps"], cert["final"]
    if not (isinstance(steps, int) and isinstance(final, int)) or not 0 <= steps <= MAX_STEPS:
        return False
    prog, s = rules(cert["program"]), 2
    for _ in range(steps):
        r = fire(s, prog)
        if r is None:
            return False
        s = r[1]
    return s == final and fire(s, prog) is None


def power(x: int, p: int) -> int:
    k = 0
    while x % p == 0:
        x //= p
        k += 1
    return k


def next_ne(n: int, e: int) -> tuple[int, int] | None:
    """Restated macro map for [14/15, 1/66, 9/2, 121/3, 5/7, 10/11] (None = halts)."""
    if n % 2 == 1 and e == 0:
        return n + 1, 2 * (n - 1) + 5
    big = n // 2 + 1 if n % 2 == 0 else n // 2
    small = e if n % 2 == 0 else e - 1
    rounds = min(big // 3, small // 2)
    big -= 3 * rounds
    small -= 2 * rounds
    if big == 0:
        return None if small == 0 else (n + 1, small - 1)
    if big == 1:
        return n + 1, small + 3
    if big == 2:
        return n + 1, small if small > 0 else 7
    return n + 1, 4 * big - (1 if small == 0 else 7)


def check_macro(m: dict) -> bool:
    if m["program"] != "[14/15, 1/66, 9/2, 121/3, 5/7, 10/11]":
        return False
    count, prog, s, t, prev = m["iterations"], rules(m["program"]), 2, 0, None
    if not isinstance(count, int) or not 1 <= count <= 2000:
        return False
    seen = []
    while len(seen) < count:
        r = fire(s, prog)
        if r is None:
            return False
        i, s = r
        t += 1
        if i != 5:
            continue
        n, e = power(s, 5), power(s, 11)
        if s != 2 * 5**n * 11**e:
            return False
        if prev is not None and next_ne(*prev) != (n, e):
            return False
        prev = (n, e)
        seen.append([t, n, e])
    return seen[0] == m["first"] and seen[-1] == m["last"]


# ---------------------------------------------------------------------------------------
# Macro lemma: symbolic check of each case for ALL values of its parameters.
#
# An affine form is a dict {param: coef, "1": const} over parameters ranging over the
# nonnegative integers. `atleast(f, c)` is a sufficient test for "f >= c for every
# parameter value": every coefficient >= 0 and const >= c. A state is a list of five forms
# (exponents of 2, 3, 5, 7, 11). Rule i is proved to fire at a set of states if, at every
# state of the set, register x >= den_i(x) for all x, and for each earlier rule k one fixed
# register x with den_k(x) >= 1 has den_k(x) - 1 - x >= 0 (so rule k cannot apply).
# A block w repeated K times (K an affine form) is checked by induction on the iteration
# index j in [0, K-1]: the state at iteration j is v + j*D (D = net effect of w), so every
# register value inside the block is affine in j, and a linear inequality that holds at
# j = 0 and at j = K-1 holds for all j between. The block is therefore fired at the two
# endpoint states jointly (same witness registers at both), under each substitution that
# encodes K >= 1 (none if const(K) >= 1; else p -> p+1 for each p with coef > 0, which
# together cover K >= 1). The state after the loop is v + K*D.

PRIMES = (2, 3, 5, 7, 11)


def form(d: dict) -> dict[str, int]:
    if not isinstance(d, dict):
        raise ValueError("affine form must be an object")
    out = {}
    for k, v in d.items():
        if not isinstance(k, str) or type(v) is not int:
            raise ValueError(f"bad affine form {d}")
        if v:
            out[k] = v
    return out


def f_add(*fs: dict, scale: tuple[int, ...] | None = None) -> dict[str, int]:
    out: dict[str, int] = {}
    for i, f in enumerate(fs):
        s = 1 if scale is None else scale[i]
        for k, v in f.items():
            out[k] = out.get(k, 0) + s * v
    return {k: v for k, v in out.items() if v}


def f_const(c: int) -> dict[str, int]:
    return {"1": c} if c else {}


def f_mul(f: dict, g: dict) -> dict[str, int]:
    """Product, allowed only when one factor is a constant (keeps everything affine)."""
    if set(f) <= {"1"}:
        f, g = g, f
    if not set(g) <= {"1"}:
        raise ValueError("non-affine product")
    c = g.get("1", 0)
    return {k: v * c for k, v in f.items() if v * c}


def f_sub(f: dict, sub: dict[str, dict]) -> dict[str, int]:
    """Substitute param -> form."""
    out: dict[str, int] = {}
    for k, v in f.items():
        g = sub.get(k, {k: 1}) if k != "1" else {"1": 1}
        for kk, vv in g.items():
            out[kk] = out.get(kk, 0) + v * vv
    return {k: v for k, v in out.items() if v}


def atleast(f: dict, c: int) -> bool:
    return f.get("1", 0) >= c and all(v >= 0 for k, v in f.items() if k != "1")


def rule_vectors(text: str) -> list[tuple[list[int], list[int]]]:
    out = []
    for p, q in rules(text):
        if math.gcd(p, q) != 1:
            raise ValueError("fraction not reduced")
        num, den = [], []
        for pr in PRIMES:
            num.append(power(p, pr))
            den.append(power(q, pr))
        if p != math.prod(pr**k for pr, k in zip(PRIMES, num)) or \
                q != math.prod(pr**k for pr, k in zip(PRIMES, den)):
            raise ValueError("prime > 11 in program")
        out.append((num, den))
    return out


def fire_joint(states: list[list[dict]], i: int, vec) -> list[list[dict]] | None:
    """Prove rule i is the first applicable rule at every state; return the successors."""
    for k in range(i):
        den = vec[k][1]
        if not any(den[x] >= 1 and all(atleast(f_add(f_const(den[x] - 1), st[x],
                                                     scale=(1, -1)), 0) for st in states)
                   for x in range(5)):
            return None
    num, den = vec[i]
    if not all(atleast(f_add(st[x], f_const(-den[x])), 0) for st in states for x in range(5)):
        return None
    return [[f_add(st[x], f_const(num[x] - den[x])) for x in range(5)] for st in states]


def run_trace(state: list[dict], trace: list, vec) -> tuple[list[dict], dict] | None:
    steps: dict[str, int] = {}
    for blk, k in trace:
        if not isinstance(blk, list) or not blk or not all(type(r) is int and
                                                           0 <= r < len(vec) for r in blk):
            return None
        k = form(k)
        if not atleast(k, 0):
            return None
        delta = [sum(vec[r][0][x] - vec[r][1][x] for r in blk) for x in range(5)]
        if k.get("1", 0) >= 1:
            subs = [{}]
        else:
            subs = [{p: {p: 1, "1": 1}} for p, v in k.items() if p != "1" and v > 0]
        for sub in subs:
            v0 = [f_sub(f, sub) for f in state]
            last = f_add(f_sub(k, sub), f_const(-1))  # j = K-1
            ends = [v0, [f_add(v0[x], f_mul(last, f_const(delta[x]))) for x in range(5)]]
            for r in blk:
                ends = fire_joint(ends, r, vec)
                if ends is None:
                    return None
        state = [f_add(state[x], f_mul(k, f_const(delta[x]))) for x in range(5)]
        steps = f_add(steps, f_mul(k, f_const(len(blk))))
    return state, steps


def check_case(case: dict, vec) -> bool:
    n, e = form(case["n"]), form(case["e"])
    trace = case["trace"]
    if not (atleast(n, 0) and atleast(e, 0)):
        return False
    start = [f_const(1), {}, n, {}, e]
    res = run_trace(start, trace, vec)
    if res is None:
        return False
    final, steps = res
    if steps != form(case["steps"]):
        return False
    fives = [i for i, (blk, _) in enumerate(trace) if 5 in blk]
    if case["end"] == "halt":
        if fives:
            return False
        # no rule applies at the final state (one witness register per rule)
        return all(any(den[x] >= 1 and atleast(f_add(f_const(den[x] - 1), final[x],
                                                     scale=(1, -1)), 0) for x in range(5))
                   for _, den in vec)
    n2, e2 = (form(x) for x in case["end"])
    if fives != [len(trace) - 1] or trace[-1][0] != [5] or form(trace[-1][1]) != {"1": 1}:
        return False
    return n2 == f_add(n, f_const(1)) and final == [f_const(1), {}, n2, {}, e2]


def params(case: dict) -> list[str]:
    return sorted({k for f in (case["n"], case["e"]) for k in f if k != "1"})


def solve(case: dict, n: int, e: int) -> dict[str, int] | None:
    """Nonnegative integer parameters with (n, e) = case's (n, e) forms, if any."""
    ps, fn, fe = params(case), form(case["n"]), form(case["e"])
    rows = [([fn.get(p, 0) for p in ps], n - fn.get("1", 0)),
            ([fe.get(p, 0) for p in ps], e - fe.get("1", 0))]
    if len(ps) == 0:
        sol = []
    elif len(ps) == 1:
        a = [r for r in rows if r[0][0]]
        if not a or a[0][1] % a[0][0][0]:
            return None
        sol = [a[0][1] // a[0][0][0]]
    elif len(ps) == 2:
        (a, b), r1 = rows[0]
        (c, d), r2 = rows[1]
        det = a * d - b * c
        if det == 0:
            raise ValueError("singular case parametrization")
        x, y = r1 * d - b * r2, a * r2 - c * r1
        if x % det or y % det:
            return None
        sol = [x // det, y // det]
    else:
        raise ValueError("more than two parameters")
    val = dict(zip(ps, sol))
    if any(v < 0 for v in sol) or any(sum(c * v for c, v in zip(r[0], sol)) != r[1]
                                      for r in rows):
        return None
    return val


def ev(f: dict, val: dict) -> int:
    return sum(v * (1 if k == "1" else val[k]) for k, v in f.items())


def case_map(cases: list, n: int, e: int):
    """(case, params) of the unique case containing (n, e); None if not exactly one."""
    hits = []
    for c in cases:
        val = solve(c, n, e)
        if val is not None:
            hits.append((c, val))
    return hits[0] if len(hits) == 1 else None


def check_lemma(lem: dict) -> bool:
    if lem["program"] != "[14/15, 1/66, 9/2, 121/3, 5/7, 10/11]":
        return False
    vec, prog, cases = rule_vectors(lem["program"]), rules(lem["program"]), lem["cases"]
    if not cases or not all(check_case(c, vec) for c in cases):
        return False
    box = lem["box"]
    if type(box) is not int or not 10 <= box <= 400:
        return False
    for c in cases:  # finite cross-check: direct integer simulation, params 0..4
        ps = params(c) + sorted({k for _, kf in c["trace"] for k in kf if k != "1"} -
                                set(params(c)))
        if set(ps) != set(params(c)):
            return False  # every loop count must be determined by (n, e)
        for vals in product(range(5), repeat=len(ps)):
            val = dict(zip(ps, vals))
            n, e, t = ev(c["n"], val), ev(c["e"], val), ev(c["steps"], val)
            s = 2 * 5**n * 11**e
            for k in range(t):
                r = fire(s, prog)
                if r is None or (r[0] == 5) != (k == t - 1 and c["end"] != "halt"):
                    return False
                s = r[1]
            if c["end"] == "halt":
                if fire(s, prog) is not None:
                    return False
            elif s != 2 * 5**ev(c["end"][0], val) * 11**ev(c["end"][1], val):
                return False
    for n in range(box):  # partition of the box; halting cases are exactly the line
        for e in range(box):
            hit = case_map(cases, n, e)
            if hit is None:
                return False
            c, val = hit
            pred = None if c["end"] == "halt" else (ev(c["end"][0], val), ev(c["end"][1], val))
            if pred != next_ne(n, e) or (pred is None) != (n % 3 == 1 and 3 * e == n + 2):
                return False
    return (check_cover(lem["coverage"], cases) and check_halt_line(cases)
            and check_invariant(lem["invariant"], cases) and check_d_form(cases)
            and check_orbit(lem, cases, prog)
            and check_obstruction(lem["obstruction"], cases))


# ---------------------------------------------------------------------------------------
# Coverage: every (n, e) in N^2 lies in some case (so the symbolic check of that case
# applies to it). A family is a pair of affine forms (n, e) over parameters ranging over N;
# it stands for the set of their values. The root family is (x, y), i.e. all of N^2. A
# split replaces the family by children whose union is the family:
#   ["mod", p, k]   p -> k*p + r for r = 0..k-1   (division by k)
#   ["low", p, k]   p -> j for j = 0..k-1, and p -> p + k   (p < k or p >= k)
#   ["cmp", p, q]   p -> q + p (case p >= q), and q -> p + q + 1 (case q > p)
# Each leaf must be contained in a case: verify finds affine forms for the case's
# parameters, in the leaf's parameters, with nonnegative coefficients and constants, that
# turn the case's (n, e) into exactly the leaf's (n, e).

def children(fam: tuple[dict, dict], op: list) -> list[tuple[dict, dict]]:
    kind = op[0]
    if kind == "mod" and len(op) == 3 and type(op[2]) is int and op[2] >= 2:
        subs = [{op[1]: {op[1]: op[2], "1": r}} for r in range(op[2])]
    elif kind == "low" and len(op) == 3 and type(op[2]) is int and op[2] >= 1:
        subs = [{op[1]: f_const(j)} for j in range(op[2])] + [{op[1]: {op[1]: 1, "1": op[2]}}]
    elif kind == "cmp" and len(op) == 3 and op[1] != op[2]:
        p, q = op[1], op[2]
        subs = [{p: {q: 1, p: 1}}, {q: {p: 1, q: 1, "1": 1}}]
    else:
        raise ValueError(f"bad split {op}")
    if not all(isinstance(x, str) and x != "1" for x in op[1:] if not isinstance(x, int)):
        raise ValueError(f"bad split {op}")
    return [(f_sub(fam[0], s), f_sub(fam[1], s)) for s in subs]


def contained(fam: tuple[dict, dict], case: dict) -> bool:
    """Is the family a subset of the case's (n, e) set (by an explicit substitution)?"""
    ps, cn, ce = params(case), form(case["n"]), form(case["e"])
    rows = [(cn, f_add(fam[0], f_const(-cn.get("1", 0)))),
            (ce, f_add(fam[1], f_const(-ce.get("1", 0))))]
    sig: dict[str, dict] = {}
    if len(ps) == 1:
        p = ps[0]
        rr = [r for r in rows if r[0].get(p, 0)]
        if not rr:
            return False
        a, rhs = rr[0][0][p], rr[0][1]
        if any(v % a for v in rhs.values()):
            return False
        sig[p] = {k: v // a for k, v in rhs.items()}
    elif len(ps) == 2:
        (a, b), r1 = [rows[0][0].get(p, 0) for p in ps], rows[0][1]
        (c, d), r2 = [rows[1][0].get(p, 0) for p in ps], rows[1][1]
        det = a * d - b * c
        if det == 0:
            return False
        x, y = f_add(r1, r2, scale=(d, -b)), f_add(r1, r2, scale=(-c, a))
        if any(v % det for v in list(x.values()) + list(y.values())):
            return False
        sig[ps[0]] = {k: v // det for k, v in x.items()}
        sig[ps[1]] = {k: v // det for k, v in y.items()}
    elif ps:
        return False
    return (all(atleast(f, 0) for f in sig.values())
            and f_sub(cn, sig) == form(fam[0]) and f_sub(ce, sig) == form(fam[1]))


def check_cover(tree, cases: list) -> bool:
    count = [0]

    def walk(fam, node) -> bool:
        if node == "leaf":
            count[0] += 1
            return any(contained(fam, c) for c in cases)
        kids = children(fam, node["split"])
        return len(kids) == len(node["kids"]) and all(walk(k, nd) for k, nd in
                                                       zip(kids, node["kids"]))

    return walk(({"x": 1}, {"y": 1}), tree) and count[0] >= 1


def check_halt_line(cases: list) -> bool:
    """The halting cases are exactly the line 3e = n + 2 (which forces n = 1 mod 3):
    each halting case lies on it, and the line {(3y+1, y+1)}, split by the parity of y,
    lies in the halting cases."""
    halts = [c for c in cases if c["end"] == "halt"]
    if any(f_add(form(c["e"]), form(c["n"]), f_const(-2), scale=(3, -1, 1)) for c in halts):
        return False
    return all(any(contained(fam, c) for c in halts)
               for fam in children(({"y": 3, "1": 1}, {"y": 1, "1": 1}), ["mod", "y", 2]))


def check_d_form(cases: list) -> bool:
    """In d = 3e - n every non-halting case is d' = d - n + k (k constant) or, on the cases
    where the 2-register is left with b >= 3 (and O0), d' = -6d - n + 8 with d <= -1."""
    for c in cases:
        if c["end"] == "halt":
            continue
        n, e = form(c["n"]), form(c["e"])
        n2, e2 = (form(x) for x in c["end"])
        d, d2 = f_add(e, n, scale=(3, -1)), f_add(e2, n2, scale=(3, -1))
        slow = f_add(d2, d, n, scale=(1, -1, 1))
        fast = f_add(d2, d, n, scale=(1, 6, 1))
        if not (set(slow) <= {"1"} or (fast == {"1": 8}
                                         and atleast(f_add(d, f_const(1), scale=(-1, -1)), 0))):
            return False
    return True


# Invariant: e = poly(n) (mod p) is preserved by every non-halting case. Each form is
# affine in the case parameters, so both sides depend only on the parameters mod p, and
# checking every residue vector of the parameters proves it for all parameter values.

def check_invariant(inv: dict, cases: list) -> bool:
    p, poly = inv["modulus"], inv["poly"]
    if type(p) is not int or not 2 <= p <= 50 or not all(type(c) is int for c in poly):
        return False
    g = lambda n: sum(c * n**i for i, c in enumerate(poly)) % p
    if g(1) != 3 % p:  # the start S(1,3)
        return False
    halt_res = set()
    for c in cases:
        ps = params(c)
        for vals in product(range(p), repeat=len(ps)):
            val = dict(zip(ps, vals))
            n, e = ev(c["n"], val), ev(c["e"], val)
            if (e - g(n)) % p:
                continue
            if c["end"] == "halt":
                halt_res.add(n % p)
            elif (ev(c["end"][1], val) - g(ev(c["end"][0], val))) % p:
                return False
    return sorted(halt_res) == inv["halt_residues"]


def check_obstruction(ob: dict, cases: list) -> bool:
    """For every modulus 2 <= M <= max_modulus, some point S(n,e) of the exact orbit from
    S(1,3) (within `iterations` macro steps) has 3e - n = 2 (mod M). Its residue class
    (n mod M, e mod M) then contains a halting point (n', e') = (3e'-2, e'), e' = e mod M,
    so no union of residue classes mod M contains the orbit and misses the halting line."""
    top, its = ob["max_modulus"], ob["iterations"]
    if type(top) is not int or type(its) is not int or not 2 <= top <= 3000 or \
            not 1 <= its <= 10**5:
        return False
    vals, n, e = [], 1, 3
    for _ in range(its):
        vals.append(3 * e - n - 2)
        hit = case_map(cases, n, e)
        if hit is None or hit[0]["end"] == "halt":
            return False
        c, val = hit
        n, e = ev(c["end"][0], val), ev(c["end"][1], val)
    return all(any(v % m == 0 for v in vals) for m in range(2, top + 1))


def check_orbit(lem: dict, cases: list, prog) -> bool:
    """From 2 the run reaches S(1,3) at step 4; then iterate the case map exactly."""
    orb = lem["orbit"]
    s, t = 2, 0
    for _ in range(4):
        s = fire(s, prog)[1]
        t += 1
    if s != 2 * 5 * 11**3:
        return False
    n, e, its = 1, 3, orb["iterations"]
    if type(its) is not int or not 1 <= its <= 10**6:
        return False
    for _ in range(its):
        hit = case_map(cases, n, e)
        if hit is None or hit[0]["end"] == "halt":
            return False
        c, val = hit
        t += ev(c["steps"], val)
        n, e = ev(c["end"][0], val), ev(c["end"][1], val)
    return [n, e, t] == orb["final"]



def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        data = json.loads(path.read_text(), parse_float=_no_float)
        listed = path.parent.joinpath(data["holdout_list"])
        if not listed.is_file():
            listed = RECORDED.with_name(data["holdout_list"])
        raw = listed.read_bytes()
        if hashlib.sha256(raw).hexdigest() != data["holdout_list_sha256"]:
            print("verify.py: holdout list hash mismatch", file=sys.stderr)
            return 1
        holdouts = set(raw.decode().splitlines())
        for cert in data["decided"]:
            if cert.get("program") not in holdouts:
                print("verify.py: program not on the holdout list", file=sys.stderr)
                return 1
            if cert.get("type") != "halt" or not check_halt(cert):
                print(f"verify.py: certificate rejected: {cert.get('program')}", file=sys.stderr)
                return 1
        if not check_macro(data["macro_check"]):
            print("verify.py: macro_check failed", file=sys.stderr)
            return 1
        if "macro_lemma" in data and not check_lemma(data["macro_lemma"]):
            print("verify.py: macro_lemma failed", file=sys.stderr)
            return 1
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        print(f"verify.py: bad record: {exc}", file=sys.stderr)
        return 1
    lem = data.get("macro_lemma")
    print(f"verify.py: OK ({len(data['decided'])} decided; macro check "
          f"{data['macro_check']['iterations']} iterations"
          + (f"; macro lemma {len(lem['cases'])} cases symbolic, coverage of N^2 symbolic, "
             f"invariant e = n(n+2) mod 7, orbit {lem['orbit']['iterations']} iterations, "
             f"no residue certificate mod M <= {lem['obstruction']['max_modulus']})"
             if lem else ")"))
    if lem:
        prog, inv = lem["program"], lem["invariant"]
        poly = " + ".join(f"{c}*n^{i}" for i, c in enumerate(inv["poly"]) if c)
        print(f"CLAIM: halting_steps({prog}) > {lem['orbit']['final'][2]}")
        print(f"CLAIM: there are {len(lem['cases'])} parametric cases covering all n, e >= 0 such that {prog}, "
              f"run from 2*5^n*11^e, halts exactly when 3e = n+2 and otherwise reaches 2*5^(n+1)*11^f(n,e) "
              f"with f given by the cases, preserving e = {poly} (mod {inv['modulus']})")
        print(f"CLAIM: no union of residue classes of (n, e) mod M contains the macro orbit of (1,3) under {prog} "
              f"and misses the halting line 3e = n+2, for every modulus M from 2 to {lem['obstruction']['max_modulus']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
