"""Write the verify.py controls from result.json (run from the repo root):
    uv run python problems/qary_covering_codes/make_controls.py

good/: the recorded K_7(8,5) code alone (a reproduction, flagged as such).
bad/: near misses a buggy checker could accept, each built from a recorded code.
"""

from __future__ import annotations

import copy
import json
from pathlib import Path

HERE = Path(__file__).parent
GOOD = HERE / "controls" / "verify" / "good"
BAD = HERE / "controls" / "verify" / "bad"


def main() -> int:
    data = json.loads((HERE / "result.json").read_text())
    by_cell = {(e["q"], e["n"], e["R"]): e for e in data["codes"]}
    e785 = by_cell[(7, 8, 5)]
    e773 = by_cell[(7, 7, 3)]
    GOOD.mkdir(parents=True, exist_ok=True)
    BAD.mkdir(parents=True, exist_ok=True)

    def dump(path: Path, entries: list[dict]) -> None:
        path.write_text(json.dumps({"codes": entries}, separators=(",", ":")) + "\n")

    dump(GOOD / "k7_8_5_linear49.json", [e785])

    # one word removed: M = 342 < 343 and every field consistent, but 3-covering fails
    e = copy.deepcopy(e773)
    e["code"] = e["code"][1:]
    e["M"] = 342
    e["reproduction"] = False
    dump(BAD / "k7_7_3_one_word_removed.json", [e])

    # wrong radius: the 49-word code does not cover Z_7^8 with radius 4
    e = copy.deepcopy(e785)
    e["R"] = 4
    e["incumbent"] = 343
    e["reproduction"] = False
    dump(BAD / "k7_8_5_radius_4.json", [e])

    # wrong alphabet: the 49 words read as a code over Z_8 do not cover Z_8^8
    e = copy.deepcopy(e785)
    e["q"] = 8
    e["incumbent"] = 90
    e["reproduction"] = False
    dump(BAD / "k7_8_5_read_as_q8.json", [e])

    # a duplicated word: 49 listed words but only 48 distinct (and they do not cover)
    e = copy.deepcopy(e785)
    e["code"][0] = list(e["code"][1])
    dump(BAD / "k7_8_5_duplicate_word.json", [e])

    # duplicate padding: 48 distinct words + a repeat, claimed as M = 49 below 50
    e = copy.deepcopy(e785)
    e["code"] = e["code"] + [list(e["code"][0])]
    e["M"] = 50
    e["incumbent"] = 51
    e["reproduction"] = False
    dump(BAD / "k7_8_5_padded_with_duplicate.json", [e])

    # equal to the incumbent but not flagged as a reproduction
    e = copy.deepcopy(e785)
    e["reproduction"] = False
    dump(BAD / "k7_8_5_not_below_incumbent.json", [e])

    # a good entry followed by a bad one: the whole file must fail
    e = copy.deepcopy(e773)
    e["code"] = e["code"][:-1]
    e["M"] = 342
    e["reproduction"] = False
    dump(BAD / "good_then_bad.json", [e785, e])

    # an entry outside the alphabet
    e = copy.deepcopy(e785)
    e["code"][3] = [7] + e["code"][3][1:]
    dump(BAD / "k7_8_5_symbol_7.json", [e])

    # a word of the wrong length
    e = copy.deepcopy(e785)
    e["code"][5] = e["code"][5][:-1]
    dump(BAD / "k7_8_5_short_word.json", [e])

    # q outside the problem's range 6..21 (a binary repetition code, which does cover)
    dump(BAD / "q2_out_of_range.json", [{"q": 2, "n": 3, "R": 1, "M": 2, "incumbent": 2, "reproduction": True, "code": [[0, 0, 0], [1, 1, 1]]}])

    # M field as a float
    e = copy.deepcopy(e785)
    e["M"] = 49.0
    dump(BAD / "k7_8_5_float_M.json", [e])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
