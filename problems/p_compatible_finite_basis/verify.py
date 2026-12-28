"""Independently re-check a variety with two unary operations whose externally compatible identities need many identities as a basis.

Run from the repo root:
    uv run python problems/p_compatible_finite_basis/verify.py            # result.json
    uv run python problems/p_compatible_finite_basis/verify.py PATH       # another record, e.g. a control

A word over {f, g} stands for the term in one variable x whose symbols it lists from the outside in; the empty word is x. An identity
u(x) = v(x) follows from a set of such identities exactly if u can be turned into v by replacing factors, one at a time, by the other side
of an identity of the set. The variety K is given by the recorded identities; it has no identity between words with different variables.
An identity is externally compatible if its two words have the same first letter, or if it is x = x. For each recorded pair (L, R) the script checks
  1. L and R are different words that begin with f;
  2. the class of L, that is, all words that the identities of K make equal to L, is finite and contains R, and L and R are its only words
     that begin with f;
  3. whenever L = a w b and R = a w' b with a and b not both empty, w and w' are not in one class.
A derivation of L = R from externally compatible identities of K runs through words of the class that begin with f, by 2, so at some step it goes
from L to R or back, and by 3 this step uses the identity L = R itself. So L = R follows from no set of externally compatible identities of K
that leaves it out. Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
LONGEST = 400
LARGEST_CLASS = 400


class Refused(Exception):
    """The record does not hold what it says."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Refused(message)


def no_repeats(pairs: list[tuple[str, object]]) -> dict[str, object]:
    out = dict(pairs)
    need(len(out) == len(pairs), "a key is given twice")
    return out


def pairs_of_words(value: object, what: str) -> list[tuple[str, str]]:
    need(type(value) is list and 1 <= len(value) <= 40, f"{what} must be a list of 1 to 40 pairs")
    out = []
    for pair in value:
        need(type(pair) is list and len(pair) == 2 and all(type(w) is str for w in pair), f"{what}: each entry is a pair of words")
        need(all(0 < len(w) <= LONGEST and set(w) <= {"f", "g"} for w in pair), f"{what}: words are non-empty and over f and g")
        out.append((pair[0], pair[1]))
    need(len({frozenset(pair) for pair in out}) == len(out), f"{what}: an entry is given twice")
    return out


def word_class(word: str, identities: list[tuple[str, str]]) -> set[str]:
    """All words that can be reached from this one by replacing a factor that is one side of an identity by the other side."""
    both_ways = identities + [(v, u) for u, v in identities]
    found, waiting = {word}, [word]
    while waiting:
        w = waiting.pop()
        for old, new in both_ways:
            for i in range(len(w) - len(old) + 1):
                if w[i : i + len(old)] == old:
                    other = w[:i] + new + w[i + len(old) :]
                    if other not in found:
                        need(len(found) < LARGEST_CLASS and len(other) <= LONGEST, "a class is too large")
                        found.add(other)
                        waiting.append(other)
    return found


def check(record: object) -> tuple[int, int]:
    need(type(record) is dict and set(record) == {"identities", "consequences"}, "wrong keys")
    identities = pairs_of_words(record["identities"], "identities")
    consequences = pairs_of_words(record["consequences"], "consequences")
    for number, (left, right) in enumerate(consequences):
        where = f"consequence {number}"
        need(left != right and left[0] == right[0] == "f", f"{where}: two different words that begin with f are wanted")
        members = word_class(left, identities)
        need(right in members, f"{where}: the two words are not equal in K")
        need({w for w in members if w[0] == "f"} == {left, right}, f"{where}: another word of the class begins with f")
        before = 0
        while before < min(len(left), len(right)) and left[before] == right[before]:
            before += 1
        after = 0
        while after < min(len(left), len(right)) and left[-1 - after] == right[-1 - after]:
            after += 1
        for a in range(before + 1):
            for b in range(after + 1):
                if a + b == 0 or a + b > min(len(left), len(right)):
                    continue
                inner, other = left[a : len(left) - b], right[a : len(right) - b]
                need(other not in word_class(inner, identities), f"{where}: it follows from a shorter identity")
    return len(identities), len(consequences)


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        axioms, number = check(json.loads(path.read_text(), object_pairs_hook=no_repeats))
    except (Refused, ValueError) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    print(f"CLAIM: the variety with two unary operations given by the {axioms} recorded identities has {number} externally compatible identities such that none of them follows from externally compatible identities of the variety other than itself")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
