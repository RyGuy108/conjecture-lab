"""Build result.json with the two C++ programs of this folder.

    python search.py closure          bounds and pinwheels (Theorems 3 and 4), about 10 seconds
    python search.py strips H Y ...   exact lists for the cross-sections H x Y (section 5 of PROOF.md)

Both update result.json. Entries of `strips` get "ci": true when verify.py should prove them as well.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).parent
RESULT = HERE / "result.json"


def compile_and_run(name: str, *args: int) -> list[list[str]]:
    with tempfile.TemporaryDirectory() as folder:
        program = Path(folder) / name
        subprocess.run(["g++", "-O2", "-std=c++20", "-o", program, HERE / f"{name}.cpp"], check=True)
        run = subprocess.run([program, *map(str, args)], capture_output=True, text=True, check=False)
    return [line.split() for line in run.stdout.splitlines()]


def closure() -> dict:
    lines = compile_and_run("closure", 230, 120, 73, 1)
    small = compile_and_run("closure", 100, 79, 7, 0)
    pins = lambda rows: [[int(v) for v in r[1:]] for r in rows if r[0] == "pin"]
    return {
        "all_sides": int(lines[0][1]),
        "size": 230,
        "largest_cube": 73,
        "faces": [{"h": int(r[1]), "from": int(r[2])} for r in lines if r[0] == "face"],
        "pinwheels": pins(lines),
        "small_cubes": {"all_sides": int(small[0][1]), "size": 100, "largest_cube": 7, "pinwheels": pins(small)},
    }


def strip(h: int, y: int) -> dict | None:
    row = compile_and_run("strip", h, y)[0]
    if "FAILED" in row:
        print("no result:", *row)
        return None
    h, y, states, *gens = map(int, row)
    ci = (h == 7 and y <= 22) or (h != 7 and states <= 400)
    return {"h": h, "y": y, "states": states, "generators": gens, "ci": ci}


def dump(data: dict) -> str:
    """JSON with one list entry to a line."""

    def show(value: object, pad: str) -> str:
        if isinstance(value, dict) and any(isinstance(v, (list, dict)) and k != "generators" for k, v in value.items()):
            body = ",\n".join(f"{pad} {json.dumps(k)}: {show(v, pad + ' ')}" for k, v in value.items())
            return "{\n" + body + "\n" + pad + "}"
        if isinstance(value, list) and value and isinstance(value[0], (list, dict)):
            return "[\n" + ",\n".join(f"{pad} {json.dumps(v)}" for v in value) + "\n" + pad + "]"
        return json.dumps(value)

    return show(data, "") + "\n"


def main(argv: list[str]) -> int:
    data = json.loads(RESULT.read_text()) if RESULT.exists() else {"strips": []}
    if argv[:1] == ["closure"]:
        data = {**closure(), "seven_to": 22, "strips": data["strips"]}
    elif argv[:1] == ["strips"] and len(argv) % 2:
        table = {(s["h"], s["y"]): s for s in data["strips"]}
        sides = [int(a) for a in argv[1:]]
        for h, y in zip(sides[::2], sides[1::2], strict=True):
            if (entry := strip(h, y)) is not None:
                table[h, y] = entry
        data["strips"] = [table[k] for k in sorted(table)]
    else:
        print(__doc__)
        return 2
    RESULT.write_text(dump(data))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
