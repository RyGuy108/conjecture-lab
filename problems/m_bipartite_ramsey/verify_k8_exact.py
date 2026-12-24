"""Prove BR_8(K_{3,3}, K_{4,4}) = value from k8_exact.json: a colouring and an exhaustive search.

Run from the repo root:
    python3 problems/m_bipartite_ramsey/verify_k8_exact.py          # k8_exact.json, about 4 CPU-minutes
    python3 problems/m_bipartite_ramsey/verify_k8_exact.py PATH     # another input, e.g. a control

BR_8(K_{3,3}, K_{4,4}) is the least n such that every red/blue colouring of the edges of K_{8,n}
(8 rows, n columns) has a red K_{3,3} or a blue K_{4,4}. A colouring with neither is good.

Input: JSON {"m": 8, "s": 3, "t": 4, "value": N, "red": [8 strings of N-1 characters '0'/'1'],
             "classes": [c4, c5, c6, c7]}; "red" is '1' where the edge is red, and "classes" are the
numbers of isomorphism classes that step 3 below must meet.

LOWER BOUND. "red" is a good colouring of K_{8,N-1}: every 3 rows have at most 2 common red columns and
every 4 rows at most 3 common blue columns. So BR_8 >= N.

UPPER BOUND: K_{8,N} has no good colouring. Proof, with the finite part done by this script.

1. Column sizes 3 and 4. Write a column as the set R of its red rows, so a colouring is a multiset of N
   subsets of an 8-set V. It is good iff
     (red)  every 3-set T is contained in at most 2 of the R;
     (blue) every 4-set P contains at most 3 of the R   (P = complement of the 4 blue rows).
   Claim: if a good multiset exists, one exists with |R| in {3, 4} for all R. Let
   F = sum (2|R| - 7)^2. While some size is not 3 or 4, one of these moves keeps N and goodness and
   lowers F, a non-negative integer:
   (E) R < R' both present, |R'| >= |R| + 2: take i in R' - R and replace them by R + i, R' - i. For T
       not containing i nothing changes; for T containing i, T is in neither R nor R' - i, and T <= R+i
       implies T <= R'. For P containing i nothing changes; for P not containing i, P contains neither
       R' nor R + i, and R'-i <= P implies R <= P. So no count rises. F drops, the sizes move closer.
   (S) |R| <= 2 and (E) does not apply to R: all present sets containing R have size <= |R| + 1 <= 3.
       Then some 3-set T > R lies in at most one present set: if |R| <= 1 a set containing T would have
       size >= 3 > |R| + 1, so it lies in none; if |R| = 2, only copies of T contain T, and if each of
       the six T > R were present twice, a 4-set P > R would contain R and two such T twice each, 5 > 3.
       Replace R by T: only the count of T rises, to at most 2, and no (blue) count rises as R < T.
   (L) |R| >= 5 and (E) does not apply to R: all present subsets of R have size >= |R| - 1 >= 4. Take a
       4-set P < R: the present sets inside P are copies of P, at most 2 by (red). Replace R by P: no
       (red) count rises, the (blue) count of P becomes at most 3, and no other 4-set contains P.
2. Numbers. Let x_T be the multiplicity of the 3-set T and y_P that of the 4-set P. The conditions are
     x_T + sum_{P > T} y_P <= 2 for the 56 T,      y_P + sum_{T < P} x_T <= 3 for the 70 P.
   Let A = sum x and Y = sum y = N - A. Summing the first kind, A + 4Y <= 112, so 3A >= 4N - 112.
   Call w = 112 - A - 4Y >= 0 the waste: the sum over T of 2 - x_T - sum_{P > T} y_P.
3. The triple system x on 8, 7, 6, 5, 4 points. x is a 3-uniform multigraph in which every 4-set of
   points spans at most 3 edges (counted with multiplicity). Deleting a point of smallest degree from
   such a system with e edges on k points leaves at least e - 3e/k edges, so at least
   ceil(e(k-3)/k) on k-1 points. From A >= ceil((4N-112)/3) this gives thresholds e_7, e_6, e_5, e_4,
   and every x on 8 points arises, up to renaming points, from a class representative on 4 points by
   adding points one at a time, each new point having the smallest degree in the system it completes
   and each system reaching its threshold. The script lists the systems on 4, 5, 6, 7 points up to
   renaming (`canon` returns a renamed copy of its argument, so only systems that are renamings of
   one another are merged). Adding the point p means choosing the multiplicities l(ab) of the triples abp.
4. The last point. Let x7 have E edges and degrees g(a); x has A edges and new point p of degree d = A - E,
   the smallest. The other degrees g(a) + l(a), l(a) = sum_b l(ab), are at least d and add up to 3A - d,
   so each is at most d + (3A - 8d). Also l(ab) <= 2 by (red). Further pruning:
   (i)  Waste. For a pair ab let c(ab) = sum_c x_abc. The six T > ab together have room 12 - c(ab), and
        each P > ab uses 2 of it, so if c(ab) is odd at least 1 of the waste lies on T > ab. Each T has
        3 pairs, so the number of pairs with c(ab) odd is at most 3w. For the pairs ap, c(ap) = l(a).
        At least (number of a with d - g(a) odd) - (3A - 8d) of the l(a) are odd, because each unit of
        excess of g(a) + l(a) over d changes one parity.
   (ii) Room. The 35 inequalities x_abc + l(ab) + l(ac) + l(bc) <= 3 have total room 105 - E, and each
        l(ab) occurs in 5 of them, so the values still to be chosen add up to at most a fifth of the room
        left in the inequalities that are not yet complete.
5. The 4-sets. For a complete x, Y 4-sets must be chosen, P at most 3 - x(P) times, covering T at most
   2 - x_T times, with waste w. First a counting bound: at most floor(room(ab)/2) of them contain ab, so
   at most floor(sum_b floor(room(ab)/2) / 3) contain a, and at most a quarter of the sum of these exist.
   Then a complete search: take the T with the fewest usable P; either one of these P is chosen, or none
   of them is and the room of T is waste. (After P has been tried, it is excluded from later branches.)
   No x admits Y such 4-sets, so K_{8,N} has no good colouring and BR_8 <= N.

Exact integers only. The script imports nothing from this folder. `second_search/` holds a separate
program with another decomposition (rows added one at a time to whole colourings); RESULT.md has its runs.
"""

from __future__ import annotations

import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations, permutations, product
from pathlib import Path

RECORDED = Path(__file__).with_name("k8_exact.json")
KEYS = {"m", "s", "t", "value", "red", "classes"}
CHUNKS = 64

System = tuple[tuple[tuple[int, int, int], int], ...]  # ((a < b < c, multiplicity >= 1), ...)

TRIPLES = list(combinations(range(8), 3))
INDEX = {t: i for i, t in enumerate(TRIPLES)}
QUADS = list(combinations(range(8), 4))
INSIDE = [tuple(INDEX[t] for t in combinations(p, 3)) for p in QUADS]
AROUND = [[q for q, ts in enumerate(INSIDE) if t in ts] for t in range(56)]
PAIRS7 = [(a, b) for b in range(1, 7) for a in range(b)]


def reject_float(text: str) -> None:
    raise ValueError(f"non-integer number {text!r}")


def no_repeats(pairs: list) -> dict:
    if len({k for k, _ in pairs}) != len(pairs):
        raise ValueError("a key occurs twice in one object")
    return dict(pairs)


def canon(x: System, k: int) -> System:
    """The least renaming of x among those that respect an isomorphism-invariant order of the points."""
    pair = [[0] * k for _ in range(k)]
    for (a, b, c), m in x:
        for u, v in ((a, b), (a, c), (b, c)):
            pair[u][v] += m
            pair[v][u] += m
    first = [tuple(sorted(row)) for row in pair]
    around: list[list] = [[] for _ in range(k)]
    for (a, b, c), m in x:
        for u, v, w in ((a, b, c), (b, a, c), (c, a, b)):
            around[u].append((m, pair[v][w], *sorted((first[v], first[w]))))
    groups: dict = {}
    for v in range(k):
        groups.setdefault((first[v], tuple(sorted(around[v]))), []).append(v)
    best = None
    for parts in product(*(permutations(groups[key]) for key in sorted(groups))):
        place = [0] * k
        for i, v in enumerate(v for part in parts for v in part):
            place[v] = i
        copy = tuple(sorted((tuple(sorted((place[a], place[b], place[c]))), m) for (a, b, c), m in x))
        if best is None or copy < best:
            best = copy
    return best


def add_point(x: System, k: int, need: int) -> list[System]:
    """All systems on k+1 points that restrict to x, whose last point has degree >= need, and at most
    the degree of any other point."""
    mult = dict(x)
    degree = [sum(m for t, m in x if v in t) for v in range(k)]
    pairs = [(a, b) for b in range(1, k) for a in range(b)]
    link = [[0] * k for _ in range(k)]
    chosen = [0] * len(pairs)
    out = []

    def rec(i: int, total: int) -> None:
        if total + 3 * (len(pairs) - i) < need:
            return
        if i == len(pairs):
            if all(total <= degree[v] + sum(link[v]) for v in range(k)):
                out.append(x + tuple(((a, b, k), z) for (a, b), z in zip(pairs, chosen) if z))
            return
        a, b = pairs[i]
        most = 3
        for c in range(k):  # entries of link not chosen yet are 0
            if c not in (a, b):
                most = min(most, 3 - mult.get(tuple(sorted((a, b, c))), 0) - link[a][c] - link[b][c])
        for z in range(most + 1):
            chosen[i] = link[a][b] = link[b][a] = z
            rec(i + 1, total + z)
        chosen[i] = link[a][b] = link[b][a] = 0

    rec(0, 0)
    return out


def thresholds(n: int) -> dict[int, int]:
    need = {8: -((112 - 4 * n) // 3)}
    for k in (7, 6, 5, 4):
        need[k] = -(-need[k + 1] * (k - 2) // (k + 1))
    return need


def systems(n: int) -> tuple[list[int], list[System]]:
    """Numbers of classes on 4, 5, 6, 7 points, and the class representatives on 7 points."""
    need = thresholds(n)
    level = set()
    for ms in product(range(4), repeat=4):
        if need[4] <= sum(ms) <= 3:
            level.add(canon(tuple((t, m) for t, m in zip(combinations(range(4), 3), ms) if m), 4))
    counts = [len(level)]
    for k in (4, 5, 6):
        level = {canon(new, k + 1) for x in level
                 for new in add_point(x, k, need[k + 1] - sum(m for _, m in x))}
        counts.append(len(level))
    return counts, sorted(level)


def cover(room: list[int], limit: list[int], more: int, waste: int) -> bool:
    """Can `more` 4-sets be chosen (P at most limit[P] times, T covered at most room[T] times) so that
    the room left over is at most `waste`?"""
    if more == 0:
        return True
    room = room[:]
    pick, options = -1, []
    for t in range(56):
        if room[t] > 0:
            usable = [q for q in AROUND[t] if limit[q] > 0 and all(room[u] > 0 for u in INSIDE[q])]
            if not usable:  # T can never be covered again: its room is waste, counted once
                waste -= room[t]
                room[t] = 0
                if waste < 0:
                    return False
            elif pick < 0 or len(usable) < len(options):
                pick, options = t, usable
    if pick < 0:
        return False
    limit = limit[:]
    for q in options:
        rest = room[:]
        for u in INSIDE[q]:
            rest[u] -= 1
        limit[q] -= 1
        if cover(rest, limit, more - 1, waste):
            return True
        limit[q] = 0
    rest = room[:]
    rest[pick] = 0
    return room[pick] <= waste and cover(rest, limit, more, waste - room[pick])


def has_quads(x: list[int], n: int) -> bool:
    """Step 5 for a system on 8 points, given as 56 multiplicities (all at most 2)."""
    size = sum(x)
    more = n - size
    room = [2 - z for z in x]
    at = [[0] * 8 for _ in range(8)]
    for (a, b, c), z in zip(TRIPLES, room):
        for u, v in ((a, b), (a, c), (b, c)):
            at[u][v] += z
            at[v][u] += z
    if sum(sum(z // 2 for z in row) // 3 for row in at) // 4 < more:
        return False
    return cover(room, [3 - sum(x[u] for u in ts) for ts in INSIDE], more, 112 - size - 4 * more)


def last_point(x7: System, n: int) -> tuple[int, list[int] | None]:
    """Number of complete 8-point systems reached from x7, and one that extends to n sets, or None."""
    if any(m > 2 for _, m in x7):
        return 0, None
    size = sum(m for _, m in x7)
    mult = [[[0] * 7 for _ in range(7)] for _ in range(7)]
    for t, m in x7:
        for a, b, c in permutations(t):
            mult[a][b][c] = m
    inner = [[sum(row) for row in mult[a]] for a in range(7)]  # c(ab) in x7
    degree = [sum(row) // 2 for row in inner]
    done = 0
    found: list[int] | None = None
    for total in range(max(thresholds(n)[8], size), n + 1):
        waste = 112 - total - 4 * (n - total)
        d = total - size
        spare = 3 * total - 8 * d
        low = [d - g for g in degree]
        high = [d + spare - g for g in degree]
        if spare < 0 or min(high) < 0:
            continue
        odd_new = max(0, sum(z & 1 for z in low) - spare)
        if odd_new > 3 * waste:
            continue
        link = [[0] * 7 for _ in range(7)]
        deg = [0] * 7

        def rec(i: int, left: int, odd: int, space: int) -> bool:
            """Pairs i.. are open; `left` is still to be placed, `odd` more odd pairs are allowed, `space`
            is the room of the inequalities that are not complete."""
            nonlocal done, found
            if i == 21:
                if left or odd + odd_new < sum(z & 1 for z in deg) or any(z < q for z, q in zip(deg, low)):
                    return False
                done += 1
                x = [0] * 56
                for t, m in x7:
                    x[INDEX[t]] = m
                for a, b in PAIRS7:
                    x[INDEX[a, b, 7]] = link[a][b]
                if has_quads(x, n):
                    found = x
                    return True
                return False
            a, b = PAIRS7[i]
            la, lb, xab = link[a], link[b], mult[a][b]
            most = min(2, left, high[a] - deg[a], high[b] - deg[b])
            least = max(left - 2 * (20 - i), low[a] - deg[a] - 2 * (6 - b), low[b] - deg[b] - 2 * (5 - a), 0)
            closed = 0
            for c in range(7):
                if c != a and c != b:
                    free = 3 - xab[c] - la[c] - lb[c]
                    if free < most:
                        most = free
                    if c < a:
                        closed += free
            for z in range(most, least - 1, -1):
                rest = space - 5 * z - (closed - a * z)
                odd2 = odd - ((inner[a][b] + z) & 1)
                if odd2 < 0 or 5 * (left - z) > rest:
                    continue
                la[b] = lb[a] = z
                deg[a] += z
                deg[b] += z
                stop = rec(i + 1, left - z, odd2, rest)
                deg[a] -= z
                deg[b] -= z
                if stop:
                    return True
            la[b] = lb[a] = 0
            return False

        if rec(0, d, 3 * waste - odd_new, 105 - size):
            return done, found
    return done, None


def run_chunk(job: tuple[list[System], int]) -> tuple[int, list[int] | None]:
    chunk, n = job
    done = 0
    for x7 in chunk:
        more, found = last_point(x7, n)
        done += more
        if found:
            return done, found
    return done, None


def no_good_colouring(level: list[System], n: int) -> tuple[bool, int]:
    jobs = [(level[i::CHUNKS], n) for i in range(CHUNKS)]
    done = 0
    with ProcessPoolExecutor(max_workers=min(4, os.cpu_count() or 1)) as pool:
        for more, found in pool.map(run_chunk, jobs):
            done += more
            if found:
                pool.shutdown(wait=False, cancel_futures=True)
                return False, done
    return True, done


def check_colouring(rows: object, n: int) -> str | None:
    if not isinstance(rows, list) or len(rows) != 8:
        return "red must list 8 rows"
    for r in rows:
        if not isinstance(r, str) or len(r) != n or set(r) - {"0", "1"}:
            return f"each row must be {n} characters 0/1"
    for k, colour, word in ((3, "1", "red"), (4, "0", "blue")):
        for some in combinations(rows, k):
            if sum(1 for column in zip(*some) if set(column) == {colour}) >= k:
                return f"the colouring has a {word} K_{{{k},{k}}}"
    return None


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED

    def fail(msg: str) -> int:
        print(f"verify_k8_exact.py: FAIL: {msg}", file=sys.stderr)
        return 1

    try:
        data = json.loads(path.read_text(), parse_float=reject_float, object_pairs_hook=no_repeats)
    except (OSError, ValueError) as err:
        return fail(f"cannot read {path}: {err}")
    if not isinstance(data, dict) or set(data) != KEYS:
        return fail(f"keys must be {sorted(KEYS)}")
    if any(type(data[k]) is not int for k in ("m", "s", "t", "value")):
        return fail("m, s, t and value must be integers")
    if (data["m"], data["s"], data["t"]) != (8, 3, 4):
        return fail("this script is for m = 8, s = 3, t = 4 only")
    n = data["value"]
    if not 52 <= n <= 57:
        return fail("value must be in 52..57 (K_{8,51} is good; counting gives at most 57)")
    if msg := check_colouring(data["red"], n - 1):
        return fail(msg)
    print(f"verify_k8_exact.py: OK good colouring of K_{{8,{n - 1}}}")
    counts, level = systems(n)
    if data["classes"] != counts or any(type(c) is not int for c in data["classes"]):
        return fail(f"{counts} classes on 4, 5, 6, 7 points, not the recorded {data['classes']}")
    empty, done = no_good_colouring(level, n)
    if not empty:
        return fail(f"K_{{8,{n}}} has a good colouring")
    print(f"verify_k8_exact.py: OK no good colouring of K_{{8,{n}}}: classes {counts}, "
          f"{done} complete triple systems, none extends")
    name = "BR_8(K_{3,3},K_{4,4})"
    for relation in (">=", "<=", "="):
        print(f"CLAIM: {name} {relation} {n}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
