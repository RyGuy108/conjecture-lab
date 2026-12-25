"""Negative controls for the rigorous computation: each of them must fail, and the last line is OK only if all of them do.

    uv run python problems/icosahedron_spin_jump/single_jump/controls.py DIR [--sample]

DIR is the work folder of a finished run.py (its programs t, p, x and its records are used, and it is not changed). About a
minute. --sample needs only DIR from run.py --sample and does five of the thirteen.
"""

import gzip
import os
import shutil
import struct
import subprocess
import sys
import tempfile
from collections.abc import Callable
from pathlib import Path

import check_x
import glue
import numpy as np
import recs

HERE = Path(__file__).resolve().parent
RESULTS: list[bool] = []


def control(name: str, failed: bool, info: str = "") -> None:
    RESULTS.append(bool(failed))
    print(("fails as it must: " if failed else "CONTROL DID NOT FAIL: ") + name, "|", info, flush=True)


def program(work: Path, scratch: Path, title: str, name: str, *arguments: str) -> None:
    command = [work / name, *arguments]
    done = subprocess.run(command, capture_output=True, text=True, cwd=scratch, env={**os.environ, "TAB": str(HERE / "tab.txt")})
    control(title, done.returncode != 0 and not (scratch / "c.out").exists(), done.stdout.strip().replace("\n", " ")[:150])


def refused(name: str, step: Callable) -> None:
    """A check in Python that must raise an AssertionError."""
    try:
        step()
    except AssertionError as error:
        control(name, True, f"AssertionError {error}"[:60])
    else:
        control(name, False)


# Changes of a record -------------------------------------------------------------------------------------------------


def box_removed(d: bytes) -> bytes:
    nc, n1, n2 = struct.unpack("3q", d[32:56])
    i = d.index(b"O", 56)
    return d[:32] + struct.pack("3q", nc - 1, n1, n2) + d[56:i] + d[i + 1 :]


def box_called_tube(d: bytes) -> bytes:
    """An accepted box far from the tube becomes a tube box, with its multipliers taken out, so that the file stays well formed."""
    nc, n1, n2 = struct.unpack("3q", d[32:56])
    code = bytearray(d[56 : 56 + nc])
    i = code.index(b"O")
    j = code[:i].count(b"O")
    code[i] = ord("T")
    m = n1 // 12
    raw = d[56 + nc : 56 + nc + 2 * n1]
    raw = b"".join(raw[k * m : (k + 1) * m][:j] + raw[k * m : (k + 1) * m][j + 1 :] for k in range(24))
    return d[:32] + struct.pack("3q", nc, n1 - 12, n2) + bytes(code) + raw + d[56 + nc + 2 * n1 :]


def column_removed(d: bytes) -> bytes:
    lines = d.decode().split("\n")
    c = [i for i, x in enumerate(lines) if x.startswith("C")]
    k = len(c) // 2
    lines = lines[: c[k]] + lines[c[k + 1] :]
    return "\n".join(lines).replace(f"END {len(c)}", f"END {len(c) - 1}").encode()


def alpha_patch_removed(d: bytes) -> bytes:
    lines = d.decode().split("\n")
    c = [i for i, x in enumerate(lines) if x.startswith("C")][3]
    del lines[c + 3]
    head = lines[c].split()
    lines[c] = " ".join([*head[:-1], str(int(head[-1]) - 1)])
    return "\n".join(lines).encode()


def p_patch_removed(d: bytes) -> bytes:
    lines = d.decode().split("\n")
    c = [i for i, x in enumerate(lines) if x.startswith("P")]
    del lines[c[10]]
    return "\n".join(lines).replace(f"END {len(c)}", f"END {len(c) - 1}").encode()


def main() -> int:
    work, small = Path(sys.argv[1]).resolve(), "--sample" in sys.argv
    rng = np.random.default_rng(1)
    xs = 20 if small else 0  # the X slab whose record is changed
    with tempfile.TemporaryDirectory() as name:
        scratch = Path(name)
        slab = (".984375", "1.046875", "n", ".09375", "c.out")
        program(work, scratch, "P with the 2-fold axis as reference", "p", *slab, "0", "0")
        if not small:
            program(work, scratch, "P with the 5-fold axis as reference", "p", *slab, "0", ".6180339887")
            window = ("2.953125", "2.9541015625", "0", ".3", "c.out", "40")
            program(work, scratch, "X above h* (h = 2.953)", "x", *window)
            program(work, scratch, "T on a window reaching alpha near 0 at h = 1", "t", "1", "1.0625", "-3.9", ".28", "c.out")
        program(work, scratch, "T on a window reaching too large alpha at h = 1", "t", "1", "1.0625", "-.28", "2.5", "c.out")
        if not small:
            b = check_x.slab(20, lambda box, lam: (box, lam + rng.choice([-0.1, 0.1], lam.shape)), work)
            control("X slab 20 with multipliers changed by +-0.1", b > 0, f"{b} boxes refused")
        b = check_x.slab(20, lambda box, lam: (np.c_[box[:, :4], box[:, 4:] * 1.5], lam), work)
        control("X slab 20 with boxes enlarged 1.5 times", b > 0, f"{b} boxes refused")

        for kind in "TPX":
            shutil.copytree(work / kind, scratch / kind)

        def changed(title: str, kind: str, k: int, change: Callable, step: Callable) -> None:
            path = scratch / kind / f"{k}.{'bin' if kind == 'X' else 'txt'}.gz"
            before = path.read_bytes()
            path.write_bytes(gzip.compress(change(gzip.decompress(before)), 1))
            refused(title, step)
            path.write_bytes(before)

        together = lambda: glue.main(scratch, [xs])  # noqa: E731
        changed("X record with one box removed", "X", xs, box_removed, lambda: recs.xslab(xs, scratch))
        changed("X record with an accepted box called a tube box (glue)", "X", xs, box_called_tube, together)
        if not small:
            changed("T record with one column removed (glue)", "T", 20, column_removed, together)
            changed("T record with one alpha patch removed (glue)", "T", 20, alpha_patch_removed, together)
            changed("P record with one patch removed (glue)", "P", 5, p_patch_removed, together)
        together()
        print("the unchanged copy passes")
    print(f"CONTROLS: {sum(RESULTS)} of {len(RESULTS)} fail as they must:", "OK" if all(RESULTS) else "NOT OK")
    return 0 if all(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
