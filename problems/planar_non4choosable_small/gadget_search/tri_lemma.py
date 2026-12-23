# Lemma used by hubsat.py, checked by brute force over every way to identify the symbols involved.
# After the hub vertices are coloured, a triangle component whose vertices keep lists of size 2 is
# uncolourable only if all three reduced lists equal one 2-set S. A "side" triangle (vertices
# seeing hubs {x}, {y}, {x,y}; lists S+{a}, S+{a,b}, S+{b} under phi(x)=a, phi(y)=b) can then
# block at most one value pair (phi(x), phi(y)); a "centre" triangle (hubs {x,y}, {x,w}, {y,w})
# at most one value triple. Two blocked patterns with the same lists would need two choices
# (S, phi) and (S', phi') giving equal lists; every identification of the 8 (side) or 10 (centre)
# symbols is tried. Exit status 0 iff no such pair exists for either shape.
import sys


def rgs(k):
    """All ways to identify k symbols (restricted growth strings)."""
    def rec(i, m, cur):
        if i == k:
            yield tuple(cur)
            return
        for v in range(m + 1):
            cur.append(v)
            yield from rec(i + 1, max(m, v + 1), cur)
            cur.pop()
    yield from rec(0, 0, [])


def side_counterexamples() -> int:
    bad = 0
    for s in rgs(8):
        S, a, b = {s[0], s[1]}, s[2], s[3]
        S2, a2, b2 = {s[4], s[5]}, s[6], s[7]
        if len(S) < 2 or len(S2) < 2 or a == b or a2 == b2:
            continue
        if a in S or b in S or a2 in S2 or b2 in S2 or (a, b) == (a2, b2):
            continue
        if S | {a} == S2 | {a2} and S | {a, b} == S2 | {a2, b2} and S | {b} == S2 | {b2}:
            bad += 1
    return bad


def centre_counterexamples() -> int:
    bad = 0
    for s in rgs(10):
        S, A, B, C = {s[0], s[1]}, s[2], s[3], s[4]
        S2, A2, B2, C2 = {s[5], s[6]}, s[7], s[8], s[9]
        if len(S) < 2 or len(S2) < 2 or len({A, B, C}) < 3 or len({A2, B2, C2}) < 3:
            continue
        if S & {A, B, C} or S2 & {A2, B2, C2} or (A, B, C) == (A2, B2, C2):
            continue
        if S | {A, C} == S2 | {A2, C2} and S | {A, B} == S2 | {A2, B2} and S | {B, C} == S2 | {B2, C2}:
            bad += 1
    return bad


if __name__ == "__main__":
    sb, cb = side_counterexamples(), centre_counterexamples()
    print("side: two blocked pairs possible in", sb, "cases; centre: two blocked triples in", cb, "cases")
    sys.exit(0 if sb == 0 and cb == 0 else 1)
