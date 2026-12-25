"""The slabs of h for the programs t, p, x, with exact dyadic ends (PROOF_LOWFIELD.md, sections 2 to 5).

HX is the field from which x uses the argument with fixed M (Lemma L4); TOP > h*. Printed: number, ends, and the arguments
of the program: the alpha window (T), mode and size of the corner V (P), mode and half width of the tube (X).
"""

import sys
from fractions import Fraction as F

HX = F(1485, 512)
TOP = F(24069, 8192)
assert TOP > F(293808, 100000) and HX < TOP


def T():
    L = (
        [(F(k, 16), F(k + 1, 16), "-.28", ".28") for k in range(38)]
        + [(F(k, 32), F(k + 1, 32), "-.38", ".38") for k in range(76, 92)]
        + [(F(92, 32), HX, "-.38", ".38"), (HX, F(187, 64), "-.38", ".52"), (F(187, 64), TOP, "-.38", ".52")]
    )
    return L


def P():
    L = [(F(0), F(19, 64), "z", ".09375")] + [
        (F(19, 64) + F(k, 16), F(19, 64) + F(k + 1, 16), "n", ".09375") for k in range(39)
    ]
    a = L[-1][1]
    while a < TOP:
        b = min(a + F(1, 32), TOP)
        L.append((a, b, "n", ".046875"))
        a = b
    return L


def X():
    L = [(F(3 * k, 64), F(3 * k + 3, 64), "0", ".2" if k < 51 else ".3") for k in range(61)]
    L.append((L[-1][1], HX, "0", ".3"))
    L.append((HX - F(1, 2048), HX, "cut", ".3"))
    return L


S = dict(T=T(), P=P(), X=X())
for n in "TP":
    assert S[n][0][0] == 0 and S[n][-1][1] == TOP and all(a[1] == b[0] for a, b in zip(S[n], S[n][1:]))
assert S["X"][0][0] == 0 and S["X"][-2][1] == HX and all(a[1] == b[0] for a, b in zip(S["X"][:-1], S["X"][1:-1]))
assert all(F(float(x)) == x for n in S for s in S[n] for x in s[:2])
if __name__ == "__main__":
    for k, (a, b, *r) in enumerate(S[sys.argv[1]]):
        print(k, repr(float(a)), repr(float(b)), *r)
