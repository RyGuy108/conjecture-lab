"""Independently re-check which of these systems preserve IFR, from the definition of the systems.

Run from the repo root:
    uv run python problems/consecutive_k_ifr_preservation/verify.py            # result.json
    uv run python problems/consecutive_k_ifr_preservation/verify.py PATH       # another record, e.g. a control

n parts stand in a line or in a circle. The system "consecutive" fails as soon as some k neighbouring parts have all failed, the system "within" as
soon as some k neighbouring parts contain two failed ones. The parts have independent lives with the same law. A life is IFR if minus the
logarithm of its survival function is convex, and a system preserves IFR if its life is IFR whenever the life of a part is. An entry of the record
holds, for n = k, k + 1, ..., the value null if the system preserves IFR, and otherwise a positive integer z as a witness.

What is computed. N[i] is the number of sets of i failed parts with which the system still works.
  1. count_line and count_circle read the parts one by one and keep only what the definition needs: for "consecutive" the number of failed parts
     since the last working one, for "within" the number of working parts since the last failed one, cut off at k - 1. In a circle the reading starts
     behind the first working (or failed) part, and what stands before it is joined to the end. For n <= 10 the numbers are compared with
     those from all 2^n sets, tested against the definition window by window.
  2. The system works with probability h(p) = sum N[i] p^(n-i) (1-p)^i if each part works with probability p. If the parts have the survival
     function exp(-R(t)), the system has exp(-H(R(t))) with H(u) = -log h(exp(-u)), which grows with u. If H is convex, H(R) is convex for every
     convex R; and R(t) = t is a possible choice. So the system preserves IFR if and only if H is convex, that is, if H'(u) = p h'(p)/h(p) at
     p = exp(-u) does not decrease. With z = (1-p)/p, which grows with u, and by differentiating h term by term,
         H' = C(z)/M(z),   M = sum N[i] z^i,   C = sum c[i] z^i,   c[i] = (n - i) N[i] - (i + 1) N[i+1].
  3. null: c[i]/N[i] does not decrease with i. Then the derivative of C/M is >= 0 for z > 0, because C'M - CM' is the sum over i < j of
     (j - i) (c[j] N[i] - c[i] N[j]) z^(i+j-1).
     z: C'M - CM' < 0 at this z. So H' falls near z, and the system does not preserve IFR.

All numbers are integers. Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
KINDS = [("consecutive", "line"), ("consecutive", "circle"), ("within", "line"), ("within", "circle")]
MOST_K = 20
MOST_PARTS = 160
ALL_SETS = 10

Counts = list[int]


class Refused(Exception):
    """The record does not hold what it says."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Refused(message)


def no_repeats(pairs: list[tuple[str, object]]) -> dict[str, object]:
    out = dict(pairs)
    need(len(out) == len(pairs), "a key is given twice")
    return out


def put(target: Counts, source: Counts, failed: int) -> None:
    """Add source to target, with this many more failed parts"""
    target.extend([0] * (len(source) + failed - len(target)))
    for i, count in enumerate(source):
        target[i + failed] += count


def read_parts(system: str, k: int, start: int, length: int) -> list[list[Counts]]:
    """row[m][s][i]: ways to read m parts with i failed ones from the state s = start to the state s"""
    row = [[[1] if s == start else [] for s in range(k)]]
    for _ in range(length):
        new: list[Counts] = [[] for _ in range(k)]
        for s, counts in enumerate(row[-1]):
            if system == "consecutive":
                put(new[0], counts, 0)
                if s + 1 < k:
                    put(new[s + 1], counts, 1)
            else:
                put(new[min(s + 1, k - 1)], counts, 0)
                if s == k - 1:
                    put(new[0], counts, 1)
        row.append(new)
    return row


def count_line(system: str, k: int, most: int) -> list[Counts]:
    """N for every n up to most"""
    out = []
    for states in read_parts(system, k, 0 if system == "consecutive" else k - 1, most):
        total: Counts = []
        for counts in states:
            put(total, counts, 0)
        out.append(total)
    return out


def count_circle(system: str, k: int, most: int) -> list[Counts]:
    """N for every n from k to most; the entries before k are empty"""
    row = read_parts(system, k, 0, most - 1)
    out: list[Counts] = [[] for _ in range(k)]
    for n in range(k, most + 1):
        total: Counts = []
        if system == "consecutive":
            # `before` failed parts stand in front of the first working part, and s failed parts at the end; together they are one run.
            for before in range(k):
                if before < n:
                    for s in range(k - before):
                        put(total, row[n - 1 - before][s], before)
        else:
            # no failed part at all, or `before` working parts in front of the first failed one and s (or more, if s = k - 1) at the end
            put(total, [1], 0)
            for before in range(n):
                for s in range(max(0, k - 1 - before), k):
                    put(total, row[n - 1 - before][s], 1)
        out.append(total)
    return out


def count_all_sets(system: str, shape: str, n: int, k: int) -> Counts:
    starts = range(n - k + 1) if shape == "line" else range(n)
    windows = [sum(1 << ((a + j) % n) for j in range(k)) for a in starts]
    allowed = k - 1 if system == "consecutive" else 1
    out = [0] * (n + 1)
    for failed in range(1 << n):
        if all((failed & w).bit_count() <= allowed for w in windows):
            out[failed.bit_count()] += 1
    return out


def strip(counts: Counts) -> Counts:
    size = len(counts)
    while size and counts[size - 1] == 0:
        size -= 1
    return counts[:size]


def check_system(counts: Counts, n: int, witness: object, name: str) -> bool:
    c = [(n - i) * counts[i] - (i + 1) * (counts[i + 1] if i + 1 < len(counts) else 0) for i in range(len(counts))]
    if witness is None:
        need(all(c[i + 1] * counts[i] >= c[i] * counts[i + 1] for i in range(len(c) - 1)), f"{name}: IFR is not shown to be preserved")
        return True
    need(type(witness) is int and witness > 0, f"{name}: a witness must be a positive integer")
    assert isinstance(witness, int)
    m0 = m1 = c0 = c1 = 0
    power = 1  # witness ** i; m1 and c1 are the derivatives, times the witness
    for i in range(len(c)):
        m0 += counts[i] * power
        m1 += i * counts[i] * power
        c0 += c[i] * power
        c1 += i * c[i] * power
        power *= witness
    need(c1 * m0 < c0 * m1, f"{name}: the failure rate does not fall at z = {witness}")
    return False


def check(record: object) -> dict[tuple[str, str, int], tuple[int, int]]:
    """For each entry: the largest n and how many of its systems preserve IFR"""
    need(type(record) is list and len(record) > 0, "the record must be a list that is not empty")
    assert isinstance(record, list)
    out: dict[tuple[str, str, int], tuple[int, int]] = {}
    for entry in record:
        need(type(entry) is dict and set(entry) == {"system", "shape", "k", "witness"}, "wrong keys")
        system, shape, k, witness = entry["system"], entry["shape"], entry["k"], entry["witness"]
        need((system, shape) in KINDS, "an unknown kind of system")
        need(type(k) is int and 2 <= k <= MOST_K, f"k must be an integer from 2 to {MOST_K}")
        name = f"{system}, {shape}, k = {k}"
        need((system, shape, k) not in out, f"{name}: given twice")
        need(type(witness) is list and 1 <= len(witness) <= MOST_PARTS - k + 1, f"{name}: a list of values for n = k, k + 1, ... is expected")
        most = k + len(witness) - 1
        table = (count_line if shape == "line" else count_circle)(system, k, most)
        preserved = 0
        for n in range(k, most + 1):
            counts = strip(table[n])
            if n <= ALL_SETS:
                need(counts == strip(count_all_sets(system, shape, n, k)), f"{name}, n = {n}: the two counts differ")
            preserved += check_system(counts, n, witness[n - k], f"{name}, n = {n}")
        out[system, shape, k] = (most, preserved)
    return out


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        found = check(json.loads(path.read_text(), object_pairs_hook=no_repeats))
    except (Refused, ValueError) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    for (system, shape, k), (most, preserved) in found.items():
        print(f"ok: {system}, {shape}, k = {k}, n = {k} to {most}: {preserved} preserve IFR")
    largest = max(k for _, _, k in found)
    if all(found.get((*kind, k), (0, 0))[0] == 8 * k for kind in KINDS for k in range(2, largest + 1)):
        systems = sum(most - k + 1 for (_, _, k), (most, _) in found.items())
        print(
            f"CLAIM: for 2 <= k <= {largest} and k <= n <= 8k, in a line and in a circle, result.json says for each consecutive-k-out-of-n:F and "
            f"2-within-consecutive-k-out-of-n:F system whether it preserves IFR ({systems} systems, {sum(p for _, p in found.values())} of them do)"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
