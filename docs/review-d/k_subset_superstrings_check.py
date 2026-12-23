"""Review-D check of the recorded k-subset covers, written from the definition in STATEMENT.md.

A k-window is turned into a bit mask over [n]; a window counts only if the mask has k bits.
There are C(n,k) masks with k bits, so "C(n,k) different good masks" means every k-subset.
Lengths below are copied by hand from the claim in status.toml, so a dropped or altered entry in
result.json fails here even though the file itself would still be self-consistent.

Run from the repo root: python3 docs/review-d/k_subset_superstrings_check.py [result.json [blocks.json]]
Exact integers and Fractions only.
"""

import json
import sys
from fractions import Fraction
from math import comb

# Claimed exact minima m(n,k) = C(n,k)+k-1 (universal cycles).
EXACT = {
    (9, 4): 129, (9, 5): 130, (10, 4): 213, (10, 6): 215, (10, 7): 126, (11, 4): 333,
    (11, 5): 466, (11, 6): 467, (11, 8): 172, (12, 5): 796, (12, 6): 929, (13, 3): 288,
    (13, 4): 718, (13, 5): 1291, (18, 4): 3063,
}
# Upper bounds only; (8,5) and (8,6) are recorded but credited to the thesis.
UPPER = {(10, 5): 264, (12, 4): 508, (9, 6): 98, (8, 6): 37}
ALSO_EXACT = {(8, 5): 60}
BETA_QUOTED = {(10, 5): 260, (12, 4): 504, (9, 6): 91, (8, 6): 34}
ALPHABET = "0123456789abcdefghij"

# Prior art against the (10,5) entry: the 260-letter string over PONDERTHIS printed in the solution
# of IBM Research "Ponder This", November 2018 (credited there to Hermann Jurksch), copied
# 2026-12-22 from https://research.ibm.com/blog/ponder-this-november-2018
PONDER_THIS = (
    "NTEPHRDSOETNIHOREPDSITROSDNTRIODSPHERNTIPHROSETHPOISEDNHISODTHIROSNTIEDRHSTOIEHS"
    "NTDEHISTNRHISDTEHRISTPEDRNIHPSTNDIHPSEONRHSPTOERISPOERIDSPNEHIRPSNOTHDPSNOHETRSD"
    "POENRDTPONEHDPONRTDHPNROIDPNETRODHPIEONDTIPONHTRPOISNDRPIENSODHERNSPTIOEDHTPIEDO"
    "PTSREINOHDRIPTENSRDH"
)


def check_published_10_5():
    seq = ["PONDERTHIS".index(c) for c in PONDER_THIS]
    good = set(masks(seq, 5, len(seq) - 4)) - {None}
    assert len(seq) == 260 == beta(10, 5) and len(good) == comb(10, 5)
    print("ok published (10,5) string: length 260 = beta, all 252 subsets, so m(10,5) = 260")


def masks(seq, k, windows):
    """Masks of the first `windows` windows of seq read cyclically; None for a repeated symbol."""
    length = len(seq)
    out = []
    for start in range(windows):
        m = 0
        for j in range(k):
            m |= 1 << seq[(start + j) % length]
        out.append(m if bin(m).count("1") == k else None)
    return out


def ceil_frac(x):
    return -(-x.numerator // x.denominator)


def beta(n, k):
    share = Fraction(comb(n, k), n)
    return k + (n - k) * ceil_frac(share) + sum(
        ceil_frac(share - Fraction(i, k)) for i in range(1, k + 1)
    )


def word(text, n):
    seq = [ALPHABET.index(c) for c in text]
    assert all(v < n for v in seq), "symbol outside [n]"
    return seq


def main(result="problems/k_subset_superstrings/result.json",
         blocks="problems/k_subset_superstrings/blocks.json"):
    check_published_10_5()
    entries = json.load(open(result))["entries"]
    by_key = {(e["n"], e["k"]): e for e in entries}
    assert len(by_key) == len(entries), "duplicate (n,k)"
    want = {**EXACT, **UPPER, **ALSO_EXACT}
    assert set(by_key) == set(want), f"entry set differs: {set(by_key) ^ set(want)}"
    for (n, k), length in sorted(want.items()):
        e = by_key[(n, k)]
        total = comb(n, k)
        cover = word(e["cover"], n)
        assert len(cover) == length == e["length"], f"({n},{k}) length"
        linear = masks(cover, k, len(cover) - k + 1)  # no wrap-around
        assert len(set(linear) - {None}) == total, f"({n},{k}) linear cover misses a subset"
        note = f"({n},{k}) length {length} covers all {total} subsets linearly"
        if (n, k) in EXACT or (n, k) in ALSO_EXACT:
            assert length == total + k - 1, f"({n},{k}) not at the trivial bound"
            assert total % n == 0 and beta(n, k) == length, f"({n},{k}) beta differs"
            cycle = word(e["cycle"], n)
            assert len(cycle) == total
            cyclic = masks(cycle, k, total)
            assert None not in cyclic and len(set(cyclic)) == total, f"({n},{k}) not a ucycle"
            assert cover == cycle + cycle[: k - 1], f"({n},{k}) cover is not the cut cycle"
            note += "; universal cycle; meets C+k-1 = beta"
        else:
            assert BETA_QUOTED[(n, k)] == beta(n, k) <= length, f"({n},{k}) beta"
            assert total % n != 0, "a ucycle is not ruled out by counting"
            note += f"; beta {beta(n, k)}"
        print("ok", note)
    # blocks.json: the recorded cycle must be B g(B) g^2(B) ... for the recorded g.
    for r in json.load(open(blocks))["records"]:
        if "g" not in r:  # annealed covers stored as plain strings
            assert r["cover"] == by_key[(r["n"], r["k"])]["cover"]
            continue
        n, k, g = r["n"], r["k"], r["g"]
        assert sorted(g) == list(range(n)), f"({n},{k}) g is not a permutation"
        block = word(r["block"], n)
        power, expanded = list(range(n)), []
        while True:
            expanded += [power[v] for v in block]
            power = [g[v] for v in power]
            if power == list(range(n)):
                break
        e = by_key[(n, k)]
        if "cycle" in e:
            assert expanded == word(e["cycle"], n), f"({n},{k}) block does not expand to cycle"
            print(f"ok ({n},{k}) block of length {len(block)} expands to the cycle")
        else:
            doubled = "".join(ALPHABET[v] for v in expanded) * 2
            inside = e["cover"][: len(expanded)] in doubled
            print(f"info ({n},{k}) cover is {'a' if inside else 'NOT a'} piece of the expanded block")


if __name__ == "__main__":
    main(*sys.argv[1:])
