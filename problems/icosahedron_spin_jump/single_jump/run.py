"""The whole rigorous computation for PROOF_LOWFIELD.md from nothing: about 12 minutes on one core.

    uv run python problems/icosahedron_spin_jump/single_jump/run.py [--work DIR] [--jobs N] [--keep] [--sample]

Steps: exact.py; a random test of the interval operations (t0.cpp); the programs t, p and x on all slabs of slabs.py
(Propositions T, P and X); glue.py; corollary.cpp; the second check of the boxes, check_x.py. The last line is VERIFIED only if every step
succeeds. Everything is written to DIR (default: icosahedron_single_jump in the temporary folder), nothing to the
repository. --keep takes up finished slabs of an earlier run. Needs g++, a processor with AVX, and numpy.

Afterwards the new files are compared with SHA256SUMS, records/glue.out and records/corollary.out. A difference is
reported but is not an error, because each run proves its own records: the multipliers in X come from floating-point
steps that use the logarithm of the C library.

--sample does one slab each of T, P and X, glues it with the recorded T and P, and does fail when T or P differ.
"""

import argparse
import gzip
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from slabs import S

HERE = Path(__file__).resolve().parent
RECORDS = HERE / "records"
FLAGS = ["-O2", "-mavx", "-frounding-math", "-ffp-contract=off"]
SUFFIX = {"T": "txt", "P": "txt", "X": "bin"}
ENV = {**os.environ, "TAB": str(HERE / "tab.txt"), "OPENBLAS_NUM_THREADS": "1", "PYTHON": sys.executable}


def build(name: str, folder: Path) -> Path:
    program = folder / name
    subprocess.run([os.environ.get("CXX", "g++"), *FLAGS, "-o", program, HERE / f"{name}.cpp"], check=True)
    return program


def output(*command: object) -> str:
    """The output of a step that must succeed."""
    done = subprocess.run([str(x) for x in command], cwd=HERE, env=ENV, capture_output=True, text=True)
    if done.returncode:
        raise SystemExit(f"FAILED {command}\n{done.stdout[-2000:]}\n{done.stderr[-2000:]}")
    return done.stdout


def slab(work: Path, kind: str, k: int) -> str:
    """Runs one slab; the record DIR/T/0.txt.gz and so on appears only when the program has finished without a failure."""
    a, b, *rest = S[kind][k]
    record = work / kind / f"{k}.{SUFFIX[kind]}.gz"
    if record.exists():
        return ""
    plain = record.with_suffix("")
    line = output(work / kind.lower(), repr(float(a)), repr(float(b)), *rest, plain)
    part = record.with_suffix(".tmp")
    part.write_bytes(gzip.compress(plain.read_bytes(), 9, mtime=0))
    part.rename(record)
    plain.unlink()
    return line


def digest(record: Path) -> str:
    return hashlib.sha256(gzip.decompress(record.read_bytes())).hexdigest()


def recorded() -> dict[str, str]:
    """SHA-256 of the uncompressed record files of the run that is described in RESULT.md."""
    lines = (HERE / "SHA256SUMS").read_text().split("\n")
    return {name: value for value, name in (line.split() for line in lines if line)}


def different(work: Path, names: list[str]) -> list[str]:
    known = recorded()
    return [n for n in names if digest(work / f"{n}.gz") != known.get(n)]


def tested_intervals(work: Path) -> None:
    if output(build("t0", work)).split("\n")[-2] != "bad 0":
        raise SystemExit("FAILED: the interval operations")


def sample(work: Path) -> int:
    """One slab of each kind (T 0, P 0, X 20), in about half a minute, most of it compilation."""
    print(output(sys.executable, HERE / "exact.py").strip())
    tested_intervals(work)
    for kind, k in (("T", 0), ("P", 0), ("X", 20)):
        build(kind.lower(), work)
        print(slab(work, kind, k).strip())
    wrong = different(work, ["T/0.txt", "P/0.txt"])
    if wrong:
        print("FAILED: other records than in SHA256SUMS:", *wrong)
        return 1
    same = not different(work, ["X/20.bin"])
    print("T/0 and P/0 are the recorded files; X/20", "is too" if same else "differs, which is allowed (see run.py)")
    print(output(sys.executable, HERE / "check_x.py", work, 20).strip())
    for kind in "TP":  # the new slab together with all recorded ones
        for record in (RECORDS / kind).iterdir():
            if record.name != "0.txt.gz":
                shutil.copy(record, work / kind)
    print(output(sys.executable, HERE / "glue.py", work, 20).strip())
    print("SAMPLE OK")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--work", type=Path, default=Path(tempfile.gettempdir()) / "icosahedron_single_jump")
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--keep", action="store_true")
    parser.add_argument("--sample", action="store_true")
    args = parser.parse_args()
    work = args.work.resolve()
    for kind in "TPX":
        if not args.keep:
            shutil.rmtree(work / kind, ignore_errors=True)
        (work / kind).mkdir(parents=True, exist_ok=True)
    if args.sample:
        return sample(work)

    start = last = time.time()

    def step(text: str) -> None:
        nonlocal last
        print(f"{text}   [{time.time() - last:.0f} s]", flush=True)
        last = time.time()

    compiler = output(os.environ.get("CXX", "g++"), "--version").split("\n")[0]
    print("compiler:", compiler, *FLAGS)
    step(output(sys.executable, HERE / "exact.py").strip())
    tested_intervals(work)
    step("interval operations: 2000000 random tests")
    with ThreadPoolExecutor(args.jobs) as pool:
        for kind in "TPX":
            build(kind.lower(), work)
            lines = list(pool.map(lambda k, kind=kind: slab(work, kind, k), range(len(S[kind]))))
            (work / f"{kind}.log").write_text("".join(lines))
            step(f"{kind}: all {len(lines)} slabs finished")
        glued = output(sys.executable, HERE / "glue.py", work)
        step(glued.strip())
        corollary = output(build("corollary", work))
        step(corollary.strip())
        parts = [f"all:{p}/{args.jobs}" for p in range(args.jobs)]
        lines = list(pool.map(lambda p: output(sys.executable, HERE / "check_x.py", work, p), parts))
        (work / "check_x.log").write_text("".join(lines))
        step("second check of the boxes: " + "; ".join(x.strip().split("\n")[-1] for x in lines))
    names = [f"{kind}/{k}.{SUFFIX[kind]}" for kind in "TPX" for k in range(len(S[kind]))]
    (work / "SHA256SUMS").write_text("".join(f"{digest(work / f'{n}.gz')}  {n}\n" for n in names))
    (work / "glue.out").write_text(glued)
    (work / "corollary.out").write_text(corollary)
    if (HERE / "SHA256SUMS").exists():
        wrong = different(work, names)
        wrong += [n for n in ("glue.out", "corollary.out") if (work / n).read_text() != (RECORDS / n).read_text()]
        n = len(names) + 2
        print(f"compared with the recorded run: {n - len(wrong)} of {n} files identical", *wrong[:9])
    print(f"VERIFIED   [{time.time() - start:.0f} s]")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
