"""Search for smaller B2 circuits for SUM_n, MAJ_n, SORT_n by SAT-based local improvement.

Run from the repo root (needs python-sat: `python3 -m pip install python-sat`):
    python3 problems/small_arithmetic_circuits/search.py START.ckt KIND OUT.ckt [options]

KIND is sum, maj or sort. START is a B2 circuit in Kulikov's .ckt format (gate line
"name in1 in2 tttt", tttt = phi(0,0) phi(0,1) phi(1,0) phi(1,1)). The loop picks a random
convex window of 4..8 gates with at most 7 inputs and asks CaDiCaL for a smaller circuit on
the window inputs. Default: the replacement may output anything that keeps every circuit
output correct for every global input (full don't-cares, computed exactly by simulating the
rest of the circuit for each window-output vector). With --sdc-only it must reproduce the
window outputs on every window-input pattern that occurs. With --plateau, equal-size
replacements are also accepted (with random solver phases) to move between circuits.
Every accepted change is checked by simulating the whole circuit on all 2^n inputs.
Floats are not used, but this is search code; verify.py is the check.
"""
import sys, os, random, time, itertools, argparse
SDC_ONLY = False
EXP = None

# ---- circuits and bit-parallel simulation ----

def parse_ckt(text):
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    n, g, m = map(int, lines[0].split())
    inputs = lines[1].split()
    assert len(inputs) == n
    gates = {}
    order = []
    for i in range(g):
        name, a, b, tt = lines[2 + i].split()
        assert len(tt) == 4 and set(tt) <= set('01')
        gates[name] = (a, b, tt)
        order.append(name)
    outputs = lines[2 + g].split()
    assert len(outputs) == m
    return inputs, gates, outputs

def topo(inputs, gates):
    done = set(inputs); out = []
    pending = list(gates)
    while pending:
        rest = []
        for x in pending:
            a, b, _ = gates[x]
            if a in done and b in done:
                done.add(x); out.append(x)
            else:
                rest.append(x)
        if len(rest) == len(pending):
            raise ValueError('cycle or undefined wire')
        pending = rest
    return out

def input_tables(n):
    N = 1 << n
    full = (1 << N) - 1
    tabs = []
    for i in range(n):
        # bit t of table = value of input i on assignment t; input i is bit i of t
        block = 1 << i
        pat = 0
        unit = ((1 << block) - 1) << block
        period = 2 * block
        x = 0
        for start in range(0, N, period):
            x |= unit << start
        tabs.append(x)
    return tabs, full

def apply(tt, a, b, full):
    # tt[2*fa+fb]
    r = 0
    if tt[0] == '1': r |= ~a & ~b
    if tt[1] == '1': r |= ~a & b
    if tt[2] == '1': r |= a & ~b
    if tt[3] == '1': r |= a & b
    return r & full

def simulate(inputs, gates, outputs):
    n = len(inputs)
    tabs, full = input_tables(n)
    val = dict(zip(inputs, tabs))
    for x in topo(inputs, gates):
        a, b, tt = gates[x]
        val[x] = apply(tt, val[a], val[b], full)
    return [val[o] for o in outputs], val, full

def popcount_tables(n):
    N = 1 << n
    return [bin(t).count('1') for t in range(N)]

def spec(kind, n):
    """Return list of output tables for SUM (LSB first), MAJ, SORT (out i = [weight >= i+1])."""
    N = 1 << n
    w = popcount_tables(n)
    def tab(pred):
        x = 0
        for t in range(N):
            if pred(w[t]): x |= 1 << t
        return x
    if kind == 'sum':
        k = n.bit_length()
        return [tab(lambda c, j=j: (c >> j) & 1) for j in range(k)]
    if kind == 'maj':
        return [tab(lambda c: 2 * c > n)]
    if kind == 'sort':
        return [tab(lambda c, i=i: c >= i + 1) for i in range(n)]
    raise ValueError(kind)

# ---- local improvement ----

class Circ:
    def __init__(self, inputs, gates, outputs):
        self.inputs = list(inputs)
        order = topo(inputs, gates)
        self.gates = [(g,) + tuple(gates[g]) for g in order]
        self.outputs = list(outputs)
    def as_dict(self):
        return {g: (a, b, tt) for g, a, b, tt in self.gates}
    def sim(self):
        outs, val, full = simulate(self.inputs, self.as_dict(), self.outputs)
        return outs, val, full
    def size(self):
        return len(self.gates)
    def to_ckt(self):
        s = f"{len(self.inputs)} {len(self.gates)} {len(self.outputs)}\n" + " ".join(self.inputs) + "\n"
        for g, a, b, tt in self.gates:
            s += f"{g} {a} {b} {tt}\n"
        s += " ".join(self.outputs) + "\n"
        return s
    def remove_dead(self):
        live = set(self.outputs)
        keep = []
        for g, a, b, tt in reversed(self.gates):
            if g in live:
                keep.append((g, a, b, tt)); live.add(a); live.add(b)
        self.gates = list(reversed(keep))

def synth(k, patterns, targets, r, timeout_conf=None, seed=0, rng=None):
    """Find circuit with r gates on k inputs; targets: list of dict pattern->bit.
    Returns (gates, outmap) with node ids: 0..k-1 inputs, k.. gates."""
    from pysat.card import CardEnc, EncType
    from pysat.formula import IDPool
    from pysat.solvers import Cadical195
    pool = IDPool()
    P = list(patterns)
    N = k + r
    V = lambda i, t: pool.id(('v', i, t))
    F = lambda i, p, q: pool.id(('f', i, p, q))
    S = lambda i, a, b: pool.id(('s', i, a, b))
    O = lambda o, j: pool.id(('o', o, j))
    cl = []
    for i in range(k):
        for ti, t in enumerate(P):
            cl.append([V(i, ti)] if (t >> i) & 1 else [-V(i, ti)])
    for i in range(k, N):
        sels = [S(i, a, b) for a in range(i) for b in range(a + 1, i)]
        cl.append(sels)
        enc = CardEnc.atmost(lits=sels, bound=1, vpool=pool, encoding=EncType.seqcounter)
        cl.extend(enc.clauses)
        # nondegenerate: not constant, not projection on either input
        f = [F(i, 0, 0), F(i, 0, 1), F(i, 1, 0), F(i, 1, 1)]
        cl.append(f); cl.append([-x for x in f])
        # not a (f(0,q)=f(1,q) for both q) -> depends on a
        cl.append([F(i,0,0), F(i,1,0), F(i,0,1), F(i,1,1)])  # placeholder kept simple
        for a in range(i):
            for b in range(a + 1, i):
                s = S(i, a, b)
                for ti in range(len(P)):
                    for p in (0, 1):
                        for q in (0, 1):
                            la = -V(a, ti) if p else V(a, ti)
                            lb = -V(b, ti) if q else V(b, ti)
                            cl.append([-s, la, lb, -F(i, p, q), V(i, ti)])
                            cl.append([-s, la, lb, F(i, p, q), -V(i, ti)])
    # depends on both inputs
    for i in range(k, N):
        # depends on first: exists q with f(0,q) != f(1,q)
        d1 = [pool.id(('d1', i, q)) for q in (0, 1)]
        d2 = [pool.id(('d2', i, p)) for p in (0, 1)]
        cl.append(d1); cl.append(d2)
        for q in (0, 1):
            x, y, d = F(i, 0, q), F(i, 1, q), d1[q]
            cl += [[-d, x, y], [-d, -x, -y]]
        for p in (0, 1):
            x, y, d = F(i, p, 0), F(i, p, 1), d2[p]
            cl += [[-d, x, y], [-d, -x, -y]]
    if isinstance(targets, dict):
        m = targets['m']; forbid = targets['forbid']
        Y = lambda o, ti: pool.id(('y', o, ti))
        for o in range(m):
            outs = [O(o, j) for j in range(N)]
            cl.append(outs)
            enc = CardEnc.atmost(lits=outs, bound=1, vpool=pool, encoding=EncType.seqcounter)
            cl.extend(enc.clauses)
            for j in range(N):
                for ti in range(len(P)):
                    cl.append([-O(o, j), -V(j, ti), Y(o, ti)])
                    cl.append([-O(o, j), V(j, ti), -Y(o, ti)])
        for ti, t in enumerate(P):
            for vec in forbid[t]:
                cl.append([(-Y(o, ti) if (vec >> o) & 1 else Y(o, ti)) for o in range(m)])
    else:
      m = len(targets)
      for o in range(m):
        outs = [O(o, j) for j in range(N)]
        cl.append(outs)
        for j in range(N):
            for ti, t in enumerate(P):
                bit = targets[o][t]
                cl.append([-O(o, j), V(j, ti) if bit else -V(j, ti)])
    # every gate used: as output or as input of later gate
    for i in range(k, N):
        uses = [O(o, i) for o in range(m)]
        for j in range(i + 1, N):
            for a in range(j):
                for b in range(a + 1, j):
                    if a == i or b == i:
                        uses.append(S(j, a, b))
        cl.append(uses)
    solver = Cadical195(bootstrap_with=cl)
    if rng is not None:
        top = pool.top
        solver.set_phases([v if rng.random() < 0.5 else -v for v in range(1, top + 1)])
    if timeout_conf:
        try:
            solver.conf_budget(timeout_conf)
            res = solver.solve_limited()
        except NotImplementedError:
            res = solver.solve()
    else:
        res = solver.solve()
    if not res:
        solver.delete()
        return None if res is False else 'timeout'
    model = set(l for l in solver.get_model() if l > 0)
    solver.delete()
    gates = []
    for i in range(k, N):
        sel = [(a, b) for a in range(i) for b in range(a + 1, i) if S(i, a, b) in model]
        a, b = sel[0]
        tt = ''.join('1' if F(i, p, q) in model else '0' for p in (0, 1) for q in (0, 1))
        gates.append((a, b, tt))
    outmap = []
    for o in range(m):
        outmap.append([j for j in range(N) if O(o, j) in model][0])
    return gates, outmap

def windows(circ, size, rng, tries=50):
    names = [g for g, *_ in circ.gates]
    fanins = {g: (a, b) for g, a, b, tt in circ.gates}
    fanouts = {g: [] for g in names}
    for g, a, b, tt in circ.gates:
        for x in (a, b):
            if x in fanouts: fanouts[x].append(g)
    pos = {g: i for i, g in enumerate(names)}
    for _ in range(tries):
        start = rng.choice(names)
        S = {start}
        frontier = [start]
        while len(S) < size:
            cand = set()
            for g in S:
                for x in fanins[g]:
                    if x in fanins and x not in S: cand.add(x)
                for x in fanouts[g]:
                    if x not in S: cand.add(x)
            if not cand: break
            S.add(rng.choice(sorted(cand)))
        if len(S) < size: continue
        # convexity: no outside gate between S gates
        lo = min(pos[g] for g in S); hi = max(pos[g] for g in S)
        desc = set(S)
        ok = True
        for g in names[lo:hi + 1]:
            if g in S: continue
            a, b = fanins[g]
            if a in desc or b in desc:
                desc.add(g)
        for g in S:
            a, b = fanins[g]
            for x in (a, b):
                if x in desc and x not in S:
                    ok = False
        if ok:
            yield sorted(S, key=lambda g: pos[g])

def try_window(circ, S, val, full, conf, rng, plateau=False):
    Sset = set(S)
    gd = {g: (a, b, tt) for g, a, b, tt in circ.gates}
    ins = []
    for g in S:
        for x in gd[g][:2]:
            if x not in Sset and x not in ins: ins.append(x)
    k = len(ins)
    if k > 7: return None
    used_outside = set(circ.outputs)
    for g, a, b, tt in circ.gates:
        if g not in Sset: used_outside.update((a, b))
    outs = [g for g in S if g in used_outside]
    # care patterns
    pats = []
    for p in range(1 << k):
        x = full
        for j, w in enumerate(ins):
            x &= val[w] if (p >> j) & 1 else (~val[w] & full)
            if not x: break
        if x:
            pats.append((p, x))
    if SDC_ONLY:
        targets = []
        for o in outs:
            d = {}
            for p, x in pats:
                d[p] = 1 if (val[o] & x) else 0
            targets.append(d)
        return _resynth(circ, S, k, ins, outs, pats, targets, conf, rng, plateau)
    # relational targets: for each pattern, which window-output vectors keep all circuit outputs correct
    m = len(outs)
    if m > 6: return None
    correct = []
    order = [(g, a, b, tt) for g, a, b, tt in circ.gates if g not in Sset]
    for vec in range(1 << m):
        v2 = dict(val)
        for o_i, o in enumerate(outs):
            v2[o] = full if (vec >> o_i) & 1 else 0
        for g, a, b, tt in order:
            v2[g] = apply(tt, v2[a], v2[b], full)
        ok = full
        for o, e in zip(circ.outputs, EXP):
            ok &= ~(v2[o] ^ e) & full
        correct.append(ok)
    forbid = {}
    for p, x in pats:
        forbid[p] = [vec for vec in range(1 << m) if x & ~correct[vec] & full]
        if len(forbid[p]) == (1 << m):
            raise RuntimeError('no allowed vector; bug')
    targets = {'m': m, 'forbid': forbid}
    return _resynth(circ, S, k, ins, outs, pats, targets, conf, rng, plateau)

def _resynth(circ, S, k, ins, outs, pats, targets, conf, rng, plateau):
    patterns = [p for p, _ in pats]
    best = None
    r = len(S) - 1
    while r >= 1:
        res = synth(k, patterns, targets, r, timeout_conf=conf, seed=rng.random())
        if res is None or res == 'timeout':
            break
        best = (r, res)
        r -= 1
    if best is None and plateau:
        res = synth(k, patterns, targets, len(S), timeout_conf=conf, rng=rng)
        if res is not None and res != 'timeout':
            best = (len(S), res)
    if best is None: return None
    return ins, outs, best

def substitute(circ, S, ins, outs, sol, tag):
    r, (gates, outmap) = sol
    Sset = set(S)
    k = len(ins)
    newname = lambda i: ins[i] if i < k else f"{tag}_{i - k}"
    new = [(newname(k + i), newname(a), newname(b), tt) for i, (a, b, tt) in enumerate(gates)]
    ren = {o: newname(j) for o, j in zip(outs, outmap)}
    gates = []
    inserted = False
    pos_first = None
    rest = [(g, ren.get(a, a), ren.get(b, b), tt) for g, a, b, tt in circ.gates if g not in Sset]
    outputs = [ren.get(o, o) for o in circ.outputs]
    gd = {g: (a, b, tt) for g, a, b, tt in rest}
    for g, a, b, tt in new: gd[g] = (a, b, tt)
    c = Circ(circ.inputs, gd, outputs)
    c.remove_dead()
    return c

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('ckt'); ap.add_argument('kind'); ap.add_argument('out')
    ap.add_argument('--seed', type=int, default=0)
    ap.add_argument('--seconds', type=float, default=600)
    ap.add_argument('--minw', type=int, default=4); ap.add_argument('--maxw', type=int, default=8)
    ap.add_argument('--conf', type=int, default=200000)
    ap.add_argument('--plateau', action='store_true')
    ap.add_argument('--iters', type=int, default=0, help='stop after this many iterations (0: time limit only)')
    ap.add_argument('--sdc-only', action='store_true', help='require exact window outputs on occurring patterns (no observability don\'t-cares)')
    a = ap.parse_args()
    global SDC_ONLY
    SDC_ONLY = a.sdc_only
    rng = random.Random(a.seed)
    ins, gates, outs = parse_ckt(open(a.ckt).read())
    circ = Circ(ins, gates, outs)
    n = len(ins)
    exp = spec(a.kind, n)
    global EXP
    got, val, full = circ.sim()
    if got != exp and got == exp[::-1]:
        exp = exp[::-1]
    assert got == exp, 'input circuit wrong'
    EXP = exp
    t0 = time.time(); it = 0; best = circ.size()
    print(f"start size {best}", flush=True)
    while time.time() - t0 < a.seconds and not (a.iters and it >= a.iters):
        it += 1
        size = rng.randint(a.minw, a.maxw)
        for S in windows(circ, size, rng, tries=5):
            res = try_window(circ, S, val, full, a.conf, rng, a.plateau)
            if res is None: break
            ins_, outs_, sol = res
            tag = f"w{it}"
            names = {g for g, *_ in circ.gates}
            while any(x.startswith(tag + "_") for x in names):
                tag += "x"  # a start circuit from an earlier run may already use this name
            c2 = substitute(circ, S, ins_, outs_, sol, tag)
            g2, v2, _ = c2.sim()
            assert g2 == exp, 'substitution broke circuit'
            if c2.size() < circ.size() or (a.plateau and c2.size() == circ.size()):
                circ, val = c2, v2
                if circ.size() < best:
                    best = circ.size()
                    print(f"{time.time()-t0:.0f}s it {it}: size {best} (window {len(S)} -> {sol[0]})", flush=True)
                    open(a.out, 'w').write(circ.to_ckt())
            break
    print(f"done size {circ.size()} best {best} iters {it}", flush=True)
    open(a.out + '.final', 'w').write(circ.to_ckt())

if __name__ == '__main__':
    main()
