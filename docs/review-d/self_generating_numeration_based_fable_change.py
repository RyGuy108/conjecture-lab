"""Review J2b, part 2: self_generating_numeration_based, the changed sentences.

Everything is built from the definitions (STATEMENT.md, PROOF.md Setting, and Section 1 of Garth-Palmer-Ta):
  - S_F by closing {0} under the maps,
  - the division algorithm of GPT Section 1 (k with b_k <= n < b_{k+1}; q_i = floor(r_{i+1} / b_i)),
  - 'U-greedy' by the suffix condition pi_U(u) < U_{|u|},
  - radix-largest representation by listing all binary words.
Exact integers and fractions only.  Nothing is imported from the repository.
"""

import itertools
import sys
from fractions import Fraction

FAILS = []


def check(ok, what):
    if not ok:
        FAILS.append(what)
        print("FAIL:", what)


# ---------- definitions ----------

def closure(maps, bound):
    """S_F below `bound`: the least set with 0 that is closed under x -> mul * x + add.  All maps increase for x >= 1."""
    seen = {0}
    todo = [0]
    while todo:
        x = todo.pop()
        for mul, add in maps:
            y = mul * x + add
            if y < bound and y not in seen:
                seen.add(y)
                todo.append(y)
    return sorted(seen)


def word(x):
    return bin(x)[2:] if x else ""  # 0 is the empty word here


def value(w, base):
    return sum(base[i] for i, ch in enumerate(reversed(w)) if ch == "1")


def division_word(n, base):
    """GPT Section 1, for n >= 1.  Digits are returned as a list (they could exceed 1 for a general base)."""
    k = 0
    while base[k + 1] <= n:
        k += 1
    assert base[k] <= n < base[k + 1]
    digits = []
    rem = n
    for i in range(k, -1, -1):
        q, rem = divmod(rem, base[i])
        digits.append(q)
    assert rem == 0  # b_0 = 1
    return digits


def u_greedy(w, base):
    return all(value(w[s:], base) < base[len(w) - s] for s in range(len(w) + 1))


def radix_key(w):
    return (len(w), w)


def parry(d):
    m = len(d)
    return all(d[s:] + "0" * s < d for s in range(1, m))


def base_of(d, length):
    t = [int(ch) for ch in d]
    m = len(t)
    u = [1]
    for n in range(1, length + 1):
        u.append(sum(t[j - 1] * u[n - j] for j in range(1, min(n, m) + 1)) + (1 if n <= m - 1 else 0))
    return u


def maps_of(d):
    t = [int(ch) for ch in d]
    return [(2 ** j, sum(t[i - 1] * 2 ** (i - 1) for i in range(1, j))) for j in range(1, len(t) + 1) if t[j - 1]]


# ---------- Corollary 1 ----------

def corollary_1():
    maps = [(2, 0), (4, 1), (16, 3), (32, 11)]
    check(maps_of("11011") == maps, "F_d for d = 11011 is not {2x, 4x+1, 16x+3, 32x+11}")
    bits = 18
    s = closure(maps, 2 ** bits)
    b = [1, 2, 4, 7, 13]
    while len(b) < bits + 3:
        b.append(b[-1] + b[-2] + b[-4] + b[-5])
    check(b == base_of("11011", len(b) - 1), "b is not U for d = 11011")
    check(all(b[i] < b[i + 1] <= 2 * b[i] for i in range(len(b) - 1)), "b not increasing with b_{i+1} <= 2 b_i")
    # based: N(w) = pi_b(w); and the word of the n-th element is the division-algorithm word of n
    top = b[bits]  # elements below 2^bits are exactly the words of at most `bits` letters
    ok_based = ok_div = True
    for n, x in enumerate(s):
        w = word(x)
        ok_based = ok_based and value(w, b) == n
        if n >= 1:
            digits = division_word(n, b)
            ok_div = ok_div and max(digits) <= 1 and "".join(map(str, digits)) == w
    check(ok_based, "S_F is not based with base b below 2^18")
    check(ok_div, "a word of S_F is not the division-algorithm word of its index")
    check(len(s) == top, f"count below 2^{bits}: {len(s)} elements, b_{bits} = {top}")
    print(f"Corollary 1: {len(s)} elements of S_F below 2^{bits}; N = pi_b on all of them; the word of the n-th element")
    print(f"  is the word of GPT's division algorithm for n, for every n = 1..{len(s) - 1}; digits 0, 1 only; count = b_{bits}")

    # words of at most L letters: S_F words = U-greedy words without leading zeros = avoiders of 111 and 11011,
    # and each is the radix-largest word without leading zeros of its value
    L = 15
    s_words = {word(x) for x in s if x < 2 ** L}
    best = {}
    greedy_words = set()
    avoid = set()
    for length in range(0, L + 1):
        for tail in itertools.product("01", repeat=max(length - 1, 0)):
            w = ("1" + "".join(tail)) if length else ""
            if length == 1:
                w = "1"
            v = value(w, b)
            if v not in best or radix_key(w) > radix_key(best[v]):
                best[v] = w
            if u_greedy(w, b):
                greedy_words.add(w)
            if "111" not in w and "11011" not in w:
                avoid.add(w)
    check(greedy_words == s_words, "U-greedy words without leading zeros != words of S_F (length <= 15)")
    check(avoid == s_words, "avoiders of 111 and 11011 != words of S_F (length <= 15)")
    # a word of length > L that starts with 1 has value >= b_L, so for n < b_L all representations were listed
    ok = all(best[n] == word(s[n]) for n in range(b[L]))
    check(ok, "a word of S_F is not the radix-largest word without leading zeros of its value")
    print(f"  words of at most {L} letters: S_F = U-greedy words without leading zeros = words avoiding 111, 11011 ({len(s_words)} words);")
    print(f"  for every n < b_{L} = {b[L]} the S_F word is the radix-largest word without leading zeros with value n")
    # the literal definition of GPT (v any word other than '0') never holds: 0w has the same value and is longer
    w = word(s[5])
    check(value("0" + w, b) == value(w, b) and radix_key("0" + w) > radix_key(w), "0w example")
    print(f"  literal GPT definition: v = 0{w} has the value of w = {w} and is larger in radix order, so 'v starts with 1' is needed")
    # the statement of Lemma 4 (c) before the change (all binary words v) is false in the same way
    check(u_greedy("01", b) and value("01", b) == value("1", b), "01 is U-greedy with the value of 1")
    print("  the word 01 is U-greedy and has the value of 1: U-greedy words may have leading zeros (old Lemma 4 (c) needed the restriction)")


# ---------- all Parry words with m <= 8 ----------

def all_parry_words(max_m):
    out = []
    for m in range(2, max_m + 1):
        for mid in itertools.product("01", repeat=m - 2):
            d = "1" + "".join(mid) + "1"
            if parry(d):
                out.append(d)
    return out


def general(max_m=8, bits=12, L=10):
    words = all_parry_words(max_m)
    based_count = 0
    for d in words:
        u = base_of(d, bits + 2)
        s = closure(maps_of(d), 2 ** bits)
        s_words = [word(x) for x in s]
        based = all(value(w, u) == n for n, w in enumerate(s_words))
        # Lemma 4 (c), new form, for every d: listing all words of at most L letters without leading zeros
        best = {}
        greedy_words = []
        for length in range(0, L + 1):
            for tail in itertools.product("01", repeat=max(length - 1, 0)):
                w = ("1" + "".join(tail)) if length else ""
                v = value(w, u)
                if v not in best or radix_key(w) > radix_key(best[v]):
                    best[v] = w
                if u_greedy(w, u):
                    greedy_words.append(w)
        for w in greedy_words:
            v = value(w, u)
            if v < u[L]:
                check(best[v] == w, f"d = {d}: U-greedy {w} is not the radix-largest word of its value")
        # U-greedy words without leading zeros take each value below U_L exactly once (they are G)
        vals = sorted(value(w, u) for w in greedy_words)
        check(vals == list(range(u[L])), f"d = {d}: U-greedy words do not take each value below U_L once")
        # the division algorithm with base U gives exactly the U-greedy word, for every d (digits 0, 1)
        by_value = {value(w, u): w for w in greedy_words}
        for n in range(1, u[L]):
            digits = division_word(n, u)
            check(max(digits) <= 1 and "".join(map(str, digits)) == by_value[n], f"d = {d}: division word of {n}")
        if based:
            based_count += 1
            lim = [w for w in s_words if len(w) <= L]
            check(lim == sorted(greedy_words, key=radix_key), f"d = {d}: based, but S words != U-greedy words")
    print(f"Family: {len(words)} Parry words d with m <= {max_m}; for each, with all words of at most {L} letters:")
    print("  U-greedy words without leading zeros take each value below U_L once, each is the radix-largest word without")
    print("  leading zeros of its value, and it is the word of the division algorithm with base U")
    print(f"  {based_count} of them are based with base U (tested below 2^{bits}); for these the words of S are the U-greedy words")
    check(len(words) == 69, f"{len(words)} Parry words with m <= 8, PROOF.md says 69")


# ---------- 'these d are d_beta(1) for the simple Parry numbers beta in (1, 2)' ----------

def poly_eval(coeffs, x):
    """coeffs[0] is the leading coefficient."""
    acc = Fraction(0)
    for c in coeffs:
        acc = acc * x + c
    return acc


def poly_divmod(a, b):
    a = [Fraction(c) for c in a]
    out = []
    while len(a) >= len(b):
        f = a[0] / b[0]
        out.append(f)
        for i in range(len(b)):
            a[i] -= f * b[i]
        a.pop(0)
    while a and a[0] == 0:
        a.pop(0)
    return out, a


def poly_gcd(a, b):
    a, b = [Fraction(c) for c in a], [Fraction(c) for c in b]
    while b:
        _, rem = poly_divmod(a, b)
        a, b = b, rem
    return a


def sign_at_root(q, p, lo, hi):
    """Sign of q(beta), beta the only root of p in [lo, hi] (a simple root); exact."""
    g = poly_gcd(p, q)
    if len(g) > 1:
        # beta is a root of g or of p / g, not of both; it is a root of g iff g changes sign on [lo, hi]
        if poly_eval(g, lo) * poly_eval(g, hi) < 0:
            return 0
    while True:
        a, c = poly_eval(q, lo), poly_eval(q, hi)
        mid = (lo + hi) / 2
        # q has no root at beta here; shrink until q keeps one sign on the whole interval (checked by a crude bound)
        width = hi - lo
        slope = sum(abs(Fraction(cf)) * (len(q) - 1 - i) * 2 ** max(len(q) - 2 - i, 0) for i, cf in enumerate(q))
        if a != 0 and abs(a) > slope * width:
            return 1 if a > 0 else -1
        if poly_eval(p, lo) * poly_eval(p, mid) <= 0:
            hi = mid
        else:
            lo = mid


def beta_check(max_m=9):
    """d = t_1..t_m (binary, t_1 = t_m = 1, m >= 2) is the greedy expansion of 1 in the base beta with
    1 = sum t_j beta^-j  iff every tail x_j = sum_{i>j} t_i beta^(j-i), 1 <= j <= m-1, is < 1 (then the digits
    floor(beta x_{j-1}) are the t_j and x_m = 0).  beta is the only positive root of p = x^m - sum t_j x^(m-j)."""
    agree = parry_count = boundary = total = 0
    for m in range(2, max_m + 1):
        for mid in itertools.product("01", repeat=m - 2):
            d = "1" + "".join(mid) + "1"
            t = [int(ch) for ch in d]
            p = [1] + [-x for x in t]
            lo, hi = Fraction(1), Fraction(2)
            check(poly_eval(p, lo) < 0 < poly_eval(p, hi), f"d = {d}: beta not in (1, 2)")
            for _ in range(40):
                midp = (lo + hi) / 2
                if poly_eval(p, midp) <= 0:
                    lo = midp
                else:
                    hi = midp
            greedy = True
            for j in range(1, m):
                # x_j < 1  <=>  q_j(beta) = sum_{i>j} t_i beta^(m-i) - beta^(m-j) < 0
                q = [0] * (m - j + 1)
                q[0] = -1
                for i in range(j + 1, m + 1):
                    q[(m - j) - (m - i)] += t[i - 1]
                sgn = sign_at_root(q, p, lo, hi)
                if sgn == 0:
                    boundary += 1
                if sgn >= 0:
                    greedy = False
            total += 1
            parry_count += parry(d)
            agree += greedy == parry(d)
            check(greedy == parry(d), f"d = {d}: greedy expansion of 1 is d: {greedy}; Parry condition: {parry(d)}")
    print(f"beta: {total} binary words with t_1 = t_m = 1, 2 <= m <= {max_m}; each has its beta in the open interval (1, 2);")
    print(f"  d is the greedy expansion of 1 in base beta exactly for the {parry_count} words with the Parry condition")
    print(f"  ({agree} of {total} agree; {boundary} tails equal to 1 exactly were decided by a polynomial gcd)")
    print("  beta = 2: the greedy expansion of 1 is the single digit 2, not a binary word, so 2 is rightly left out")


def main():
    corollary_1()
    general()
    beta_check()
    print("FAIL" if FAILS else "OK")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
