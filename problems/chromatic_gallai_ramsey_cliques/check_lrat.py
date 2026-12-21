"""A small streaming LRAT proof checker, independent of the SAT solver.

Usage: python3 check_lrat.py formula.cnf proof.lrat   (exits 0 iff the proof derives the empty clause)

Copied unchanged in its checking code from problems/rado_three_colour_ax_ay_bz/check_lrat.py,
which was adapted from problems/rado_three_colour_b11/check_lrat.py (same RUP rule, text and
CaDiCaL binary LRAT), changed to read the proof twice as a stream instead of holding it in memory, so
that it runs within 2 GB on proofs of a few hundred MB. Only RUP steps are accepted: every
hint must be unit or falsified under the negation of the new clause, and the last must be
falsified. Added clause ids must be larger than every formula clause id. It is the lab's own
checker, not an established one such as drat-trim or cake_lpr, so results it accepts are
recorded as computational evidence (AGENTS.md, "Solver answers need certificates").
"""
import sys


def binary_proof(path):
    with open(path, "rb") as f:
        data = f.read()
    i = 0
    n = len(data)

    def num():
        nonlocal i
        x = s = 0
        while True:
            b = data[i]
            i += 1
            x |= (b & 127) << s
            s += 7
            if b < 128:
                return x

    def signed(v):
        return -(v >> 1) if v & 1 else v >> 1

    while i < n:
        t = data[i]
        i += 1
        if t == ord("a"):
            cid = num()
            lits = []
            while (v := num()) != 0:
                lits.append(signed(v))
            hints = []
            while (v := num()) != 0:
                hints.append(signed(v))
            yield "a", cid, lits, hints
        elif t == ord("d"):
            ids = []
            while (v := num()) != 0:
                ids.append(v >> 1)
            yield "d", ids, None, None
        else:
            raise ValueError(f"bad byte {t} at {i}")


def text_proof(path):
    with open(path) as f:
        for line in f:
            t = line.split()
            if not t:
                continue
            if t[1] == "d":
                yield "d", [int(x) for x in t[2:-1]], None, None
            else:
                z = t.index("0", 1)
                yield "a", int(t[0]), [int(x) for x in t[1:z]], [int(x) for x in t[z + 1:-1]]


def steps(path):
    with open(path, "rb") as f:
        binary = f.read(1) in (b"a", b"d")
    return binary_proof(path) if binary else text_proof(path)


def main(cnf_path, proof_path):
    with open(cnf_path, encoding="ascii") as f:
        header = f.readline().split()
    assert header[:2] == ["p", "cnf"], header
    nclauses = int(header[3])
    # pass 1: which formula clauses are used as hints
    need = set()
    for kind, cid, lits, hints in steps(proof_path):
        if kind == "a":
            if cid <= nclauses:
                sys.exit(f"added clause id {cid} collides with a formula clause")
            for h in hints:
                if h < 0:
                    sys.exit("RAT hint not supported")
                if h <= nclauses:
                    need.add(h)
    db = {}
    k = 0
    with open(cnf_path, encoding="ascii") as f:
        f.readline()
        for line in f:
            if line[0] == "c" or not line.strip():
                continue
            k += 1
            if k in need:
                db[k] = [int(x) for x in line.split()[:-1]]
    if k != nclauses:
        sys.exit(f"header says {nclauses} clauses, file has {k}")
    if not need <= db.keys():
        sys.exit("a hint names a clause outside the formula")
    # pass 2: check every step
    for kind, cid, lits, hints in steps(proof_path):
        if kind == "d":
            for c in cid:
                db.pop(c, None)
            continue
        val = {}
        for lit in lits:
            val[abs(lit)] = lit < 0   # the negation of the new clause: lit is false
        ok = False
        for h in hints:
            cl = db.get(h)
            if cl is None:
                sys.exit(f"hint {h} is not an active clause")
            unassigned = None
            cnt = 0
            sat = False
            for lit in cl:
                v = val.get(abs(lit))
                if v is None:
                    cnt += 1
                    unassigned = lit
                elif v == (lit > 0):
                    sat = True
                    break
            if sat or cnt > 1:
                sys.exit(f"hint {h} not unit for clause {cid}")
            if cnt == 0:
                ok = True
                break
            val[abs(unassigned)] = unassigned > 0
        if not ok:
            sys.exit(f"clause {cid} not derived")
        db[cid] = lits
        if not lits:
            print("VERIFIED: empty clause derived")
            return 0
    sys.exit("no empty clause")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
