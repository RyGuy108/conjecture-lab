"""Turn cert_window.json, cert_energy.json (mk.py) and states.json (mkstates.py) into result.json.

    python3 record.py OUT.json

A matrix is stored by one entry (p, q, value, value) for each class of pairs of monomials under the 120
automorphisms and transposition, as integers over one common denominator for each certificate.
"""
import json
import math
import sys
from fractions import Fraction as F

W, En = (json.load(open(f"cert_{n}.json")) for n in ("window", "energy"))
states = json.load(open("states.json"))
assert W["edges"] == En["edges"] == states["edges"] and W["h"] == En["h"]
E = {tuple(e) for e in W["edges"]}
near = [[(min(a, b), max(a, b)) in E for b in range(12)] for a in range(12)]
group = []


def extend(p):
    k = len(p)
    if k == 12:
        group.append(tuple(p))
    for w in range(12):
        if k < 12 and w not in p and all(near[w][p[j]] == near[k][j] for j in range(k)):
            extend([*p, w])


extend([])
dens = [math.lcm(*(F(x).denominator for B in c["blocks"] for x in B["values"])) for c in (W, En)]
blocks = []
for BW, BE in zip(W["blocks"], En["blocks"]):
    basis = [tuple(tuple(t) for t in m) for m in BW["basis"]]
    assert BW["basis"] == BE["basis"]
    index = {m: i for i, m in enumerate(basis)}
    perms = [[index[tuple(sorted((g[s], a, q) for s, a, q in m))] for m in basis] for g in group]
    values = [[int(F(x) * d) for x in B["values"]] for B, d in zip((BW, BE), dens)]
    done, entries = set(), []
    for i in range(len(basis)):
        for j in range(i, len(basis)):
            if (i, j) in done:
                continue
            orbit = {(p[i], p[j]) for p in perms}
            orbit |= {(b, a) for a, b in orbit}
            done |= orbit
            found = {tuple(v[B["lab"][a][b]] for v, B in zip(values, (BW, BE))) for a, b in orbit}
            assert len(found) == 1
            pair = found.pop()
            if any(pair):
                entries.append([basis[i], basis[j], *pair])
    blocks.append(entries)
record = {
    "field": W["h"], "edges": W["edges"], "low_state": states["low"], "high_state": states["high"],
    "window": {"low": "47228/10000", "high": "50992/10000"},
    "critical_field": {"above": "293806/100000", "below": "293808/100000"},
    "jump": "3764/10000", "energy_floor": En["g"],
    "window_certificate": {"c": W["c"], "m": W["m"], "g": W["g"], "denominator": dens[0]},
    "energy_certificate": {"denominator": dens[1]}, "blocks": blocks,
}
line = lambda x: json.dumps(x, separators=(",", ":"))
many = lambda xs: "[\n" + ",\n".join(map(line, xs)) + "\n]"
parts = []
for k, v in record.items():
    text = "[\n" + ",\n".join(map(many, v)) + "\n]" if k == "blocks" else many(v) if k.endswith("_state") else line(v)
    parts.append(line(k) + ":" + text)
open(sys.argv[1], "w").write("{\n" + ",\n".join(parts) + "\n}\n")
