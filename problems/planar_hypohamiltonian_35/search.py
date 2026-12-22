"""Exhaustive searches for planar hypohamiltonian graphs on 35 vertices and planar almost
hypohamiltonian graphs on 32 vertices, in the class of plane graphs whose faces are all
4-gons and 5-gons and whose 4-gons form one disk-shaped patch (the "core").

Run from the repo root (needs a C compiler):
    uv run python problems/planar_hypohamiltonian_35/search.py            # every case in CASES
    uv run python problems/planar_hypohamiltonian_35/search.py control    # 31 and 34 only
    uv run python problems/planar_hypohamiltonian_35/search.py sweep DIR  # the long run, REST
                                                                          # (resumable, logs in DIR)
    uv run python problems/planar_hypohamiltonian_35/search.py sweep32 DIR  # REST32, at 32

Steps (code in gen/):
1. gen/patches.py K lists every disk patch of K quadrilaterals up to plane isomorphism
   (interior vertices of degree >= 3), grown one quad at a time and deduplicated by a
   canonical code of the plane map.
2. gen/gfilter.py keeps the patches that block a Hamiltonian cycle by Grinberg's theorem:
   with only 4- and 5-gons a Hamiltonian cycle needs g4 = 2*f4 (mod 3) quads inside, and the
   filter lists the inside/outside colourings of the core's quads allowed by local
   conditions (see its docstring). A patch passes if none has the right g4 mod 3.
3. gen/fill.c fills the outside of each core with 5-gons in every possible way (each
   plane graph once per labelling of the core) and tests every completed graph: minimum
   degree 3, 3-connected, non-Hamiltonian, and how many vertices v leave G - v
   non-Hamiltonian ("bad" vertices). 0 bad = hypohamiltonian, 1 bad = almost.

Writes runs.json (per-case and per-core counts) and witnesses.jsonl (every completed graph
with at most one bad vertex, as oriented faces). result.json, which verify.py checks, holds
the selected witnesses and is assembled by assemble().
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
GEN = HERE / "gen"

# (name, quads in the core, vertices, pentagons, Grinberg-filter the cores?)
CASES = [
    ("control_31", 5, 31, 16, False),
    ("control_34", 5, 34, 18, False),
    ("hypo_35_f4_9", 9, 35, 16, True),
    ("almost_32_f4_3", 3, 32, 18, True),
    ("almost_32_f4_9", 9, 32, 14, True),
]
# the long run (about 5 hours on 4 cores): every nine-4-gon core that FAILS the filter
REST = ("hypo_35_f4_9_rest", 9, 35, 16, "rest")
# the same at 32 vertices, for almost hypohamiltonian graphs (about 30 minutes on 4 cores)
REST32 = ("almost_32_f4_9_rest", 9, 32, 14, "rest")


def build(work: Path) -> Path:
    exe = work / "fill"
    subprocess.run(["cc", "-O3", "-o", str(exe), str(GEN / "fill.c")], check=True)
    return exe


def patches(k: int, work: Path) -> list[Path]:
    out = work / f"p{k}"
    if not out.exists():
        subprocess.run([sys.executable, "-I", str(GEN / "patches.py"), str(k), str(out)], check=True)
    return sorted(out.glob("*.core"))


def select(cores: list[Path], f5: int, filt: object) -> list[Path]:
    if filt is False:
        return cores
    kept = gfilter(cores, f5)
    if filt == "rest":
        ks = set(kept)
        return [c for c in cores if c not in ks]
    return kept


def gfilter(cores: list[Path], f5: int) -> list[Path]:
    res = subprocess.run([sys.executable, "-I", str(GEN / "gfilter.py"), str(f5)] + [str(c) for c in cores],
                         check=True, capture_output=True, text=True)
    keep = {line.split()[0] for line in res.stdout.splitlines() if line.strip()}
    return [c for c in cores if str(c) in keep]


def run_core(exe: Path, core: Path, nv: int, p: int, work: Path) -> dict:
    pre = work / f"{core.stem}_{nv}"
    res = subprocess.run([str(exe), str(core), str(nv), "0", str(p), "1", "0", "0", str(pre)],
                         check=True, capture_output=True, text=True)
    t = res.stdout.split()
    rec = {"core": core.stem, "complete": int(t[1]), "nonham_3conn": int(t[3]),
           "nonham_not3conn": int(t[5]), "hypo": int(t[7]), "almost": int(t[9]), "best_bad": int(t[11])}
    wit = []
    wf = Path(str(pre) + ".witness.jsonl")
    for line in wf.read_text().splitlines():
        w = json.loads(line)
        w["core"] = core.stem
        wit.append(w)
    rec["witnesses"] = wit
    return rec


def summarize(recs: list[dict], keep_per_core) -> dict:
    hist: dict[str, int] = {}
    for r in recs:
        hist[str(r["best_bad"])] = hist.get(str(r["best_bad"]), 0) + 1
    return {
        "complete": sum(r["complete"] for r in recs),
        "nonham_3conn": sum(r["nonham_3conn"] for r in recs),
        "hypo": sum(r["hypo"] for r in recs), "almost": sum(r["almost"] for r in recs),
        "best_bad": min(r["best_bad"] for r in recs),
        "cores_by_best_bad": dict(sorted(hist.items(), key=lambda kv: int(kv[0]))),
        "per_core": [r for r in recs if keep_per_core(r)],
    }


def sweep(outdir: Path, case: tuple = REST) -> int:
    """The long run, resumable: one log per core in outdir; finished cores are skipped.
    Adds the case to runs.json (and its witnesses to witnesses.jsonl) once every core is done."""
    name, k, nv, p, filt = case
    outdir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        exe = build(work)
        cores = patches(k, work)
        sel = select(cores, p, filt)

        def one(c: Path) -> None:
            f = outdir / f"{c.stem}.json"
            if f.exists():
                return
            rec = run_core(exe, c, nv, p, work)
            f.write_text(json.dumps(rec) + "\n")

        with ThreadPoolExecutor(max_workers=4) as pool:
            list(pool.map(one, sel))
        recs = [json.loads((outdir / f"{c.stem}.json").read_text()) for c in sel]
    wit = []
    for r in recs:
        for w in r.pop("witnesses"):
            w["case"] = name
            wit.append(w)
    runs = json.loads((HERE / "runs.json").read_text())
    runs[name] = {"quads": k, "vertices": nv, "pentagons": p, "patches": len(cores),
                  "cores_searched": len(sel), "grinberg_filter": "cores that fail it",
                  **summarize(recs, lambda r: r["best_bad"] <= 3)}
    (HERE / "runs.json").write_text(json.dumps(runs, indent=1) + "\n")
    old = [l for l in (HERE / "witnesses.jsonl").read_text().splitlines() if json.loads(l)["case"] != name]
    (HERE / "witnesses.jsonl").write_text("".join(l + "\n" for l in old) + "".join(json.dumps(w) + "\n" for w in wit))
    print(name, {k2: v for k2, v in runs[name].items() if k2 != "per_core"})
    return 0


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args and args[0] in ("sweep", "sweep32"):
        case = REST if args[0] == "sweep" else REST32
        return sweep(Path(args[1]) if len(args) > 1 else HERE / f"{args[0]}_logs", case)
    cases = [c for c in CASES if not args or (args[0] == "control" and c[0].startswith("control"))]
    runs = {}
    witnesses = []
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        exe = build(work)
        for name, k, nv, p, filt in cases:
            cores = patches(k, work)
            sel = select(cores, p, filt)
            with ThreadPoolExecutor(max_workers=4) as pool:
                recs = list(pool.map(lambda c: run_core(exe, c, nv, p, work), sel))
            for r in recs:
                for w in r.pop("witnesses"):
                    w["case"] = name
                    witnesses.append(w)
            runs[name] = {
                "quads": k, "vertices": nv, "pentagons": p, "patches": len(cores),
                "cores_searched": len(sel), "grinberg_filter": filt,
                "complete": sum(r["complete"] for r in recs),
                "nonham_3conn": sum(r["nonham_3conn"] for r in recs),
                "hypo": sum(r["hypo"] for r in recs), "almost": sum(r["almost"] for r in recs),
                "best_bad": min(r["best_bad"] for r in recs),
                "per_core": [r for r in recs if r["nonham_3conn"]],
            }
            print(name, {k2: v for k2, v in runs[name].items() if k2 != "per_core"}, flush=True)
    (HERE / "runs.json").write_text(json.dumps(runs, indent=1) + "\n")
    (HERE / "witnesses.jsonl").write_text("".join(json.dumps(w) + "\n" for w in witnesses))
    return 0


def assemble() -> dict:
    """result.json: Tsai's two 34-vertex graphs and Wiener's 31-vertex graph as found by the
    control searches, and one almost hypohamiltonian 35-vertex graph from the main search."""
    ws = [json.loads(l) for l in (HERE / "witnesses.jsonl").read_text().splitlines()]
    graphs = []
    # Tsai's two graphs, each found twice (once per labelling of the core); all four are
    # recorded and checked (two isomorphism classes, matching House of Graphs 51071, 51073)
    hypo34 = [w for w in ws if w["case"] == "control_34" and not w["bad"]]
    for i, w in enumerate(hypo34):
        graphs.append({"name": f"tsai34_found{i + 1}", "n": 34, "faces": w["faces"], "f4": 5, "f5": 18,
                       "kind": "hypohamiltonian", "exceptional": None})
    w31 = [w for w in ws if w["case"] == "control_31" and len(w["bad"]) == 1][0]
    graphs.append({"name": "wiener31", "n": 31, "faces": w31["faces"], "f4": 5, "f5": 16,
                   "kind": "almost", "exceptional": w31["bad"][0]})
    a35 = [w for w in ws if w["case"] == "hypo_35_f4_9" and len(w["bad"]) == 1][0]
    graphs.append({"name": "almost35_" + a35["core"], "n": 35, "faces": a35["faces"], "f4": 9, "f5": 16,
                   "kind": "almost", "exceptional": a35["bad"][0]})
    return {"graphs": graphs}


if __name__ == "__main__":
    rc = main()
    if rc == 0 and (not sys.argv[1:] or sys.argv[1] in ("sweep", "sweep32")):
        (HERE / "result.json").write_text(json.dumps(assemble()) + "\n")
    raise SystemExit(rc)
