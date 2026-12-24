"""Write claims.toml: one exact claim per recorded value (README.md gives the format).

Run from the repo root: uv run python problems/quadratic_vdw_four_colour/make_claims.py

The values are read from result.json and result_slow.json; this script only words them and names
the previous best. Nothing is claimed new, for the reasons in STATEMENT.md (Verdict). The test
checks that the committed claims.toml is what this script writes.
"""

from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).parent
RECORDS = ("result.json", "result_slow.json")

HEADER = """\
# What this problem establishes; format in README.md. Written by make_claims.py, not by hand.
# W(P; 4) is Definition 1.3 of arXiv:2611.14913 (d over all integers; STATEMENT.md). Nothing is
# claimed new: the values are published, follow in one line from published ones, or are plain finite
# computations of no independent interest beside the published general bound (STATEMENT.md, Verdict).
# NOT claimed: the values and lower bounds of RESULT.md that rest on SAT runs outside this folder,
# and C_4 = 57.
"""

KGRW = "Kumthekar, Gasarch, Regli, Whitehouse, arXiv:2611.14913"
ONEILL = (
    "O'Neill, Kirkby, 'Astra', The optimal constant for four-colour quadratic van der Waerden numbers, "
    "25 November 2026, github.com/charlieoneill11/maths-releases (LaTeX source opened 2026-12-24)"
)
TABLE_1 = {(1, 1), (2, 1), (3, 1), (2, 7), (1, 7), (2, 9), (1, 9), (3, 7), (3, 11)}
THEOREM_2 = {(1, j) for j in (2, 3, 4, 5, 6, 8)}
NOTES = {
    (5, 9): f"; the value is within reach of the methods of {KGRW} (RESULT.md)",
    (1, 11): "; the same result as W(2 x^2 + 11 x; 4) = 23, by Proposition 2.9 of arXiv:2611.14913",
    (2, 11): "; the same result as W(1 x^2 + 11 x; 4) = 45, by Proposition 2.9 of arXiv:2611.14913",
}


def general_bound(e: int, f: int) -> tuple[int, str]:
    """The least upper bound on W(e x^2 + f x; 4) that the O'Neill, Kirkby and Astra paper gives
    for all pairs of a range: (bound, where). For coprime e, f >= 1."""
    bounds = [(57 * e + 39 * f + 1, "Theorem 1")]
    if e >= 6 * f:
        bounds.append((57 * e + 11 * f + 1, "the near-axis theorem, e >= 6f"))
    if not any(f == d * e for d in range(1, 9)):
        crop = 64 * e + 10 * f - 2 * min(8 * f, e + f, 2 * e) + 1
        bounds.append((crop, "the corollary on the 350-point set, f not in e, ..., 8e"))
    return min(bounds)


def previous(e: int, f: int, w: int) -> tuple[str, str]:
    """(previous_best, previous_best_source)."""
    if (e, f) in TABLE_1:
        return f"= {w}", f"{KGRW}, Table 1 (opened 2026-12-13)"
    if (e, f) == (1, 0):
        return f"= {w}", "Canakci et al., arXiv:2312.01159 (opened 2026-12-24)"
    if (e, f) in THEOREM_2:
        return f"= {w}", f"{ONEILL}, Theorem 2"
    if (e, f) in ((2, 3), (2, 5)):
        return f"= {w}", (
            f"not printed in this form; W(1 x^2 + {f} x; 4) = {2 * w - 1} in {ONEILL}, Theorem 2, and "
            "W(x^2 + fx; r) = 2 W(2x^2 + fx; r) - 1 for odd f, arXiv:2611.14913, Proposition 2.9"
        )
    bound, where = general_bound(e, f)
    return f"<= {bound}", (
        f"general bound: {ONEILL}, {where}; no earlier exact value found (STATEMENT.md, 2026-12-24)"
        + NOTES.get((e, f), "")
    )


def claims_toml() -> str:
    out = [HEADER]
    for record in RECORDS:
        for i, ent in enumerate(json.loads((HERE / record).read_text())["entries"]):
            e, f, w = ent["e"], ent["f"], ent["W"]
            best, source = previous(e, f, w)
            out.append(f'''
[[claim]]
id = "w_{e}_{f}"
quantity = "W(e x^2 + f x; 4)"
parameters = {{ e = {e}, f = {f} }}
kind = "exact"
value = "{w}"
method = "exhaustive"
check = "ci"
verify = "verify.py"
record = "{record}"
bind = {{ value = "/entries/{i}/W", e = "/entries/{i}/e", f = "/entries/{i}/f" }}
novelty = "none"
previous_best = "{best}"
previous_best_source = "{source}"
''')
    return "".join(out)


def main() -> int:
    (HERE / "claims.toml").write_text(claims_toml())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
