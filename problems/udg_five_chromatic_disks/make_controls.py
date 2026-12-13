"""Write the verify.py controls (Moser spindle format controls and near misses).

Run: /home/claude/tools-venv/bin/python problems/udg_five_chromatic_disks/make_controls.py
"""
import sys, json, copy, hashlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import search as S
P = str(Path(__file__).parent) + "/"
C = P + "controls/verify/"
rec = json.load(open(P + "result.json"))
def dump(obj, name):
    open(C + name, "w").write(json.dumps(obj, separators=(",", ":")) + "\n")

# good: Moser spindle in K (A+B union theta_3(A+B)), radius 2 about the origin
A = [S.ORIGIN, S.ONE]; B = [S.ORIGIN, S.T1]
ab = sorted({S.cadd(p, q) for p in A for q in B})
sp = sorted(set(ab) | {S.cmul(S.T3, p) for p in ab})
e = S.unit_edges(sp); tri = S.find_triangle(len(sp), e)
print("spindle", len(sp), len(e))
moser = {"description": "Moser spindle (4-chromatic): format control, no proof supplied",
         "field_basis": rec["field_basis"], "denominator": 96,
         "disk": {"centre": [[0, 1], [0, 1]], "radius": [2, 1]},
         "points": [list(p[0]) + list(p[1]) for p in sp], "edges": [list(x) for x in e],
         "triangle": list(tri), "five_colouring": S.five_colouring(len(sp), e),
         "claimed": {"vertices": len(sp), "edges": len(e)},
         "proof": {"sha256": "0" * 64}}
dump(moser, "good/moser_spindle_no_proof.json")
# smallest closed disk about (1/2, sqrt(3)/6)? keep simple: a tighter rational disk that still holds
m2 = copy.deepcopy(moser); m2["disk"] = {"centre": [[31, 50], [33, 50]], "radius": [566, 625]}
dump(m2, "good/moser_spindle_tight_disk.json")

def bad(name, f, base=moser):
    r = copy.deepcopy(base); f(r); dump(r, "bad/" + name)
bad("moser_disk_too_small.json", lambda r: r["disk"].update(radius=[1811, 2000]),
    m2)
bad("moser_point_moved.json", lambda r: r["points"][3].__setitem__(1, r["points"][3][1] + 1))
bad("moser_edge_not_unit.json", lambda r: r["edges"].append([0, len(r["points"]) - 1]) if [0, len(r["points"]) - 1] not in r["edges"] else None)
bad("moser_bad_colouring.json", lambda r: r["five_colouring"].__setitem__(r["edges"][0][1], r["five_colouring"][r["edges"][0][0]]))
bad("moser_float_coordinate.json", lambda r: r["points"][1].__setitem__(0, float(r["points"][1][0])))
bad("moser_repeated_point.json", lambda r: (r["points"].append(r["points"][0]), r["five_colouring"].append(4)))
bad("moser_not_a_triangle.json", lambda r: r.__setitem__("triangle", [0, 1, len(r["points"]) - 1]))
bad("moser_claimed_count_wrong.json", lambda r: r["claimed"].update(vertices=r["claimed"]["vertices"] + 1))
bad("moser_truncated.json", lambda r: r.pop("edges"))
# proof path: a committed fake proof, with matching hash, must be rejected
fake = b"100 0 1 2 0\n"
open(C + "fake_proof.lrat", "wb").write(fake)
def withproof(r, sha):
    r["proof"] = {"file": "../fake_proof.lrat", "sha256": sha}
bad("moser_fake_proof.json", lambda r: withproof(r, hashlib.sha256(fake).hexdigest()))
bad("moser_proof_hash_mismatch.json", lambda r: withproof(r, "0" * 64))
