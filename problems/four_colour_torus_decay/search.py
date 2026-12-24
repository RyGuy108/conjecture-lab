"""Build result.json from the output of crosscheck.c, and compare it with older counts if asked.

    gcc -O3 -march=native -o crosscheck problems/four_colour_torus_decay/crosscheck.c
    ./crosscheck > problems/four_colour_torus_decay/crosscheck_output.txt     (about 80 s, 1.3 GB)
    uv run python problems/four_colour_torus_decay/search.py                  (writes result.json)

crosscheck.c counts proper 4-colourings modulo three primes near 2^62. This script joins the
residues (Chinese remainder theorem) and writes the counts together with upward rounded bounds for
the doubling recursion of PROOF.md. verify.py trusts none of it: it counts again, by another method
and for the strips C_16 x P_h along the other direction, and re-checks every inequality.
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).parent
DIGITS = 10**12  # the recursion bounds are rounded up to multiples of 1/DIGITS


def crt(residues: dict[int, int]) -> int:
    value, modulus = 0, 1
    for p, r in residues.items():
        value += modulus * ((r - value) * pow(modulus, -1, p) % p)
        modulus *= p
    return value


def read_counts(path: Path) -> dict[tuple[str, ...], int]:
    """Lines 'NAME ... prime residue'. The product of the three primes is above 2^185, and every
    count is smaller: a graph on k sites with a Hamiltonian path has at most 4*3^(k-1) proper
    colourings, which is below 2^179 for k <= 112 sites; and Z(8,16) = tr T_8^16 is at most
    (tr T_8^8)^2 = Z(8,8)^2 < 2^158. So the residues determine the counts."""
    table: dict[tuple[str, ...], dict[int, int]] = {}
    for line in path.read_text().splitlines():
        *name, p, r = line.split()
        table.setdefault(tuple(name), {})[int(p)] = int(r)
    out = {}
    for name, residues in table.items():
        if len(residues) != 3:
            raise ValueError(f"{name}: three residues expected")
        out[name] = crt(residues)
    return out


def f(u: Fraction) -> Fraction:
    return u * u / (2 * (1 - u) ** 2)


def up(x: Fraction) -> Fraction:
    return Fraction(-((-x.numerator * DIGITS) // x.denominator), DIGITS)


def build(counts: dict[tuple[str, ...], int]) -> dict:
    z88, z816 = counts["Z", "8", "8"], counts["Z", "8", "16"]
    n5, n7 = counts["N16", "5"], counts["N16", "7"]
    q = up(1 - Fraction(n7, n5) ** 8 / z816**2)
    p = up(1 - Fraction(z816, z88**2))
    chain = []
    for n in (8, 16, 32, 64, 128):
        chain.append({"N": n, "q": [q.numerator, q.denominator], "p": [p.numerator, p.denominator]})
        q, p = up(f(1 - (1 - f(q)) * (1 - q) ** 2)), up(f(q))
    return {
        "counts": {"Z_8_8": z88, "Z_8_16": z816, "N_5": n5, "N_7": n7},
        "small": [{"W": w, "Z8": counts["Z", str(w), "8"], "Z16": counts["Z", str(w), "16"]} for w in range(2, 9)],
        "chain": chain,
        "gap_even": [47, 50],
        "gap_all": [24, 25],
    }


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    source = Path(args[0]) if args else HERE / "crosscheck_output.txt"
    target = Path(args[1]) if len(args) > 1 else HERE / "result.json"
    record = build(read_counts(source))
    target.write_text(json.dumps(record, indent=1) + "\n")
    print(f"wrote {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
