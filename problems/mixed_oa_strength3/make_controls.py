"""Regenerate controls/verify/{good,bad}/ from result.json.

Run from the repo root: uv run python problems/mixed_oa_strength3/make_controls.py
"""

from __future__ import annotations

import copy
import json
from pathlib import Path

HERE = Path(__file__).parent
GOOD, BAD = HERE / "controls/verify/good", HERE / "controls/verify/bad"


def main() -> int:
    arrays = json.loads((HERE / "result.json").read_text())["arrays"]
    base, new11, new12 = arrays[0], arrays[1], arrays[2]
    oa96_3, oa96_43, oa96_64, oa96_443 = arrays[3], arrays[4], arrays[5], arrays[6]
    GOOD.mkdir(parents=True, exist_ok=True)
    BAD.mkdir(parents=True, exist_ok=True)

    def dump(folder: Path, name: str, entries: list) -> None:
        (folder / name).write_text(json.dumps({"arrays": entries}, separators=(",", ":")) + "\n")

    dump(GOOD, "oa80_5_2x10_reproduction.json", [base])
    dump(GOOD, "oa80_5_2x11.json", [new11])
    dump(GOOD, "oa80_5_2x12.json", [new12])
    dump(GOOD, "oa96_3_2x18.json", [oa96_3])
    dump(GOOD, "oa96_4_3_2x11.json", [oa96_43])
    dump(GOOD, "oa96_6_4_2x10.json", [oa96_64])
    dump(GOOD, "oa96_4_4_3_2x8.json", [oa96_443])
    # a smaller good array: OA(16; 2^4 ...) is not mixed; use three blocks of the regular
    # OA(8; 2^4; 3) (columns v = 1, 2, 4, 7 of F_2^3, no lines), giving OA(24; 3 * 2^4; 3)
    small = []
    for b in range(3):
        for u in range(8):
            small.append([b] + [bin(u & v).count("1") & 1 for v in (1, 2, 4, 7)])
    dump(GOOD, "oa24_3_2x4.json", [{"N": 24, "levels": [3, 2, 2, 2, 2], "best_known": 4,
                                     "reproduction": True, "array": small}])

    def bad(name: str, f) -> None:
        e = copy.deepcopy(base)
        out = f(e)
        dump(BAD, name, out if isinstance(out, list) else [e])

    bad("one_bit_flipped.json", lambda e: e["array"][17].__setitem__(3, 1 - e["array"][17][3]))
    bad("two_rows_swapped_between_blocks.json",
        lambda e: e["array"].__setitem__(5, [1] + e["array"][5][1:]) or e["array"].__setitem__(20, [0] + e["array"][20][1:]))
    bad("no_reproduction_flag.json", lambda e: e.pop("reproduction"))
    bad("below_best_known.json", lambda e: [{**e, "levels": e["levels"][:-1], "array": [r[:-1] for r in e["array"]]}])
    bad("best_known_inflated.json", lambda e: e.__setitem__("best_known", 11))
    bad("last_row_missing.json", lambda e: e.__setitem__("array", e["array"][:-1]))
    bad("binary_entry_2.json", lambda e: e["array"][0].__setitem__(4, 2))
    bad("float_entry.json", lambda e: e["array"][0].__setitem__(4, float(e["array"][0][4])))
    bad("five_level_read_as_four.json", lambda e: e["levels"].__setitem__(0, 4))
    bad("duplicated_column.json", lambda e: [{**e, "levels": e["levels"] + [2], "array": [r + [r[1]] for r in e["array"]]}])
    bad("good_then_bad.json", lambda e: [copy.deepcopy(base), {**e, "reproduction": None}])

    def bad11(name: str, f) -> None:
        e = copy.deepcopy(new11)
        f(e)
        dump(BAD, name, [e])

    bad11("a11_one_bit_flipped.json", lambda e: e["array"][63].__setitem__(9, 1 - e["array"][63][9]))
    # complement one column inside block 3 only (rows 48..63): still strength 2, breaks strength 3
    bad11("a11_column_negated_in_one_block.json",
          lambda e: [r.__setitem__(1, 1 - r[1]) for r in e["array"][48:64]])
    bad11("a11_best_known_claimed_11.json", lambda e: e.__setitem__("best_known", 11))
    bad11("a11_block_label_swapped.json",
          lambda e: e["array"][0].__setitem__(0, 1) or e["array"][16].__setitem__(0, 0))

    def bad12(name: str, f) -> None:
        e = copy.deepcopy(new12)
        f(e)
        dump(BAD, name, [e])

    bad12("a12_one_bit_flipped.json", lambda e: e["array"][40].__setitem__(12, 1 - e["array"][40][12]))
    # complement the new (12th) two-level column inside block 0 only: strength 2, not 3
    bad12("a12_new_column_negated_in_block0.json",
          lambda e: [r.__setitem__(12, 1 - r[12]) for r in e["array"][0:16]])
    # the other one-column extension's vector in block 0 (column 12 of block 0 as <u, 2>)
    bad12("a12_new_column_wrong_vector.json",
          lambda e: [r.__setitem__(12, bin(u & 2).count("1") & 1) for u, r in enumerate(e["array"][0:16])])
    bad12("a12_best_known_claimed_12.json", lambda e: e.__setitem__("best_known", 12))

    def bad_of(src: dict, name: str, f) -> None:
        e = copy.deepcopy(src)
        f(e)
        dump(BAD, name, [e])

    bad_of(oa96_3, "oa96_3_2x18_one_bit_flipped.json",
           lambda e: e["array"][50].__setitem__(10, 1 - e["array"][50][10]))
    # complement one binary column in the bottom 48 rows only: still strength 2, breaks strength 3
    bad_of(oa96_3, "oa96_3_2x18_bottom_half_negated.json",
           lambda e: [r.__setitem__(1, 1 - r[1]) for r in e["array"][48:96]])
    bad_of(oa96_3, "oa96_3_2x18_best_known_18.json", lambda e: e.__setitem__("best_known", 18))
    bad_of(oa96_43, "oa96_4_3_2x11_one_entry_changed.json",
           lambda e: e["array"][12].__setitem__(0, (e["array"][12][0] + 1) % 4))
    bad_of(oa96_64, "oa96_6_4_2x10_one_entry_changed.json",
           lambda e: e["array"][7].__setitem__(0, (e["array"][7][0] + 1) % 6))
    bad_of(oa96_443, "oa96_4_4_3_2x8_one_bit_flipped.json",
           lambda e: e["array"][80].__setitem__(5, 1 - e["array"][80][5]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
