"""Check every recorded LRAT refutation with drat-trim's lrat-check and write drat_trim_lrat.json.

Run from the repo root (drat-trim built from github.com/marijnheule/drat-trim, commit 2e3b2dc):
    python3 problems/chromatic_gallai_ramsey_cliques/drat_trim_check.py \
        --lrat-check PATH/TO/drat-trim/lrat-check --scratch DIR [--kept DIR ...] [--jobs 2]

For each upper run in table3.json and four_colour.json (kind "upper"), in order of proof size:
1. rebuild the canonical CNF with search.py and require its SHA-256 and clause count to equal
   the record's (verify.py does the same rebuild with its own code);
2. take the proof DIR/<stem>.lrat from a --kept folder if its SHA-256 equals the record's
   lrat_sha256, otherwise regenerate it with the recorded command,
   `nice -n 10 timeout 3000 cadical -q --lrat=true --binary=false CNF PROOF` (CaDiCaL 1.7.3),
   and require the new proof's SHA-256 to equal the record's (CaDiCaL is deterministic);
3. run `nice -n 10 timeout 3600 lrat-check CNF PROOF` and require exit 0 and "c VERIFIED";
4. delete the CNF and every regenerated proof (their SHA-256 stay in the log).
Times are whole milliseconds (the records hold no floats).

A kept file whose SHA-256 differs from the record (an older proof of a different CNF) is never
checked against the recorded CNF. Exits 0 only if every refutation passes all three checks.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import search

RECORDS = ["table3.json", "four_colour.json"]
LOG = HERE / "drat_trim_lrat.json"
SOLVE = ["nice", "-n", "10", "timeout", "3000", "cadical", "-q", "--lrat=true", "--binary=false"]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 22), b""):
            h.update(chunk)
    return h.hexdigest()


def upper_runs() -> list[tuple[str, dict]]:
    out = []
    for name in RECORDS:
        for run in json.loads((HERE / name).read_text())["runs"]:
            if run["kind"] == "upper":
                out.append((name, run))
    return out


def stem(run: dict) -> str:
    return f"{run['family']}_{'_'.join(map(str, run['params']))}_n{run['n']}"


def check_one(record: str, run: dict, lrat_check: str, kept: list[Path], scratch: Path) -> dict:
    st = stem(run)
    row = {"record": record, "family": run["family"], "params": run["params"], "n": run["n"],
           "cnf_sha256": run["cnf_sha256"], "lrat_sha256": run["lrat_sha256"],
           "lrat_bytes": run["lrat_bytes"]}
    sym, sort0 = run["sym"], bool(run.get("sort0", False))
    cnf = scratch / f"{st}.cnf"
    text = search.cnf_text(run["family"], run["params"], run["n"], sym, sort0)
    cnf.write_text(text)
    row["cnf_matches"] = (sym == search.sym_ok(run["family"], run["params"])
                          and hashlib.sha256(text.encode()).hexdigest() == run["cnf_sha256"]
                          and text.count("\n") - 1 == run["clauses"])
    proof = next((d / f"{st}.lrat" for d in kept if (d / f"{st}.lrat").is_file()
                  and sha256_file(d / f"{st}.lrat") == run["lrat_sha256"]), None)
    row["proof"] = "kept" if proof else "regenerated"
    if proof is None:
        proof = scratch / f"{st}.lrat"
        t0 = time.time()
        res = subprocess.run(SOLVE + [str(cnf), str(proof)], capture_output=True, text=True,
                             check=False)
        row["solver_ms"] = int(1000 * (time.time() - t0))
        row["solver_exit"] = res.returncode
    row["proof_matches"] = (proof.is_file() and proof.stat().st_size == run["lrat_bytes"]
                            and sha256_file(proof) == run["lrat_sha256"])
    t0 = time.time()
    res = subprocess.run(["nice", "-n", "10", "timeout", "3600", lrat_check, str(cnf), str(proof)],
                         capture_output=True, text=True, check=False)
    row["check_ms"] = int(1000 * (time.time() - t0))
    verified = res.returncode == 0 and "c VERIFIED" in res.stdout.splitlines()
    row["result"] = "VERIFIED" if verified else "FAILED"
    if not verified:
        row["output_tail"] = res.stdout[-400:]
    cnf.unlink()
    if row["proof"] == "regenerated" and proof.exists():
        proof.unlink()
    return row


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lrat-check", required=True)
    ap.add_argument("--scratch", required=True, type=Path)
    ap.add_argument("--kept", action="append", default=[], type=Path)
    ap.add_argument("--jobs", type=int, default=2)
    args = ap.parse_args(argv)
    args.scratch.mkdir(parents=True, exist_ok=True)
    items = sorted(upper_runs(), key=lambda it: it[1]["lrat_bytes"])
    lock, rows = threading.Lock(), []
    t_start = time.time()

    def job(item):
        row = check_one(*item, args.lrat_check, args.kept, args.scratch)
        with lock:
            rows.append(row)
            print(stem(item[1]), row["proof"], row["result"], row["check_ms"],
                  file=sys.stderr, flush=True)

    with ThreadPoolExecutor(args.jobs) as ex:
        list(ex.map(job, items))
    order = {(r, stem(run)): k for k, (r, run) in enumerate(upper_runs())}
    rows.sort(key=lambda row: order[(row["record"], stem(row))])
    ok = [r for r in rows if r["cnf_matches"] and r["proof_matches"] and r["result"] == "VERIFIED"]
    log = {
        "checker": "lrat-check from drat-trim (github.com/marijnheule/drat-trim, commit 2e3b2dc)",
        "check_command": "nice -n 10 timeout 3600 lrat-check CNF PROOF (accepted iff exit 0 and 'c VERIFIED')",
        "solver_command": " ".join(SOLVE) + " CNF PROOF  (CaDiCaL 1.7.3; only for proofs not kept)",
        "date": time.strftime("%Y-%m-%d"),
        "refutations": len(rows),
        "verified": len(ok),
        "regenerated": sum(r["proof"] == "regenerated" for r in rows),
        "check_ms_total": sum(r["check_ms"] for r in rows),
        "solver_ms_total": sum(r.get("solver_ms", 0) for r in rows),
        "wall_ms": int(1000 * (time.time() - t_start)),
        "runs": rows,
    }
    text = json.dumps(log, indent=None, separators=(",", ":"))
    text = text.replace('"runs":[', '"runs":[\n').replace('},{', '},\n{')
    LOG.write_text(text + "\n")
    print(f"{len(ok)}/{len(rows)} refutations VERIFIED by lrat-check", file=sys.stderr)
    return 0 if len(ok) == len(rows) else 1


if __name__ == "__main__":
    raise SystemExit(main())
