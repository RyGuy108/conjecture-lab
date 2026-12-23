"""Independently re-check the recorded codes: Small r-identifying codes in the binary hypercube Q_n.

Run from the repo root:
    uv run python problems/hypercube_identifying_codes/verify.py            # the recorded result
    uv run python problems/hypercube_identifying_codes/verify.py PATH       # another input, e.g. a control

Input: {"description": str, "codes": [entry, ...]} where each entry is
    {"r": int, "n": int, "words": [int, ...], "table_2010": int, "relation": str}
and optionally "note": str. Words are integers 0 <= w < 2^n, strictly increasing.

For every entry the script checks, with integers only, that the words form an r-identifying
code of F_2^n: for every x in F_2^n the set I(x) = {w in words : d(x, w) <= r} is nonempty, and
no two x share the same I(x). It then checks that "table_2010" is the upper bound printed in
Charon, Cohen, Hudry, Lobstein, Eur. J. Combin. 31 (2010) 491-501, Tables 1-5 (copied below
by hand from that paper, not from any other file here; Table 1 is r = 1), and that "relation" says correctly
whether the code is "below", "equal" to or "above" that value.

Exit 0 only if every entry passes. This script does not import search.py or any other code
in this folder.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")

# Upper bounds on M_r(n) in Tables 1-5 of Charon-Cohen-Hudry-Lobstein, EJC 31 (2010).
# For r = 1, n = 11 the table has no new value and lists the previous bound 352.
TABLE_2010: dict[tuple[int, int], int] = {
    (1, 2): 3, (1, 3): 4, (1, 4): 7, (1, 5): 10, (1, 6): 19, (1, 7): 32, (1, 8): 61,
    (1, 9): 112, (1, 10): 208, (1, 11): 352, (1, 12): 684,
    (2, 3): 7, (2, 4): 6, (2, 5): 6, (2, 6): 8, (2, 7): 14, (2, 8): 21, (2, 9): 32,
    (2, 10): 57, (2, 11): 100, (2, 12): 177,
    (3, 4): 15, (3, 5): 10, (3, 6): 7, (3, 7): 8, (3, 8): 13, (3, 9): 17, (3, 10): 25,
    (3, 11): 36, (3, 12): 67,
    (4, 5): 31, (4, 6): 18, (4, 7): 14, (4, 8): 13, (4, 9): 14, (4, 10): 16, (4, 11): 20,
    (4, 12): 33,
    (5, 6): 63, (5, 7): 32, (5, 8): 21, (5, 9): 17, (5, 10): 16, (5, 11): 17, (5, 12): 22,
}

TOP_KEYS = {"description", "codes"}
ENTRY_KEYS = {"r", "n", "words", "table_2010", "relation"}
OPTIONAL_KEYS = {"note"}


def reject_decimal(text: str) -> int:
    raise ValueError(f"non-integer number {text!r} in input")


def is_int(v: object) -> bool:
    return type(v) is int


def popcount(v: int) -> int:
    return bin(v).count("1")


def is_identifying(n: int, r: int, words: list[int]) -> str | None:
    """Return None if words is r-identifying in F_2^n, else a reason."""
    seen: dict[frozenset[int], int] = {}
    for x in range(2**n):
        ident = frozenset(w for w in words if popcount(x ^ w) <= r)
        if not ident:
            return f"word {x} is r-covered by no codeword"
        if ident in seen:
            return f"words {seen[ident]} and {x} have the same identifying set"
        seen[ident] = x
    return None


def check_entry(entry: object) -> str | None:
    """Return None if the entry passes every check, else the reason it fails."""
    if not isinstance(entry, dict):
        return "entry is not an object"
    keys = set(entry)
    if not ENTRY_KEYS <= keys or not keys <= ENTRY_KEYS | OPTIONAL_KEYS:
        return f"entry keys {sorted(keys)} are not {sorted(ENTRY_KEYS)} (+ optional note)"
    r, n, words = entry["r"], entry["n"], entry["words"]
    if not (is_int(r) and is_int(n)):
        return "r and n must be integers"
    if not (1 <= r < n <= 12):
        return f"need 1 <= r < n <= 12, got r={r}, n={n}"
    if not isinstance(words, list) or not words:
        return "words must be a nonempty list"
    if not all(is_int(w) for w in words):
        return "every word must be an integer"
    if not all(0 <= w < 2**n for w in words):
        return f"a word is outside [0, 2^{n})"
    if any(words[i] >= words[i + 1] for i in range(len(words) - 1)):
        return "words must be strictly increasing (sorted, no repeats)"
    reason = is_identifying(n, r, words)
    if reason is not None:
        return reason
    if (r, n) not in TABLE_2010:
        return f"no 2010 table value for r={r}, n={n}"
    table = TABLE_2010[(r, n)]
    if not is_int(entry["table_2010"]) or entry["table_2010"] != table:
        return f"table_2010 is {entry['table_2010']!r}, but the 2010 table gives {table}"
    size = len(words)
    relation = "below" if size < table else ("equal" if size == table else "above")
    if entry["relation"] != relation:
        return f"relation is {entry['relation']!r}, but {size} words vs {table} is {relation!r}"
    if "note" in entry and not isinstance(entry["note"], str):
        return "note must be a string"
    return None


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        data = json.loads(Path(path).read_text(), parse_float=reject_decimal)
    except (OSError, ValueError) as exc:
        print(f"verify.py: cannot read {path}: {exc}", file=sys.stderr)
        return 1
    if not isinstance(data, dict) or set(data) != TOP_KEYS:
        print(f"verify.py: top-level keys must be {sorted(TOP_KEYS)}", file=sys.stderr)
        return 1
    if not isinstance(data["description"], str):
        print("verify.py: description must be a string", file=sys.stderr)
        return 1
    codes = data["codes"]
    if not isinstance(codes, list) or not codes:
        print("verify.py: codes must be a nonempty list", file=sys.stderr)
        return 1
    failed = 0
    for i, entry in enumerate(codes):
        reason = check_entry(entry)
        if reason is None:
            e = entry
            print(f"ok  M_{e['r']}({e['n']}) <= {len(e['words'])}  ({e['relation']} the 2010 value {e['table_2010']})")
        else:
            failed += 1
            print(f"FAIL entry {i}: {reason}", file=sys.stderr)
    if failed:
        print(f"verify.py: {failed} of {len(codes)} entries failed", file=sys.stderr)
        return 1
    print(f"verify.py: all {len(codes)} codes are r-identifying and match the 2010 table comparison")
    for e in codes:
        r, n, size = e["r"], e["n"], len(e["words"])
        print(f"CLAIM: there is a code of length {n} with {size} words that is {r}-identifying, so M_{r}({n}) <= {size}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
