"""Search tools for the size-24 Fractran holdouts (see STATEMENT.md).

Run from the repo root:
    python3 problems/fractran_bbf24/search.py record        # write result.json
    python3 problems/fractran_bbf24/search.py sample STEPS  # C simulation of every holdout

`sample` compiles sim.c (gcc) and prints one summary line per program. `record` checks the
hand-derived macro map of the slow holdout [14/15, 1/66, 9/2, 121/3, 5/7, 10/11] against
direct simulation, records the macro lemma case table (macro_lemma(): explicit rule traces
with symbolic parameters, checked for all parameters by verify.py), the split tree that
shows the cases cover all (n, e), the mod-7 invariant, the residue-obstruction bound and an
exact orbit of the map, and writes result.json (no program is decided; see RESULT.md).
macro257.c runs that macro map far (gcc -O2 macro257.c; ./a.out ITERATIONS).
"""

from __future__ import annotations

import hashlib
import re
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).parent
LIST = HERE / "holdouts_sz24_2117.txt"
PRIMES = [2, 3, 5, 7, 11, 13, 17, 19, 23]
SLOW = "[14/15, 1/66, 9/2, 121/3, 5/7, 10/11]"


def exps(n: int) -> list[int]:
    out = []
    for p in PRIMES:
        c = 0
        while n % p == 0:
            n //= p
            c += 1
        out.append(c)
    if n != 1:
        raise ValueError("prime factor too large")
    return out


def parse(line: str) -> tuple[list[list[int]], list[list[int]]]:
    """Return (numerator exponents, denominator exponents), trimmed to the primes used."""
    fr = [tuple(map(int, t.strip().split("/"))) for t in line.strip().strip("[]").split(",")]
    num = [exps(a) for a, _ in fr]
    den = [exps(b) for _, b in fr]
    d = max([i + 1 for v in num + den for i, x in enumerate(v) if x] + [1])
    return [v[:d] for v in num], [v[:d] for v in den]


def step(v: list[int], num, den) -> tuple[int, list[int]] | None:
    for i, (a, b) in enumerate(zip(num, den)):
        if all(x >= y for x, y in zip(v, b)):
            return i, [x - y + z for x, y, z in zip(v, b, a)]
    return None


def slow_macro(n: int, e: int) -> tuple[int, int] | None:
    """Macro map S(n,e) -> S(n+1,e') for SLOW, where S(n,e) = 2*5^n*11^e (the state right
    after rule 10/11 fires). Derived by hand from the rule order; None means it halts."""
    if n % 2 == 0:
        a, ee = 1 + n // 2, e
    elif e >= 1:
        a, ee = (n - 1) // 2, e - 1
    else:
        return n + 1, 4 * ((n - 1) // 2) + 5
    j = min(a // 3, ee // 2)
    a, ee = a - 3 * j, ee - 2 * j
    if a == 0:
        return None if ee == 0 else (n + 1, ee - 1)
    if a == 1:
        return n + 1, ee + 3
    if a == 2:
        return n + 1, 7 if ee == 0 else ee
    return n + 1, 4 * a - 1 if ee == 0 else 4 * a - 7


def affine(text: str) -> dict[str, int]:
    """Parse '6R+2c+4' into {'R': 6, 'c': 2, '1': 4} (parameters are single letters)."""
    out: dict[str, int] = {}
    for sign, coef, var in re.findall(r"([+-]?)(\d*)([A-Za-z]?)", text.replace(" ", "")):
        if not coef and not var:
            continue
        k = int(coef or "1") * (-1 if sign == "-" else 1)
        key = var or "1"
        out[key] = out.get(key, 0) + k
    return {k: v for k, v in out.items() if v}


# Macro lemma for SLOW. From S(n,e) = 2*5^n*11^e (registers over 2,3,5,7,11 = (1,0,n,0,e)):
# phase A fires (9/2, 14/15, 14/15) m times; for odd n it then fires 9/2, 14/15 and, if
# e >= 1, 1/66. That leaves 2-register B and 11-register E (B = m+1, E = e for n = 2m;
# B = m, E = e-1 for n = 2m+1). Rounds (9/2, 1/66, 1/66) take (B, E) to (B-3, E-2) R times,
# leaving (b, s) with b < 3 or s < 2. Each case below fixes the shape of (b, s), writes n
# and e as affine forms in fresh nonnegative parameters, and lists the exact rule trace
# as (block, repeat count) pairs. end = (n', e') after the next 10/11, or "halt".
def _cases() -> list[dict]:
    cases = []

    def add(name, n, e, m, odd, rounds, tail, end):
        trace = [([2, 0, 0], m)]
        if odd:
            trace += [([2], "1"), ([0], "1")]
            if rounds is not None:
                trace += [([1], "1")]
        if rounds is not None:
            trace += [([2, 1, 1], rounds)]
        trace += tail + [([4], n)]
        if end != "halt":
            trace += [([5], "1")]
        cases.append({"name": name, "n": n, "e": e, "trace": trace, "end": end})

    for odd in (False, True):
        p = "O" if odd else "E"
        # (m, n) for b = 0, 1, 2 and b = c + 3; even: m = B - 1, odd: m = B.
        if odd:
            mb = {0: ("3R", "6R+1"), 1: ("3R+1", "6R+3"), 2: ("3R+2", "6R+5"),
                  3: ("3R+c+3", "6R+2c+7")}
            ee = lambda s: f"2R+{s}+1"  # e = E + 1
            rnd = "R"
        else:
            mb = {0: ("3R+2", "6R+4"), 1: ("3R", "6R"), 2: ("3R+1", "6R+2"),
                  3: ("3R+c+2", "6R+2c+4")}
            rnd = "R"
            ee = lambda s: f"2R+{s}"
        if odd:
            add(p + "1 b=0 s=0", mb[0][1], ee("0"), mb[0][0], odd, rnd, [], "halt")
            add(p + "2 b=0 s=t+1", mb[0][1], ee("t+1"), mb[0][0], odd, rnd, [],
                [mb[0][1] + "+1", "t"])
        else:  # b = 0 forces B = 3R with R >= 1 since B = m+1 >= 1; write R+1 rounds
            add(p + "1 b=0 s=0", mb[0][1], "2R+2", mb[0][0], odd, "R+1", [], "halt")
            add(p + "2 b=0 s=t+1", mb[0][1], "2R+t+3", mb[0][0], odd, "R+1", [],
                [mb[0][1] + "+1", "t"])
        n1 = mb[1][1]
        add(p + "3 b=1", n1, ee("s"), mb[1][0], odd, rnd, [([2], "1"), ([3], "2")],
            [n1 + "+1", "s+3"])
        n2 = mb[2][1]
        add(p + "4 b=2 s=0", n2, ee("0"), mb[2][0], odd, rnd, [([2], "2"), ([3], "4")],
            [n2 + "+1", "7"])
        add(p + "5 b=2 s=t+1", n2, ee("t+1"), mb[2][0], odd, rnd,
            [([2], "1"), ([1], "1"), ([3], "1")], [n2 + "+1", "t+1"])
        n3 = mb[3][1]
        add(p + "6 b=c+3 s=0", n3, ee("0"), mb[3][0], odd, rnd,
            [([2], "c+3"), ([3], "2c+6")], [n3 + "+1", "4c+11"])
        add(p + "7 b=c+3 s=1", n3, ee("1"), mb[3][0], odd, rnd,
            [([2], "1"), ([1], "1"), ([2], "c+1"), ([3], "2c+3")], [n3 + "+1", "4c+5"])
    # n odd, e = 0: 9/2 then 1/66 is blocked, so all of the 2-register goes to 3s.
    cases.append({"name": "O0 e=0", "n": "2m+1", "e": "0",
                  "trace": [([2, 0, 0], "m"), ([2], "1"), ([0], "1"), ([2], "m+1"),
                            ([3], "2m+3"), ([4], "2m+1"), ([5], "1")],
                  "end": ["2m+2", "4m+5"]})
    return cases


def macro_lemma() -> dict:
    """The case table as JSON data: affine forms as {param: coef, '1': const}."""
    out = []
    for c in _cases():
        trace = [[blk, affine(k)] for blk, k in c["trace"]]
        steps: dict[str, int] = {}
        for blk, k in trace:
            for var, coef in k.items():
                steps[var] = steps.get(var, 0) + len(blk) * coef
        end = c["end"] if c["end"] == "halt" else [affine(x) for x in c["end"]]
        out.append({"name": c["name"], "n": affine(c["n"]), "e": affine(c["e"]),
                    "trace": trace, "end": end,
                    "steps": {k: v for k, v in steps.items() if v}})
    n, e, t = orbit(ORBIT)
    return {"program": SLOW, "cases": out, "box": BOX,
            "orbit": {"iterations": ORBIT, "final": [n, e, t]},
            "coverage": coverage_tree(),
            "invariant": {"modulus": 7, "poly": [0, 2, 1], "halt_residues": [5]},
            "obstruction": OBSTRUCTION}


BOX, ORBIT = 120, 20000
OBSTRUCTION = {"max_modulus": 1000, "iterations": 20000}


def coverage_tree() -> dict:
    """Split N^2 = {(x, y)} (n = x, e = y) into families that each lie in one case.
    n even: x -> 2x, B = x+1; n odd: x -> 2x+1, then y = 0 is case O0, else y -> y+1 and
    B = x, E = y. Split x mod 3 (so B = 3x + b0, or B = 3(x+1) for n even, x = 2 mod 3),
    y mod 2 (E = 2y + s0), then compare floor(B/3) with y = floor(E/2) to see which loop
    stops first: R = floor(B/3), b = b0, s = 2(y - R) + s0, or R = y, b >= 3, s = s0.
    For b = 0 or 2 with s0 = 0, one more split (y = 0 or y >= 1) separates s = 0."""
    leaf = "leaf"

    def node(op, *kids):
        return {"split": op, "kids": list(kids)}

    def s_split(need):
        return node(["low", "y", 1], leaf, leaf) if need else leaf

    def b_floor_x(b0):  # B = 3x + b0: tie y = x goes to R = x
        return node(["mod", "y", 2],
                    node(["cmp", "y", "x"], s_split(b0 != 1), leaf),
                    node(["cmp", "y", "x"], leaf, leaf))

    b_floor_x1 = node(["mod", "y", 2],  # B = 3(x+1): R = x+1 iff y > x
                      node(["cmp", "x", "y"], leaf, s_split(True)),
                      node(["cmp", "x", "y"], leaf, leaf))
    even = node(["mod", "x", 3], b_floor_x(1), b_floor_x(2), b_floor_x1)
    odd = node(["low", "y", 1], leaf,
               node(["mod", "x", 3], b_floor_x(0), b_floor_x(1), b_floor_x(2)))
    return node(["mod", "x", 2], even, odd)


def slow_steps(n: int, e: int) -> int:
    """Fractran steps of one macro step from S(n,e) (to the next 10/11, or to the halt),
    counted from the phase structure described above _cases()."""
    m = n // 2
    t = 3 * m + n + 1  # phase A, the n firings of 5/7, the final 10/11
    if n % 2 == 1 and e == 0:
        return t + 2 + (m + 1) + (2 * m + 3)
    big, small = (m + 1, e) if n % 2 == 0 else (m, e - 1)
    t += 0 if n % 2 == 0 else 3
    r = min(big // 3, small // 2)
    t += 3 * r
    big, small = big - 3 * r, small - 2 * r
    if big == 0:
        return t - (1 if small == 0 else 0)
    if big == 1:
        return t + 3
    if big == 2:
        return t + (6 if small == 0 else 3)
    return t + (3 * big if small == 0 else 3 * big - 3)


def orbit(iterations: int) -> tuple[int, int, int]:
    """Iterate slow_macro from S(1,3) (reached from 2 after 4 steps); total step count."""
    n, e, t = 1, 3, 4
    for _ in range(iterations):
        nxt = slow_macro(n, e)
        assert nxt is not None, "halted"
        t += slow_steps(n, e)
        n, e = nxt
    return n, e, t



def check_slow_macro(iterations: int) -> list[list[int]]:
    """Simulate SLOW directly; return [step, n, e] at each firing of rule 5 (10/11) and
    assert that the macro map predicts each one from the previous."""
    num, den = parse(SLOW)
    v = [1] + [0] * (len(num[0]) - 1)
    seen: list[list[int]] = []
    t = 0
    while len(seen) < iterations:
        r = step(v, num, den)
        assert r is not None, "halted"
        i, v = r
        t += 1
        if i == 5:
            assert v[0] == 1 and v[1] == 0 and v[3] == 0
            if seen:
                assert slow_macro(seen[-1][1], seen[-1][2]) == (v[2], v[4])
            seen.append([t, v[2], v[4]])
    return seen


def record(iterations: int = 300) -> dict:
    seen = check_slow_macro(iterations)
    return {
        "holdout_list": LIST.name,
        "holdout_list_sha256": hashlib.sha256(LIST.read_bytes()).hexdigest(),
        "decided": [],
        "macro_check": {
            "program": SLOW,
            "iterations": iterations,
            "first": seen[0],
            "last": seen[-1],
        },
        "macro_lemma": macro_lemma(),
    }


def sample(steps: int) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        exe = Path(tmp) / "sim"
        subprocess.run(["gcc", "-O2", "-w", "-o", str(exe), str(HERE / "sim.c")], check=True)
        for line in LIST.read_text().splitlines():
            num, den = parse(line)
            src = f"{len(num[0])} {len(num)}\n" + "".join(
                " ".join(map(str, den[i] + num[i])) + "\n" for i in range(len(num))
            )
            out = subprocess.run(
                [str(exe)], input=src + f"{steps} 0\n", capture_output=True, text=True
            ).stdout
            print(line, out.strip(), flush=True)


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args and args[0] == "sample":
        sample(int(args[1]) if len(args) > 1 else 10**6)
        return 0
    data = record()
    (HERE / "result.json").write_text(json.dumps(data, indent=1) + "\n")
    print(json.dumps(data["macro_check"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
