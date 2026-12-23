"""Second, separately written checks of explicit constructions (account D, claude-opus-5-6).

    python3 docs/review-d/second_checks.py [PROBLEM ...]

For each claim below this reads the value and parameters from the problem's claims.toml and the
construction from its record, and checks the mathematical statement again from the definition in
STATEMENT.md, with other code and mostly another method than the problem's verify.py, which was not
read first. It then damages the construction and requires the same check to refuse it. Integers only.
Exit 0 only if every claim holds and every damaged copy is refused.
"""

import copy
import json
import sys
import tomllib
from collections import defaultdict
from itertools import combinations
from math import gcd
from pathlib import Path

PROBLEMS = Path(__file__).parents[2] / "problems"
CHECKS = {}


def check(slug, *ids):
    def add(function):
        CHECKS.setdefault(slug, []).append((ids, function))
        return function

    return add


def pick(rows, **want):
    found = [r for r in rows if all(r[k] == v for k, v in want.items())]
    if len(found) != 1:
        raise ValueError(f"{len(found)} records with {want}")
    return found[0]


# cages: build the Cayley graph from the identity, then find the girth from there alone, which is
# enough because left multiplication moves any vertex to any other.
def field_times(p, modulus):
    degree = len(modulus) - 1

    def times(a, b):
        out = [0] * (2 * degree - 1)
        for i, x in enumerate(a):
            for j, y in enumerate(b):
                out[i + j] += x * y
        for top in range(2 * degree - 2, degree - 1, -1):
            for k in range(degree):
                out[top - degree + k] -= out[top] * modulus[k]
        return tuple(x % p for x in out[:degree])

    return times


@check("cage_degree6_girth9_10", "n6_9_upper", "n6_10_upper")
def cage(claim, record):
    k, g = claim["parameters"]["k"], claim["parameters"]["g"]
    entry = pick(record["graphs"], k=k, g=g)
    group, p = entry["group"], entry["group"]["p"]
    times = field_times(p, group["modulus"])
    plus = lambda a, b: tuple((x + y) % p for x, y in zip(a, b))
    minus = lambda a: tuple(-x % p for x in a)
    projective = group["kind"].startswith("P")

    def normal(m, z):
        return (min(m, tuple(map(minus, m))) if projective else m, z % group["cyclic"])

    def product(x, y):
        (a, b, c, d), (e, f, g_, h) = x[0], y[0]
        entries = plus(times(a, e), times(b, g_)), plus(times(a, f), times(b, h)), \
            plus(times(c, e), times(d, g_)), plus(times(c, f), times(d, h))
        return normal(entries, x[1] + y[1])

    one, zero = tuple([1] + [0] * (len(group["modulus"]) - 2)), tuple([0] * (len(group["modulus"]) - 1))
    steps = []
    for gen in entry["generators"]:
        a, b, c, d = map(tuple, gen["matrix"])
        if plus(times(a, d), minus(times(b, c))) != one:
            return False
        steps += [normal((a, b, c, d), gen["z"]), normal((d, minus(b), minus(c), a), -gen["z"])]
    start = normal((one, zero, zero, one), 0)
    if len(set(steps)) != k or start in steps:
        return False
    if any(product(steps[i], steps[i + 1]) != start for i in range(0, len(steps), 2)):
        return False
    distance, parent, order, girth = {start: 0}, {start: None}, [start], 10**9
    for x in order:
        for s in steps:
            y = product(x, s)
            if y not in distance:
                distance[y], parent[y] = distance[x] + 1, x
                order.append(y)
            elif parent[x] != y:
                girth = min(girth, distance[x] + distance[y] + 1)
    return len(order) <= int(claim["value"]) and girth >= g


# Constant weight codes: two words of weight w are at distance >= d exactly when they share at most
# w - d/2 ones, so no (w - d/2 + 1)-set of positions may lie in two words.
@check("constant_weight_codes", *(f"a{x}_lower" for x in ("23_8_7", "24_8_8", "26_8_6", "27_8_6", "28_8_7")))
def constant_weight(claim, record):
    n, d, w = (int(x) for x in claim["id"][1:].split("_")[:3])
    words = pick(record["codes"], claim=f"A({n},{d},{w}) >= {claim['value']}")["words"]
    seen = set()
    for word in words:
        ones = [i for i in range(word.bit_length()) if word >> i & 1]
        if len(ones) != w or word >> n:
            return False
        for part in combinations(ones, w - d // 2 + 1):
            if part in seen:
                return False
            seen.add(part)
    return len(set(words)) >= int(claim["value"])


# No four coplanar: every three points span a plane, and no plane comes up twice.
@check("cube_no_four_coplanar", "b28_lower", "b26_lower")
def coplanar(claim, record):
    n = claim["parameters"]["n"]
    points = sorted({tuple(p) for p in pick(record["witnesses"], n=n)["points"]})
    if len(points) < int(claim["value"]) or any(not 0 <= x < n for p in points for x in p):
        return False
    planes = set()
    for a, b, c in combinations(points, 3):
        u, v = [y - x for x, y in zip(a, b)], [y - x for x, y in zip(a, c)]
        normal = u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]
        size = gcd(*normal)
        if not size:
            return False
        normal = [x // size for x in normal]
        if next(x for x in normal if x) < 0:
            normal = [-x for x in normal]
        plane = (*normal, sum(x * y for x, y in zip(normal, a)))
        if plane in planes:
            return False
        planes.add(plane)
    return True


@check("grid_l_three_colour", "r3l_lower")
def grid_l(claim, record):
    rows, n = record["colouring"], int(claim["value"]) - 1
    if len(rows) != n or any(len(r) != n or set(r) - set("012") for r in rows):
        return False
    where = defaultdict(set)
    for i, row in enumerate(rows):
        for j, colour in enumerate(row):
            where[colour].add((i, j))
    return not any(
        i == i2 and j2 > j and (i + j2 - j, j2) in cells
        for cells in where.values() for i, j in cells for i2, j2 in cells
    )


@check("grid_no_square_any_orientation", *(f"a{n}_lower" for n in range(13, 25)))
def grid_square(claim, record):
    n = claim["parameters"]["n"]
    rows = pick(record["witnesses"], n=n)["rows"]
    if len(rows) != n or any(len(r) != n for r in rows):
        return False
    cells = {(x, y) for x, row in enumerate(rows) for y, c in enumerate(row) if c == "X"}
    return len(cells) >= int(claim["value"]) and not any(
        (x - b, y + a) in cells and (x + a - b, y + b + a) in cells
        for x, y in cells for u, v in cells if (u, v) != (x, y) for a, b in [(u - x, v - y)]
    )


# A graph is a forest exactly when removing vertices with at most one neighbour empties it.
@check("hypercube_decycling", *(f"q{n}_upper" for n in range(5, 14)))
def decycling(claim, record):
    n = int(claim["id"][1:].split("_")[0])
    left = set(pick(record["upper_bounds"], n=n)["forest"])
    if any(not 0 <= v < 1 << n for v in left) or (1 << n) - len(left) > int(claim["value"]):
        return False
    degree = {v: sum(v ^ 1 << i in left for i in range(n)) for v in left}
    loose = [v for v in left if degree[v] <= 1]
    while loose:
        v = loose.pop()
        if v not in left:
            continue
        left.discard(v)
        for i in range(n):
            if (u := v ^ 1 << i) in left:
                degree[u] -= 1
                if degree[u] == 1:
                    loose.append(u)
    return not left


def hamiltonian_cycles(vertices, edges):
    """The number of Hamiltonian cycles, adding edges one by one: a state gives each vertex still
    in play its other path end, itself while it has no edge, or None once it has two."""
    order = sorted(vertices, key=lambda v: (min(vertices.index(u) for e in edges for u in e if v in e), vertices.index(v)))
    place = {v: i for i, v in enumerate(order)}
    edges = sorted((tuple(sorted(e, key=place.get)) for e in edges), key=lambda e: (place[e[0]], place[e[1]]))
    last = {v: max(i for i, e in enumerate(edges) if v in e) for v in vertices}
    states, total = {(): 1}, 0
    born = set()
    live = []
    for index, (a, b) in enumerate(edges):
        for v in (a, b):
            if v not in born:
                born.add(v)
                live.append(v)
                states = {(*s, v): c for s, c in states.items()}
        where = {v: i for i, v in enumerate(live)}
        out = defaultdict(int)
        retire = [v for v in (a, b) if last[v] == index]
        keep = [i for i, v in enumerate(live) if v not in retire]
        for state, count in states.items():
            options = [state]
            x, y = state[where[a]], state[where[b]]
            if x is not None and y is not None:
                if x == b:  # closes a cycle: it must hold every vertex
                    rest = [e for i, e in enumerate(state) if i not in (where[a], where[b])]
                    if len(born) == len(vertices) and all(e is None for e in rest):
                        total += count
                else:
                    joined = list(state)
                    joined[where[a]] = None if x != a else y
                    joined[where[b]] = None if y != b else x
                    joined[where[x]], joined[where[y]] = y, x
                    if x != a:
                        joined[where[a]] = None
                    if y != b:
                        joined[where[b]] = None
                    options.append(tuple(joined))
            for option in options:
                if all(option[where[v]] is None for v in retire):
                    out[tuple(option[i] for i in keep)] += count
        live = [live[i] for i in keep]
        states = out
    return total


def sphere_graph(n, faces):
    """The edges, if the faces close up to a sphere: each edge in two faces, one ring of faces round
    each vertex, connected, and V - E + F = 2."""
    sides, corners = defaultdict(int), defaultdict(list)
    for face in faces:
        if len(set(face)) != len(face) or len(face) < 3:
            return None
        for i, v in enumerate(face):
            sides[frozenset((v, face[i - 1]))] += 1
            corners[v].append((face[i - 1], face[(i + 1) % len(face)]))
    if set(corners) != set(range(n)) or set(sides.values()) != {2} or n - len(sides) + len(faces) != 2:
        return None
    for pairs in corners.values():
        pairs, ring = pairs[1:], [pairs[0][0], pairs[0][1]]
        while pairs:
            step = next((p for p in pairs if ring[-1] in p), None)
            if step is None:
                return None
            pairs.remove(step)
            ring.append(step[0] if step[1] == ring[-1] else step[1])
        if ring[0] != ring[-1] or len(set(ring)) != len(ring) - 1:
            return None
    edges, reached, queue = [tuple(e) for e in sides], {0}, [0]
    for v in queue:
        for e in edges:
            if v in e:
                u = e[0] + e[1] - v
                if u not in reached:
                    reached.add(u)
                    queue.append(u)
    return edges if len(reached) == n else None


@check("planar_hypohamiltonian_35", "hypo34", "almost31", "almost35")
def hypohamiltonian(claim, record):
    n, almost = int(claim["id"][-2:]), claim["id"].startswith("almost")
    kind = "almost" if almost else "hypohamiltonian"
    found = [g for g in record["graphs"] if g["n"] == n and g["kind"] == kind]
    if not found:
        raise ValueError(f"no {kind} graph on {n} vertices in the record")
    for graph in found:
        edges = sphere_graph(n, graph["faces"])
        if edges is None or hamiltonian_cycles(list(range(n)), edges):
            return False
        bad = [v for v in range(n) if not hamiltonian_cycles(
            [u for u in range(n) if u != v], [e for e in edges if v not in e])]
        if bad != ([graph["exceptional"]] if almost else []):
            return False
    return True


def graph6(text):
    bits = "".join(f"{ord(c) - 63:06b}" for c in text[1:])
    n, rows, at = ord(text[0]) - 63, [0] * (ord(text[0]) - 63), 0
    for j in range(n):
        for i in range(j):
            if bits[at] == "1":
                rows[i] |= 1 << j
                rows[j] |= 1 << i
            at += 1
    return n, rows


@check("regular_induced_six_lower", "n6_lower")
def regular_six(claim, record):
    graphs = [g for g in record["graphs"] if g["class"] == "R6"]
    for entry in graphs:
        n, rows = graph6(entry["graph6"])
        if n != int(claim["value"]) - 1:
            return False
        for six in combinations(range(n), 6):
            inside = sum(1 << v for v in six)
            first = (rows[six[0]] & inside).bit_count()
            if all((rows[v] & inside).bit_count() == first for v in six[1:]):
                return False
    return bool(graphs)


# Ring loading: for each possible total S, walk the prefix sums and keep only those with
# |2 P_k - S| below the claimed value. None may arrive at S.
@check("ring_loading_beta", "beta_lower")
def ring_loading(claim, record):
    top, _, bottom = claim["value"].partition("/")
    scale = record["denominator"]
    u, v = record["u"], record["v"]
    if len(u) != len(v) or any(a < 0 or b < 0 or a + b > scale for a, b in zip(u, v)):
        return False
    limit = int(top) * scale  # |2 P_k - S| * bottom < limit is what must be impossible
    for total in range(-sum(u), sum(v) + 1):
        reached = {0}
        for a, b in zip(u, v):
            reached = {q for p in reached for q in (p + b, p - a) if abs(2 * q - total) * int(bottom or 1) < limit}
        if total in reached:
            return False
    return True


@check("weak_schur_lower", "ws7_lower", "ws8_lower", "ws9_lower")
def weak_schur(claim, record):
    k, n = int(claim["id"][2]), int(claim["value"])
    word = pick(record["colourings"], k=k)["word"]
    if len(word) < n or len(set(word)) > k:
        return False
    members = defaultdict(int)
    for x, colour in enumerate(word, 1):
        members[colour] |= 1 << x
    # x + y = z with x < y: y and x + y both in the set, y above x
    return not any((members[c] & members[c] >> x) >> x + 1 for x, c in enumerate(word, 1))


@check("generalized_schur_four_colour", *(f"s4_{t}_lower" for t in ("3334", "3335", "3336", "3337", "3344", "3345", "3444")))
def generalized_schur(claim, record):
    sizes = [int(c) for c in claim["id"].split("_")[1]]
    colouring = pick(record["records"], t=sizes)["colouring"]
    n = int(claim["value"]) - 1
    if len(colouring) != n or set(colouring) - {0, 1, 2, 3}:
        return False
    for colour, t in enumerate(sizes):
        members = [x for x, c in enumerate(colouring, 1) if c == colour]
        sums, mask = 1, (2 << n) - 1
        for _ in range(t - 1):
            step = 0
            for x in members:
                step |= sums << x
            sums = step & mask
        if any(sums >> x & 1 for x in members):
            return False
    return True


def damaged(slug, claim, record):
    """The claim and record with one change that breaks the property itself, not just the format."""
    c, r = copy.deepcopy(claim), copy.deepcopy(record)
    if slug == "cage_degree6_girth9_10":  # ask for a longer girth than the graph has
        r["graphs"] = [pick(r["graphs"], g=c["parameters"]["g"])]
        r["graphs"][0]["g"] += 1
        c["parameters"]["g"] += 1
    elif slug == "constant_weight_codes":  # a word at distance 2 from another
        for code in r["codes"]:
            word = code["words"][1]
            free = next(i for i in range(code["n"]) if not word >> i & 1)
            code["words"][0] = word & word - 1 | 1 << free
    elif slug == "cube_no_four_coplanar":  # the fourth corner of a parallelogram
        for w in r["witnesses"]:
            have = {tuple(p) for p in w["points"]}
            w["points"][0] = next(
                list(q) for a, b, d in combinations(w["points"][1:], 3)
                for q in [tuple(x + y - z for x, y, z in zip(a, b, d))]
                if q not in have and all(0 <= x < w["n"] for x in q)
            )
    elif slug == "grid_l_three_colour":
        r["colouring"][:2] = ["0" * len(row) for row in r["colouring"][:2]]
    elif slug == "grid_no_square_any_orientation":
        for w in r["witnesses"]:
            w["rows"][:2] = ["X" * w["n"]] * 2
    elif slug == "hypercube_decycling":  # all but two vertices
        for b in r["upper_bounds"]:
            b["forest"] = list(range(2, 1 << b["n"]))
    elif slug == "planar_hypohamiltonian_35":  # another exceptional vertex; a prism, which has a cycle
        for g in r["graphs"]:
            if g["kind"] == "almost":
                g["exceptional"] -= 1
            else:
                h = g["n"] // 2
                g["faces"] = [list(range(h)), list(range(h, 2 * h))]
                g["faces"] += [[i, (i + 1) % h, h + (i + 1) % h, h + i] for i in range(h)]
    elif slug == "regular_induced_six_lower":
        r["graphs"][0]["graph6"] = r["graphs"][0]["graph6"][0] + "?" * (len(r["graphs"][0]["graph6"]) - 1)
    elif slug == "ring_loading_beta":  # half a unit more than the instance gives
        c["value"] = f"{2 * 9 + 1}/{2 * 8}"
    elif slug == "weak_schur_lower":  # 1 + 2 = 3
        for row in r["colourings"]:
            row["word"] = row["word"][0] * 3 + row["word"][3:]
    elif slug == "generalized_schur_four_colour":  # 1 + 1 = 2
        for row in r["records"]:
            row["colouring"][:2] = [0, 0]
    return c, r


def main(names):
    unknown, failures = set(names) - set(CHECKS), 0
    if unknown:
        raise SystemExit(f"no second check for {', '.join(sorted(unknown))}")
    for slug in names or CHECKS:
        entries = {c["id"]: c for c in tomllib.loads((PROBLEMS / slug / "claims.toml").read_text())["claim"]}
        for ids, function in CHECKS[slug]:
            for i in ids:
                claim = entries[i]
                record = json.loads((PROBLEMS / slug / claim["record"]).read_text())
                holds = function(claim, record)
                refused = not function(*damaged(slug, claim, record))
                failures += not (holds and refused)
                print(f"{'ok  ' if holds and refused else 'FAIL'} {slug} {i} = {claim['value'] or claim.get('statement')}"
                      + ("" if holds else ": the claim does not hold") + ("" if refused else ": damaged copy accepted"), flush=True)
    return bool(failures)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
