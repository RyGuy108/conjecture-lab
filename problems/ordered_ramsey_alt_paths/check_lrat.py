"""A small LRAT proof checker, written here and independent of the SAT solver.

Usage: python3 check_lrat.py formula.cnf proof.lrat   (exits 0 iff the proof derives the empty clause)

It accepts text LRAT and CaDiCaL's binary LRAT, and only RUP steps (every hint must be unit or
falsified under the negation of the new clause; the last must be falsified). It is ours, not an
established checker such as drat-trim or cake_lpr, so results it accepts are recorded as
computational evidence (AGENTS.md, "Solver answers need certificates").

Copied for ordered_ramsey_alt_paths from problems/rado_three_colour_b11/check_lrat.py on branch
fm/b-rado-a34 (commit 9caae05). One change: the proof is read twice as a stream instead of
being held in a list, so that proofs of several hundred MB fit in 2.5 GB; the checking logic
is unchanged.
"""
import sys
def binary_proof(path):
    data = open(path, "rb").read(); i = 0; n = len(data)
    def num():
        nonlocal i
        x = s = 0
        while True:
            b = data[i]; i += 1; x |= (b & 127) << s; s += 7
            if b < 128: return x
    while i < n:
        t = data[i]; i += 1
        if t == ord('a'):
            cid = num(); lits = []
            while (v := num()) != 0: lits.append(-(v >> 1) if v & 1 else v >> 1)
            hints = []
            while (v := num()) != 0: hints.append(-(v >> 1) if v & 1 else v >> 1)
            yield 'a', cid, lits, hints
        elif t == ord('d'):
            ids = []
            while (v := num()) != 0: ids.append(v >> 1)
            yield 'd', ids, None, None
        else: raise ValueError("bad byte %d at %d" % (t, i))
def text_proof(path):
    for line in open(path):
        t = line.split()
        if t[1] == 'd': yield 'd', [int(x) for x in t[2:-1]], None, None
        else:
            z = t.index('0', 1)
            yield 'a', int(t[0]), [int(x) for x in t[1:z]], [int(x) for x in t[z+1:-1]]
path = sys.argv[2]
binary = open(path, 'rb').read(1) in (b'a', b'd')
def proof_steps():  # streamed twice instead of held in a list (change for this problem, see header)
    return binary_proof(path) if binary else text_proof(path)
first = min(p[1] for p in proof_steps() if p[0] == 'a')
need = set()
for kind, cid, lits, hints in proof_steps():
    if kind == 'a':
        for h in hints:
            if h < 0: sys.exit("RAT hint not supported")
            if h < first: need.add(h)
db = {}; k = 0
for line in open(sys.argv[1], encoding='ascii'):
    if line[0] in 'pc' or not line.strip(): continue
    k += 1
    if k in need: db[k] = [int(x) for x in line.split()[:-1]]
assert k == first - 1, (k, first)
assert need <= db.keys()
for kind, cid, lits, hints in proof_steps():
    if kind == 'd':
        for c in cid: db.pop(c, None)
        continue
    val = {}
    for l in lits: val[abs(l)] = (l < 0)   # assign negation: literal l false
    def value(l):
        v = val.get(abs(l))
        return None if v is None else (v if l > 0 else not v)
    ok = False
    for h in hints:
        cl = db.get(h)
        if cl is None: sys.exit(f"hint {h} is not an active clause")
        unassigned = None; sat = False; cnt = 0
        for l in cl:
            v = value(l)
            if v is True: sat = True; break
            if v is None: cnt += 1; unassigned = l
        if sat or cnt > 1: sys.exit(f"hint {h} not unit for clause {cid}")
        if cnt == 0: ok = True; break
        val[abs(unassigned)] = unassigned > 0
    if not ok: sys.exit(f"clause {cid} not derived")
    db[cid] = lits
    if not lits: print("VERIFIED: empty clause derived"); sys.exit(0)
sys.exit("no empty clause")
