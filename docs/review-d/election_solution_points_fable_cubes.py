"""Part B of Theorem 3 of problems/election_solution_points/PROOF.md, walked again by account D (reviewer), in fractions.

Run from the repository root:  uv run python docs/review-d/election_solution_points_fable_cubes.py
No code is imported from problems/; the recorded list of cubes (result.json) is read as data.
What is shown, for the nine voters, the point p = (0, 0, 4) and a = 93/20:
  1. the first cube contains every ball B(v, |p - v|), so it contains every point that beats p;
  2. the letters of the record describe a division of the first cube into smaller cubes that leaves nothing out
     (each "s" is cut into eight halves; the volumes of the cubes marked d and w add up to the volume of the first cube);
  3. a cube marked d holds no point that beats p: five voters are at least as far from the whole closed cube as from p;
  4. a cube marked w has a point z that does not beat p and is nearer than a to every point of the closed cube.
So no open ball of radius a, or of a radius tending to a, lies in the set of the points that beat p.
Wrong variants (another point, a larger first claim, a smaller radius) must fail.
"""
import itertools
import json
from fractions import Fraction as F

VOTERS = [(-96, 0, 40), (-96, 0, -40), (48, 84, 40), (48, 84, -40), (48, -84, 40), (48, -84, -40), (8, 0, 0), (-4, 7, 0), (-4, -7, 0)]
record = json.load(open("problems/election_solution_points/result.json"))
assert sorted(map(tuple, record["voters"])) == sorted(VOTERS) and record["radius"] == [93, 20] and record["point"] == [0, 0, 4]
UNIT = record["unit"]
HALF = F(record["half_side"])
TREE = record["tree"]
WITNESSES = [tuple(F(t, UNIT) for t in z) for z in record["witnesses"]]


def sq(u, v):
    return sum((s - t) ** 2 for s, t in zip(u, v))


def walk(p, a):
    """Return (ok, numbers of d cubes, w cubes, cuts, total volume of the d and w cubes)."""
    reach = [F(sq(p, v)) for v in VOTERS]                      # |p - v|^2
    letters = iter(TREE)
    witnesses = iter(WITNESSES)
    count = {"d": 0, "w": 0, "s": 0}
    volume = [F(0)]
    ok = [True]

    def cube(centre, h):
        letter = next(letters)
        count[letter] += 1
        if letter == "s":
            for signs in itertools.product((-1, 1), repeat=3):
                cube(tuple(c + e * h / 2 for c, e in zip(centre, signs)), h / 2)
            return
        volume[0] += (2 * h) ** 3
        if letter == "d":
            # squared distance from a voter to the closed cube
            far = sum(sum(max(F(0), abs(c - t) - h) ** 2 for c, t in zip(centre, v)) >= r for v, r in zip(VOTERS, reach))
            ok[0] = ok[0] and far >= 5
        else:
            z = next(witnesses)
            not_beaten = sum(sq(z, v) >= r for v, r in zip(VOTERS, reach)) >= 5
            farthest = sum((abs(s - c) + h) ** 2 for s, c in zip(z, centre))   # to the farthest corner, squared
            ok[0] = ok[0] and not_beaten and farthest < a * a

    try:
        cube((F(0), F(0), F(0)), HALF)
    except StopIteration:
        return False, count, volume[0]
    rest = sum(1 for _ in letters) + sum(1 for _ in witnesses)
    return ok[0] and rest == 0 and volume[0] == (2 * HALF) ** 3, count, volume[0]


def first_cube_holds(p):
    """|t| + |p - v| <= half side for every coordinate t of every voter v (compared after squaring)."""
    return all(HALF >= abs(t) and sq(p, v) <= (HALF - abs(t)) ** 2 for v in VOTERS for t in v)


fails = 0
P, A = (0, 0, 4), F(93, 20)
good, count, volume = walk(P, A)
print(f"cubes marked d: {count['d']}, marked w: {count['w']}, cuts: {count['s']}, letters: {len(TREE)}, witnesses: {len(WITNESSES)}")
print(f"volume of the d and w cubes: {volume}, of the first cube: {(2 * HALF) ** 3}")
for what, value in [("the first cube contains the nine balls", first_cube_holds(P)),
                    ("the walk for p = (0, 0, 4) and a = 93/20", good),
                    ("1 + 8 * cuts = letters", 1 + 8 * count["s"] == len(TREE) == sum(count.values())),
                    ("a wrong point (0, 0, 0) is refused", not walk((0, 0, 0), A)[0]),
                    ("a wrong point (0, 0, 5) is refused", not walk((0, 0, 5), A)[0]),
                    ("the radius 23/5 is refused", not walk(P, F(23, 5))[0]),
                    ("a first cube of half side 128 would be too small", not all(128 >= abs(t) and sq(P, v) <= (128 - abs(t)) ** 2 for v in VOTERS for t in v))]:
    print("ok  " if value else "FAIL", what)
    fails += not value
print("failures", fails)
raise SystemExit(1 if fails else 0)
