"""Account D check of R(C4,C4,K4,K4) >= 90 and of the paper's structural statements.

    python3 docs/review-d/ramsey_c4c4k4k4_check.py [PATH]          # colouring only
    python3 docs/review-d/ramsey_c4c4k4k4_check.py [PATH] --paper  # plus structure

Core check works from the definition: every 4-subset, its three 4-cycles (colours 0, 1)
and its six edges (colours 2, 3). Exit 0 only if no forbidden copy. Integers only.
"""

import json
import sys
from itertools import combinations, product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RECORDED = ROOT / "problems/ramsey_c4c4k4k4/result.json"
QR = {pow(a, 2, 17) for a in range(1, 17)}


def load(path):
    data = json.loads(Path(path).read_text())
    n, rows = data["n"], data["rows"]
    assert type(n) is int and len(rows) == n and data["lower_bound"] == n + 1
    assert data["forbidden"] == ["C4", "C4", "K4", "K4"]
    col = {}
    for i in range(n):
        assert len(rows[i]) == n and rows[i][i] == "-"
        for j in range(n):
            if i != j:
                assert rows[i][j] == rows[j][i] and rows[i][j] in "0123"
                col[i, j] = int(rows[i][j])
    return n, col


def copies(n, col):
    """All forbidden copies as (colour, vertex tuple), by brute force over 4-subsets."""
    out = []
    for a, b, c, d in combinations(range(n), 4):
        ab, ac, ad = col[a, b], col[a, c], col[a, d]
        bc, bd, cd = col[b, c], col[b, d], col[c, d]
        if ab > 1 and ab == ac == ad == bc == bd == cd:
            out.append((ab, (a, b, c, d)))
        for x, y, z, w, order in (
            (ab, bc, cd, ad, (a, b, c, d)),
            (ab, bd, cd, ac, (a, b, d, c)),
            (ac, bc, bd, ad, (a, c, b, d)),
        ):
            if x < 2 and x == y == z == w:
                out.append((x, order))
    return out


def has_c4(vs, col, c):
    return any(
        all(col[p[i], p[(i + 1) % 4]] == c for i in range(4))
        for s in combinations(vs, 4)
        for p in ((s[0], s[1], s[2], s[3]), (s[0], s[1], s[3], s[2]), (s[0], s[2], s[1], s[3]))
    )


def shape(vs, col, c):
    """Degree sequence and number of triangles of colour c on vs."""
    deg = sorted(sum(col[u, v] == c for v in vs if v != u) for u in vs)
    tri = sum(col[a, b] == col[a, d] == col[b, d] == c for a, b, d in combinations(vs, 3))
    return tuple(deg), tri


def lemma():
    paley = {s: {t for t in range(17) if (s - t) % 17 in QR} for s in range(17)}
    four = list(combinations(range(17), 4))
    k4 = sum(all(b in paley[a] for a, b in combinations(s, 2)) for s in four)
    co = sum(all(b not in paley[a] for a, b in combinations(s, 2)) for s in four)
    print("P17 edges", sum(map(len, paley.values())) // 2, "4-sets", len(four), "K4", k4, co)
    print("3s is anti-isomorphism", all((t in paley[s]) != (3 * t % 17 in paley[3 * s % 17])
                                        for s, t in combinations(range(17), 2)))
    for n in (5, 6):
        e = list(combinations(range(n), 2))
        good = []
        for bits in product((0, 1), repeat=len(e)):
            col = {}
            for (a, b), x in zip(e, bits):
                col[a, b] = col[b, a] = x
            if not has_c4(range(n), col, 0) and not has_c4(range(n), col, 1):
                good.append(tuple(shape(range(n), col, c) for c in (0, 1)))
        kinds = {}
        for g in good:
            kinds[g] = kinds.get(g, 0) + 1
        print(f"K{n}: {len(good)} good 2-colourings", kinds)


def paper(n, col):
    lemma()
    beta = [v // 5 for v in range(85)] + [0, 13, 3, 14]
    V, E = range(n), list(combinations(range(n), 2))
    print("colour classes", [sum(col[e] == c for e in E) for c in range(4)])
    # colour refinement
    cls = [0] * n
    while True:
        sig = [(cls[v], tuple(sorted((col[v, u], cls[u]) for u in V if u != v))) for v in V]
        ids = {s: i for i, s in enumerate(sorted(set(sig)))}
        new = [ids[s] for s in sig]
        if len(set(new)) == len(set(cls)):
            break
        cls = new
    print("refinement classes", len(set(cls)))
    prodcol = lambda s, t: 2 if (s - t) % 17 in QR else 3
    inb = [e for e in E if beta[e[0]] == beta[e[1]]]
    cross = [e for e in E if beta[e[0]] != beta[e[1]]]
    print("in-block", len(inb), [sum(col[e] == c for e in inb) for c in range(4)],
          "colour>1:", [(e, col[e]) for e in inb if col[e] > 1])
    reg = [e for e in cross if col[e] == prodcol(beta[e[0]], beta[e[1]])]
    low = [e for e in cross if col[e] < 2]
    anom = [(e, col[e]) for e in cross if col[e] > 1 and e not in set(reg)]
    print("cross", len(cross), "regular", len(reg), "colour01", len(low),
          [sum(col[e] == c for e in low) for c in (0, 1)], "anomalous", anom)
    c5 = ((2, 2, 2, 2, 2), 0)
    bull = ((1, 1, 2, 3, 3), 1)
    kinds = {t: [shape(range(5 * t, 5 * t + 5), col, c) for c in (0, 1)] for t in range(17)}
    print("C5 blocks", [t for t in kinds if kinds[t] == [c5, c5]],
          "bull blocks", [t for t in kinds if kinds[t] == [bull, bull]])
    for t in (0, 3, 13, 14):
        B = [v for v in V if beta[v] == t]
        desc = []
        for c in (0, 1):
            ys = []
            for y in B:
                rest = [v for v in B if v != y]
                nb = [v for v in rest if col[y, v] == c]
                if shape(rest, col, c) == c5 and len(nb) == 2 and col[nb[0], nb[1]] == c:
                    ys.append(y)
            desc.append(ys)
        print("six-block", t, "valid apex per colour", desc,
              "mono C4", [has_c4(B, col, 0), has_c4(B, col, 1)])
    for v in range(85, 89):
        scores = {}
        for t in range(17):
            others = [u for u in range(85) if u // 5 != t]
            assert len(others) == 80
            scores[t] = sum(col[u, v] == prodcol(t, u // 5) for u in others)
        own = beta[v]
        allout = [u for u in V if beta[u] != own]
        print("vertex", v, "own block", own, scores[own], "/80; best other",
              max(s for t, s in scores.items() if t != own),
              "| all vertices outside B'own:", sum(col[u, v] == prodcol(own, beta[u]) for u in allout),
              "/", len(allout))
    # exceptional pairs table
    exc = [e for e in E if col[e] > 1 and not (beta[e[0]] != beta[e[1]]
                                                and col[e] == prodcol(beta[e[0]], beta[e[1]]))]
    for u, v in exc:
        c = col[u, v]
        W = [w for w in V if w not in (u, v) and col[u, w] == c and col[v, w] == c]
        bl = sorted({beta[w] for w in W})
        adj = [(s, t) for s, t in combinations(bl, 2) if prodcol(s, t) == c]
        inside = [f for f in exc if f[0] in W and f[1] in W and col[f] == c]
        print("exceptional", (u, v), "colour", c, "W", W, "blocks", bl, "adjacent", adj,
              "exceptional inside W", inside)
    print("colours 88-{75..78}", [col[88, w] for w in (75, 76, 77, 78)])
    # which changes are needed
    orig = [e for e in low if e[1] < 85]
    print("low pairs between original blocks", len(orig), "with added vertex", len(low) - len(orig))
    target = {e: prodcol(beta[e[0]], beta[e[1]]) for e in orig}

    def k4_through(cc, u, v):
        c = cc[u, v]
        W = [w for w in V if w not in (u, v) and cc[u, w] == c and cc[v, w] == c]
        return [(u, v, a, b) for a, b in combinations(W, 2) if cc[a, b] == c]

    bad, all_have_new = [], True
    for u, v in orig:
        cc = dict(col)
        cc[u, v] = cc[v, u] = target[u, v]
        hits = k4_through(cc, u, v)
        if hits:
            bad.append((u, v))
            all_have_new &= all(max(h) >= 85 for h in hits)
    print("single recolourings creating K4", len(bad), "all through added vertex", all_have_new)
    cc = dict(col)
    for u, v in orig:
        cc[u, v] = cc[v, u] = target[u, v]
    found = copies(n, cc)
    for c in range(4):
        hs = [h for k, h in found if k == c]
        print("all recoloured: colour", c, "copies", len(hs),
              "added vertices per copy", sorted({sum(x >= 85 for x in h) for h in hs}))
    # greedy joint reversion (supports "mostly not needed")
    cc, kept = dict(col), 0
    for u, v in orig:
        old = cc[u, v]
        cc[u, v] = cc[v, u] = target[u, v]
        if k4_through(cc, u, v):
            cc[u, v] = cc[v, u] = old
            kept += 1
    print("greedy (index order): reverted", len(orig) - kept, "kept", kept, "copies", len(copies(n, cc)))
    for c in range(4):  # give edge 01 each other colour
        if c != col[0, 1]:
            cc = dict(col)
            cc[0, 1] = cc[1, 0] = c
            print("edge 01 ->", c, "forbidden copies", len(copies(n, cc)))


def main():
    args = [a for a in sys.argv[1:] if a != "--paper"]
    try:
        n, col = load(args[0] if args else RECORDED)
    except (AssertionError, KeyError, TypeError, ValueError, OSError) as e:
        print("REJECT: malformed input", type(e).__name__)
        return 1
    found = copies(n, col)
    print(f"n={n} forbidden copies={len(found)}", found[:3])
    if found:
        return 1
    print(f"OK: R(C4,C4,K4,K4) >= {n + 1}")
    if "--paper" in sys.argv:
        paper(n, col)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
