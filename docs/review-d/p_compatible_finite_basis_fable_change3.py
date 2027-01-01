"""Helper H1a, p_compatible_finite_basis: the changed text of PROOF.md section 2 and of Lemma 3.

Nothing is imported from the repository.  Terms: a variable is a str, every other term is a tuple
(symbol, arg, ...).  The type: h binary, k unary, e a constant, all in the block N; c, d constants outside N.

Part A  definition of S_y (renaming first, then y for x): every r^sigma with x^sigma = y is an instance of
        the member by a substitution that fixes y; two members share only y.  Control: the old order fails.
Part B  runs outside N: for random bases B (true in a non-trivial finite algebra, so K is non-trivial) and all
        terms with at most MAXSIZE symbols, every run p_i, v, ..., w, p_j is ONE step at the top by an identity
        of 4 or 5 as now printed.  Control: with the old 5 (rho = rho' for members of S_y only) it fails.
        Also: the identities 4 and 5 hold in the algebra; rho = rho'[y := rho] is an instance of 3 (the remark).
Part C  Lemma 3, the new bracket: the sides g c a, g c b in the listed words, and the class by search.
"""
import itertools
import random
import sys

random.seed(20270101)
FAIL = []
ARITY = {"h": 2, "k": 1, "e": 0, "c": 0, "d": 0}
NBLOCK = {"h", "k", "e"}
OUTC = ["c", "d"]


def check(name, ok, detail=""):
    print(("ok   " if ok else "FAIL ") + name + (" : " + detail if detail else ""))
    if not ok:
        FAIL.append(name)


def is_var(t):
    return isinstance(t, str)


def in_n(t):
    return (not is_var(t)) and t[0] in NBLOCK


def subst(t, s):
    if is_var(t):
        return s.get(t, t)
    return (t[0],) + tuple(subst(a, s) for a in t[1:])


def variables(t, acc=None):
    acc = [] if acc is None else acc
    if is_var(t):
        if t not in acc:
            acc.append(t)
    else:
        for a in t[1:]:
            variables(a, acc)
    return acc


def size(t):
    return 1 if is_var(t) else 1 + sum(size(a) for a in t[1:])


def match(pat, term, s):
    """Extend the substitution s so that pat^s == term; None if impossible."""
    if is_var(pat):
        if pat in s:
            return s if s[pat] == term else None
        s = dict(s)
        s[pat] = term
        return s
    if is_var(term) or pat[0] != term[0]:
        return None
    for a, b in zip(pat[1:], term[1:]):
        s = match(a, b, s)
        if s is None:
            return None
    return s


def match2(l, r, p, q):
    s = match(l, p, {})
    return None if s is None else match(r, q, s)


def terms_upto(atoms, maxsize):
    by = {1: list(atoms) + [("e",), ("c",), ("d",)]}
    for n in range(2, maxsize + 1):
        out = [("k", a) for a in by[n - 1]]
        for i in range(1, n - 1):
            out += [("h", a, b) for a in by[i] for b in by[n - 1 - i]]
        by[n] = out
    return [t for n in range(1, maxsize + 1) for t in by[n]]


# ---------------------------------------------------------------- Part A
def member(x, r, y, tag):
    """The member of S_y for x = r: first new names for the variables of r other than x, then y for x."""
    ren = {z: "%s~%s" % (tag, z) for z in variables(r) if z != x}
    return subst(subst(r, ren), {x: y})


def member_old(x, r, y, tag):
    """The order that the earlier review found wrong: y for x first, then the other variables renamed."""
    t = subst(r, {x: y})
    ren = {z: "%s~%s" % (tag, z) for z in variables(r) if z != x and z != y}
    return subst(t, ren)


def part_a():
    pool = terms_upto(["x", "y", "z", "w"], 5)
    rs = [t for t in pool if in_n(t) and "x" in variables(t)]
    small = terms_upto(["y", "z"], 3)
    bad_new = bad_old = n = multi = toy = 0
    for r in random.sample(rs, min(len(rs), 1500)):
        for _ in range(6):
            sigma = {z: ("y" if random.random() < 0.3 else random.choice(small)) for z in variables(r)}
            sigma["x"] = "y"
            inst = subst(r, sigma)
            n += 1
            multi += sum(1 for _ in _occ(r, "x")) > 1
            toy += any(sigma[z] == "y" for z in variables(r) if z != "x")
            s = match(member("x", r, "y", "m"), inst, {})
            if s is None or s.get("y", "y") != "y":
                bad_new += 1
            s = match(member_old("x", r, "y", "m"), inst, {})
            if s is None or s.get("y", "y") != "y":
                bad_old += 1
    check("A1 r^sigma with x^sigma = y is an instance of the member, y fixed", bad_new == 0,
          "%d cases, %d with x several times in r, %d with another variable sent to y" % (n, multi, toy))
    check("A2 control: the old order (y for x first) fails somewhere", bad_old > 0, "%d failures" % bad_old)
    # the variable x of the identity may be y itself, and r may contain y as another variable
    r = ("h", "x", "y")
    m = member("x", r, "y", "m")
    check("A3 x = h(x, y): member is h(y, new), not h(y, y)", m == ("h", "y", "m~y") and m != ("h", "y", "y"))
    m2 = member("y", ("h", "y", "z"), "y", "n")
    check("A4 y = h(y, z) in B: member h(y, new)", m2 == ("h", "y", "n~z"))
    check("A5 two members share only y", set(variables(m)) & set(variables(m2)) == {"y"})


def _occ(t, x):
    if is_var(t):
        if t == x:
            yield 1
    else:
        for a in t[1:]:
            yield from _occ(a, x)


# ---------------------------------------------------------------- Part B
def evaluate(t, alg, env):
    if is_var(t):
        return env[t]
    if t[0] == "h":
        return alg["h"][evaluate(t[1], alg, env)][evaluate(t[2], alg, env)]
    if t[0] == "k":
        return alg["k"][evaluate(t[1], alg, env)]
    return alg[t[0]]


def holds(l, r, alg):
    vs = variables(l, variables(r))
    for vals in itertools.product(range(alg["n"]), repeat=len(vs)):
        env = dict(zip(vs, vals))
        if evaluate(l, alg, env) != evaluate(r, alg, env):
            return False
    return True


def random_algebra(n):
    return {"n": n, "h": [[random.randrange(n) for _ in range(n)] for _ in range(n)],
            "k": [random.randrange(n) for _ in range(n)], "e": random.randrange(n),
            "c": random.randrange(n), "d": random.randrange(n)}


def designed_algebras():
    out = []
    for n in (2, 3):
        ident = list(range(n))
        for hname in ("first", "min", "second"):
            h = [[{"first": a, "min": min(a, b), "second": b}[hname] for b in range(n)] for a in range(n)]
            for c, d in ((0, 0), (0, 1), (1, 1)):
                out.append({"n": n, "h": h, "k": ident, "e": n - 1, "c": c, "d": d})
    return out


POOL = terms_upto(["x", "y", "z"], 4)
POOL_N = [t for t in POOL if in_n(t)]


def random_basis(alg):
    vn = [(v, r) for v in ("x", "y", "z") for r in POOL_N if v in variables(r) and holds(v, r, alg)]
    cn = [((c,), r) for c in OUTC for r in POOL_N if size(r) <= 3 and holds((c,), r, alg)]
    if not vn and not cn:
        return None
    small_n = [t for t in POOL_N if size(t) <= 3]
    nn = []
    for _ in range(300):
        l, r = random.choice(small_n), random.choice(small_n)
        if l != r and holds(l, r, alg):
            nn.append((l, r))
    basis = []
    if vn:
        basis += random.sample(vn, min(len(vn), random.randint(1, 3)))
    if cn:
        basis += random.sample(cn, min(len(cn), random.randint(0, 2)))
    if nn:
        basis += random.sample(nn, min(len(nn), random.randint(0, 2)))
    if alg["c"] == alg["d"] and random.random() < 0.7:
        basis.append((("c",), ("d",)))
    sym = []
    for l, r in basis:
        for pair in ((l, r), (r, l)):
            if pair not in sym:
                sym.append(pair)
    return sym


def star_sets(basis, y):
    """S_c for the constants outside N and S_y, as printed."""
    s_const = {}
    for c in OUTC:
        mem = []
        for l, r in basis:
            if l == (c,) and in_n(r):
                mem.append(r)
            if is_var(l) and in_n(r):
                mem.append(subst(r, {l: (c,)}))
        s_const[c] = mem
    s_y = [member(l, r, y, "m%d" % i) for i, (l, r) in enumerate(basis) if is_var(l) and in_n(r)]
    return s_const, s_y


def prime(t, keep, mark="'"):
    return subst(t, {z: z + mark for z in variables(t) if z != keep})


def const_classes(basis):
    cls = {c: {c} for c in OUTC}
    changed = True
    while changed:
        changed = False
        for l, r in basis:
            if l in [(c,) for c in OUTC] and r in [(c,) for c in OUTC]:
                a, b = l[0], r[0]
                if cls[a] is not cls[b]:
                    u = cls[a] | cls[b]
                    for z in u:
                        cls[z] = u
                    changed = True
    return cls


def one_step(ids, p, q):
    for l, r in ids:
        if match2(l, r, p, q) is not None or match2(r, l, p, q) is not None:
            return True
    return False


def part_b(maxsize=5, nbases=150, sample_size=6, sample_pairs=400):
    algebras = designed_algebras()
    while len(algebras) < 400:
        algebras.append(random_algebra(random.choice((2, 2, 3))))
    universe = [t for t in terms_upto(["y", "z"], maxsize) if in_n(t)]
    big = [t for t in terms_upto(["y", "z"], sample_size) if in_n(t) and size(t) > maxsize]
    atoms = ["y", "z", ("c",), ("d",)]
    done = runs = 0
    stats = {"same member": 0, "different members": 0, "v constant": 0, "v variable": 0,
             "l contains y besides x": 0, "p_i = p_j": 0, "v = z, not y": 0}
    bad_new = bad_old = bad_inst = bad_sound = bad_remark = bases_old_fails = 0
    random.shuffle(algebras)
    for alg in algebras:
        if done >= nbases:
            break
        if alg["n"] < 2:
            continue
        basis = random_basis(alg)
        if basis is None:
            continue
        # K is non-trivial because the algebra has at least two elements and satisfies B
        assert all(holds(l, r, alg) for l, r in basis)
        s_const, s_y = star_sets(basis, "y")
        cls = const_classes(basis)
        ids4 = [(rho, prime(rho2, None)) for c in OUTC for d in OUTC if d in cls[c]
                for rho in s_const[c] for rho2 in s_const[d]]
        ids5 = [(rho, prime(rho2, "y")) for rho in s_y for rho2 in s_y]
        ids5_old = [(rho, rho2) for rho in s_y for rho2 in s_y]
        for l, r in ids4 + ids5:
            if not holds(l, r, alg) or not (in_n(l) and in_n(r)):
                bad_sound += 1
        # the remark: rho = rho'[y := rho] is an instance of an identity of 3
        ids3 = []
        for l, r in basis:
            if is_var(l) and in_n(r):
                rr = subst(r, {z: "r~" + z for z in variables(r)})
                for hsym in ("h", "k", "e"):
                    top = (hsym,) + tuple("zz%d" % i for i in range(ARITY[hsym]))
                    ids3.append((top, subst(rr, {"r~" + l: top})))
        for rho, rho2 in ids5:
            if not one_step(ids3, rho, subst(rho2, {"y": rho})):
                bad_remark += 1

        def first_steps(p):
            """(v, index of the identity l = r of B) with p = l^sigma and v = r^sigma, v not in N."""
            out = []
            for v in atoms:
                for idx, (l, r) in enumerate(basis):
                    if match2(l, r, p, v) is not None:
                        out.append((v, idx))
            return out

        def test_pair(pi, fi, pj, fj):
            nonlocal runs, bad_new, bad_old, bad_inst
            old_failed = False
            for v, iv in fi:
                for w, iw in fj:
                    if is_var(v) != is_var(w):
                        continue
                    if is_var(v) and v != w:
                        continue
                    if (not is_var(v)) and w[0] not in cls[v[0]]:
                        continue
                    runs += 1
                    if is_var(v):
                        stats["v variable"] += 1
                        stats["v = z, not y"] += v == "z"
                        stats["same member" if iv == iw else "different members"] += 1
                        lx, ll = basis[iv][1], basis[iv][0]
                        stats["l contains y besides x"] += ("y" in variables(ll) and lx != "y")
                        # p_i is an instance of the member of S_v, by a substitution that fixes v
                        mem = member(lx, ll, v, "q")
                        s = match(mem, pi, {})
                        if s is None or s.get(v, v) != v:
                            bad_inst += 1
                        if not one_step(ids5, pi, pj):
                            bad_new += 1
                        if not one_step(ids5_old, pi, pj):
                            bad_old += 1
                            old_failed = True
                    else:
                        stats["v constant"] += 1
                        if not one_step(ids4, pi, pj):
                            bad_new += 1
                    stats["p_i = p_j"] += pi == pj
            return old_failed

        fs = [(p, first_steps(p)) for p in universe]
        fs = [(p, f) for p, f in fs if f]
        old_fail_here = False
        for pi, fi in fs:
            for pj, fj in fs:
                old_fail_here |= test_pair(pi, fi, pj, fj)
        fb = [(p, f) for p, f in ((p, first_steps(p)) for p in random.sample(big, 500)) if f]
        if fb:
            for _ in range(sample_pairs):
                pi, fi = random.choice(fb)
                pj, fj = random.choice(fb + fs)
                old_fail_here |= test_pair(pi, fi, pj, fj)
        bases_old_fails += old_fail_here
        done += 1
    check("B1 bases tested", done == nbases, "%d bases, %d runs (p_i, v .. w, p_j)" % (done, runs))
    print("     cases met:", stats)
    check("B2 every case occurs", all(stats[k] > 0 for k in stats))
    check("B3 p_i is an instance of the member of S_v by a substitution that fixes v", bad_inst == 0)
    check("B4 p_i = p_j is one step at the top by 4 or 5 (as now printed)", bad_new == 0, "%d failures" % bad_new)
    check("B5 control: with the old 5 the one step fails", bad_old > 0,
          "%d runs in %d of %d bases" % (bad_old, bases_old_fails, done))
    check("B6 the identities 4 and 5 hold in the algebra and both sides are in N", bad_sound == 0)
    check("B7 remark: rho = rho'[y := rho] is an instance of 3", bad_remark == 0)
    # the example of the text
    basis = [("x", ("h", "x", "z")), (("h", "x", "z"), "x")]
    _, s_y = star_sets(basis, "y")
    ids5 = [(rho, prime(rho2, "y")) for rho in s_y for rho2 in s_y]
    a, b = ("k", ("e",)), ("e",)
    check("B8 the example h(y, a), y, h(y, b) with x = h(x, z) in B", one_step(ids5, ("h", "y", a), ("h", "y", b))
          and not one_step([(r1, r2) for r1 in s_y for r2 in s_y], ("h", "y", a), ("h", "y", b)))
    check("B9 one variable y is enough: h(z, a) = h(z, y) and h(y, z) = h(y, y) are instances too",
          one_step(ids5, ("h", "z", a), ("h", "z", "y")) and one_step(ids5, ("h", "y", "z"), ("h", "y", "y")))


# ---------------------------------------------------------------- Part C
def part_c(nmax=7):
    w = {name: "ff" + "g" * i + "f" + "g" * (9 - i) for i, name in enumerate("pqatsc", start=1)}
    # order of the text: p, q, a, b, t, s, c = w_1 .. w_7
    names = ["p", "q", "a", "b", "t", "s", "c"]
    w = {name: "ff" + "g" * i + "f" + "g" * (9 - i) for i, name in enumerate(names, start=1)}
    check("C1 seven code words of length 12, all end with g", all(len(v) == 12 and v.endswith("g") for v in w.values())
          and len(set(w.values())) == 7)
    p, q, a, b, t, s, c = (w[x] for x in names)
    rules = [(p, "g" + c + a), (q, "g" + c + b), (a + t, t + a), (b + t, t + b), (a + s, b + s)]
    sides = [x for r in rules for x in r]

    def neighbours(word):
        out = set()
        for l, r in rules:
            for x, y in ((l, r), (r, l)):
                i = word.find(x)
                while i >= 0:
                    out.add(word[:i] + y + word[i + len(x):])
                    i = word.find(x, i + 1)
        return out

    ok_class = ok_gca = ok_c = True
    for n in range(nmax + 1):
        listed = {p + t * n + s, q + t * n + s}
        for i in range(n + 1):
            for yv in (a, b):
                listed.add("g" + c + t * i + yv + t * (n - i) + s)
        seen = {p + t * n + s}
        todo = [p + t * n + s]
        while todo:
            u = todo.pop()
            for v in neighbours(u):
                if v not in seen:
                    seen.add(v)
                    todo.append(v)
            if len(seen) > 10 * len(listed):
                break
        ok_class &= seen == listed
        for word in listed:
            for side in ("g" + c + a, "g" + c + b):
                i = word.find(side)
                while i >= 0:
                    ok_gca &= i == 0
                    i = word.find(side, i + 1)
            i = word.find(c)
            while i >= 0:
                ok_c &= i == 1
                i = word.find(c, i + 1)
    check("C2 Lemma 3: the class of p t^n s by search is the list, n <= %d" % nmax, ok_class)
    check("C3 bracket: in the listed words g c a and g c b occur only at the first letter", ok_gca)
    check("C4 bracket: in the listed words the code word c occurs only behind the first letter g", ok_c)
    # the bracket is not empty: behind another code word the side g c a does begin with that word's last letter
    word = t + c + a
    check("C5 the remark is needed in general: in t c a the side g c a begins at the last letter of t",
          word.find("g" + c + a) == 11)
    del sides


part_a()
part_b()
part_c()
print("FAIL" if FAIL else "OK")
sys.exit(1 if FAIL else 0)
