"""Check the certificate behind the lower bound for all k (PROOF.md, section 5).

Run from the repo root:
    uv run python problems/hex_strip_locating/verify_all_k.py            # certificate.json
    uv run python problems/hex_strip_locating/verify_all_k.py PATH       # another input, e.g. a control

The certificate holds three deterministic automata that read the labels (0..5, as in verify.py) of
the vertical edges leaving a row of a trapezoid downwards. The script checks, for rows of every
length at once, the inequalities (a) to (e) of Lemma 12, by exploring all partial rows together with the states of the automata.
With Lemmas 0 to 2, 11 and 13 of PROOF.md they give d*(H_k) >= 1/3 + 1/(3ks) for every k not divisible by 3.
Written from PROOF.md; it shares no code with the programs that found the certificate.
Exact integer arithmetic only.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("certificate.json")
STATEMENT = (
    "no locating-dominating set of the hexagonal strip H_k has density below 1/3 + 1/(3k(k+4)) for any "
    "k = 1 (mod 3), or below 1/3 + 1/(3k(k+2)) for any k = 2 (mod 3)"
)
FLIP = (0, 1, 4, 5, 2, 3)
LABELS = range(6)
CAP = 2


class Reject(Exception):
    """The input does not verify."""


def defects(seen: tuple[int, ...]) -> int | None:
    """Defects of a vertex from the labels of its edges, seen from it; None if impossible."""
    if all(a in (0, 2, 3) for a in seen):
        private = seen.count(2)
        return None if private > 1 else (1 - private) + (3 - len(seen)) + seen.count(0)
    if all(a in (1, 4, 5) for a in seen):
        number = len(seen) - seen.count(1)
        if number == 0 or (4 in seen) != (number == 1):
            return None
        return 1 if number == 3 else 0
    return None


def steps(vertical: bool) -> dict[int, list[tuple[int | None, int, int]]]:
    """Left label (seen from the left) -> all (vertical label seen from the vertex, defects, right label)."""
    table = {}
    for left in LABELS:
        options = []
        for v in LABELS if vertical else (None,):
            for right in LABELS:
                seen = (FLIP[left], right) if v is None else (FLIP[left], right, v)
                cost = defects(seen)
                if cost is not None:
                    options.append((v, cost, right))
        table[left] = options
    return table


THREE, TWO = steps(True), steps(False)


class Automaton:
    def __init__(self, raw: object) -> None:
        if not isinstance(raw, dict) or set(raw) != {"output", "next"}:
            raise Reject("an automaton must have exactly the fields output and next")
        self.output, self.next = raw["output"], raw["next"]
        if (
            not isinstance(self.output, list)
            or not isinstance(self.next, list)
            or not self.output
        ):
            raise Reject("output and next must be nonempty lists")
        size = len(self.output)
        if len(self.next) != size:
            raise Reject("output and next have different lengths")
        for value in self.output:
            if type(value) is not int or not 0 <= value <= CAP:
                raise Reject(f"output {value!r} is not 0, 1 or 2")
        for row in self.next:
            if (
                not isinstance(row, list)
                or len(row) != 6
                or any(type(t) is not int or not 0 <= t < size for t in row)
            ):
                raise Reject("each state needs six transitions to existing states")


def rows_hold(
    above: Automaton | None, below: Automaton | None, tops: int | None
) -> int:
    """Explore all rows B A B A ... A B. A site B has its vertical edge upwards, a site A downwards.
    `above` reads the upper edges (None: first row, no upper edges), `below` the lower edges (None:
    last row, no lower edges); the first and last B are side sites and their defects are not counted.
    Check: above(upper word) + defects >= below(lower word), or >= 2 for a last row. `tops` fixes the
    number of A's; None means every number >= 1. Returns the number of situations explored."""
    first = [
        (label, 0, 0, 0, 0) for label in LABELS
    ]  # label of the edge to the left, states, defects so far, number of A's
    seen, stack = set(first), list(first)
    while stack:
        left, p, q, cost, number = stack.pop()
        # site B
        for up, c, middle in (THREE if above else TWO)[left]:
            p2 = (
                above.next[p][FLIP[up]] if above else 0
            )  # the label as seen from the site above
            if number >= 1 and tops in (
                None,
                number,
            ):  # this B may be the right side site
                have = (above.output[p2] if above else 0) + cost
                need = below.output[q] if below else CAP
                if have < need:
                    raise Reject(f"a row with {have} defects where {need} are needed")
            if tops is not None and number == tops:
                continue
            cost2 = min(CAP, cost + (c if number else 0))
            # site A
            for down, c3, right in (THREE if below else TWO)[middle]:
                q2 = below.next[q][down] if below else 0
                state = (
                    right,
                    p2,
                    q2,
                    min(CAP, cost2 + c3),
                    1 if tops is None else number + 1,
                )
                if state not in seen:
                    seen.add(state)
                    stack.append(state)
    return len(seen)


def check(document: object) -> list[str]:
    if not isinstance(document, dict) or set(document) != {"statement", "automata"}:
        raise Reject("the record must have exactly the fields statement and automata")
    if document["statement"] != STATEMENT:
        raise Reject("the record states something else than what this script checks")
    if not isinstance(document["automata"], list) or len(document["automata"]) != 3:
        raise Reject("three automata are needed")
    v = [Automaton(raw) for raw in document["automata"]]
    lines = [f"(a) first row: {rows_hold(None, v[1], None)} situations"]
    for j in range(3):
        lines.append(
            f"(b) V_{j} to V_{(j + 1) % 3}: {rows_hold(v[j], v[(j + 1) % 3], None)} situations"
        )
    lines.append(f"(c) k = 1: {rows_hold(None, None, 3)} situations")
    lines.append(
        f"(d) last row for k = 2 (mod 3): {rows_hold(v[1], None, 2)} situations"
    )
    lines.append(
        f"(e) last row for k = 1 (mod 3), k >= 4: {rows_hold(v[0], None, 3)} situations"
    )
    lines.append(
        "Lemma 12 of PROOF.md checked; the CLAIM follows from it by Lemmas 0 to 2, 11 and 13, "
        "proved by hand, not reviewed"
    )
    lines.append(f"CLAIM: {STATEMENT}")
    return lines


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED

    def no_float(text: str) -> None:
        raise Reject(f"float {text} in the record")

    try:
        document = json.loads(
            path.read_text(encoding="utf-8"),
            parse_float=no_float,
            parse_constant=no_float,
        )
        lines = check(document)
    except (Reject, OSError, ValueError) as exc:
        print(f"REJECTED {path}: {exc}", file=sys.stderr)
        return 1
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
