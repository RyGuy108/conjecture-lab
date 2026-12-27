"""Independently re-check the automata of the inverse generalized Thue-Morse sequences for small primes.

Run from the repo root:
    uv run python problems/inverse_thue_morse_primes/verify.py            # result.json
    uv run python problems/inverse_thue_morse_primes/verify.py PATH       # another record, e.g. a control

t(n) is the sum of the base-p digits of n, mod p; F = sum t(n) X^n over the field with p elements, and C = sum c_n X^n its inverse under
composition. The states of the automaton of (c_n) are the sequences c(p^k n + j). As in PROOF.md, section 3, with z = X(1 - C) and
X = z + z^2 - z^(p+1), a state is the start, one of two p-cycles, or a polynomial g of degree at most p - 1 in z. The operators on these
polynomials are computed here from X. For each recorded p this script
  1. computes the first terms of (c_n) from the definition of F and compares them with the automaton;
  2. finds all states, and compares the number of all states and of the non-zero polynomials ("core");
  3. checks that every state of the core leads to every other one, and that the recorded word sends every state to the zero state;
  4. applies the recorded words for p = 5 and 11 to the constant 1 and compares with multiples of z(z - k), a step of PROOF.md.
Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from array import array
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
TERMS = {3: 400, 5: 400, 7: 400, 11: 300}


class Refused(Exception):
    """The record does not hold what it says."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Refused(message)


def no_repeats(pairs: list[tuple[str, object]]) -> dict[str, object]:
    out = dict(pairs)
    need(len(out) == len(pairs), "a key is given twice")
    return out


def whole(x: object) -> bool:
    return type(x) is int


def times(a: list[int], b: list[int], p: int, size: int) -> list[int]:
    """Product of two polynomials mod p, cut after `size` coefficients. The coefficients are packed into one integer, 4 bytes each."""

    def pack(x: list[int]) -> int:
        return int.from_bytes(b"".join(c.to_bytes(4, "little") for c in x), "little")

    raw = (pack(a) * pack(b)).to_bytes(4 * (len(a) + len(b) + 1), "little")
    return [int.from_bytes(raw[4 * i : 4 * i + 4], "little") % p for i in range(min(size, len(a) + len(b) - 1))]


def inverse_from_definition(p: int, size: int) -> list[int]:
    """c_0, ..., c_(size-1): Newton's method for F(C) = X, then a check of F(C) = X itself."""

    def digit_sum(n: int) -> int:
        return n % p + digit_sum(n // p) if n else 0

    f = [digit_sum(n) % p for n in range(size)]
    slope = [n * f[n] % p for n in range(1, size)] + [0]

    def compose(outer: list[int], inner: list[int], length: int) -> list[int]:
        total = [0] * length
        for coefficient in reversed(outer[:length]):
            total = times(total, inner[:length], p, length)
            total += [0] * (length - len(total))
            total[0] = (total[0] + coefficient) % p
        return total

    c, known = [0, 1], 2
    while known < size:
        known = min(2 * known, size)
        c += [0] * (known - len(c))
        error = compose(f, c, known)
        error[1] = (error[1] - 1) % p
        derivative = compose(slope, c, known)
        need(derivative[0] == 1, "F'(0) is not 1")
        quotient = []
        for i in range(known):  # error / derivative
            quotient.append((error[i] - sum(derivative[j] * quotient[i - j] for j in range(1, i + 1))) % p)
        c = [(x - q) % p for x, q in zip(c, quotient, strict=True)]
    check = compose(f, c, size)
    need(check == [0, 1] + [0] * (size - 2), f"p = {p}: F(C) is not X")
    return c


class Automaton:
    """States: "start", ("low", k) for c(p^k n), ("high", k) for c(p^k n + p^k - 1), and polynomials as bytes."""

    def __init__(self, p: int) -> None:
        self.p = p
        x = [0, 1, 1] + [0] * (p - 2) + [p - 1]
        powers = [[1]]
        for _ in range(p - 1):
            powers.append(times(powers[-1], x, p, p * p))
        self.image = []  # image[r][i]: L_r(z^i); its coefficient j is that of z^(p(j+1)-1) in X^(p-1-r) z^i
        for r in range(p):
            rows = []
            for i in range(p):
                g = [0] * i + powers[p - 1 - r]
                rows.append([g[p * j + p - 1] if p * j + p - 1 < len(g) else 0 for j in range(p + 2)])
                need(not any(rows[-1][p:]), "W is not mapped into itself")
            self.image.append([row[:p] for row in rows])
        self.half = p // 2
        self.table = bytes(i % p for i in range(256))
        self.parts = [({}, {}) for _ in range(p)]
        self.zero = bytes(p)
        self.lifted = [self.poly(1)]  # h_k = L_0^k(1), up to k = p
        for _ in range(p):
            self.lifted.append(self.step(self.lifted[-1], 0))
        need(self.lifted[p] == self.lifted[0], "h_p is not 1")
        # p-th step of the other cycle: L_0(z(z - k)) = z(z - k - 1)
        need(all(self.step(self.poly(0, -k, 1), 0) == self.poly(0, -k - 1, 1) for k in range(p)), "L_0(z(z - k))")

    def poly(self, *g: int) -> bytes:
        return bytes([c % self.p for c in g] + [0] * (self.p - len(g)))

    def minus(self, g: bytes, factor: int = 1) -> bytes:
        return bytes(-factor * c % self.p for c in g)

    def step(self, g: bytes, r: int) -> bytes:
        low, high = self.parts[r]
        a, b = g[: self.half], g[self.half :]
        if a not in low:
            low[a] = self.packed(r, a, 0)
        if b not in high:
            high[b] = self.packed(r, b, self.half)
        return (low[a] + high[b]).to_bytes(self.p, "little").translate(self.table)

    def packed(self, r: int, digits: bytes, first: int) -> int:
        rows = self.image[r][first : first + len(digits)]
        return int.from_bytes(bytes(sum(d * row[j] for d, row in zip(digits, rows, strict=True)) % self.p for j in range(self.p)), "little")

    def next(self, state: object, r: int) -> object:
        p = self.p
        if isinstance(state, bytes):
            return self.step(state, r)
        kind, k = state
        if r == 0 and kind != "high":
            return ("low", k % p + 1)
        if r == p - 1 and kind != "low":
            return ("high", k % p + 1)
        if kind == "start":  # -L_(r+1)(S), and i L_i(S) = L_(i-1)(1)
            return self.minus(self.step(self.lifted[0], r), pow(r + 1, -1, p))
        if kind == "low":
            return self.minus(self.step(self.lifted[k], r))
        return self.minus(self.step(self.poly(0, -k, 1), r + 1))

    def output(self, state: object) -> int:
        if isinstance(state, bytes):
            return state[0]
        kind, k = state
        return k % self.p if kind == "high" else 0


def compare_terms(machine: Automaton) -> None:
    p = machine.p
    for m, term in enumerate(inverse_from_definition(p, TERMS[p])):
        state: object = ("start", 0)
        rest = m
        while rest:
            state, rest = machine.next(state, rest % p), rest // p
        need(machine.output(state) == term, f"p = {p}: term {m} of the automaton differs from the definition")


def explore(machine: Automaton) -> tuple[int, int, list[object]]:
    """Number of all states, of non-zero polynomials, and the states; checks that the non-zero polynomials are strongly connected."""
    p = machine.p
    others: list[object] = [("start", 0)]
    index: dict[bytes, int] = {}
    order: list[bytes] = []
    for state in others:
        for r in range(p):
            after = machine.next(state, r)
            if isinstance(after, bytes):
                if after not in index:
                    index[after] = len(order)
                    order.append(after)
            elif after not in others:
                others.append(after)
    need(len(others) == 2 * p + 1, f"p = {p}: the two cycles do not have {p} states each")
    arrows = array("l")
    steps = [lambda g, r=r: machine.step(g, r) for r in range(p)]
    for g in order:
        for step in steps:
            after = step(g)
            if after not in index:
                index[after] = len(order)
                order.append(after)
            arrows.append(index[after])
    need(machine.zero in index, f"p = {p}: the zero state is not reached")
    zero, one = index[machine.zero], index.get(machine.poly(1))
    need(one is not None, f"p = {p}: the constant 1 is not reached")
    size = len(order)
    need(all(arrows[zero * p + r] == zero for r in range(p)), "the zero state is not terminal")
    # forwards from 1
    seen = bytearray(size)
    seen[one] = 1
    stack = [one]
    while stack:
        i = stack.pop()
        for j in arrows[i * p : i * p + p]:
            if not seen[j]:
                seen[j] = 1
                stack.append(j)
    need(sum(seen) == size, f"p = {p}: some state is not reached from the constant 1")
    # backwards from 1: sort the arrows by their ends
    first = array("l", bytes(arrows.itemsize * (size + 1)))
    for j in arrows:
        first[j + 1] += 1
    for i in range(size):
        first[i + 1] += first[i]
    place, begins = array("l", first), array("l", bytes(arrows.itemsize * len(arrows)))
    for a, j in enumerate(arrows):
        begins[place[j]] = a // p
        place[j] += 1
    seen = bytearray(size)
    seen[one] = 1
    stack = [one]
    while stack:
        j = stack.pop()
        for i in begins[first[j] : first[j + 1]]:
            if not seen[i]:
                seen[i] = 1
                stack.append(i)
    need(sum(seen) == size - 1 and not seen[zero], f"p = {p}: some non-zero state does not lead to the constant 1")
    return len(others) + size, size - 1, [*others, *order]


def check(record: object) -> list[str]:
    need(type(record) is dict and set(record) == {"automata", "quadratics"}, "wrong keys")
    automata, quadratics = record["automata"], record["quadratics"]
    need(type(automata) is list and type(quadratics) is list, "automata and quadratics must be lists")
    need(all(type(x) is dict and set(x) == {"p", "states", "core", "reset_word"} for x in automata), "automata: wrong keys")
    need(all(type(x) is dict and set(x) == {"p", "words"} for x in quadratics), "quadratics: wrong keys")
    need(all(whole(x["p"]) for x in [*automata, *quadratics]), "p must be an integer")
    primes = [x["p"] for x in automata]
    need(primes in ([3], [3, 5], [3, 5, 7]), "automata must be for p = 3, 5, 7, in this order")
    need([x["p"] for x in quadratics] == [5, 11], "quadratics must be for p = 5 and 11")

    def is_word(x: object, p: int) -> bool:
        return type(x) is list and 1 <= len(x) <= 100 and all(whole(r) and 0 <= r < p for r in x)

    lines = []
    for entry in quadratics:
        p, words = entry["p"], entry["words"]
        machine = Automaton(p)
        need(type(words) is list and len(words) == p and all(is_word(w, p) for w in words), f"p = {p}: {p} words are needed")
        for k, word in enumerate(words):
            g = machine.poly(1)
            for r in word:
                g = machine.step(g, r)
            need(g[2] != 0 and g == machine.poly(0, -k * g[2], g[2]), f"p = {p}: word {k} does not lead to a multiple of z(z - {k})")
        if p == 11:
            compare_terms(machine)
    for entry in automata:
        p, word = entry["p"], entry["reset_word"]
        need(is_word(word, p), f"p = {p}: bad word")
        machine = Automaton(p)
        compare_terms(machine)
        states, core, everything = explore(machine)
        need(whole(entry["states"]) and entry["states"] == states, f"p = {p}: there are {states} states")
        need(whole(entry["core"]) and entry["core"] == core, f"p = {p}: the core has {core} states")
        for state in everything:
            for r in word:
                state = machine.next(state, r)
            need(state == machine.zero, f"p = {p}: the word does not send every state to the zero state")
        lines.append(f"p = {p}: the automaton has {states} states, {core} of them in one strongly connected part, and a word of length {len(word)} resets it")
    return lines


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        lines = check(json.loads(path.read_text(), object_pairs_hook=no_repeats))
    except (Refused, ValueError) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    for line in lines:
        print(f"CLAIM: {line}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
