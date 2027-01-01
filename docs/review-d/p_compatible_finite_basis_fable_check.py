"""Independent re-check of problems/p_compatible_finite_basis/PROOF.md (review program, account D).

Run from the repository root:
    uv run python docs/review-d/p_compatible_finite_basis_fable_check.py

Nothing is imported from the repository. Only exact integer and string work. The one file that is read is the recorded
result.json of the problem folder, as data, through a path relative to the current directory.

Every object is built from the TEXT of PROOF.md: the seven code words, the five rules, the identities I_n, the separating
algebras, the algebra A with 330 elements, the map phi of Lemma 7, the algebra B_P, the set B* of section 2 and the set E of
section 5. The last line gives the number of checks and of failures; the exit code is 1 if a check failed.

Sections
  A  words: Lemma 1, Lemma 3, Lemma 4, the record, all words up to length 13, code words as free letters
  B  all algebras with two unary operations on at most 4 elements (the easy direction of "follows from")
  C  finite separating algebras built from the classes of words (K itself, and K_Ex without I_n)
  D  Theorem 1 (a) in types with unary symbols and constants: the set B* of the text against bounded derivations;
     and one basis with a binary symbol
  E  the algebra A: the identities Sigma, normal forms, Lemma 6, the identities J, Lemma 7, Lemma 8
  F  Proposition 3 on all algebras with two unary operations on 2 and 3 elements
  G  two examples of the source (Examples 11 and 13) as controls for the notion "externally compatible identities of K"
  W  wrong variants, which must be noticed
"""

from __future__ import annotations

import json
import sys
import time
from itertools import product
from pathlib import Path

CHECKS = 0
FAILS = 0
CASES = 0
NOTICED: list[str] = []
T0 = time.time()


def check(name: str, ok: bool, cases: int = 1, detail: str = "") -> bool:
    global CHECKS, FAILS, CASES
    CHECKS += 1
    CASES += cases
    if not ok:
        FAILS += 1
        print(f"FAIL  {name}  {detail}")
    return ok


def noticed(name: str, was_noticed: bool) -> None:
    """A wrong variant: the check passes exactly if the error was noticed."""
    if check("wrong variant noticed: " + name, was_noticed):
        NOTICED.append(name)


def section(title: str) -> None:
    print(f"[{time.time() - T0:6.1f} s] {title}")


class Rng:
    """A small deterministic generator (integers only)."""

    def __init__(self, seed: int) -> None:
        self.x = seed

    def below(self, n: int) -> int:
        self.x = (self.x * 6364136223846793005 + 1442695040888963407) % (1 << 64)
        return (self.x >> 33) % n


# ----------------------------------------------------------------------------------------------------------------------
# A. Words
# ----------------------------------------------------------------------------------------------------------------------


def code_word(i: int) -> str:
    return "ff" + "g" * i + "f" + "g" * (9 - i)


CODE = [code_word(i) for i in range(1, 8)]
p, q, a, b, t, s, c = CODE
RULES = [(p, "g" + c + a), (q, "g" + c + b), (a + t, t + a), (b + t, t + b), (a + s, b + s)]


def left(n: int) -> str:
    return p + t * n + s


def right(n: int) -> str:
    return q + t * n + s


class TooLarge(Exception):
    pass


def word_class(word: str, rules: list[tuple[str, str]], cache: dict | None = None, cap: int = 20000) -> frozenset[str]:
    """All words reachable from `word` by replacing a factor that is one side of a rule by the other side."""
    if cache is not None and word in cache:
        return cache[word]
    seen = {word}
    stack = [word]
    while stack:
        w = stack.pop()
        for one, two in rules:
            for old, new in ((one, two), (two, one)):
                k = w.find(old)
                while k >= 0:
                    v = w[:k] + new + w[k + len(old) :]
                    if v not in seen:
                        if len(seen) >= cap:
                            raise TooLarge(word)
                        seen.add(v)
                        stack.append(v)
                    k = w.find(old, k + 1)
    out = frozenset(seen)
    if cache is not None:
        for v in out:
            cache[v] = out
    return out


CLASS_CACHE: dict[str, frozenset[str]] = {}


def cls(word: str) -> frozenset[str]:
    return word_class(word, RULES, CLASS_CACHE)


def lemma1_holds(codes: list[str], most: int = 3) -> tuple[bool, int]:
    """Lemma 1 for all products of at most `most` code words, with or without g in front, and every proper beginning behind."""
    length = len(codes[0])
    code_set = set(codes)
    tails = sorted({w[:k] for w in codes for k in range(length)})
    cases = 0
    for count in range(most + 1):
        for factors in product(codes, repeat=count):
            body = "".join(factors)
            for front in ("", "g"):
                starts = {len(front) + length * j: factors[j] for j in range(count)}
                for tail in tails:
                    word = front + body + tail
                    cases += 1
                    for k in range(len(word) - length + 1):
                        piece = word[k : k + length]
                        if piece in code_set and starts.get(k) != piece:
                            return False, cases
    return True, cases


def lemma3_list(n: int, P: str = p, Q: str = q, A: str = a, B: str = b, T: str = t, S: str = s, C: str = c) -> set[str]:
    out = {P + T * n + S, Q + T * n + S}
    for i in range(n + 1):
        for y in (A, B):
            out.add("g" + C + T * i + y + T * (n - i) + S)
    return out


def lemma3_holds(n: int, rules: list[tuple[str, str]]) -> bool:
    try:
        return word_class(left(n), rules) == lemma3_list(n)
    except TooLarge:
        return False


def decompositions(one: str, two: str, with_trivial: bool = False):
    """All (alpha, w, w', beta) with one = alpha w beta and two = alpha w' beta, alpha and beta not both empty."""
    before = 0
    while before < min(len(one), len(two)) and one[before] == two[before]:
        before += 1
    after = 0
    while after < min(len(one), len(two)) and one[len(one) - 1 - after] == two[len(two) - 1 - after]:
        after += 1
    for i in range(before + 1):
        for j in range(after + 1):
            if i + j > min(len(one), len(two)) or (i + j == 0 and not with_trivial):
                continue
            yield one[:i], one[i : len(one) - j], two[i : len(two) - j], one[len(one) - j :]


def lemma4_holds(n: int, rules: list[tuple[str, str]], cache: dict | None) -> tuple[bool, int]:
    cases = 0
    for _alpha, w, w2, _beta in decompositions(left(n), right(n)):
        cases += 1
        try:
            if w2 in word_class(w, rules, cache):
                return False, cases
        except TooLarge:
            return False, cases
    return True, cases


def part_a() -> None:
    section("A. words")
    check("code words: seven different words of length 12", len(set(CODE)) == 7 and all(len(w) == 12 for w in CODE))
    check(
        "code words begin with ff, end with g, and have ff nowhere else",
        all(w.startswith("ff") and w.endswith("g") and w.find("ff", 1) < 0 for w in CODE),
    )
    ok, cases = lemma1_holds(CODE)
    check("Lemma 1: code words occur only as the factors (products of <= 3, g in front, proper beginning behind)", ok, cases)

    # the record of the folder is the example of the text
    path = Path("problems") / "p_compatible_finite_basis" / "result.json"
    try:
        record = json.loads(path.read_text())
    except (OSError, ValueError) as error:
        record = None
        check("the recorded result.json can be read", False, detail=str(error))
    if record is not None:
        check("record: the five identities are the five rules of the text", record.get("identities") == [list(r) for r in RULES])
        cons = record.get("consequences")
        check("record: the consequences are I_0, ..., I_8", cons == [[left(n), right(n)] for n in range(9)])
        changed = json.loads(json.dumps(record))
        changed["identities"][2][1] = t + b
        noticed("record with the third identity changed to a t = t b", changed["identities"] != [list(r) for r in RULES])

    # Lemma 3, n <= 12
    for n in range(13):
        members = cls(left(n))
        check(f"Lemma 3, n = {n}: the class of p t^n s is the list of the text ({2 * n + 4} words)", members == lemma3_list(n), len(members))
        check(f"Lemma 3, n = {n}: p t^n s and q t^n s are the only words of the class that begin with f", {w for w in members if w[0] == "f"} == {left(n), right(n)})
    # Lemma 4, n <= 8, every decomposition; and the intermediate statements of its proof
    for n in range(9):
        ok, cases = lemma4_holds(n, RULES, CLASS_CACHE)
        check(f"Lemma 4, n = {n}: w ~ w' for no decomposition with alpha, beta not both empty", ok, cases)
        fine = True
        cases = 0
        for alpha, w, w2, beta in decompositions(left(n), right(n)):
            cases += 1
            if alpha:  # the proof: no rule applies to w
                fine = fine and cls(w) == {w} and w != w2
            else:  # alpha empty, beta not: w = p T with T = t^i r
                tail = w[12:]
                i = len(tail) // 12
                r = tail[12 * i :]
                want = {w} | {"g" + c + t * j + a + t * (i - j) + r for j in range(i + 1)} if len(w) >= 12 else {w}
                fine = fine and cls(w) == want and w2 not in want
        check(f"Lemma 4, n = {n}: the classes named in its proof", fine, cases)
    check("the trivial decomposition is excluded for a reason: p t^n s ~ q t^n s", all(right(n) in cls(left(n)) for n in range(9)), 9)

    # all words up to length 13
    count = 0
    fine = True
    for length in range(14):
        for letters in product("fg", repeat=length):
            w = "".join(letters)
            count += 1
            members = word_class(w, RULES)
            if p in w or q in w:
                fine = fine and len(members) > 1 and "" not in members
            else:
                fine = fine and members == {w}
    check("all words of length <= 13: a class has more than one word exactly if the word contains p or q; none contains the empty word", fine, count)

    # code words as letters: words over {P,Q,A,B,T,S,C,G} of length <= 4, classes computed on letters and on {f,g}.
    # Every code word ends with g, so on f, g the side g c a also occurs behind a code word. Such classes are left out and counted.
    letters = "PQABTSCG"
    spell = dict(zip(letters, CODE + ["g"]))
    letter_rules = [("P", "GCA"), ("Q", "GCB"), ("AT", "TA"), ("BT", "TB"), ("AS", "BS")]
    count = 0
    left_out = 0
    fine = True
    for length in range(1, 5):
        for word in product(letters, repeat=length):
            w = "".join(word)
            members = word_class(w, letter_rules)
            if any(v[k] != "G" and v[k + 1] == "C" and v[k + 2] in "AB" for v in members for k in range(len(v) - 2)):
                left_out += 1
                continue
            count += 1
            high = {"".join(spell[x] for x in v) for v in members}
            fine = fine and high == word_class("".join(spell[x] for x in w), RULES)
    check(f"words of <= 4 code words and letters g: the class is the same on code letters and on f, g ({left_out} classes with a code word before c a or c b left out)", fine, count)


# ----------------------------------------------------------------------------------------------------------------------
# B. All small algebras with two unary operations
# ----------------------------------------------------------------------------------------------------------------------


def comp(x: tuple[int, ...], y: tuple[int, ...]) -> tuple[int, ...]:
    """x after y."""
    return tuple([x[i] for i in y])


def word_map(w: str, F: tuple[int, ...], G: tuple[int, ...]) -> tuple[int, ...]:
    """The map of the term w(x): first letter outermost."""
    m = tuple(range(len(F)))
    for letter in reversed(w):
        m = comp(F if letter == "f" else G, m)
    return m


def part_b() -> None:
    section("B. all algebras with two unary operations on <= 4 elements")
    total = 0
    in_k = 0
    fine = True
    refutes_f_eq_g = 0
    drop_first_noticed = 0
    for size in range(1, 5):
        maps = list(product(range(size), repeat=size))
        ident = tuple(range(size))
        for F in maps:
            FF = comp(F, F)
            for G in maps:
                total += 1
                powers = [ident]
                for _ in range(8):
                    powers.append(comp(G, powers[-1]))
                cw = [comp(FF, comp(powers[i], comp(F, powers[9 - i]))) for i in range(1, 8)]
                P, Q, A, B, T, S, C = cw
                sat = [P == comp(G, comp(C, A)), Q == comp(G, comp(C, B)), comp(A, T) == comp(T, A), comp(B, T) == comp(T, B), comp(A, S) == comp(B, S)]
                if all(sat):
                    in_k += 1
                    tail = S
                    for _n in range(9):
                        if comp(P, tail) != comp(Q, tail):
                            fine = False
                        tail = comp(T, tail)
                    if F != G:
                        refutes_f_eq_g += 1
                elif sat[1:] == [True] * 4 and size <= 3:
                    if comp(P, S) != comp(Q, S) or comp(P, comp(T, S)) != comp(Q, comp(T, S)):
                        drop_first_noticed += 1
        if size == 3:
            # the code-word shortcut against the plain definition, on all algebras with 3 elements
            same = True
            for F in maps:
                for G in maps[::5]:
                    same = same and word_map(p, F, G) == comp(comp(F, F), comp(G, comp(F, word_map("g" * 8, F, G))))
            check("the map of a code word, by the plain definition and by powers", same, len(maps) * len(maps[::5]))
    check(f"every algebra with <= 4 elements that satisfies the five identities satisfies I_0, ..., I_8 ({in_k} of {total} algebras are in K)", fine and in_k > 0, total)
    noticed("f(x) = g(x) as a consequence of the five identities (refuted by small algebras of K)", refutes_f_eq_g > 0)
    noticed("the first identity p = g c a left out (I_0 or I_1 then fails in an algebra with <= 3 elements)", drop_first_noticed > 0)


# ----------------------------------------------------------------------------------------------------------------------
# C. Finite separating algebras
# ----------------------------------------------------------------------------------------------------------------------


def closed_set(seeds: set[str]) -> set[str]:
    """The least set of words that contains the seeds and is closed under ~ and under removing the first letter."""
    D: set[str] = set()
    stack = list(seeds)
    while stack:
        w = stack.pop()
        if w in D:
            continue
        for v in cls(w):
            if v not in D:
                D.add(v)
                if v:
                    stack.append(v[1:])
    return D


def quotient_algebra(D: set[str], block_of) -> tuple[dict[str, int], dict[str, list[int]], bool]:
    """Elements: the blocks of D (given by block_of) and one more element, the sink. h . [w] = [h w] if h w is in D, else the sink.

    Returns the index of each word, the two tables, and whether the tables do not depend on the chosen word.
    """
    names: dict[object, int] = {}
    index: dict[str, int] = {}
    for w in sorted(D, key=lambda v: (len(v), v)):
        index[w] = names.setdefault(block_of(w), len(names))
    sink = len(names)
    tables = {h: [-1] * (sink + 1) for h in "fg"}
    well = True
    for w in D:
        for h in "fg":
            target = index.get(h + w, sink)
            if tables[h][index[w]] not in (-1, target):
                well = False
            tables[h][index[w]] = target
    for h in "fg":
        tables[h][sink] = sink
    return index, tables, well


def act(w: str, tables: dict[str, list[int]], element: int) -> int:
    for letter in reversed(w):
        element = tables[letter][element]
    return element


def holds(u: str, v: str, tables: dict[str, list[int]]) -> bool:
    return all(act(u, tables, e) == act(v, tables, e) for e in range(len(tables["f"])))


def ex_algebra(n: int):
    """The algebra for K_Ex without I_n: words of D modulo 'equal in K, same first letter, and not the pair of I_n'."""
    D = closed_set({left(n), right(n)})
    L, R = left(n), right(n)

    def block_of(w: str):
        if w == L:
            return "L"
        if w == R:
            return "R"
        return (cls(w), w[:1])

    return D, quotient_algebra(D, block_of)


def part_c() -> None:
    section("C. finite separating algebras")
    # C1: K itself. Words of D modulo ~, for D generated by all factors of p t^n s and q t^n s.
    for n in (0, 1):
        seeds = {w[i:j] for w in (left(n), right(n)) for i in range(len(w) + 1) for j in range(i, len(w) + 1)}
        D = closed_set(seeds)
        index, tables, well = quotient_algebra(D, cls)
        size = len(tables["f"])
        check(f"C1, n = {n}: the algebra of classes ({size} elements, from {len(D)} words) is well defined", well, 2 * len(D))
        check(f"C1, n = {n}: it satisfies the five identities", all(holds(u, v, tables) for u, v in RULES), 5 * size)
        check(f"C1, n = {n}: it satisfies I_n", holds(left(n), right(n), tables), size)
        start = index[""]
        pairs = list(decompositions(left(n), right(n)))
        check(
            f"C1, n = {n}: it satisfies w = w' for no decomposition of Lemma 4",
            all(act(w, tables, start) != act(w2, tables, start) for _a, w, w2, _b in pairs),
            len(pairs),
        )
        if n == 0:
            noticed("p = q as an identity of K (fails in the algebra of classes)", not holds(p, q, tables))
            noticed("a = b as an identity of K (fails in the algebra of classes)", not holds(a, b, tables))
    # C2: K_Ex without I_n.
    compatible = [(h + u, h + v) for u, v in RULES[:2] for h in "fg"] + RULES[2:]
    for n in range(4):
        D, (index, tables, well) = ex_algebra(n)
        size = len(tables["f"])
        check(f"C2, n = {n}: the algebra ({size} elements, from {len(D)} words) is well defined", well, 2 * len(D))
        check(f"C2, n = {n}: I_n fails in it", not holds(left(n), right(n), tables))
        check(f"C2, n = {n}: I_m holds in it for every m <= 8 other than n", all(holds(left(m), right(m), tables) for m in range(9) if m != n), 8 * size)
        check(f"C2, n = {n}: h p = h g c a, h q = h g c b for h = f, g, and the last three identities hold in it", all(holds(u, v, tables) for u, v in compatible), 7 * size)
        check(f"C2, n = {n}: p = g c a fails in it, so it is not in K", not holds(*RULES[0], tables))
        # every externally compatible identity of K between words of D, other than I_n
        maps: dict[str, tuple[int, ...]] = {"": tuple(range(size))}
        for w in sorted(D, key=len):
            if w:
                maps[w] = comp(tuple(tables[w[0]]), maps[w[1:]])
        groups: dict[object, set[tuple[int, ...]]] = {}
        pairs = 0
        for w in D:
            if w in (left(n), right(n)):
                continue
            key = (cls(w), w[:1])
            groups.setdefault(key, set()).add(maps[w])
            pairs += 1
        check(f"C2, n = {n}: every externally compatible identity of K between two words of D other than I_n holds in it", all(len(g) == 1 for g in groups.values()), pairs)
        if n == 1:
            # one value of the table changed: f . [f g f g^8 t s] becomes [q t s] in place of [p t s]
            bad = {h: list(tables[h]) for h in "fg"}
            bad["f"][index[left(n)[1:]]] = index[right(n)]
            noticed("the algebra for K_Ex without I_1 with one value of f changed (I_1 then holds)", holds(left(n), right(n), bad))


# ----------------------------------------------------------------------------------------------------------------------
# D. Theorem 1 (a) in types with unary symbols and constants
# ----------------------------------------------------------------------------------------------------------------------

VARS = "xy"


class UnaryType:
    """Unary symbols (all in the block N), constants in N, and blocks of constants outside N. Terms are (word, leaf)."""

    def __init__(self, unary: str, n_constants: str, other_blocks: list[str], longest: int) -> None:
        self.unary = unary
        self.n_constants = n_constants
        self.outside = "".join(other_blocks)
        self.constants = n_constants + self.outside
        self.block = {h: "N" for h in unary + n_constants}
        for blk in other_blocks:
            for x in blk:
                self.block[x] = blk
        words = [""]
        for length in range(1, longest + 1):
            words += ["".join(x) for x in product(unary, repeat=length)]
        self.universe = [(w, e) for w in words for e in VARS + self.constants]
        self.number = {term: i for i, term in enumerate(self.universe)}
        self.by_prefix: dict[str, list[int]] = {}
        for i, (w, _e) in enumerate(self.universe):
            for k in range(len(w) + 1):
                self.by_prefix.setdefault(w[:k], []).append(i)

    def outer(self, term: tuple[str, str]):
        w, e = term
        if w:
            return w[0]
        return e if e in self.constants else None

    def in_n(self, term: tuple[str, str]) -> bool:
        o = self.outer(term)
        return o is not None and self.block[o] == "N"

    def compatible(self, one: tuple[str, str], two: tuple[str, str]) -> bool:
        o1, o2 = self.outer(one), self.outer(two)
        if o1 is None or o2 is None:
            return one == two
        return self.block[o1] == self.block[o2]

    def closure(self, identities: list[tuple[tuple[str, str], tuple[str, str]]]) -> list[int]:
        """Components of the universe under single replacement steps that stay inside the universe."""
        parent = list(range(len(self.universe)))

        def find(i: int) -> int:
            while parent[i] != i:
                parent[i] = parent[parent[i]]
                i = parent[i]
            return i

        both = identities + [(r, l) for l, r in identities]
        for number, (w, e) in enumerate(self.universe):
            for (lw, le), (rw, re) in both:
                for i in range(len(w) + 1):
                    sub = w[i:]
                    if le in VARS:
                        if not sub.startswith(lw):
                            continue
                        rest = sub[len(lw) :]
                    else:
                        if sub != lw or e != le:
                            continue
                        rest = ""
                    if re not in VARS:
                        targets = [self.number.get((w[:i] + rw, re))]
                    elif le in VARS and re == le:
                        targets = [self.number.get((w[:i] + rw + rest, e))]
                    else:  # a variable that occurs on one side only: every term may be put for it
                        targets = self.by_prefix.get(w[:i] + rw, [])
                    for target in targets:
                        if target is not None:
                            x, y = find(number), find(target)
                            if x != y:
                                parent[x] = y
        return [find(i) for i in range(len(self.universe))]


def star(ty: UnaryType, basis, comp_b: list[int], leave_out: int = 0):
    """The set B* of section 2 of the text, for a basis of a non-trivial variety. 'holds in K' is read off comp_b."""

    def same(one, two) -> bool:
        return comp_b[ty.number[one]] == comp_b[ty.number[two]]

    both = basis + [(r, l) for l, r in basis]
    out = []
    if leave_out != 1:
        for (lw, le), (rw, re) in both:
            for h in ty.unary:
                out.append(((h + lw, le), (h + rw, re)))
    if leave_out != 2:
        for l, r in both:
            lo, ro = ty.outer(l), ty.outer(r)
            if (lo is None and ro is None and l == r) or (lo is not None and ro is not None and ty.block[lo] == ty.block[ro]):
                out.append((l, r))
    from_variable = [rw for (lw, le), (rw, re) in both if lw == "" and le in VARS and ty.in_n((rw, re))]
    for (lw, le), (rw, re) in both:
        if lw == "" and le in VARS and ty.in_n((rw, re)):
            assert re == le and rw, "x = r with x not in r: the variety is trivial"
    if leave_out != 3:
        for rw in from_variable:
            for h in ty.unary:
                out.append(((h, "x"), (rw + h, "x")))
            for h in ty.n_constants:
                out.append((("", h), (rw, h)))
    if leave_out != 4:
        S = {}
        for k in ty.outside:
            S[k] = {(rw, "x" if re in VARS else re) for (lw, le), (rw, re) in both if (lw, le) == ("", k) and ty.in_n((rw, re))}
            S[k] |= {(rw, k) for rw in from_variable}
        for k1 in ty.outside:
            for k2 in ty.outside:
                if same(("", k1), ("", k2)):
                    for rho in S[k1]:
                        for rho2 in S[k2]:
                            out.append((rho, (rho2[0], "y" if rho2[1] in VARS else rho2[1])))
    if leave_out != 5:
        for rw in from_variable:
            for rw2 in from_variable:
                out.append(((rw, "x"), (rw2, "x")))
    if leave_out != 6:
        for k1 in ty.constants:
            for k2 in ty.constants:
                if k1 != k2 and ty.block[k1] == ty.block[k2] and same(("", k1), ("", k2)):
                    out.append((("", k1), ("", k2)))
    return out


def identity_is_compatible(ty: UnaryType, l, r) -> bool:
    lo, ro = ty.outer(l), ty.outer(r)
    if lo is None or ro is None:
        return l == r
    return ty.block[lo] == ty.block[ro]


def theorem_1a_on(ty: UnaryType, big: UnaryType, basis, leave_out: int = 0) -> tuple[str, int]:
    """Returns ('trivial' | 'ok' | 'bad', number of pairs of terms compared).

    Derivations are bounded: all their terms lie in the universe of ty (words up to some length). The replacement of section 2
    of the text uses only terms of the given derivation, so within the same bound
        (B-derivable and P-compatible) implies B*-derivable.
    In the other direction a step by an identity 4 or 6 stands for a derivation of c = d under a context, which may be twice as
    long; so B*-derivable must imply P-compatible and B-derivable in the universe of `big`, whose words are twice as long.
    """
    comp_b = ty.closure(basis)
    size = len(ty.universe)
    pairs = size * (size - 1) // 2
    if comp_b[ty.number[("", "x")]] == comp_b[ty.number[("", "y")]]:
        # the trivial variety: the identities h(x) = h'(y) with h, h' in one block
        heads = [((h, "x") if h in ty.unary else ("", h)) for h in ty.unary + ty.constants]
        trivial = [(u, (v[0], "y" if v[1] in VARS else v[1])) for u in heads for v in heads if ty.block[ty.outer(u)] == ty.block[ty.outer(v)]]
        comp_t = ty.closure(trivial)
        for i in range(size):
            for j in range(i):
                if (comp_t[i] == comp_t[j]) != ty.compatible(ty.universe[i], ty.universe[j]):
                    return "bad", pairs
        return "trivial", pairs
    try:
        bstar = star(ty, basis, comp_b, leave_out)
    except AssertionError:
        return "bad", pairs
    if not all(identity_is_compatible(ty, l, r) for l, r in bstar):
        return "bad", pairs
    comp_s = ty.closure(bstar)
    comp_big = big.closure(basis)
    in_big = [comp_big[big.number[term]] for term in ty.universe]
    for i in range(size):
        for j in range(i):
            compatible = ty.compatible(ty.universe[i], ty.universe[j])
            if comp_b[i] == comp_b[j] and compatible and comp_s[i] != comp_s[j]:
                return "bad", pairs
            if comp_s[i] == comp_s[j] and not (compatible and in_big[i] == in_big[j]):
                return "bad", pairs
    return "ok", pairs


def random_basis(ty: UnaryType, rng: Rng):
    basis = []
    for _ in range(1 + rng.below(3)):
        sides = []
        for which in range(2):
            w = "".join(ty.unary[rng.below(len(ty.unary))] for _ in range(rng.below(3)))
            pool = ("x" if which == 0 else "xy") + ty.constants
            sides.append((w, pool[rng.below(len(pool))]))
        if sides[0] != sides[1]:
            basis.append((sides[0], sides[1]))
    return basis


def part_d() -> None:
    section("D. Theorem 1 (a): B* of the text against bounded derivations, unary symbols and constants")
    types = [
        ("h", "", ["c", "d"], 6),
        ("h", "", ["cd"], 6),
        ("h", "c", ["d"], 6),
        ("h", "cd", [], 6),
        ("hk", "", ["c", "d"], 3),
        ("hk", "", ["cd"], 3),
        ("hk", "c", ["d"], 3),
        ("hk", "cd", [], 3),
        ("hk", "", [], 3),
    ]
    rng = Rng(20261228)
    for unary, n_const, others, longest in types:
        ty = UnaryType(unary, n_const, others, longest)
        big = UnaryType(unary, n_const, others, 2 * longest)
        counts = {"ok": 0, "trivial": 0, "bad": 0}
        cases = 0
        for _ in range(90):
            basis = random_basis(ty, rng)
            if not basis:
                continue
            verdict, pairs = theorem_1a_on(ty, big, basis)
            counts[verdict] += 1
            cases += pairs
        name = f"N = {{{','.join(unary + n_const)}}}" + "".join(f", {{{','.join(o)}}}" for o in others)
        check(f"Theorem 1 (a), {name}: B* gives exactly the P-compatible identities of K ({counts['ok']} bases, {counts['trivial']} trivial)", counts["bad"] == 0 and counts["ok"] >= 20, cases)
    # fixed bases, and the same with one family of B* left out
    ty = UnaryType("hk", "", ["c", "d"], 3)
    big = UnaryType("hk", "", ["c", "d"], 6)
    through_constant = [(("h", "x"), ("", "c")), (("k", "x"), ("", "c"))]
    involution = [(("", "x"), ("hh", "x"))]
    two_constants = [(("h", "x"), ("", "c")), (("h", "x"), ("", "d"))]
    check("Theorem 1 (a): h(x) = c, k(x) = c", theorem_1a_on(ty, big, through_constant)[0] == "ok")
    check("Theorem 1 (a): x = h(h(x))", theorem_1a_on(ty, big, involution)[0] == "ok")
    noticed("B* without the identities 1 (x = h(h(x)))", theorem_1a_on(ty, big, involution, leave_out=1)[0] == "bad")
    noticed("B* without the identities 3 (x = h(h(x)))", theorem_1a_on(ty, big, involution, leave_out=3)[0] == "bad")
    noticed("B* without the identities 4 (h(x) = c, k(x) = c)", theorem_1a_on(ty, big, through_constant, leave_out=4)[0] == "bad")
    ty2 = UnaryType("hk", "", ["cd"], 3)
    big2 = UnaryType("hk", "", ["cd"], 6)
    check("Theorem 1 (a): h(x) = c, h(x) = d, constants in one block", theorem_1a_on(ty2, big2, two_constants)[0] == "ok")
    noticed("B* without the identities 6 (h(x) = c, h(x) = d, constants in one block)", theorem_1a_on(ty2, big2, two_constants, leave_out=6)[0] == "bad")
    # a type with constants only: finitely many identities, nothing to prove; the P-compatible ones are x = x and c = d in one block
    ty3 = UnaryType("", "", ["cd", "e"], 0)
    comp_b = ty3.closure([(("", "c"), ("", "d")), (("", "d"), ("", "e"))])
    wanted = [(("", "c"), ("", "d"))]
    comp_w = ty3.closure(wanted)
    fine = all(
        (comp_w[i] == comp_w[j]) == (comp_b[i] == comp_b[j] and ty3.compatible(ty3.universe[i], ty3.universe[j]))
        for i in range(len(ty3.universe))
        for j in range(i)
    )
    check("constants only, c = d = e with blocks {c,d}, {e}: the P-compatible identities are those of c = d", fine)


# D2. Section 2 with a binary symbol: the basis x = h(x, z), one block. Terms: a variable is a string, h(s, t) is ("h", s, t).


def match(pattern, term, sub: dict) -> bool:
    if isinstance(pattern, str):
        if pattern in sub:
            return sub[pattern] == term
        sub[pattern] = term
        return True
    if isinstance(term, str) or pattern[0] != term[0] or len(pattern) != len(term):
        return False
    return all(match(x, y, sub) for x, y in zip(pattern[1:], term[1:]))


def places(term):
    yield ()
    if not isinstance(term, str):
        for i in range(1, len(term)):
            for rest in places(term[i]):
                yield (i,) + rest


def at(term, place):
    for i in place:
        term = term[i]
    return term


def put(term, place, new):
    if not place:
        return new
    return term[: place[0]] + (put(term[place[0]], place[1:], new),) + term[place[0] + 1 :]


def one_step(one, two, identities) -> bool:
    """Does `two` come from `one` by replacing one subterm l^sigma by r^sigma, for l = r or r = l among the identities?"""
    for x, y in identities:
        for l, r in ((x, y), (y, x)):
            for place in places(one):
                if place not in set(places(two)):
                    continue
                sub: dict = {}
                if match(l, at(one, place), sub) and put(one, place, at(two, place)) == two and match(r, at(two, place), sub):
                    return True
    return False


def part_d2() -> None:
    section("D2. section 2 with a binary symbol: the basis x = h(x, z)")
    H = lambda u, v: ("h", u, v)
    basis = [("x", H("x", "z"))]
    one, two = H("y", "a"), H("y", "b")  # a and b stand for any two terms
    check("h(y, a) = h(y, b) holds in K: h(y, a) -> y -> h(y, b), a run outside N", one_step(one, "y", basis) and one_step("y", two, basis))
    family1 = [(H("z1", "x"), H("z1", H("x", "z"))), (H("x", "z1"), H(H("x", "z"), "z1"))]
    family3 = [(H("z1", "z2"), H(H("z1", "z2"), "z"))]
    family5_as_printed = [(H("y", "z"), H("y", "z"))]  # S_y has the one member h(y, z)
    family5_with_copy = [(H("y", "z"), H("y", "w"))]
    check(
        "finding: with one member rho of S_y used twice, the step from h(y, a) to h(y, b) is not one step by an identity 5 as printed (rho = rho), nor by any identity of B*",
        not one_step(one, two, family5_as_printed) and not one_step(one, two, family1 + family3 + family5_as_printed),
    )
    check("it is one step by rho = rho' for a copy rho' of rho with new variables", one_step(one, two, family5_with_copy))
    middle = H(H("y", "a"), "b")
    check("and it follows from the identities 3 and 1 in two steps, as the remark after the proof says", one_step(one, middle, family3) and one_step(middle, two, family1))
    noticed("a step that is none: h(y, a) -> h(a, y)", not one_step(one, H("a", "y"), family1 + family3 + family5_with_copy + basis))
    # the order of 'rename' and 'put y for x' in S_y: for x = h(x, y) the term h(y, y) has too few instances
    sub: dict = {"y": "y"}
    check("S_y for x = h(x, y): h(y, q) is an instance of h(y, z) that fixes y, but not of h(y, y)", match(H("y", "z"), H("y", "q"), dict(sub)) and not match(H("y", "y"), H("y", "q"), dict(sub)))


# ----------------------------------------------------------------------------------------------------------------------
# E. The algebra A with 330 elements
# ----------------------------------------------------------------------------------------------------------------------

LOW, MID, TOP = 0, 1, 2
CHAIN = (LOW, MID, TOP)
A_ELEMENTS = (
    [("l", v) for v in CHAIN]
    + [("p", v) for v in CHAIN]
    + [("q",) + e for e in product(CHAIN, repeat=5)]
    + [("s",) + e for e in product(CHAIN, repeat=4)]
)
ZERO = ("l", LOW)
ONE = ("l", TOP)


def pi(u) -> int:
    return u[1]


def join(u, v):
    return ("l", max(pi(u), pi(v)))


def meet(u, v):
    return ("l", min(pi(u), pi(v)))


def op_g(u1, u2, u3, u4, u5):
    return ("q", pi(u1), pi(u2), pi(u3), pi(u4), pi(u5))


def op_f(u1, u2, u3, u4, u5):
    x, y, z, w, e = pi(u1), pi(u2), pi(u3), pi(u4), pi(u5)
    if e == LOW:
        return ("q", x, y, z, w, min(x, y))
    if e == TOP:
        return ("q", x, y, z, w, min(x, y, max(z, w)))
    return ("s", x, y, z, w)


def op_f_one_value_changed(u1, u2, u3, u4, u5):
    if (pi(u1), pi(u2), pi(u3), pi(u4), pi(u5)) == (TOP, TOP, LOW, LOW, TOP):
        return ("q", TOP, TOP, LOW, LOW, TOP)
    return op_f(u1, u2, u3, u4, u5)


def op_f_middle_as_zero(u1, u2, u3, u4, u5):
    x, y, z, w, e = pi(u1), pi(u2), pi(u3), pi(u4), pi(u5)
    if e == TOP:
        return ("q", x, y, z, w, min(x, y, max(z, w)))
    return ("q", x, y, z, w, min(x, y))


def bar(u):
    return join(u, u)


REPS = [("l", v) for v in CHAIN] + [("p", v) for v in CHAIN] + [("q", v, TOP, LOW, MID, v) for v in CHAIN] + [("s", v, LOW, MID, TOP) for v in CHAIN]


def monotone_maps(n: int) -> list[tuple[int, ...]]:
    """D(n) as the monotone maps {0,1}^n -> {0,1}; the table is indexed by the set of coordinates that are 1 (as bits)."""
    out = [(0,), (1,)]
    for _ in range(n):
        out = [lo + hi for lo in out for hi in out if all(x <= y for x, y in zip(lo, hi))]
    return out


BITS = {n: [[i for i in range(n) if mask >> i & 1] for mask in range(1 << n)] for n in range(6)}


def value(d: tuple[int, ...], vals: tuple[int, ...]) -> int:
    """The element d of D(n) as a lattice term (join of the meets of its true points), at a point of the chain."""
    best = LOW
    bits = BITS[len(vals)]
    for mask, bit in enumerate(d):
        if bit:
            best = max(best, min([vals[i] for i in bits[mask]], default=TOP))
    return best


def d_join(d, e):
    return tuple(max(x, y) for x, y in zip(d, e))


def d_meet(d, e):
    return tuple(min(x, y) for x, y in zip(d, e))


def d_var(n: int, i: int):
    return tuple(mask >> i & 1 for mask in range(1 << n))


def evaluate(term, env, f=op_f):
    kind = term[0]
    if kind == "v":
        return env[term[1]]
    if kind == "0":
        return ZERO
    if kind == "1":
        return ONE
    args = [evaluate(x, env, f) for x in term[1:]]
    if kind == "j":
        return join(*args)
    if kind == "m":
        return meet(*args)
    if kind == "g":
        return op_g(*args)
    return f(*args)


def normal_form(term, n: int, zero_case_with_join: bool = False):
    """The normal form of Lemma 5 and bar(term) as an element of D(n), by the induction of its proof."""
    kind = term[0]
    if kind == "v":
        return ("v", term[1]), d_var(n, term[1])
    if kind == "0":
        d = (0,) * (1 << n)
        return ("d", d), d
    if kind == "1":
        d = (1,) * (1 << n)
        return ("d", d), d
    bars = [normal_form(x, n, zero_case_with_join)[1] for x in term[1:]]
    if kind == "j":
        d = d_join(*bars)
        return ("d", d), d
    if kind == "m":
        d = d_meet(*bars)
        return ("d", d), d
    if kind == "g":
        return ("g", *bars), bars[0]
    d1, d2, d3, d4, e = bars
    if e == (0,) * (1 << n):
        last = d_meet(d_meet(d1, d2), d_join(d3, d4)) if zero_case_with_join else d_meet(d1, d2)
        return ("g", d1, d2, d3, d4, last), d1
    if e == (1,) * (1 << n):
        return ("g", d1, d2, d3, d4, d_meet(d_meet(d1, d2), d_join(d3, d4))), d1
    return ("f", *bars), d1


def evaluate_form(form, env, f=op_f):
    kind = form[0]
    if kind == "v":
        return env[form[1]]
    vals = tuple(pi(u) for u in env)
    if kind == "d":
        return ("l", value(form[1], vals))
    args = [("l", value(d, vals)) for d in form[1:]]
    return op_g(*args) if kind == "g" else f(*args)


def lemma6_holds(n: int, f=op_f) -> tuple[bool, int]:
    """All normal forms in n variables are different maps on A (tested at the values in L and L')."""
    points = list(product(REPS[:6], repeat=n))
    D = monotone_maps(n)
    consts = {(0,) * (1 << n), (1,) * (1 << n)}
    table = {d: [("l", value(d, tuple(pi(u) for u in pt))) for pt in points] for d in D}
    seen: set[tuple] = set()
    count = 0

    def add(signature: tuple) -> bool:
        nonlocal count
        count += 1
        if signature in seen:
            return False
        seen.add(signature)
        return True

    for i in range(n):
        if not add(tuple(pt[i] for pt in points)):
            return False, count
    for d in D:
        if not add(tuple(table[d])):
            return False, count
    for ds in product(D, repeat=5):
        if not add(tuple(op_g(*[table[d][k] for d in ds]) for k in range(len(points)))):
            return False, count
        if ds[4] not in consts:
            if not add(tuple(f(*[table[d][k] for d in ds]) for k in range(len(points)))):
                return False, count
    return True, count


def phi(S: frozenset, M: int, wrong: bool = False) -> tuple[int, int, int, int]:
    """The map of Lemma 7. Coordinates: ('a', i) and ('b', j)."""
    if not S:
        return (0, 0, 0, 0)
    kinds = {x[0] for x in S}
    if kinds == {"a"}:
        return (1, 0, 0, 0)
    if kinds == {"b"}:
        return (0, 1, 0, 0)
    if len(S) == 2:
        (k1, i1), (k2, i2) = sorted(S)
        return (1, 1, 1, 0) if (i1 == i2 or wrong) else (1, 1, 0, 1)
    return (1, 1, 1, 1)


def leq(x: tuple[int, ...], y: tuple[int, ...]) -> bool:
    return all(u <= v for u, v in zip(x, y))


def factorisation_exists(N: int, M: int, wrong: bool = False) -> tuple[bool, int]:
    """Is there a monotone psi on the points with at most two coordinates 1 (one a, one b), and a monotone phi' on {0,1}^N
    that avoids 1100, with phi = phi' o psi there? If not, phi is not phi' o psi on the whole cube either."""
    cube = list(product((0, 1), repeat=N))
    tried = 0
    components = monotone_maps(N)  # a monotone map {0,1}^N -> {0,1}^4 is four elements of D(N)
    order = [tuple(z[i] for i in range(N)) for z in cube]
    position = {z: sum(z[i] << i for i in range(N)) for z in order}
    for four in product(components, repeat=4):
        image = {z: tuple(comp_[position[z]] for comp_ in four) for z in order}
        if (1, 1, 0, 0) in image.values():
            continue
        spots_a = [z for z in order if image[z] == (1, 0, 0, 0)]
        spots_b = [z for z in order if image[z] == (0, 1, 0, 0)]
        if not spots_a or not spots_b:
            continue
        # which pairs (za, zb) admit a point above both with value 1110, or with value 1101
        can = {}
        for za in spots_a:
            for zb in spots_b:
                up = tuple(max(u, v) for u, v in zip(za, zb))
                above = {image[z] for z in order if leq(up, z)}
                can[za, zb] = above
        for psi_a in product(spots_a, repeat=M):
            for psi_b in product(spots_b, repeat=M):
                tried += 1
                if all(phi(frozenset({("a", i), ("b", j)}), M, wrong) in can[psi_a[i], psi_b[j]] for i in range(M) for j in range(M)):
                    return True, tried
    return False, tried


def largest_m(N: int, limit: int) -> tuple[int, int]:
    """The largest M <= limit for which phi (for this M) is phi' o psi on the points with at most two coordinates 1, with
    psi monotone into {0,1}^N and phi' monotone on {0,1}^N avoiding 1100. The points {a_i}, {b_i}, {a_i, b_i} are placed one
    index at a time. A factorisation for M restricts to one for every smaller M, so none exists above the value returned."""
    cube = list(product((0, 1), repeat=N))
    position = {z: sum(z[i] << i for i in range(N)) for z in cube}
    above = {z: [y for y in cube if leq(z, y)] for z in cube}
    components = monotone_maps(N)
    best = 0
    tried = 0
    for c1 in components:
        for c2 in components:
            if not any((c1[position[z]], c2[position[z]]) == (1, 0) for z in cube) or not any((c1[position[z]], c2[position[z]]) == (0, 1) for z in cube):
                continue
            for c3 in components:
                for c4 in components:
                    image = {z: (c1[position[z]], c2[position[z]], c3[position[z]], c4[position[z]]) for z in cube}
                    if (1, 1, 0, 0) in image.values():
                        continue
                    spots_a = [z for z in cube if image[z] == (1, 0, 0, 0)]
                    spots_b = [z for z in cube if image[z] == (0, 1, 0, 0)]
                    if not spots_a or not spots_b:
                        continue
                    tried += 1
                    can = {(za, zb): {image[y] for y in above[tuple(max(u, v) for u, v in zip(za, zb))]} for za in spots_a for zb in spots_b}
                    equal = [pair for pair, values in can.items() if (1, 1, 1, 0) in values]

                    def extend(chosen: list) -> None:
                        nonlocal best
                        best = max(best, len(chosen))
                        if len(chosen) >= limit:
                            return
                        for za, zb in equal:
                            if all((1, 1, 0, 1) in can[za, ob] and (1, 1, 0, 1) in can[oa, zb] for oa, ob in chosen):
                                extend(chosen + [(za, zb)])

                    extend([])
    return best, tried


def part_e() -> None:
    section("E. the algebra A with 330 elements")
    check("A has 3 + 3 + 243 + 81 = 330 different elements", len(A_ELEMENTS) == 330 == len(set(A_ELEMENTS)))
    A = A_ELEMENTS
    L = REPS[:3]
    # the operations read their arguments through pi only (this is how they are defined); tested for the binary ones on all of A
    check("u v u' and u ^ u' are the join and meet of pi(u), pi(u') in the chain, for all u, u' in A", all(join(u, v) == ("l", max(pi(u), pi(v))) and meet(u, v) == ("l", min(pi(u), pi(v))) for u in A for v in A), 330 * 330)
    check("bar(u) = pi(u) for all u in A", all(bar(u) == ("l", pi(u)) for u in A), 330)
    # (S1)
    check("(S1) commutative laws, all of A", all(join(u, v) == join(v, u) and meet(u, v) == meet(v, u) for u in A for v in A), 330 * 330)
    R = REPS
    check("(S1) associative laws, 12 representatives", all(join(u, join(v, w)) == join(join(u, v), w) and meet(u, meet(v, w)) == meet(meet(u, v), w) for u in R for v in R for w in R), 12**3)
    check("(S1) distributive laws, 12 representatives", all(meet(u, join(v, w)) == join(meet(u, v), meet(u, w)) and join(u, meet(v, w)) == meet(join(u, v), join(u, w)) for u in R for v in R for w in R), 12**3)
    # (S2), (S3)
    check("(S2) all of A", all(join(u, meet(u, v)) == bar(u) and meet(u, join(u, v)) == bar(u) for u in A for v in A) and all(join(u, ZERO) == bar(u) and meet(u, ONE) == bar(u) for u in A), 330 * 330)
    check("(S3) all of A", all(join(bar(u), v) == join(u, v) and meet(bar(u), v) == meet(u, v) for u in A for v in A) and bar(ZERO) == ZERO and bar(ONE) == ONE, 330 * 330)
    noticed("(S2) without the bar: x v (x ^ y) = x", not all(join(u, meet(u, v)) == u for u in A for v in A))
    # (S4), (S5): 9 representatives outside L (and L itself separately)
    small = REPS[3:]
    fine = True
    count = 0
    for pool in (small, L):
        for us in product(pool, repeat=5):
            count += 1
            fu, gu = op_f(*us), op_g(*us)
            if bar(fu) != bar(us[0]) or bar(gu) != bar(us[0]):
                fine = False
            for i in range(5):
                vs = us[:i] + (bar(us[i]),) + us[i + 1 :]
                if op_f(*vs) != fu or op_g(*vs) != gu:
                    fine = False
    check("(S4), (S5): 9 representatives outside L, and L", fine, count)
    rng = Rng(330)
    fine = True
    for _ in range(20000):
        us = tuple(A[rng.below(330)] for _ in range(5))
        fu, gu = op_f(*us), op_g(*us)
        vs = tuple(bar(u) for u in us)
        fine = fine and op_f(*vs) == fu and op_g(*vs) == gu and bar(fu) == bar(us[0]) == bar(gu)
    check("(S4), (S5): 20000 quintuples of A drawn by a fixed generator", fine, 20000)

    def s6(f) -> bool:
        return all(
            f(x, y, z, w, ZERO) == op_g(x, y, z, w, meet(x, y)) and f(x, y, z, w, ONE) == op_g(x, y, z, w, meet(meet(x, y), join(z, w)))
            for x in R
            for y in R
            for z in R
            for w in R
        )

    check("(S6): 12 representatives", s6(op_f), 12**4)
    noticed("A with one value of f changed (f(1,1,0,0,1) with last entry 1): (S6) fails", not s6(op_f_one_value_changed))
    check("no operation has a value in L' (so no term other than x is equal to x)", all(op_f(*us)[0] in "qs" and op_g(*us)[0] == "q" for us in product(REPS[3:9], repeat=5)) and all(join(u, v)[0] == "l" == meet(u, v)[0] for u in A for v in A), 6**5)

    # D(n)
    sizes = [len(monotone_maps(n)) for n in range(5)]
    check("D(0), ..., D(4) have 2, 3, 6, 20, 168 elements", sizes == [2, 3, 6, 20, 168])
    for n in range(1, 5):
        D = monotone_maps(n)
        consts = {(0,) * (1 << n), (1,) * (1 << n)}
        pts = list(product(CHAIN, repeat=n))
        # the statement of Lemma 6 on pairs of points v1 <= v2
        fine = True
        count = 0
        cube = list(product((0, 1), repeat=n))
        for v1 in cube:
            for v2 in cube:
                if not leq(v1, v2):
                    continue
                vals = tuple(v1[i] + v2[i] for i in range(n))  # (0,0) -> 0, (0,1) -> m, (1,1) -> 1
                m1 = sum(v1[i] << i for i in range(n))
                m2 = sum(v2[i] << i for i in range(n))
                for e in D:
                    count += 1
                    fine = fine and (value(e, vals) == MID) == (e[m1] == 0 and e[m2] == 1) and value(e, vals) == e[m1] + e[m2]
        check(f"Lemma 6, n = {n}: e has the value m at the point given by v1 <= v2 exactly if e(v1) = 0 and e(v2) = 1", fine, count)
        middle = {}
        for e in D:
            if e not in consts:
                middle.setdefault(frozenset(pt for pt in pts if value(e, pt) == MID), []).append(e)
        check(f"Lemma 6, n = {n}: the sets where e = m are not empty and different for the {len(D) - 2} elements other than 0, 1", all(len(v) == 1 for v in middle.values()) and frozenset() not in middle, len(D) - 2)
        check(f"Lemma 6, n = {n}: different elements of D(n) differ at a point with values 0, 1", len({tuple(value(e, tuple(2 * x for x in pt)) for pt in cube) for e in D}) == len(D), len(D))
    for n in (1, 2):
        ok, count = lemma6_holds(n)
        check(f"Lemma 6, n = {n}: all {count} normal forms are different maps on A", ok, count)
    ok, _count = lemma6_holds(1, op_f_middle_as_zero)
    noticed("A with f(x,y,z,w,m) := f(x,y,z,w,0): two normal forms are the same map", not ok)

    # Lemma 5: the normal form of a term has the same values in A as the term
    n = 2
    level0 = [("v", 0), ("v", 1), ("0",), ("1",)]
    level1 = level0 + [(o, x, y) for o in "jm" for x in level0 for y in level0]
    lattice2 = [(o, x, y) for o in "jm" for x in level1 for y in level1]
    rng = Rng(5)
    deep = []
    for _ in range(700):
        deep.append(("fg"[rng.below(2)],) + tuple(level1[rng.below(len(level1))] for _ in range(5)))
    for _ in range(500):
        pool = deep[:700] + lattice2[::37] + level1
        head = "fgjm"[rng.below(4)]
        deep.append((head,) + tuple(pool[rng.below(len(pool))] for _ in range(5 if head in "fg" else 2)))
    envs = list(product(REPS, repeat=n))
    fine = True
    kinds = set()
    for term in level1 + lattice2[::3] + deep:
        form, d = normal_form(term, n)
        kinds.add(form[0])
        for env in envs:
            if evaluate(term, env) != evaluate_form(form, env) or bar(evaluate(term, env)) != ("l", value(d, tuple(pi(u) for u in env))):
                fine = False
    count = len(level1 + lattice2[::3] + deep)
    check(f"Lemma 5: {count} terms in two variables have the values of their normal form, at 144 points; all four kinds occur", fine and kinds == {"v", "d", "g", "f"}, count * len(envs))
    wrong_seen = False
    for term in deep:
        form, _d = normal_form(term, n, zero_case_with_join=True)
        if any(evaluate(term, env) != evaluate_form(form, env) for env in envs[:9]):
            wrong_seen = True
            break
    noticed("(S6) with x ^ y ^ (z v w) also for the fifth argument 0: a normal form with other values", wrong_seen)

    # the identities J and the statement on them, for N = 2
    for N in (1, 2):
        D = monotone_maps(N)
        zero, one = (0,) * (1 << N), (1,) * (1 << N)
        pts = [tuple(("l", v) for v in vals) for vals in product(CHAIN, repeat=N)] + [tuple(("p", v) for v in vals) for vals in product(CHAIN, repeat=N)]
        table = {d: [("l", value(d, tuple(pi(u) for u in pt))) for pt in pts] for d in D}
        fine = True
        count = 0
        solutions = 0
        for r in product(D, repeat=4):
            solution = leq(d_meet(r[0], r[1]), d_join(r[2], r[3]))
            solutions += solution
            sig = {r5: tuple(op_f(*[table[d][k] for d in r], table[r5][k]) for k in range(len(pts))) for r5 in D}
            if solution:
                both = tuple(op_g(*[table[d][k] for d in r], table[d_meet(r[0], r[1])][k]) for k in range(len(pts)))
                fine = fine and sig[zero] == both == sig[one]
            for r5 in D:
                for r6 in D:
                    count += 1
                    equal = sig[r5] == sig[r6]
                    fine = fine and equal == (r5 == r6 or ({r5, r6} == {zero, one} and solution))
        check(f"J, N = {N}: f(r, r5) = f(r, r5') holds in A exactly if r5 = r5', or {{r5, r5'}} = {{0, 1}} and r is a solution ({solutions} solutions)", fine, count)
    noticed("J for (1, 1, 0, 0), which is not a solution", op_f(ONE, ONE, ZERO, ZERO, ZERO) != op_f(ONE, ONE, ZERO, ZERO, ONE))

    # Lemma 7
    for M in (1, 2, 3, 4, 5):
        coords = [("a", i) for i in range(M)] + [("b", j) for j in range(M)]
        fine = True
        count = 0
        for mask in range(1 << (2 * M)):
            S = frozenset(coords[i] for i in range(2 * M) if mask >> i & 1)
            v = phi(S, M)
            fine = fine and v != (1, 1, 0, 0)
            for x in coords:
                if x not in S:
                    count += 1
                    fine = fine and leq(v, phi(S | {x}, M))
        check(f"Lemma 7, M = {M}: phi is monotone and avoids 1100", fine, count)
    for N, M in ((1, 3), (2, 5)):
        found, tried = factorisation_exists(N, M)
        check(f"Lemma 7, N = {N}, M = {M}: phi is not phi' o psi", not found, tried)
    for N in (1, 2, 3):
        best, tried = largest_m(N, 3)
        check(f"Lemma 7, N = {N}: a factorisation exists for no M >= 2, so for no M > 2^N ({tried} maps phi' with both values 1000 and 0100; largest M found: {best})", best < 2, tried)
    found, _tried = factorisation_exists(2, 5, wrong=True)
    noticed("Lemma 7 with phi({a_i, b_j}) = 1110 for all i, j: a factorisation exists", found)
    # solutions are the monotone maps that avoid 1100 (n = 2)
    D = monotone_maps(2)
    fine = all(leq(d_meet(r[0], r[1]), d_join(r[2], r[3])) == all(tuple(d[k] for d in r) != (1, 1, 0, 0) for k in range(4)) for r in product(D, repeat=4))
    check("an element of D(2)^4 is a solution exactly if it never takes the value 1100", fine, 6**4)
    # a homomorphism D(N) -> D(n) of bounded lattices is r -> r o psi (N = 2, n = 2: all maps that keep 0, 1, joins and meets)
    D2 = monotone_maps(2)
    zero, one = (0,) * 4, (1,) * 4
    homs = 0
    by_psi = set()
    for xa in D2:
        for xb in D2:
            by_psi.add(tuple(tuple(r[xa[k] + 2 * xb[k]] for k in range(4)) for r in D2))
    for images in product(D2, repeat=4):  # images of the four elements other than 0 and 1
        others = [d for d in D2 if d not in (zero, one)]
        h = dict(zip(others, images))
        h[zero], h[one] = zero, one
        if all(h[d_join(x, y)] == d_join(h[x], h[y]) and h[d_meet(x, y)] == d_meet(h[x], h[y]) for x in D2 for y in D2):
            homs += 1
            if tuple(h[r] for r in D2) not in by_psi:
                homs = -10**6
    check("the homomorphisms D(2) -> D(2) of bounded lattices are the 36 maps r -> r o psi with psi monotone", homs == 36 == len(by_psi), 6**4)


def part_e8() -> None:
    section("E8. Lemma 8: the algebra B_P")
    symbols = {"u": 1, "w": 1, "j": 2, "k": 0}

    def partitions(items: list[str]):
        if not items:
            yield []
            return
        first, rest = items[0], items[1:]
        for part in partitions(rest):
            yield [[first]] + part
            for i in range(len(part)):
                yield part[:i] + [[first] + part[i]] + part[i + 1 :]

    level0 = [("x",), ("y",)]
    level1 = level0 + [("k",)] + [(h, x) for h in "uw" for x in level0] + [("j", x, y) for x in level0 for y in level0]
    level2 = level1 + [(h, x) for h in "uw" for x in level1[2:]] + [("j", x, y) for x in level1 for y in level1 if len(x) > 1 or len(y) > 1]

    def run(with_extra: bool) -> tuple[bool, int]:
        count = 0
        fine = True
        for part in partitions(list(symbols)):
            block = {h: i for i, blk in enumerate(part) for h in blk}
            elements = list(range(len(part))) + (["extra"] if with_extra else [])

            def val(term, env):
                if term[0] in "xy":
                    return env[term[0]]
                for x in term[1:]:
                    val(x, env)
                return block[term[0]]

            envs = [{"x": u, "y": v} for u in elements for v in elements]
            sig = [tuple(val(term, env) for env in envs) for term in level2]
            for i, one in enumerate(level2):
                for k, two in enumerate(level2):
                    count += 1
                    if one[0] in "xy" or two[0] in "xy":
                        compatible = one == two
                    else:
                        compatible = block[one[0]] == block[two[0]]
                    if (sig[i] == sig[k]) != compatible:
                        fine = False
        return fine, count

    ok, count = run(True)
    check(f"Lemma 8: B_P satisfies exactly the P-compatible identities ({len(level2)} terms, 15 partitions of 4 symbols)", ok, count)
    ok, _count = run(False)
    noticed("B_P without the extra element k (for one block it has one element and satisfies x = y)", not ok)


# ----------------------------------------------------------------------------------------------------------------------
# F. Proposition 3
# ----------------------------------------------------------------------------------------------------------------------

WORDS4 = ["".join(x) for n in range(5) for x in product("fg", repeat=n)]
WORDS6 = ["".join(x) for n in range(7) for x in product("fg", repeat=n)]


def proposition3_on(F, G, constant, block: dict[str, int], ignore_blocks: bool = False) -> tuple[bool, int]:
    size = len(F)
    ident = tuple(range(size))
    cache: dict[str, tuple[int, ...]] = {"": ident}

    def wm(w: str) -> tuple[int, ...]:
        if w not in cache:
            cache[w] = comp(F if w[0] == "f" else G, wm(w[1:]))
        return cache[w]

    def key(w: str):
        if ignore_blocks:
            return (wm(w), bool(w))
        return (wm(w), block[w[0]] if w else -1)

    chosen = {key(""): ""}
    queue = [""]
    while queue:
        r = queue.pop(0)
        for h in "fg":
            k = key(r + h)
            if k not in chosen:
                chosen[k] = r + h
                queue.append(r + h)
    count = 0
    # the identities of the first kind are P-compatible identities of K
    for r in list(chosen.values()):
        for h in "fg":
            r2 = chosen[key(r + h)]
            count += 1
            if not r2 or block[(r + h)[0]] != block[r2[0]] or wm(r + h) != wm(r2):
                return False, count
    # reading a word from its first letter on and replacing the beginning by its chosen word ends at the chosen word of the class
    for u in WORDS6:
        cur = ""
        for h in u:
            cur = chosen[key(cur + h)]
        count += 1
        if cur != chosen[key(u)] or (u == "") != (cur == ""):
            return False, count
    # a P-compatible identity u(e) = v(e') of K becomes a P-compatible identity of K between chosen words
    leaf_pairs = ["xx", "xy"] + (["cc", "xc"] if constant is not None else [])

    def holds_in(u: str, e: str, v: str, e2: str) -> bool:
        mu, mv = wm(u), wm(v)
        if e == "x" and e2 == "x":
            return mu == mv
        if e == "x" and e2 == "y":
            return all(mu[i] == mv[j] for i in range(size) for j in range(size))
        if e == "c" and e2 == "c":
            return mu[constant] == mv[constant]
        return all(mu[i] == mv[constant] for i in range(size))

    def outer(u: str, e: str):
        return u[0] if u else (e if e == "c" else None)

    def compatible(u: str, e: str, v: str, e2: str) -> bool:
        o1, o2 = outer(u, e), outer(v, e2)
        if o1 is None or o2 is None:
            return (u, e) == (v, e2)
        return block[o1] == block[o2]

    for u in WORDS4:
        ru = chosen[key(u)]
        for v in WORDS4:
            rv = chosen[key(v)]
            for e, e2 in leaf_pairs:
                count += 1
                if holds_in(u, e, v, e2) and compatible(u, e, v, e2):
                    if not (holds_in(ru, e, rv, e2) and compatible(ru, e, rv, e2)):
                        return False, count
    return True, count


def part_f() -> None:
    section("F. Proposition 3")
    fine = True
    count = 0
    algebras = 0
    noticed_wrong = False
    for size in (2, 3):
        maps = list(product(range(size), repeat=size))
        for F in maps:
            for G in maps:
                for block in ({"f": 0, "g": 1}, {"f": 0, "g": 0}):
                    ok, n = proposition3_on(F, G, None, block)
                    fine = fine and ok
                    count += n
                    algebras += 1
                if size == 2 and not noticed_wrong:
                    noticed_wrong = not proposition3_on(F, G, None, {"f": 0, "g": 1}, ignore_blocks=True)[0]
    check(f"Proposition 3: all algebras with two unary operations on 2 and 3 elements, both partitions ({algebras} cases)", fine, count)
    fine = True
    count = 0
    algebras = 0
    blocks = [{"f": 0, "g": 1, "c": 2}, {"f": 0, "g": 0, "c": 1}, {"f": 0, "g": 1, "c": 0}, {"f": 0, "g": 1, "c": 1}, {"f": 0, "g": 0, "c": 0}]
    for size, step in ((2, 1), (3, 11)):
        maps = list(product(range(size), repeat=size))
        pairs = [(F, G) for F in maps for G in maps][::step]
        for F, G in pairs:
            for constant in range(size):
                for block in blocks:
                    ok, n = proposition3_on(F, G, constant, block)
                    fine = fine and ok
                    count += n
                    algebras += 1
    check(f"Proposition 3 with a constant: all algebras on 2 elements and every 11th on 3 elements, five partitions ({algebras} cases)", fine, count)
    noticed("Proposition 3 with the classes of words taken without the blocks of the first letters", noticed_wrong)


# ----------------------------------------------------------------------------------------------------------------------
# G. Two examples of the source
# ----------------------------------------------------------------------------------------------------------------------


def bounded_classes(rules: list[tuple[str, str]], longest: int) -> dict[str, int]:
    words = ["".join(x) for n in range(longest + 1) for x in product("fg", repeat=n)]
    parent = {w: w for w in words}

    def find(w: str) -> str:
        while parent[w] != w:
            parent[w] = parent[parent[w]]
            w = parent[w]
        return w

    for w in words:
        for one, two in rules:
            for old, new in ((one, two), (two, one)):
                k = w.find(old)
                while k >= 0:
                    v = w[:k] + new + w[k + len(old) :]
                    if len(v) <= longest:
                        parent[find(w)] = find(v)
                    k = w.find(old, k + 1)
    names: dict[str, int] = {}
    return {w: names.setdefault(find(w), len(names)) for w in words}


def part_g() -> None:
    section("G. Examples 11 and 13 of the source as controls")
    examples = {
        "Example 11": ([("f", "ff"), ("f", "g")], [("ff", "fg"), ("fg", "f"), ("gg", "gf"), ("gf", "g")]),
        "Example 13": ([("f", "g"), ("fff", "ff")], [("fff", "ff"), ("ff", "fg"), ("ggg", "gg"), ("gg", "gf")]),
    }
    for name, (variety, base) in examples.items():
        in_k = bounded_classes(variety, 7)
        in_base = bounded_classes(base, 7)
        words = list(in_k)
        fine = all((in_base[u] == in_base[v]) == (in_k[u] == in_k[v] and u[:1] == v[:1]) for u in words for v in words)
        check(f"{name}: the base given in the source defines 'equal in K and the same first letter' (words of length <= 7)", fine, len(words) ** 2)


# ----------------------------------------------------------------------------------------------------------------------
# W. Wrong variants of the words
# ----------------------------------------------------------------------------------------------------------------------


def part_w() -> None:
    section("W. wrong variants of the example with two unary operations")
    without_last = RULES[:4]
    noticed("the fifth identity a s = b s left out (Lemma 3 fails)", not any(lemma3_holds(n, without_last) for n in range(3)))
    shifted = RULES[:2] + [(a + c, c + a)] + RULES[3:]
    noticed("the third identity changed to a c = c a (Lemma 3 fails for n >= 1)", not any(lemma3_holds(n, shifted) for n in range(1, 4)))
    with_pq = RULES + [(p, q)]
    noticed("the identity p = q added (Lemma 4 fails: I_n follows from a shorter identity)", not lemma4_holds(1, with_pq, {})[0])
    with_at = RULES + [(p + t, q + t)]
    noticed("the identity p t = q t added (Lemma 4 fails for n = 1)", not lemma4_holds(1, with_at, {})[0])
    doubled = ["ff" + "g" * i + "ff" + "g" * (8 - i) for i in range(1, 8)]
    noticed("code words f f g^i f f g^(8-i) (Lemma 1 fails)", not lemma1_holds(doubled, 2)[0])
    noticed("the consequence p t^n c = q t^n c in place of I_n (not an identity of K)", all(q + t * n + c not in cls(p + t * n + c) for n in range(4)))
    noticed("the consequence p t^(n+1) s = q t^n s", all(right(n) not in cls(left(n + 1)) for n in range(4)))
    # the statement 'only L and R begin with f' with q replaced by a
    noticed("Lemma 3 with the word a t^n s in the list", all(a + t * n + s not in cls(left(n)) for n in range(4)))


def main() -> int:
    part_a()
    part_b()
    part_c()
    part_d()
    part_d2()
    part_e()
    part_e8()
    part_f()
    part_g()
    part_w()
    print(f"wrong variants noticed ({len(NOTICED)}):")
    for name in NOTICED:
        print("  -", name)
    print(f"run time {time.time() - T0:.1f} s")
    print(f"checks: {CHECKS} (single cases: {CASES}), failures: {FAILS}")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
