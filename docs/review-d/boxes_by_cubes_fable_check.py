"""Reviewer's checks for problems/boxes_by_cubes (account D, model claude-fable-5-2, 2026-12-26).

    uv run python docs/review-d/boxes_by_cubes_fable_check.py              # the default run
    uv run python docs/review-d/boxes_by_cubes_fable_check.py --more       # larger cross-sections
    uv run python docs/review-d/boxes_by_cubes_fable_check.py --self-test  # wrong statements are noticed

Nothing is imported from problems/. The only file of the problem that is read is data: result.json.
A tiling of the box x by y by z is a partition of its unit cells into cubes of whole cells with side at least 2.

  A  From the definition alone: a search that fills the first empty cell with a cube of any side >= 2 and remembers the
     sets of filled cells it has seen. It decides every box up to a volume bound. The same with prime sides only
     (Lemma 1), and compared with the slice walks of part B (Lemma 3).
  B  Lemma 3 with the reviewer's own code, and another way to cover all lengths z than the one in verify.py: all closed
     walks at node 0 have a length divisible by g (labels on the nodes), so with generators whose gcd divides g only
     the lengths below the conductor are left, and these are listed. This gives L(h, y) for every z.
  C  Theorem 1: for h = 2, 3, 4, 5, 6, 8 and each y in a range, L(h, y) from part B equals the set that the table gives.
     On tilings drawn from the walks (each one painted cell by cell, so it is a tiling by the definition): the kinds of
     lines, the table (*) for h = 8 and its analogues for h = 5 and 6 (each entry is a union of k by k squares), and
     the row counts with their congruences.
  D  Theorem 2 on small boxes: with p not dividing x, q not y, r not z, no tiling by cubes whose sides are all divisible
     by one of p, q, r.
  E  Theorems 3 and 4: the C program next to this file rebuilds the boxes from prime cubes, cuts and the recorded
     pinwheels, each pinwheel painted cell by cell, and answers for the ranges of the two theorems. The small boxes it
     builds are tileable by part A.
  F  The cross-sections recorded in result.json ("strips") that are small enough: the generators, by part B.
"""
from __future__ import annotations

import json
import random
import subprocess
import sys
import tempfile
import time
from functools import reduce
from math import gcd
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "boxes_by_cubes_fable_build.c"
RECORD = HERE.parent.parent / "problems" / "boxes_by_cubes" / "result.json"
sys.setrecursionlimit(100000)


class Failed(Exception):
    pass


def need(ok: bool, message: str) -> None:
    if not ok:
        raise Failed(message)


def is_prime(n: int) -> bool:
    return n >= 2 and all(n % k for k in range(2, n) if k * k <= n)


# ---------------------------------------------------------------- A: from the definition

def tileable(x: int, y: int, z: int, sides=None) -> bool:
    """Is the box a disjoint union of cubes with a side from `sides` (default: every side >= 2)?"""
    x, y, z = sorted((x, y, z))
    if sides is None:
        sides = range(2, x + 1)
    sides = [s for s in sides if s <= x]
    cells = x * y * z
    full = (1 << cells) - 1
    cube = {}
    for s in sides:
        base = 0
        for c in range(s):
            for b in range(s):
                for a in range(s):
                    base |= 1 << (a + x * (b + y * c))
        cube[s] = base
    seen = set()

    def fill(filled: int) -> bool:
        if filled == full:
            return True
        if filled in seen:
            return False
        seen.add(filled)
        first = (~filled & (filled + 1)).bit_length() - 1
        a, b, c = first % x, first // x % y, first // (x * y)
        for s in sides:
            if a + s <= x and b + s <= y and c + s <= z:
                mask = cube[s] << first
                if not mask & filled and fill(filled | mask):
                    return True
        return False

    return fill(0)


# ---------------------------------------------------------------- B: slices and walks (Lemma 3)

class Slices:
    """The graph of Lemma 3 for the slice h by y; cubes may have the sides in `sides` (default: the primes)."""

    def __init__(self, h: int, y: int, sides=None, limit: int = 0):
        self.h, self.y = h, y
        self.sides = [s for s in (sides or [s for s in range(2, min(h, y) + 1) if is_prime(s)]) if s <= min(h, y)]
        self.square = {}
        for s in self.sides:
            for i in range(h - s + 1):
                for j in range(y - s + 1):
                    self.square[i * y + j, s] = [(i + a) * y + j + b for a in range(s) for b in range(s)]
        self.nodes = [bytes(h * y)]
        self.index = {self.nodes[0]: 0}
        self.edges = []          # edges[k]: set of (weight, node)
        self.moves = []          # moves[k]: for the tilings, one cover for each edge
        covers = {}
        k = 0
        while k < len(self.nodes):
            node = self.nodes[k]
            free = frozenset(c for c in range(h * y) if node[c] == 0)
            if free not in covers:
                covers[free] = self.covers(free)
            out, how = set(), {}
            for cover in covers[free]:
                values = bytearray(node)
                for cell, s in cover:
                    for c in self.square[cell, s]:
                        values[c] = s
                step = min(values)
                nxt = bytes(v - step for v in values)
                if nxt not in self.index:
                    self.index[nxt] = len(self.nodes)
                    self.nodes.append(nxt)
                    need(not limit or len(self.nodes) <= limit, f"more than {limit} nodes for the slice {h} by {y}")
                edge = (step, self.index[nxt])
                out.add(edge)
                how.setdefault(edge, cover)
            self.edges.append(out)
            self.moves.append(how)
            k += 1
        # the nodes from which node 0 can be reached again
        back = [[] for _ in self.nodes]
        for u, out in enumerate(self.edges):
            for _, v in out:
                back[v].append(u)
        self.home = {0}
        todo = [0]
        while todo:
            v = todo.pop()
            for u in back[v]:
                if u not in self.home:
                    self.home.add(u)
                    todo.append(u)

    def covers(self, free: frozenset) -> list:
        """Every way to cover exactly the free cells by squares: the least free cell is the corner of its square."""
        if not free:
            return [[]]
        cell = min(free)
        found = []
        for s in self.sides:
            square = self.square.get((cell, s))
            if square and all(c in free for c in square):
                for rest in self.covers(free - frozenset(square)):
                    found.append([(cell, s)] + rest)
        return found

    def period(self) -> int:
        """g with: every closed walk at node 0 has a length divisible by g (0 if there is no closed walk but the empty one)."""
        label = {0: 0}
        todo = [0]
        g = 0
        while todo:
            u = todo.pop()
            for w, v in self.edges[u]:
                if v not in self.home:
                    continue
                if v not in label:
                    label[v] = label[u] + w
                    todo.append(v)
                g = gcd(g, label[u] + w - label[v])
        return g

    def lengths(self, top: int) -> list[bool]:
        """lengths[t]: is there a closed walk of length t at node 0, for t <= top."""
        at = [set() for _ in range(top + 1)]
        at[0].add(0)
        for t in range(top + 1):
            for u in at[t]:
                for w, v in self.edges[u]:
                    if t + w <= top and v in self.home:
                        at[t + w].add(v)
        return [0 in nodes for nodes in at]

    def tiling(self, rng: random.Random, length: int):
        """Cubes (corner in the slice, height, side) of a tiling of h by y by `length`, drawn at random, or None."""
        can = [{0}]                     # can[t]: nodes from which node 0 is reached in exactly t more
        for t in range(1, length + 1):
            can.append({u for u in self.home if any(w <= t and v in can[t - w] for w, v in self.edges[u])})
        if 0 not in can[length]:
            return None
        cubes, u, t = [], 0, 0
        while t < length:
            options = sorted((w, v) for w, v in self.edges[u] if w <= length - t and v in can[length - t - w])
            w, v = rng.choice(options)
            for cell, s in self.moves[u][w, v]:
                cubes.append((cell // self.y, cell % self.y, t, s))
            u, t = v, t + w
        return cubes


def semigroup(gens: list[int], top: int) -> list[bool]:
    member = [t == 0 for t in range(top + 1)]
    for t in range(1, top + 1):
        member[t] = any(t >= g and member[t - g] for g in gens)
    return member


def conductor(gens: list[int]) -> int:
    """c with: every multiple of gcd(gens) from c on is in the semigroup."""
    d, low = reduce(gcd, gens), min(gens)
    top = 4 * max(gens) ** 2 + 4 * max(gens)
    member = semigroup(gens, top)
    run = 0
    for t in range(0, top + 1, d):
        run = run + 1 if member[t] else 0
        if run * d >= low:
            return t - (run - 1) * d
    raise Failed(f"no conductor found for {gens}")


def least_generators(lengths: list[bool]) -> list[int]:
    gens = []
    for t in range(1, len(lengths)):
        if lengths[t] and not semigroup(gens, t)[t]:
            gens.append(t)
    return gens


def all_lengths(graph: Slices, gens: list[int]) -> None:
    """Proves: the lengths of the closed walks at node 0 are exactly the semigroup of gens, for every length."""
    g = graph.period()
    if not gens:
        need(g == 0 and not any(graph.lengths(4)[1:]), f"{graph.h} by {graph.y}: there is a closed walk")
        return
    d = reduce(gcd, gens)
    need(g != 0 and g % d == 0, f"{graph.h} by {graph.y}: walks of a length not divisible by {d} (g = {g})")
    c = conductor(gens)
    top = max(c, max(gens))
    occurs, member = graph.lengths(top), semigroup(gens, top)
    need(all(occurs[t] for t in gens), f"{graph.h} by {graph.y}: a generator of {gens} is not a length")
    need(all(member[t] for t in range(top + 1) if occurs[t]), f"{graph.h} by {graph.y}: a length outside the semigroup of {gens}")


# ---------------------------------------------------------------- C: Theorem 1

def s_condition(p: int, q: int, y: int, z: int) -> bool:
    def sums(n: int) -> bool:
        return any((n - p * a) % q == 0 for a in range(n // p + 1))
    return (y % p == 0 and z % p == 0) or (y % q == 0 and z % q == 0) or (y % (p * q) == 0 and sums(z)) or (z % (p * q) == 0 and sums(y))


def theorem_1(h: int, y: int, z: int, wrong: str = "") -> bool:
    if y < 2 or z < 2:
        return False
    if h in (2, 4):
        return y % 2 == 0 and z % 2 == 0
    if h == 3:
        return y % 3 == 0 and z % 3 == 0
    if h == 5:
        return s_condition(5, 6, y, z)
    if h == 6:
        return s_condition(2, 3, y, z)
    if h == 8:
        return s_condition(2, 5, y, z) if wrong == "S(2,5)" else s_condition(2, 15, y, z)
    raise Failed("Theorem 1 is for h = 2, 3, 4, 5, 6, 8")


def paint(h: int, y: int, z: int, cubes) -> None:
    """The cubes fill the box, every cell once: straight from the definition."""
    seen = bytearray(h * y * z)
    for i, j, t, s in cubes:
        need(s >= 2 and 0 <= i and i + s <= h and 0 <= j and j + s <= y and 0 <= t and t + s <= z, "a cube leaves the box")
        for a in range(i, i + s):
            for b in range(j, j + s):
                for c in range(t, t + s):
                    seen[(a * y + b) * z + c] += 1
    need(all(v == 1 for v in seen), "the cubes do not fill the box once")


def unions_of_squares(cells: set, k: int) -> bool:
    cells = set(cells)
    while cells:
        i, j = min(cells)
        square = {(i + a, j + b) for a in range(k) for b in range(k)}
        if not square <= cells:
            return False
        cells -= square
    return True


KINDS = {
    5: {(5,): "A", (2, 3): "B", (3, 2): "C"},
    6: {(2, 2, 2): "N", (3, 3): "M"},
    8: {(2, 2, 2, 2): "N", (2, 3, 3): "A", (3, 2, 3): "B", (3, 3, 2): "C", (3, 5): "D", (5, 3): "E"},
}
# side, starting height, the kinds whose cells the cubes of that side and height cover: PROOF.md, section 2
ENTRIES = {
    5: [(5, 0, "A"), (2, 0, "B"), (3, 2, "B"), (3, 0, "C"), (2, 3, "C")],
    6: [(2, 0, "N"), (3, 0, "M")],
    8: [(2, 0, "AN"), (2, 2, "N"), (2, 3, "B"), (2, 4, "N"), (2, 6, "CN"), (3, 0, "BCD"), (3, 2, "A"), (3, 3, "C"), (3, 5, "ABE"), (5, 0, "E"), (5, 3, "D")],
}


def lines_of(h: int, y: int, z: int, cubes) -> dict:
    """For each face cell (t, j), the sides of the cubes that its line meets, from height 0 upwards.

    The thickness is the first coordinate of the slice, the face is spanned by the walk direction t and by j."""
    meets = {}
    for i, j, t, s in cubes:
        for b in range(j, j + s):
            for c in range(t, t + s):
                meets.setdefault((c, b), []).append((i, s))
    lines = {}
    for cell, parts in meets.items():
        parts.sort()
        need(sum(s for _, s in parts) == h and all(parts[n][0] + parts[n][1] == parts[n + 1][0] for n in range(len(parts) - 1)), "a line is not filled")
        lines[cell] = tuple(s for _, s in parts)
    return lines


def check_tiling(h: int, y: int, z: int, cubes, wrong: str = "", seen=None) -> None:
    paint(h, y, z, cubes)
    lines = lines_of(h, y, z, cubes)
    if seen is not None:
        seen.update((h, line) for line in lines.values())
    need(len(lines) == y * z and set(lines.values()) <= set(KINDS[h]), f"h = {h}: a line of another kind: {set(lines.values()) - set(KINDS[h])}")
    kind = {cell: KINDS[h][line] for cell, line in lines.items()}
    entries = ENTRIES[h] + ([(3, 0, "A")] if wrong == "entry" else [])
    for side, height, kinds in entries:
        covered = {(c, b) for i, j, t, s in cubes if s == side and i == height for b in range(j, j + s) for c in range(t, t + s)}
        cells = {cell for cell, name in kind.items() if name in kinds}
        need(covered == cells, f"h = {h}: the cubes of side {side} at height {height} do not lie over {kinds}")
        need(unions_of_squares(cells, side), f"h = {h}: {kinds} is not a union of squares of side {side}")
    for row in ([(0, b) for b in range(y)], [(c, 0) for c in range(z)]):        # the two border rows through the corner
        n = {name: sum(kind[cell] == name for cell in row) for name in "ABCDEMN"}
        if h == 5:
            need(n["A"] % 5 == 0 and n["B"] % 6 == 0 and n["C"] % 6 == 0, "h = 5: the row counts")
        if h == 6:
            need(n["N"] % 2 == 0 and n["M"] % 3 == 0, "h = 6: the row counts")
        if h == 8:
            need(n["N"] % 2 == 0 and n["B"] % 2 == 0 and n["A"] % 2 == 0 and n["C"] % 2 == 0, "h = 8: the even counts")
            need(n["A"] % 3 == 0 and n["C"] % 3 == 0 and (n["B"] + n["C"] + n["D"]) % 3 == 0 and (n["A"] + n["B"] + n["E"]) % 3 == 0, "h = 8: the counts mod 3")
            need(n["D"] % 5 == 0 and n["E"] % 5 == 0 and (n["D"] - n["E"]) % 3 == 0, "h = 8: the counts of D and E")
            if len(row) % 2:
                need((n["D"] + n["E"]) % 2 == 1 and n["D"] != n["E"] and len(row) >= 15, "h = 8: an odd row")


def part_c(more: bool, wrong: str = "") -> str:
    rng = random.Random(20261226)
    top = {2: 20, 3: 20, 4: 18, 5: 18, 6: 16, 8: 17}
    if more:
        top = {2: 30, 3: 30, 4: 24, 5: 24, 6: 20, 8: 20}
    pairs = tilings = nodes = odd = 0
    seen = set()
    for h, last in top.items():
        for y in range(2, last + 1):
            graph = Slices(h, y)
            nodes += len(graph.nodes)
            occurs = graph.lengths(400)
            gens = least_generators(occurs)
            all_lengths(graph, gens)
            # the table, for every z: both sets are the same up to 400, far beyond the conductor and several periods of 30
            # for z >= 30 the table depends only on z mod 30, beyond its conductor the semigroup only on z mod d, and the two
            # agree on a stretch of 120 >= 30 + d: so they agree for every z
            need(not gens or (conductor(gens) + 4 * 30 <= 400 and reduce(gcd, gens) <= 60), f"h = {h}, y = {y}: the bound 400 is too small")
            for z in range(1, 401):
                need(occurs[z] == theorem_1(h, y, z, wrong), f"Theorem 1 at {h} x {y} x {z}: walks say {occurs[z]}")
            pairs += 1
            for z in [t for t in range(1, 61) if occurs[t]][:6] + ([30] if occurs[30] else []):
                if h * y * z <= 6000:
                    cubes = graph.tiling(rng, z)
                    paint(h, y, z, cubes)
                    if h in KINDS:
                        check_tiling(h, y, z, cubes, seen=seen)
                        odd += h == 8 and (y % 2 == 1 or z % 2 == 1)
                    tilings += 1
    need(seen == {(h, line) for h in KINDS for line in KINDS[h]}, f"kinds of lines never seen: {sorted({(h, line) for h in KINDS for line in KINDS[h]} - seen)}")
    return (
        f"C  Theorem 1: h = 2, 3, 4, 5, 6, 8 with y up to {top}: {pairs} slices ({nodes} nodes), L(h, y) for every z as in the table; "
        f"{tilings} tilings painted, with their kinds of lines (each of the {len(seen)} kinds occurs), the entries of (*) and the row counts; "
        f"{odd} of them of thickness 8 with an odd side"
    )


# ---------------------------------------------------------------- A and D

def part_a(volume: int) -> str:
    boxes = agree = 0
    graphs = {}
    for x in range(2, 9):
        for y in range(x, 40):
            for z in range(y, 200):
                if x * y * z > volume:
                    break
                answer = tileable(x, y, z)
                need(answer == tileable(x, y, z, [s for s in range(2, x + 1) if is_prime(s)]), f"Lemma 1 at {x} x {y} x {z}")
                if (x, y) not in graphs:
                    graphs[x, y] = Slices(x, y).lengths(volume // (x * y) + 1)
                need(answer == graphs[x, y][z], f"Lemma 3 at {x} x {y} x {z}: the definition says {answer}")
                for h, a, b in ((x, y, z), (y, x, z), (z, x, y)):
                    if h in (2, 3, 4, 5, 6, 8):
                        need(answer == theorem_1(h, a, b), f"Theorem 1 at {h} x {a} x {b}: the definition says {answer}")
                        agree += 1
                boxes += 1
    return f"A  from the definition: {boxes} boxes of volume up to {volume}; prime sides are enough (Lemma 1); the walks agree (Lemma 3); Theorem 1 in {agree} cases (box and thickness)"


def part_d(volume: int) -> str:
    boxes = 0
    for p, q, r in [(2, 3, 5), (2, 5, 3), (3, 2, 5), (3, 5, 2), (5, 2, 3), (5, 3, 2), (2, 3, 7), (3, 7, 2), (2, 5, 7)]:
        for x in range(2, 30):
            for y in range(2, 30):
                for z in range(2, 60):
                    if x * y * z > volume or x % p == 0 or y % q == 0 or z % r == 0:
                        continue
                    sides = [s for s in range(2, min(x, y, z) + 1) if s % p == 0 or s % q == 0 or s % r == 0]
                    need(not tileable(x, y, z, sides), f"Theorem 2 at {x} x {y} x {z} with {p}, {q}, {r}")
                    boxes += 1
    need(tileable(7, 7, 7) and not tileable(7, 7, 7, [2, 3, 4, 5, 6]), "the cube of side 7")
    return f"D  Theorem 2: {boxes} cases (box and primes) of volume up to {volume}, none tiled by cubes with a side divisible by p, q or r"


# ---------------------------------------------------------------- E

def ask(folder: Path, size: int, largest: int, pinwheels: list, questions: list[str]) -> tuple[int, list[str]]:
    binary = folder / "build"
    if not binary.exists():
        subprocess.run(["cc", "-O2", "-o", str(binary), str(SOURCE)], check=True)
    text = f"{size} {largest} {len(pinwheels)}\n" + "\n".join(" ".join(map(str, p)) for p in pinwheels) + "\n" + "\n".join(questions) + "\n"
    done = subprocess.run([str(binary)], input=text, capture_output=True, text=True)
    return done.returncode, done.stdout.splitlines()


def part_e(volume: int) -> str:
    record = json.loads(RECORD.read_text())
    n, small = record["all_sides"], record["small_cubes"]
    need(n == 38 and small["all_sides"] == 40 and small["largest_cube"] == 7, "the bounds of Theorem 3")
    faces = {f["h"]: f["from"] for f in record["faces"]}
    need(sorted(faces) == [7, *range(9, 38)] and (faces[7], faces[10], faces[30]) == (100, 56, 10), "the thicknesses of Theorem 4")
    for p in record["pinwheels"] + small["pinwheels"]:
        need(len(p) == 7 and all(type(v) is int and v >= 1 for v in p), f"a pinwheel is not seven positive integers: {p}")
    with tempfile.TemporaryDirectory() as name:
        folder = Path(name)
        questions = [f"R {n} {2 * n - 1}"] + [f"F {h} {m} {2 * m - 1}" for h, m in sorted(faces.items())] + [f"D {volume}"]
        code, lines = ask(folder, record["size"], record["largest_cube"], record["pinwheels"], questions)
        need(code == 0 and not any(line.startswith("missing") for line in lines), f"Theorems 3 (a) and 4: {[x for x in lines if x.startswith('missing')][:3]}")
        first = lines[0]
        checked = 0
        for line in lines:
            if line.startswith("B "):
                x, y, z, flag = map(int, line.split()[1:])
                if flag:
                    need(tileable(x, y, z), f"the box {x} x {y} x {z} was built and has no tiling")
                    checked += 1
        m = small["all_sides"]
        code, lines2 = ask(folder, small["size"], 7, small["pinwheels"], [f"R {m} {2 * m - 1}", f"D {volume}"])
        need(code == 0 and not any(line.startswith("missing") for line in lines2), "Theorem 3 (b)")
        for line in lines2:
            if line.startswith("B ") and line.endswith(" 1"):
                x, y, z, _ = map(int, line.split()[1:])
                need(tileable(x, y, z, [2, 3, 5, 7]), f"the box {x} x {y} x {z} was built from sides 2, 3, 5, 7 and has no such tiling")
        # the program can say no: one side less, and without the pinwheels
        code, _ = ask(folder, record["size"], record["largest_cube"], record["pinwheels"], [f"R {n - 1} {2 * n - 3}"])
        need(code == 1, "all boxes with sides from 37 to 73 were built")
        code, _ = ask(folder, record["size"], record["largest_cube"], [], [f"R {n} {2 * n - 1}"])
        need(code == 1, "the pinwheels are not needed")
        code, _ = ask(folder, small["size"], 7, small["pinwheels"], [f"R {m - 1} {2 * m - 3}"])
        need(code == 1, "sides 2, 3, 5, 7: all boxes with sides from 39 to 77 were built")
    return (
        f"E  Theorems 3 and 4: {first}; all boxes with sides {n}..{2 * n - 1} built; with cubes of sides 2, 3, 5, 7 all with sides "
        f"{m}..{2 * m - 1} ({lines2[0]}); for h = 7 and 9..37 all faces with sides N_h..2 N_h - 1; "
        f"the {checked} built boxes of volume up to {volume} have a tiling by part A; not built: sides 37..73, and 39..77 with the four small cubes"
    )


# ---------------------------------------------------------------- F

def part_f(limit: int) -> str:
    record = json.loads(RECORD.read_text())
    done, skipped, nodes = [], 0, 0
    for entry in record["strips"]:
        h, y, gens = entry["h"], entry["y"], entry["generators"]
        if entry["states"] > limit:
            skipped += 1
            continue
        graph = Slices(h, y)
        all_lengths(graph, gens)
        need(least_generators(graph.lengths(max(gens, default=1) + 1)) == [g for g in gens], f"{h} by {y}: the generators are not the least ones")
        nodes += len(graph.nodes)
        done.append(f"{h}x{y}")
    return f"F  result.json, strips: the recorded generators give L(h, y) for every z in {len(done)} cross-sections ({nodes} nodes): {' '.join(done)}; {skipped} larger ones not done"


def run(more: bool) -> None:
    start = time.time()
    print(part_a(1000 if more else 600), flush=True)
    print(part_c(more), flush=True)
    print(part_d(600 if more else 350), flush=True)
    print(part_e(700 if more else 400), flush=True)
    print(part_f(40000 if more else 3000), flush=True)
    print(f"ALL CHECKS PASSED in {time.time() - start:.0f} s")


def self_test() -> None:
    count = 0

    def expect_failure(name, action):
        nonlocal count
        try:
            action()
        except Failed as error:
            print(f"rejected as it should be: {name} ({str(error)[:80]})")
            count += 1
        else:
            raise Failed(f"self-test: {name} was accepted")

    need(tileable(2, 2, 2) and not tileable(2, 2, 3) and tileable(5, 6, 6) and not tileable(5, 5, 6) and tileable(6, 6, 5, [2, 3]), "small boxes")
    need(not tileable(1, 4, 4) and tileable(4, 4, 4, [4]) and not tileable(4, 4, 6, [4]), "small boxes, given sides")
    count += 2
    expect_failure("S(2, 5) in place of S(2, 15) for h = 8", lambda: part_c(False, "S(2,5)"))
    stack = [(0, j, t, 2) for j in (0, 2, 4) for t in (0, 2, 4)] + [(i, j, t, 3) for i in (2, 5) for j in (0, 3) for t in (0, 3)]
    check_tiling(8, 6, 6, stack)          # every line is 2, 3, 3
    tower = [(0, j, t, 3) for j in range(0, 15, 3) for t in range(0, 15, 3)] + [(3, j, t, 5) for j in range(0, 15, 5) for t in range(0, 15, 5)]
    check_tiling(8, 15, 15, tower)        # every line is 3, 5
    count += 2
    expect_failure("an entry A at side 3, height 0 in the table (*)", lambda: check_tiling(8, 6, 6, stack, "entry"))
    need(unions_of_squares({(0, 0), (0, 1), (1, 0), (1, 1), (0, 2), (0, 3), (1, 2), (1, 3)}, 2) and not unions_of_squares({(0, 0), (0, 1), (1, 0), (1, 2)}, 2), "unions of squares")
    count += 1
    expect_failure("7 by 13 with the generators 30 alone", lambda: all_lengths(Slices(7, 13), [30]))
    expect_failure("7 by 13 with the generators 30, 42, 44", lambda: all_lengths(Slices(7, 13), [30, 42, 44]))
    expect_failure("7 by 13 with the generators 15, 21", lambda: all_lengths(Slices(7, 13), [15, 21]))
    expect_failure("7 by 8 with the generator 56", lambda: all_lengths(Slices(7, 8), [56]))
    expect_failure("7 by 7 with no generator", lambda: all_lengths(Slices(7, 7), []))
    expect_failure("cubes that overlap", lambda: paint(2, 2, 4, [(0, 0, 0, 2), (0, 0, 1, 2)]))
    expect_failure("cubes that leave a gap", lambda: paint(2, 2, 6, [(0, 0, 0, 2), (0, 0, 4, 2)]))
    print(f"SELF-TEST PASSED: {count} cases")


if __name__ == "__main__":
    try:
        if "--self-test" in sys.argv[1:]:
            self_test()
        else:
            run("--more" in sys.argv[1:])
    except Failed as error:
        print(f"FAILED: {error}")
        sys.exit(1)
