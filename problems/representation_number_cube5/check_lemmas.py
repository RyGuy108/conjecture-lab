"""Checks of the statements of PROOF.md on small cases, from the definitions.

Added by the reviewer (account D, 2026-12-25). Nothing is imported from verify.py, search.py or gen_cnf.py. The
recorded words are read from result.json, and gen_cnf.py is run as a program, because Lemma 7 is a statement about the
formula it prints.

"Alternate" is always computed from the definition: delete all other letters and look for a factor xx or yy. Each
statement of PROOF.md is compared with that, or with a count of all words by a plain search that knows nothing about
the lemmas:

    Lemma 1   alternation against the two patterns of comparisons, on random uniform words
    Lemma 2   every cyclic shift of a uniform word has the same alternating pairs
    Lemma 3   images of the recorded words under automorphisms of the cube
    Lemma 4   the recorded words restricted to the subcubes
    Lemma 5   a normalised word made from each recorded word
    Theorem   the recorded words; no 1-uniform word for Q_2, none with k <= 2 for Q_3 (all words searched);
              the numbers of 3-uniform words of Q_2 and Q_3 with first letter 0 (36 and 82944 in RESULT.md)
    Words     the block form u s(u) ... s^(r-1)(u) and the invariance under s
    Lemma 7   the number of satisfying assignments of the formula of gen_cnf.py against the number of words
    Corollary the recorded word for Q_7, and the construction of the cited theorem applied to the recorded words

The statement that Q_4 has no 3-uniform word is too large for this file; it is checked by verify.py's replay and, with a
separate encoding and a checked proof, by docs/review-d/representation_number_cube5_fable_check.py.

    python3 check_lemmas.py              all statements but the count for Q_3 (a few seconds)
    python3 check_lemmas.py --long       with the count of the 3-uniform words of Q_3 (a minute or two)
    python3 check_lemmas.py --self-test  each wrong version of a statement must be noticed

Exit code 0 if no statement failed. This is a test on finitely many cases, not a proof.
"""

from __future__ import annotations

import itertools
import json
import os
import random
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
MUT: set[str] = set()
LONG = False  # --long: also count the 3-uniform words of Q_3 (a minute or two)


class Tally:
    def __init__(self) -> None:
        self.rows: dict[str, list[int]] = {}

    def check(self, name: str, cond: bool) -> None:
        row = self.rows.setdefault(name, [0, 0])
        row[0] += 1
        if not cond:
            row[1] += 1

    def failures(self) -> int:
        return sum(r[1] for r in self.rows.values())

    def cases(self) -> int:
        return sum(r[0] for r in self.rows.values())


# ---------------------------------------------------------------------------------------------------------------
# the definitions


def alternate(word: list[int], x: int, y: int) -> bool:
    """Deleting all letters but x and y leaves a word with no factor xx or yy."""
    rest = [c for c in word if c == x or c == y]
    return all(a != b for a, b in zip(rest, rest[1:]))


def uniform(word: list[int], letters: int, k: int) -> bool:
    return len(word) == letters * k and all(word.count(v) == k for v in range(letters))


def cube_edge(x: int, y: int) -> bool:
    return (x ^ y).bit_count() == 1


def alternating_pairs(word: list[int], letters: int) -> set[tuple[int, int]]:
    """All pairs x < y that alternate, each tested from the definition (in one pass over the word per letter)."""
    places: list[list[int]] = [[] for _ in range(letters)]
    for i, c in enumerate(word):
        places[c].append(i)
    out = set()
    for x, y in itertools.combinations(range(letters), 2):
        merged = sorted([(p, x) for p in places[x]] + [(p, y) for p in places[y]])
        if all(a[1] != b[1] for a, b in zip(merged, merged[1:])):
            out.add((x, y))
    return out


def represents_cube(word: list[int], n: int, k: int) -> bool:
    size = 1 << n
    if not uniform(word, size, k):
        return False
    want = {(x, y) for x, y in itertools.combinations(range(size), 2) if cube_edge(x, y)}
    if "all_pairs" in MUT:
        want = set(itertools.combinations(range(size), 2))
    return alternating_pairs(word, size) == want


# ---------------------------------------------------------------------------------------------------------------
# a plain search through all k-uniform words that represent a graph


def count_words(adj: list[int], k: int, first: int | None, order: list[int], limit: int | None = None) -> int:
    """The number of k-uniform words that represent the graph with adjacency bitmasks adj.

    first: the first letter, if it is fixed. order: letters whose first occurrences must come in this order.
    The word is built from left to right. A branch is cut when two adjacent letters stop alternating, or when two
    non-adjacent letters have all their occurrences and still alternate. Nothing else is used.
    """
    size = len(adj)
    full = (1 << size) - 1
    before = {b: a for a, b in zip(order, order[1:])}
    cnt = [0] * size
    last = [0] * size  # last[v]: letters u such that v came after the latest u (or u has not come yet)
    broken = [0] * size  # broken[v]: letters u such that the restriction to u, v has a factor uu or vv
    total = 0

    def rec(length: int) -> None:
        nonlocal total
        if limit is not None and total >= limit:
            return
        if length == size * k:
            total += 1
            return
        for v in range(size) if (length or first is None) else [first]:
            if cnt[v] == k:
                continue
            if cnt[v] == 0 and v in before and cnt[before[v]] == 0:
                continue
            hit = last[v] if cnt[v] else 0  # a second v with no u in between: vv
            if hit & adj[v]:
                continue
            saved = (last[:], broken[:])
            for u in range(size):
                if hit >> u & 1:
                    broken[u] |= 1 << v
                last[u] &= ~(1 << v)
            broken[v] |= hit
            last[v] = full & ~(1 << v)
            cnt[v] += 1
            good = True
            if cnt[v] == k:
                for u in range(size):
                    if u != v and cnt[u] == k and not adj[v] >> u & 1 and not broken[v] >> u & 1:
                        good = False
                        break
            if good:
                rec(length + 1)
            cnt[v] -= 1
            last[:], broken[:] = saved

    rec(0)
    return total


def cube_adj(n: int) -> list[int]:
    return [sum(1 << (v ^ (1 << b)) for b in range(n)) for v in range(1 << n)]


def slow_count(adj: list[int], k: int) -> int:
    """All k-uniform words, one by one, each tested from the definition (tiny cases only)."""
    size = len(adj)
    total = 0
    for word in set(itertools.permutations([v for v in range(size) for _ in range(k)])):
        pairs = alternating_pairs(list(word), size)
        total += all(((x, y) in pairs) == bool(adj[x] >> y & 1) for x, y in itertools.combinations(range(size), 2))
    return total


# ---------------------------------------------------------------------------------------------------------------
# counting the satisfying assignments of a formula


def count_models(variables: int, clauses: list[list[int]]) -> int:
    occurs: dict[int, list[int]] = {}
    for i, clause in enumerate(clauses):
        for lit in clause:
            occurs.setdefault(lit, []).append(i)
    value = [0] * (variables + 1)

    def assign(lit: int, trail: list[int]) -> bool:
        """Set lit and everything that follows by unit clauses; False on a conflict."""
        queue = [lit]
        while queue:
            lit = queue.pop()
            var = abs(lit)
            sign = 1 if lit > 0 else -1
            if value[var] == sign:
                continue
            if value[var] == -sign:
                return False
            value[var] = sign
            trail.append(var)
            for i in occurs.get(-lit, ()):
                free = None
                satisfied = False
                many = False
                for other in clauses[i]:
                    v = value[abs(other)]
                    if v == 0:
                        if free is None:
                            free = other
                        else:
                            many = True
                    elif (v > 0) == (other > 0):
                        satisfied = True
                        break
                if satisfied or many:
                    continue
                if free is None:
                    return False
                queue.append(free)
        return True

    def rec() -> int:
        var = next((v for v in range(1, variables + 1) if value[v] == 0), None)
        if var is None:
            return 1
        total = 0
        for lit in (var, -var):
            trail: list[int] = []
            if assign(lit, trail):
                total += rec()
            for v in trail:
                value[v] = 0
        return total

    start: list[int] = []
    for clause in clauses:
        if len(clause) == 1 and not assign(clause[0], start):
            return 0
        if not clause:
            return 0
    return rec()


def formula(n: int, k: int, plain: bool) -> tuple[int, list[list[int]]]:
    """The formula that gen_cnf.py prints."""
    args = [sys.executable, os.path.join(HERE, "gen_cnf.py"), str(n), str(k)] + (["plain"] if plain else [])
    lines = subprocess.run(args, check=True, capture_output=True, text=True).stdout.splitlines()
    head = lines[0].split()
    clauses = [[int(t) for t in line.split()[:-1]] for line in lines[1:]]
    assert head[:2] == ["p", "cnf"] and int(head[3]) == len(clauses)
    return int(head[2]), clauses


# ---------------------------------------------------------------------------------------------------------------
# the statements


def random_uniform(rng: random.Random, letters: int, k: int) -> list[int]:
    word = [v for v in range(letters) for _ in range(k)]
    rng.shuffle(word)
    return word


def part_lemmas_1_2(t: Tally) -> None:
    rng = random.Random(1)
    for _ in range(400):
        letters, k = rng.randrange(2, 7), rng.randrange(1, 5)
        word = random_uniform(rng, letters, k)
        if rng.random() < 0.4:  # make some pairs alternate
            x, y = rng.sample(range(letters), 2)
            slots = [i for i, c in enumerate(word) if c in (x, y)]
            for j, i in enumerate(slots):
                word[i] = (x, y)[j % 2]
        pos = [[i for i, c in enumerate(word) if c == v] for v in range(letters)]
        pairs = alternating_pairs(word, letters)
        for x, y in itertools.combinations(range(letters), 2):
            def pattern(a: int, b: int) -> bool:
                first = all(pos[a][i] < pos[b][i] for i in range(k))
                second = all(pos[b][i] < pos[a][i + 1] for i in range(k - 1))
                return first and (second or "lemma1_half" in MUT)

            t.check("Lemma 1: x and y alternate exactly when P(x, y) or P(y, x) holds",
                    alternate(word, x, y) == (pattern(x, y) or pattern(y, x)))
            t.check("the two ways of computing the alternating pairs agree", alternate(word, x, y) == ((x, y) in pairs))
        shift = rng.randrange(1, len(word))
        moved = word[shift:] + word[:shift]
        if "lemma2_reverse_half" in MUT:
            moved = word[shift:] + word[:shift][::-1]
        t.check("Lemma 2: a cyclic shift of a uniform word has the same alternating pairs",
                alternating_pairs(moved, letters) == pairs)


def cube_automorphism(rng: random.Random, n: int):
    perm = list(range(n))
    rng.shuffle(perm)
    mask = rng.randrange(1 << n)
    return lambda v: sum((v >> i & 1) << perm[i] for i in range(n)) ^ mask


def part_words(t: Tally, data: dict) -> None:
    rng = random.Random(2)
    best: dict[int, int] = {}
    for entry in data["words"]:
        n, k, word = entry["n"], entry["k"], entry["word"]
        size = 1 << n
        t.check("Theorem: each recorded word is k-uniform and represents Q_n (every pair, from the definition)",
                represents_cube(word, n, k))
        if n == 7:
            t.check("Corollary: the recorded word for Q_7 is 5-uniform, so R(Q_7) <= 5", k == 5)
        # Lemma 4
        for m in range(1, n + 1):
            small = [c for c in word if c < (1 << m)]
            ok = represents_cube(small, m, k)
            t.check("Lemma 4: deleting the letters outside 0..2^m-1 gives a k-uniform word for Q_m", ok)
            if ok:
                best[m] = min(best.get(m, k), k)
        if n > 6:
            continue
        # Corollary: the construction of Broere and Zantema, Theorem 7 (x_1 = x, x_2 = x + 2^n), for k > 1
        if k > 1:
            seen = [0] * size
            f_word: list[int] = []
            g_word: list[int] = []
            for c in word:
                seen[c] += 1
                i = seen[c]
                f_word += [c] if i == 1 else [c + size, c]
                g_word += [c + size] if i == 1 else ([c, c + size] if i == 2 or "product_g" in MUT else [])
            t.check("Corollary: the word f(w)g(w) of the cited theorem is (k+1)-uniform and represents Q_(n+1)",
                    represents_cube(f_word + g_word, n + 1, k + 1))
        # Lemma 2 on the recorded words
        for shift in (range(1, len(word)) if n <= 4 else rng.sample(range(1, len(word)), 6)):
            t.check("Lemma 2: the cyclic shifts of a recorded word represent Q_n",
                    represents_cube(word[shift:] + word[:shift], n, k))
        # Lemma 3
        for _ in range(4):
            f = cube_automorphism(rng, n)
            image = [f(c) for c in word]
            if "lemma3_not_auto" in MUT and n >= 2:
                image = [c if c > 1 else 1 - c for c in word]  # exchanging 0 and 1 only is no automorphism for n >= 2
            t.check("Lemma 3: the image of a recorded word under an automorphism of the cube represents Q_n",
                    represents_cube(image, n, k))
        # Lemma 5
        start = word.index(0)
        shifted = word[start:] + word[:start]
        seen = [v for v in dict.fromkeys(shifted) if v in [1 << i for i in range(n)]]
        digit = {v.bit_length() - 1: i for i, v in enumerate(seen)}  # the digit of the i-th such letter goes to place i
        normal = [sum((c >> d & 1) << digit[d] for d in range(n)) for c in shifted]
        firsts = [normal.index(1 << i) for i in range(n)]
        t.check("Lemma 5: a word that begins with 0, with the first 1, 2, 4, ... in this order, and represents Q_n",
                normal[0] == 0 and firsts == sorted(firsts) and represents_cube(normal, n, k))
        # the block form
        if "block" in entry:
            image, flip, block = entry["image"], entry["flip"], entry["block"]

            def s(v: int) -> int:
                return sum((v >> i & 1) << image[i] for i in range(n)) ^ flip

            r = len(word) // len(block)
            built, cur = [], list(block)
            for _ in range(r):
                built += cur
                cur = [s(c) for c in cur]
            order = next(j for j in range(1, 4 * size) if all(_power(s, j, v) == v for v in range(size)))
            t.check("The words: the word is u s(u) ... s^(r-1)(u), and s has order r", built == word and order == r
                    and len(word) == r * len(block))
            t.check("The words: s is an automorphism of the cube",
                    sorted(s(v) for v in range(size)) == list(range(size))
                    and all(cube_edge(s(x), s(y)) for x in range(size) for y in range(size) if cube_edge(x, y)))
            pairs = alternating_pairs(word, size)
            t.check("The words: x, y alternate exactly when s(x), s(y) do",
                    {tuple(sorted((s(x), s(y)))) for x, y in pairs} == pairs)
    want = {1: 1, 2: 2, 3: 3, 4: 4, 5: 4, 6: 4, 7: 5}
    if "table" in MUT:
        want[5] = 3
    t.check("Theorem: the words give R(Q_n) <= 1, 2, 3, 4, 4, 4, 5 for n = 1, ..., 7", best == want)
    t.check("Theorem: the recorded lower bounds are 1, 2, 3, 4, 4, 4 and the least n below n is 5",
            [e["value"] for e in data["at_least"]] == [1, 2, 3, 4, 4, 4] and data["least_n_below"] == 5
            and min(n for n in want if want[n] < n) == 5)


def _power(s, j: int, v: int) -> int:
    for _ in range(j):
        v = s(v)
    return v


def part_search(t: Tally) -> None:
    # the plain search against a test of every word, on tiny graphs
    path3, tri, c4 = [0b010, 0b101, 0b010], [0b110, 0b101, 0b011], cube_adj(2)
    for adj, ks in ((path3, (1, 2, 3)), (tri, (1, 2)), (c4, (1, 2)), ([0b10, 0b01], (1, 2, 3, 4)), ([0, 0], (1, 2, 3))):
        for k in ks:
            t.check("the plain search finds as many words as a test of every word (tiny graphs)",
                    count_words(adj, k, None, []) == slow_count(adj, k))
    for n, k, none in ((1, 1, False), (2, 1, True), (2, 2, False), (3, 1, True), (3, 2, True), (3, 3, False)):
        found = count_words(cube_adj(n), k, 0, [1 << i for i in range(n)], limit=1)
        if "q3_two" in MUT and (n, k) == (3, 2):
            found = 1
        t.check("Theorem: Q_2 has no 1-uniform word, Q_3 none with k = 1 or 2; Q_1, Q_2, Q_3 have one with k = n",
                (found == 0) == none)
    for n in (2, 3, 4, 5):
        size = 1 << n
        t.check("Theorem: a 1-uniform word represents only complete graphs, so none represents Q_n for n >= 2",
                len(alternating_pairs(list(range(size)), size)) == size * (size - 1) // 2 > n * size // 2)
    t.check("RESULT.md: Q_2 has 36 3-uniform words with first letter 0", count_words(cube_adj(2), 3, 0, []) == 36)
    if LONG:
        whole = count_words(cube_adj(3), 3, 0, [1, 2, 4])
        t.check("RESULT.md: Q_3 has 82944 3-uniform words with first letter 0 (one sixth of them normalised as in Lemma 5)",
                6 * whole == 82944)


def part_lemma7(t: Tally) -> None:
    for n, k, plain in ((1, 1, False), (1, 2, True), (2, 1, False), (2, 2, False), (2, 2, True), (2, 3, False),
                        (2, 3, True), (3, 1, True), (3, 2, False), (3, 2, True)):
        variables, clauses = formula(n, k, plain)
        if "lemma7_drop" in MUT:
            clauses = [c for c in clauses if len(c) != 2 * k - 1 or any(lit > 0 for lit in c)]
        models = count_models(variables, clauses)
        words = count_words(cube_adj(n), k, 0, [] if plain else [1 << i for i in range(n)])
        t.check("Lemma 7: the formula of gen_cnf.py has as many satisfying assignments as there are words "
                "(first letter 0; with the order of 1, 2, 4 unless 'plain')", models == words)
        t.check("Lemma 7: the formula is satisfiable exactly when Q_n has a k-uniform word", (models > 0) == (words > 0))


MUTANTS = {
    "all_pairs": ("the recorded words represent complete graphs", "words"),
    "lemma1_half": ("Lemma 1 with only the comparisons x_i < y_i", "lemmas"),
    "lemma2_reverse_half": ("Lemma 2 with the moved part reversed", "lemmas"),
    "lemma3_not_auto": ("Lemma 3 with a map that is no automorphism", "words"),
    "table": ("R(Q_5) <= 3 from the words", "words"),
    "product_g": ("the product construction with g(x, i) = x_1 x_2 for every i >= 2", "words"),
    "q3_two": ("Q_3 has a 2-uniform word", "search"),
    "lemma7_drop": ("Lemma 7 without the clauses of the non-edges", "lemma7"),
}


def run(parts: tuple[str, ...] = ("lemmas", "words", "search", "lemma7")) -> Tally:
    t = Tally()
    with open(os.path.join(HERE, "result.json")) as handle:
        data = json.load(handle)
    if "lemmas" in parts:
        part_lemmas_1_2(t)
    if "words" in parts:
        part_words(t, data)
    if "search" in parts:
        part_search(t)
    if "lemma7" in parts:
        part_lemma7(t)
    return t


def main(argv: list[str]) -> int:
    t0 = time.time()
    if "--self-test" in argv:
        missed = []
        for name, (text, part) in MUTANTS.items():
            MUT.clear()
            MUT.add(name)
            t = run((part,))
            if t.failures() == 0:
                missed.append(name)
            print(f"{'noticed' if t.failures() else 'NOT NOTICED'}: {text}", flush=True)
        MUT.clear()
        print(f"{len(MUTANTS)} wrong statements, {len(missed)} not noticed  [{time.time() - t0:.0f} s]")
        return 1 if missed else 0
    global LONG
    LONG = "--long" in argv
    t = run()
    for name, (cases, bad) in t.rows.items():
        print(f"{cases:7d} {'ok  ' if not bad else 'FAIL'} {name}" + (f"  ({bad} failures)" if bad else ""))
    print(f"{len(t.rows)} statements, {t.cases()} cases, {t.failures()} failures  [{time.time() - t0:.0f} s]")
    return 1 if t.failures() else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
