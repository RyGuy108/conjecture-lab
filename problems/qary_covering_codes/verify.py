"""Independently re-check the recorded covering codes: q-ary covering codes K_q(n,R).

Run from the repo root:
    uv run python problems/qary_covering_codes/verify.py            # the recorded result
    uv run python problems/qary_covering_codes/verify.py PATH       # another input, e.g. a control

The input is a JSON file {"codes": [entry, ...]}; each entry has integer fields q, n, R,
M, incumbent and a list "code" of M codewords, each a list of n integers in [0, q).
For every entry this script checks, with integers only:

  * 6 <= q <= 21, 1 <= R < n, the code has exactly M words, every word is a list of n
    integers in [0, q), and the M words are pairwise distinct;
  * M < incumbent, i.e. the code is below the bound it is recorded against (M equal to the
    incumbent is accepted only when the entry says "reproduction": true);
  * every word of Z_q^n is within Hamming distance R of some codeword.

The covering check represents a set of words of Z_q^n as one Python integer with q^n
bits (bit x is word x, read base q with coordinate k of weight q^k). One Hamming step is
a dilation: for each coordinate k, collapse every line {x + t q^k : t in Z_q} to the OR of
its bits and spread that back over the line; the OR over k (together with the set
itself) is the set of words at distance <= 1. Applying it R times to the code gives the
words at distance <= R; the code covers iff that is all q^n bits. This is a different
method from the search (which tracks ball counts word by word) and shares no code with
search.py or covsearch.c.

Exit 0 only if every entry passes. `conjecture-lab check` also runs this on every file in
controls/verify/good/ (must exit 0) and controls/verify/bad/ (must not).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
FIELDS = ("q", "n", "R", "M", "incumbent")


def is_int(v: object) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def index_of(word: list[int], q: int) -> int:
    x = 0
    for d in reversed(word):
        x = x * q + d
    return x


def repeat(block: int, width: int, times: int) -> int:
    """The bit pattern `block` (width bits) repeated `times` times."""
    # sum_{t < times} 2^(t*width) is (2^(width*times) - 1) / (2^width - 1), an exact quotient
    ones = ((1 << (width * times)) - 1) // ((1 << width) - 1)
    return block * ones


def dilate(s: int, q: int, n: int) -> int:
    """Words at Hamming distance <= 1 from the set s."""
    size = q**n
    out = s
    for k in range(n):
        p = q**k
        line = (1 << p) - 1  # one digit value's slot inside a block of q*p bits
        low = repeat(line, p * q, size // (p * q))  # positions with digit k == 0
        fiber = 0
        for a in range(q):
            fiber |= (s >> (a * p)) & low
        for b in range(q):
            out |= fiber << (b * p)
    return out & ((1 << size) - 1)


def uncovered(q: int, n: int, R: int, words: list[list[int]]) -> int:
    """Number of words of Z_q^n at distance > R from the code."""
    size = q**n
    s = 0
    for w in words:
        s |= 1 << index_of(w, q)
    for _ in range(R):
        s = dilate(s, q, n)
    return size - bin(s).count("1")


def check_entry(e: object) -> str | None:
    if not isinstance(e, dict):
        return "entry is not an object"
    for f in FIELDS:
        if not is_int(e.get(f)):
            return f"field {f} missing or not an integer"
    q, n, R, M, inc = (e[f] for f in FIELDS)
    if not 6 <= q <= 21:
        return f"q = {q} outside 6..21"
    if not (1 <= R < n <= 12):
        return f"bad n = {n} or R = {R}"
    if q**n > 50_000_000:
        return f"q^n = {q**n} too large for this checker"
    repro = e.get("reproduction", False)
    if not isinstance(repro, bool):
        return "reproduction must be true or false"
    if not (M < inc or (repro and M == inc)):
        return f"M = {M} is not below the incumbent {inc}"
    code = e.get("code")
    if not isinstance(code, list) or len(code) != M:
        return f"code does not have exactly M = {M} words"
    for w in code:
        if not isinstance(w, list) or len(w) != n:
            return f"word {w!r} does not have length n = {n}"
        if not all(is_int(d) and 0 <= d < q for d in w):
            return f"word {w!r} has an entry outside 0..{q - 1}"
    if len({tuple(w) for w in code}) != M:
        return "code has repeated words"
    bad = uncovered(q, n, R, code)
    if bad:
        return f"{bad} words of Z_{q}^{n} are at distance > {R} from the code"
    return None


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError) as exc:
        print(f"verify.py: cannot read {path}: {exc}", file=sys.stderr)
        return 1
    entries = data.get("codes") if isinstance(data, dict) else None
    if not isinstance(entries, list) or not entries:
        print("verify.py: no codes", file=sys.stderr)
        return 1
    ok = True
    for e in entries:
        err = check_entry(e)
        label = f"K_{e.get('q')}({e.get('n')},{e.get('R')}) <= {e.get('M')}" if isinstance(e, dict) else "?"
        if err:
            ok = False
            print(f"FAIL {label}: {err}")
        else:
            kind = "reproduces" if e.get("reproduction") else "is below"
            print(f"OK   {label}: all {e['q'] ** e['n']} words within distance {e['R']}; {kind} incumbent {e['incumbent']}")
    if ok:
        for e in entries:
            print(f"CLAIM: K_{e['q']}({e['n']},{e['R']}) <= {e['M']}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
