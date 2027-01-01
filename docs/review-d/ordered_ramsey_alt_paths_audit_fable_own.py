# MODEL: claude-fable-5-2
"""Audit of the cube split and of `dp+reddeg<K>` in problems/ordered_ramsey_alt_paths/verify_unsat.py.

Auditor: account D, model claude-fable-5-2, 2027-01-01.  Run from the checkout root:
    uv run --no-sync python <this file>

Everything below is compared with brute force from the definitions in STATEMENT.md:
 good(colouring) = no red K_a and no blue P_b^alt (edges {i, b+1-i}, {b+1-i, i+1}) under
 every increasing map.  Nothing is imported from the folder except verify_unsat (the object
 under test); the CNFs it builds are re-parsed here and decided by a Horn least-model
 computation written here (no SAT solver).

Parts:
 A. covers(): against brute force over all assignments, and a planted wrong cover test.
 B. my own encoder of dp and dp+reddeg from the docstring: byte-for-byte equal to the
    folder's for a grid, and the recorded hashes of the three good controls and unsat.json.
 C. for every colouring of ordered K_n (small n): the CNF dp+reddegK has a model with
    these edge colours  <=>  the colouring is good and every red degree is <= K.
    Planted wrong variants (counter for K-1 under the label K; counter clause with the
    wrong sign) must break the equivalence.
 D. the lemma: in every good colouring for (a, b), every red degree is <= R(a-1, b) - 1,
    with R(a-1, b) computed here by brute force; and the bound K = R(a-1,b) - 2 is NOT
    implied (a good colouring with a vertex of red degree R(a-1,b) - 1 exists) where found.
 G. the folder's recorded good colourings (n = 12 to 22), checked good here by brute force:
    dp+reddegK has a model with these colours exactly when K >= their largest red degree.
 E. cube CNFs: for every colouring, some cube CNF of a covering split has a model iff F has;
    with one cube removed (planted) a good colouring is lost.
 F. the gate in main(): hand-made records with self-consistent hashes; the lemma entry must
    be present and strong enough.
"""

from __future__ import annotations

import hashlib
import importlib.util
import itertools
import json
import random
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path.cwd()
spec = importlib.util.spec_from_file_location(
    "vu", ROOT / "problems/ordered_ramsey_alt_paths/verify_unsat.py")
vu = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vu)

T0 = time.time()
FAILS = []


def check(cond: bool, what: str) -> None:
    if not cond:
        FAILS.append(what)
        print("  FAIL:", what)


# ---------- definitions, written from STATEMENT.md ----------

def alt_path_edges(b: int):
    """Edges of P_b^alt on positions 0..b-1 (STATEMENT: {i, b+1-i} for 1<=i<=floor(b/2),
    {b+1-i, i+1} for 1<=i<=floor((b-1)/2), 1-based)."""
    es = []
    for i in range(1, b // 2 + 1):
        es.append((i - 1, b - i))
    for i in range(1, (b - 1) // 2 + 1):
        es.append((i, b - i))
    return [(min(p, q), max(p, q)) for p, q in es]


def pairs(n):
    return [(i, j) for i in range(n) for j in range(i + 1, n)]


def is_good(n, a, b, blue) -> bool:
    """blue: dict pair -> bool.  Brute force over all a-subsets and b-subsets."""
    for S in itertools.combinations(range(n), a):
        if all(not blue[S[p], S[q]] for p in range(a) for q in range(p + 1, a)):
            return False
    pe = alt_path_edges(b)
    for S in itertools.combinations(range(n), b):
        if all(blue[S[p], S[q]] for p, q in pe):
            return False
    return True


def red_degrees(n, blue):
    deg = [0] * n
    for (i, j), bl in blue.items():
        if not bl:
            deg[i] += 1
            deg[j] += 1
    return deg


def colourings(n):
    ps = pairs(n)
    for bits in itertools.product([False, True], repeat=len(ps)):
        yield dict(zip(ps, bits))


# ---------- Horn decision of a CNF under fixed edge variables ----------

def parse(text: bytes):
    lines = text.decode().split("\n")
    head = lines[0].split()
    assert head[:2] == ["p", "cnf"]
    nv, nc = int(head[2]), int(head[3])
    cls = []
    for ln in lines[1:]:
        if ln == "":
            continue
        t = [int(x) for x in ln.split()]
        assert t[-1] == 0 and 0 not in t[:-1]
        cls.append(t[:-1])
    assert len(cls) == nc
    assert all(1 <= abs(l) <= nv for c in cls for l in c)
    return nv, cls


def sat_given_edges(cls, nedge, blue_bits) -> bool:
    """Is there a model whose variables 1..nedge equal blue_bits?  After fixing them every
    remaining clause must be Horn (asserted); then the least model decides."""
    rest = []
    for c in cls:
        sat = False
        r = []
        for l in c:
            v = abs(l)
            if v <= nedge:
                if (l > 0) == blue_bits[v - 1]:
                    sat = True
                    break
            else:
                r.append(l)
        if sat:
            continue
        pos = [l for l in r if l > 0]
        assert len(pos) <= 1, "not Horn after fixing the edges"
        if not r:
            return False
        rest.append(([-l for l in r if l < 0], pos[0] if pos else 0))
    true = set()
    changed = True
    while changed:
        changed = False
        for body, head in rest:
            if head and head not in true and all(x in true for x in body):
                true.add(head)
                changed = True
    for body, head in rest:
        if not head and all(x in true for x in body):
            return False
    return True


# ---------- my own encoder, from the docstring only ----------

def my_dp(n, a, b):
    x = {p: t + 1 for t, p in enumerate(pairs(n))}
    nv = len(x)
    out = []
    for S in itertools.combinations(range(n), a):
        out.append([x[p] for p in itertools.combinations(S, 2)])
    prev = x
    for m in range(3, b + 1):
        left = (b - m) % 2 == 0
        cur = {}
        for i in range(n):
            for j in range(i + m - 1, n):
                h = None
                if m != b:
                    nv += 1
                    h = nv
                    cur[i, j] = h
                for k in range(i + 1, j):
                    sub = (k, j) if left else (i, k)
                    if sub[1] - sub[0] + 1 >= m - 1:
                        out.append([-x[i, j], -prev[sub]] + ([h] if h else []))
        prev = cur
    return nv, out


def my_reddeg(n, a, b, K, shift=0, flip=False):
    """shift=1 plants a counter for K-1 under the label K; flip plants a wrong sign."""
    nv, out = my_dp(n, a, b)
    x = {p: t + 1 for t, p in enumerate(pairs(n))}
    for v in range(n):
        others = [u for u in range(n) if u != v]
        red = [-x[min(u, v), max(u, v)] for u in others]
        s = {}
        for t in range(n - 1):
            for r in range(K):
                nv += 1
                s[t, r] = nv
        for t in range(n - 1):
            out.append([-red[t], s[t, 0]])
            if t > 0:
                for r in range(K):
                    out.append([-s[t - 1, r], s[t, r]])
                    if r > 0:
                        out.append([-red[t], -s[t - 1, r - 1], s[t, r]])
                last = K - 1 - shift
                if last >= 0:
                    out.append([(red[t] if flip else -red[t]), -s[t - 1, last]])
                else:
                    out.append([-red[t]])
    return nv, out


def text_of(nv, cls) -> bytes:
    return (f"p cnf {nv} {len(cls)}\n" + "".join(" ".join(map(str, c)) + " 0\n" for c in cls)).encode()


# ---------- A. covers() ----------

def brute_cover(cubes, nvar) -> bool:
    for bits in itertools.product([False, True], repeat=nvar):
        if not any(all((l > 0) == bits[abs(l) - 1] for l in c) for c in cubes):
            return False
    return True


def wrong_covers(cubes):
    """Planted: forgets to drop the cubes that contain the opposite literal."""
    if not cubes:
        return False
    if any(not c for c in cubes):
        return True
    v = abs(min(cubes[0], key=abs))
    for lit in (v, -v):
        sub = [c - {lit, -lit} for c in cubes]
        if not wrong_covers(sub):
            return False
    return True


def part_a():
    print("A. covers() against brute force")
    rng = random.Random(20270101)
    n_true = n_false = wrong_diff = 0
    for trial in range(60000):
        nvar = rng.randint(1, 7)
        cubes = []
        for _ in range(rng.randint(0, 9)):
            vs = rng.sample(range(1, nvar + 1), rng.randint(0, min(nvar, 4)))
            cubes.append(frozenset(v if rng.random() < 0.5 else -v for v in vs))
        if trial % 3 == 0 and cubes:
            # a real cover by a random decision tree, then maybe one leaf removed
            leaves = []

            def tree(prefix, free):
                if not free or rng.random() < 0.3:
                    leaves.append(frozenset(prefix))
                    return
                v = rng.choice(free)
                rest = [u for u in free if u != v]
                tree(prefix + [v], rest)
                tree(prefix + [-v], rest)
            tree([], list(range(1, nvar + 1)))
            rng.shuffle(leaves)
            if rng.random() < 0.5 and len(leaves) > 1:
                leaves.pop()
            cubes = leaves
        if trial % 7 == 0 and cubes:
            # a contradictory cube (v and -v), which covers nothing
            v = rng.randint(1, nvar)
            cubes.append(frozenset({v, -v}))
        want = brute_cover(cubes, nvar)
        got = vu.covers(list(cubes))
        check(got == want, f"covers differs from brute force on {cubes}")
        n_true += want
        n_false += not want
        if wrong_covers(list(cubes)) != want:
            wrong_diff += 1
    print(f"   60000 random cube sets on 1..7 variables: {n_true} covering, {n_false} not; "
          f"covers() agrees on all: {not FAILS}")
    print(f"   planted wrong cover test differs from brute force on {wrong_diff} sets")
    check(wrong_diff > 0, "the planted wrong cover test was not caught")
    # all cube sets on 2 variables with up to 4 cubes, exhaustively
    lits2 = [frozenset(s) for s in [(), (1,), (-1,), (2,), (-2,), (1, 2), (1, -2), (-1, 2), (-1, -2), (1, -1)]]
    cnt = 0
    for r in range(0, 5):
        for cs in itertools.product(lits2, repeat=r):
            cnt += 1
            check(vu.covers(list(cs)) == brute_cover(cs, 2), f"covers differs on {cs}")
    print(f"   all {cnt} lists of up to 4 cubes on 2 variables (with a contradictory cube): agree")


# ---------- B. encoders ----------

def part_b():
    print("B. my encoder against the folder's, byte for byte")
    cnt = 0
    for n, a, b in [(5, 3, 3), (6, 3, 4), (7, 4, 3), (8, 3, 5), (9, 4, 4), (10, 3, 6), (12, 4, 6), (13, 3, 6),
                    (15, 3, 7), (19, 4, 6), (20, 3, 9), (11, 5, 4), (6, 2, 3), (7, 2, 5)]:
        check(text_of(*my_dp(n, a, b)) == vu.dimacs(n, a, b)[2], f"dp differs at {(n, a, b)}")
        cnt += 1
        for K in sorted({1, 2, 3, n // 2, n - 1}):
            if 1 <= K < n:
                nv, ncl, text = vu.dimacs_reddeg(n, a, b, K)
                mine = text_of(*my_reddeg(n, a, b, K))
                check(mine == text, f"dp+reddeg{K} differs at {(n, a, b)}")
                check((nv, ncl) == parse(text)[0:1] + (len(parse(text)[1]),), "header counts")
                cnt += 1
    print(f"   {cnt} CNFs equal byte for byte")
    nv, cls = my_reddeg(19, 4, 6, 12)
    print(f"   dp+reddeg12 at (n,a,b)=(19,4,6): {nv} variables, {len(cls)} clauses (RESULT.md: 4,684 and 14,995)")
    check((nv, len(cls)) == (4684, 14995), "counts of dp+reddeg12 at (19,4,6)")
    folder = ROOT / "problems/ordered_ramsey_alt_paths"
    files = [folder / "unsat.json"] + sorted((folder / "controls/verify_unsat/good").glob("*.json"))
    for f in files:
        for e in json.loads(f.read_text())["unsat"]:
            enc = e["encoding"]
            if enc == "dp":
                t = text_of(*my_dp(e["n"], e["a"], e["b"]))
            else:
                t = text_of(*my_reddeg(e["n"], e["a"], e["b"], int(enc[9:])))
            ok = hashlib.sha256(t).hexdigest() == e["cnf_sha256"]
            check(ok, f"{f.name}: recorded cnf hash")
            ncube = 0
            if "cubes" in e:
                nv = int(t.split(b"\n", 1)[0].split()[2])
                ncl = int(t.split(b"\n", 1)[0].split()[3])
                body = t.split(b"\n", 1)[1]
                x = {p: i + 1 for i, p in enumerate(pairs(e["n"]))}
                for c in e["cubes"]:
                    ls = [x[i, j] if col == "blue" else -x[i, j] for i, j, col in c["edges"]]
                    ct = (f"p cnf {nv + 1} {ncl + 2 * len(ls)}\n".encode() + body
                          + "".join(f"{l} {nv + 1} 0\n{l} {-(nv + 1)} 0\n" for l in ls).encode())
                    check(hashlib.sha256(ct).hexdigest() == c["cnf_sha256"], f"{f.name}: cube hash")
                    ncube += 1
            print(f"   {f.name}: {e['claim']} [{enc}] CNF hash from my encoder: {ok}; cube CNF hashes rebuilt: {ncube}")


# ---------- C. the formula against the definition ----------

def part_c():
    print("C. dp+reddegK has a model with these edge colours <=> good and every red degree <= K")
    total = 0
    planted_shift = planted_flip = 0
    rows = []
    for n, a, b, Ks in [(4, 3, 3, [1, 2, 3]), (5, 3, 3, [1, 2, 3, 4]), (5, 3, 4, [1, 2, 3, 4]),
                        (5, 4, 3, [1, 2, 3, 4]), (6, 3, 4, [2, 3, 5]), (6, 4, 3, [2, 3, 4, 5]),
                        (6, 3, 5, [3, 4]), (6, 4, 4, [3, 4]), (6, 3, 6, [4, 5]), (6, 2, 4, [1, 2])]:
        ne = n * (n - 1) // 2
        cols = []
        for blue in colourings(n):
            cols.append((tuple(blue[p] for p in pairs(n)), is_good(n, a, b, blue), max(red_degrees(n, blue))))
        ngood = sum(g for _, g, _ in cols)
        for K in Ks:
            if not 1 <= K < n:
                continue
            _, cls = parse(vu.dimacs_reddeg(n, a, b, K)[2])
            _, cls_shift = my_reddeg(n, a, b, K, shift=1)
            _, cls_flip = my_reddeg(n, a, b, K, flip=True)
            nsat = 0
            for bits, g, md in cols:
                want = g and md <= K
                got = sat_given_edges(cls, ne, bits)
                check(got == want, f"{(n, a, b, K)}: formula {got}, definition {want}")
                nsat += got
                total += 1
                if sat_given_edges(cls_shift, ne, bits) != want:
                    planted_shift += 1
                if sat_given_edges(cls_flip, ne, bits) != want:
                    planted_flip += 1
            rows.append((n, a, b, K, len(cols), ngood, nsat))
    for r in rows:
        print("   n=%d a=%d b=%d K=%d: %d colourings, %d good, %d good with red degree <= K = models" % r)
    print(f"   {total} (colouring, K) cases, all agree: {not FAILS}")
    print(f"   planted counter for K-1: {planted_shift} disagreements; planted wrong sign: {planted_flip}")
    check(planted_shift > 0 and planted_flip > 0, "a planted wrong counter was not caught")
    # plain dp as well (the K = n-1 counter must not remove anything)
    for n, a, b in [(5, 3, 3), (5, 3, 4), (6, 4, 3), (6, 3, 5)]:
        ne = n * (n - 1) // 2
        _, c0 = parse(vu.dimacs(n, a, b)[2])
        _, c1 = parse(vu.dimacs_reddeg(n, a, b, n - 1)[2])
        for blue in colourings(n):
            bits = tuple(blue[p] for p in pairs(n))
            g = is_good(n, a, b, blue)
            check(sat_given_edges(c0, ne, bits) == g, "dp against the definition")
            check(sat_given_edges(c1, ne, bits) == g, "dp+reddeg(n-1) against the definition")
    print("   dp and dp+reddeg(n-1) against the definition on 4 more (n,a,b): done")
    # random colourings at larger n
    rng = random.Random(7)
    cnt = hit = 0
    for n, a, b, K in [(8, 3, 4, 3), (9, 3, 5, 4), (9, 4, 3, 4), (10, 4, 4, 7), (11, 3, 6, 5), (12, 3, 6, 5)]:
        ne = n * (n - 1) // 2
        _, cls = parse(vu.dimacs_reddeg(n, a, b, K)[2])
        for _ in range(1500):
            q = rng.choice([0.5, 0.7, 0.8, 0.9])
            blue = {p: rng.random() < q for p in pairs(n)}
            want = is_good(n, a, b, blue) and max(red_degrees(n, blue)) <= K
            got = sat_given_edges(cls, ne, tuple(blue[p] for p in pairs(n)))
            check(got == want, f"random {(n, a, b, K)}")
            cnt += 1
            hit += want
    print(f"   {cnt} random colourings at n = 8..12: agree ({hit} of them good with red degree <= K)")


# ---------- D. the lemma ----------

def ramsey(a, b, nmax):
    """Least n <= nmax such that no good colouring of ordered K_n exists (brute force)."""
    for n in range(1, nmax + 1):
        if n < min(a, b):
            continue
        if not any(is_good(n, a, b, blue) for blue in colourings(n)):
            return n
    return None


def part_d():
    print("D. the lemma: red degree <= R(K_(a-1), P_b) - 1 in every good colouring")
    R = {}
    for a, b in [(2, 3), (2, 4), (2, 5), (2, 6), (3, 3)]:
        R[a, b] = ramsey(a, b, 6)
        print(f"   brute force: R_ord(K_{a}, P_{b}^alt) = {R[a, b]}" + ("  (= b)" if a == 2 else "  (Table 15: 5)"))
    check(all(R[2, b] == b for b in (3, 4, 5, 6)), "R(K_2,P_b) = b")
    check(R[3, 3] == 5, "R(K_3,P_3) = 5")
    for n, a, b in [(4, 3, 3), (5, 3, 4), (6, 3, 4), (6, 3, 5), (6, 3, 6), (5, 4, 3), (6, 4, 3)]:
        r = R[a - 1, b]
        worst = -1
        ngood = 0
        for blue in colourings(n):
            if is_good(n, a, b, blue):
                ngood += 1
                worst = max(worst, max(red_degrees(n, blue)))
        check(worst <= r - 1, f"lemma fails at {(n, a, b)}: red degree {worst} > {r - 1}")
        print(f"   n={n} a={a} b={b}: {ngood} good colourings, largest red degree {worst}, lemma bound {r - 1}"
              + ("  (bound attained: K = %d would lose a good colouring)" % (r - 2) if worst == r - 1 else ""))


# ---------- E. cube CNFs ----------

def part_e():
    print("E. cube CNFs: some cube CNF has a model with these edges <=> F has")
    for n, a, b, K in [(5, 3, 4, None), (6, 4, 3, 4), (6, 3, 5, 4)]:
        ne = n * (n - 1) // 2
        nv, ncl, text = vu.dimacs(n, a, b) if K is None else vu.dimacs_reddeg(n, a, b, K)
        _, F = parse(text)
        x = {p: t + 1 for t, p in enumerate(pairs(n))}
        e1, e2, e3 = x[0, n - 1], x[0, n - 2], x[1, n - 1]
        cubes = [[e1, e2], [e1, -e2, e3], [e1, -e2, -e3], [-e1]]
        check(vu.covers([frozenset(c) for c in cubes]), "my split covers")
        check(not vu.covers([frozenset(c) for c in cubes[:-1]]), "split without a cube")
        y = nv + 1
        cnfs = [F + [c2 for l in c for c2 in ([l, y], [l, -y])] for c in cubes]
        lost = 0
        nmod = 0
        for blue in colourings(n):
            bits = tuple(blue[p] for p in pairs(n))
            f = sat_given_edges(F, ne, bits)
            # y is a non-edge variable that occurs positively and negatively: decide both values
            def cube_sat(cl):
                for yv in (False, True):
                    red = []
                    dead = False
                    for c in cl:
                        if y in c or -y in c:
                            if (y in c) == yv:
                                continue
                            c = [l for l in c if abs(l) != y]
                        red.append(c)
                    if sat_given_edges(red, ne, bits):
                        return True
                return False
            some = [cube_sat(cl) for cl in cnfs]
            check(any(some) == f, f"cube CNFs against F at {(n, a, b, K)}")
            check(sum(some) <= 1, "two disjoint cubes both satisfied")
            nmod += f
            if f and not any(some[:-1]):
                lost += 1
        print(f"   n={n} a={a} b={b} K={K}: {nmod} colourings extend to models of F; each lies in exactly one "
              f"cube CNF; with the last cube removed {lost} of them are lost (planted)")
        check(lost > 0, "planted missing cube not seen")


# ---------- F. the gate in main() ----------

def entry(n, a, b, enc, cubes_lits):
    K = None if enc == "dp" else int(enc[9:])
    nv, ncl, text = vu.dimacs(n, a, b) if K is None else vu.dimacs_reddeg(n, a, b, K)
    body = text[text.index(b"\n") + 1:]
    x = {p: t + 1 for t, p in enumerate(pairs(n))}
    cubes = []
    for c in cubes_lits:
        ls = [x[i, j] if col == "blue" else -x[i, j] for i, j, col in c]
        ct = (f"p cnf {nv + 1} {ncl + 2 * len(ls)}\n".encode() + body
              + "".join(f"{l} {nv + 1} 0\n{l} {-(nv + 1)} 0\n" for l in ls).encode())
        cubes.append({"edges": [list(t) for t in c], "cnf_sha256": hashlib.sha256(ct).hexdigest(),
                      "lrat_sha256": "0" * 64, "lrat_bytes": 1})
    return {"a": a, "b": b, "n": n, "claim": f"R_ord(K_{a},P_{b}^alt) <= {n}", "encoding": enc,
            "cnf_vars": nv, "cnf_clauses": ncl, "cnf_sha256": hashlib.sha256(text).hexdigest(),
            "split": "cubes", "cubes": cubes, "lrat_checks": ["audit record, no proof exists"]}


def run_main(entries) -> int:
    import contextlib
    import io
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump({"unsat": entries}, f)
        name = f.name
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        rc = vu.main([name])
    Path(name).unlink()
    return rc


def part_f():
    print("F. the gate in main() (records with self-consistent hashes and no proofs; gate logic only)")
    two = [[(0, 6, "blue")], [(0, 6, "red")]]
    lemma5 = entry(5, 3, 3, "dp", [[]])            # R(K_3,P_3) <= 5 (true)
    lemma6 = entry(6, 3, 3, "dp", [[]])            # R(K_3,P_3) <= 6 (true, weaker)
    cases = [
        ("K_4,P_3,n=7 reddeg4 with lemma <= 5", [entry(7, 4, 3, "dp+reddeg4", two), lemma5], 0),
        ("the same, lemma listed first", [lemma5, entry(7, 4, 3, "dp+reddeg4", two)], 0),
        ("reddeg3 with lemma <= 5 (needs <= 4)", [entry(7, 4, 3, "dp+reddeg3", two), lemma5], 1),
        ("reddeg4 with lemma <= 6 only", [entry(7, 4, 3, "dp+reddeg4", two), lemma6], 1),
        ("reddeg5 with lemma <= 6", [entry(7, 4, 3, "dp+reddeg5", two), lemma6], 0),
        ("reddeg4 with no lemma", [entry(7, 4, 3, "dp+reddeg4", two)], 1),
        ("reddeg4 with a lemma for another b", [entry(7, 4, 3, "dp+reddeg4", two), entry(8, 3, 4, "dp", [[]])], 1),
        ("a=3, b=4, reddeg3 (b <= K+1, no lemma needed)", [entry(8, 3, 4, "dp+reddeg3", [[]])], 0),
        ("a=3, b=4, reddeg2 (b > K+1)", [entry(8, 3, 4, "dp+reddeg2", [[]])], 1),
        ("a=2 reddeg1 (no K_1 lemma can exist)", [entry(5, 2, 4, "dp+reddeg1", [[]])], 1),
        ("cubes: one of two missing", [entry(7, 4, 3, "dp", two[:1])], 1),
        ("cubes: complete pair", [entry(7, 4, 3, "dp", two)], 0),
        ("cubes: blue cube twice", [entry(7, 4, 3, "dp", [two[0], two[0]])], 1),
        ("cubes on different edges, not covering", [entry(7, 4, 3, "dp", [[(0, 6, "blue")], [(1, 6, "red")]])], 1),
        ("cubes: 3-level tree", [entry(7, 4, 3, "dp", [[(0, 6, "blue"), (0, 5, "blue")], [(0, 5, "red"), (0, 6, "blue")],
                                                   [(0, 6, "red"), (1, 6, "blue")], [(1, 6, "red"), (0, 6, "red")]])], 0),
        ("cubes: 3-level tree with a sign changed", [entry(7, 4, 3, "dp", [[(0, 6, "blue"), (0, 5, "blue")], [(0, 5, "red"), (0, 6, "blue")],
                                                   [(0, 6, "red"), (1, 6, "blue")], [(1, 6, "red"), (0, 6, "blue")]])], 1),
    ]
    for name, es, want in cases:
        rc = run_main(es)
        print(f"   {name}: exit {rc} (expected {want})")
        check(rc == want, f"gate: {name}: exit {rc}, expected {want}")
    # a reddeg CNF presented with a cube whose literal is on a counter variable is impossible:
    # cube literals are made from edges only (read in check_cube_entry).


# ---------- G. recorded good colourings at real sizes ----------

def part_g():
    print("G. the folder's recorded colourings (good by my brute force): model of dp+reddegK <=> K >= largest red degree")
    folder = ROOT / "problems/ordered_ramsey_alt_paths"
    files = [folder / "result.json"] + sorted((folder / "controls/verify/good").glob("*.json"))
    known = {(2, 6): 6, (2, 7): 7, (2, 9): 9, (2, 5): 5, (3, 5): 10, (3, 6): 13, (3, 7): 15}  # R(K_(a-1),P_b): b, or Table 15
    for f in files:
        for e in json.loads(f.read_text())["lower_bounds"]:
            n, a, b = e["n"], e["a"], e["b"]
            red = {(i - 1, j - 1) for i, j in e["red_edges"]}
            blue = {p: p not in red for p in pairs(n)}
            g = is_good(n, a, b, blue)
            check(g, f"{f.name}: recorded colouring is not good by my brute force")
            D = max(red_degrees(n, blue))
            ne = n * (n - 1) // 2
            bits = tuple(blue[p] for p in pairs(n))
            res = {}
            for K in sorted({D - 1, D, D + 1, known[a - 1, b] - 1}):
                if 1 <= K < n:
                    _, cls = parse(vu.dimacs_reddeg(n, a, b, K)[2])
                    res[K] = sat_given_edges(cls, ne, bits)
                    check(res[K] == (K >= D), f"{f.name} {(n, a, b)} K={K}")
            # one red edge turned blue / one blue edge turned red: formula must follow the definition
            rng = random.Random(n * 100 + a * 10 + b)
            _, cls = parse(vu.dimacs_reddeg(n, a, b, known[a - 1, b] - 1)[2])
            flips = bad = 0
            for p in rng.sample(pairs(n), 12):
                b2 = dict(blue)
                b2[p] = not b2[p]
                want = is_good(n, a, b, b2) and max(red_degrees(n, b2)) <= known[a - 1, b] - 1
                got = sat_given_edges(cls, ne, tuple(b2[q] for q in pairs(n)))
                check(got == want, f"{f.name} flip {p}")
                flips += 1
                bad += not want
            check(D <= known[a - 1, b] - 1, "lemma bound violated by a recorded colouring")
            print(f"   {f.name} K_{a} vs P_{b} on {n}: good; largest red degree {D}; lemma bound "
                  f"{known[a - 1, b] - 1}; model for K: {res}; {flips} one-edge changes ({bad} not good) agree")


if __name__ == "__main__":
    for part in (part_a, part_b, part_c, part_d, part_e, part_f, part_g):
        t = time.time()
        part()
        print(f"   [{time.time() - t:.1f} s]")
    print(f"total {time.time() - T0:.1f} s")
    if FAILS:
        print(f"AUDIT PROGRAM: {len(FAILS)} FAILURES")
        sys.exit(1)
    print("AUDIT PROGRAM: all checks passed")
