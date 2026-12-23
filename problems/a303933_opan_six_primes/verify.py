"""Independently re-check the recorded result for OEIS A303933 (odd primitive abundant numbers).

Run from the repo root:
    python3 problems/a303933_opan_six_primes/verify.py            # the recorded result
    python3 problems/a303933_opan_six_primes/verify.py PATH       # another input, e.g. a control

Exit 0 only if every check passes:
1. the record holds only integers (plus the labelled estimate strings), nothing else;
2. the published values it quotes are the published ones (copied here independently);
3. internal arithmetic: parts add up, Omega splits add up to the published Omega totals of
   Amato-Hasler-Melfi-Parton (Table 2), squarefree counts equal their Table 1, the capped
   six-prime counts increase with the cap, and the lower bounds are the stated sums;
4. a from-scratch recount with plain Python integers (no code from this folder): every
   candidate N of the small classes is tested against the definition (sigma(N) > 2N and
   sigma(N/p) < 2N/p for each prime p | N), last primes scanned one by one, for
   k=3 (cap 60), k=4 (cap 20), squarefree k=5 and k=6, and the Omega = 5, 6, 7 entries
   for k <= 5;
5. the per-interval prime counts in data/ add up to the recorded pi parts, and every
   interval of length <= 300000 (round 5 files) or <= 1000 (the round 6 file of 46483
   intervals) is recounted with a deterministic Miller-Rabin test;
6. round 6, no exponent cap: a(3) and a(4) are recounted from scratch with this file's own
   Python version of the stop rule (no cap; reaching the safety cap is a failure); the
   recorded uncapped runs report no capped loop; the six-prime slices by the exponent of 3
   add up (table part + pi part, slices to the total, the total to a6_lower_bound);
7. round 8: every explicit six-prime N in data/witnesses_v3_ge10.txt.gz (3^e || N, e >= 10)
   is re-tested against the definition with deterministic Miller-Rabin for its primes, the
   recorded counts per e match, and a6_lower_bound = slice total + the witnesses with e
   beyond the counted slices;
8. round 10: the capped slices (3^e || N for e = 10..n, every other exponent <= the cap)
   add up (table part + pi part, slices to their total), their intervals beyond 2^32 in
   data/pi_counts_k6_v3_capped.txt.gz add up to the pi parts (short ones recounted), the
   witnesses that fall in a capped slice are counted once (in the slice), and
   a6_lower_bound = uncapped slice total + capped slice total + the witnesses in no counted
   class.
Exact integer arithmetic only.
"""

from __future__ import annotations

import gzip
import json
import math
from fractions import Fraction
import sys
from pathlib import Path

HERE = Path(__file__).parent
RECORDED = HERE.joinpath("result.json")

PUBLISHED = {
    "A303933": {"3": 8, "4": 576, "5": 3913172},
    "A303933_6_unverified_Liddy_2018": 59687996404445,
    "AHMP2019_table1_odd_squarefree_by_omega": {"5": 87, "6": 14172, "7": 101053625, "8": 3475496953795289},
    "AHMP2019_table2_odd_by_Omega": {"5": 121, "6": 15772, "7": 102896101, "8": 3475842606319962},
}
ESTIMATE_KEYS = {"estimate_li"}
TEXT_KEYS = {"problem", "definition"}


class Fail(Exception):
    pass


def need(cond: bool, msg: str) -> None:
    if not cond:
        raise Fail(msg)


def only_ints(x: object, key: str = "") -> None:
    if isinstance(x, bool):
        raise Fail(f"non-integer value at {key!r}")
    if isinstance(x, dict):
        for k, v in x.items():
            if k in ESTIMATE_KEYS:
                need(isinstance(v, str), f"estimate {k} must be a string")
            else:
                only_ints(v, k)
    elif isinstance(x, list):
        for v in x:
            only_ints(v, key)
    elif isinstance(x, str):
        need(key in TEXT_KEYS, f"unexpected string at {key!r}")
    elif not isinstance(x, int):
        raise Fail(f"non-integer value at {key!r}")


# ---------------- independent recount ----------------

def odd_primes(limit: int) -> list[int]:
    s = bytearray([1]) * (limit + 1)
    s[0] = s[1] = 0
    for i in range(2, math.isqrt(limit) + 1):
        if s[i]:
            s[i * i :: i] = bytearray(len(s[i * i :: i]))
    return [i for i in range(3, limit + 1, 2) if s[i]]


def sig_pow(p: int, e: int) -> int:
    return (p ** (e + 1) - 1) // (p - 1)


def is_opan(fac: list[tuple[int, int]]) -> bool:
    """Definition test: N abundant and every N/p deficient (perfect values stop the check)."""
    n = 1
    s = 1
    for p, e in fac:
        n *= p**e
        s *= sig_pow(p, e)
    if s == 2 * n:
        raise Fail("perfect number met")
    if s < 2 * n:
        return False
    for p, e in fac:
        sd = s // sig_pow(p, e) * sig_pow(p, e - 1)
        nd = n // p
        if sd == 2 * nd:
            raise Fail("perfect divisor met")
        if sd > 2 * nd:
            return False
    return True


def recount(k: int, ecap: int, omega_total: int | None, primes: list[int], v3: int | None = None) -> int:
    """Count odd primitive abundant N with k distinct primes, exponents <= ecap
    (and Omega(N) = omega_total if given; and 3^v3 || N if v3 is given), scanning every candidate."""
    count = 0
    np_ = len(primes)

    def rec(fac: list[tuple[int, int]], s: int, n: int, start: int) -> None:
        nonlocal count
        r = k - len(fac)
        used = sum(e for _, e in fac)
        if r == 1:
            d = 2 * n - s  # > 0: the prefix is deficient
            for idx in range(start, np_):
                t = primes[idx]
                if t * d >= 2 * n:  # t/(t-1) <= 2n/s: no exponent of t makes N abundant
                    return
                for f in range(1, ecap + 1):
                    if omega_total is not None and used + f != omega_total:
                        continue
                    if is_opan(fac + [(t, f)]):
                        count += 1
            raise Fail("prime list too short in recount")
        for idx in range(start, np_ - r):
            p = primes[idx]
            num, den = s, n  # s/n times prod of q/(q-1) over the next r primes must exceed 2
            for j in range(r):
                q = primes[idx + j]
                num *= q
                den *= q - 1
            if num <= 2 * den:
                return
            for e in range(1, ecap + 1):
                if omega_total is not None and used + e + (r - 1) > omega_total:
                    break
                s2, n2 = s * sig_pow(p, e), n * p**e
                if s2 >= 2 * n2:
                    break  # a non-deficient proper divisor
                if v3 is not None and p == 3 and e != v3:
                    continue
                rec(fac + [(p, e)], s2, n2, idx + 1)
            if v3 is not None and not fac:
                return  # p = 3 was the first prime; N without 3 are not in a 3^v3 class
        raise Fail("prime list too short in recount")

    rec([], 1, 1, 0)
    return count


# ---------------- uncapped recount with the stop rule ----------------

def h_pow(p: int, e: int) -> Fraction:
    return Fraction(sig_pow(p, e), p**e)


def quo(a: Fraction, b: Fraction) -> Fraction:
    """a divided by b for positive Fractions, without the / operator."""
    return a * Fraction(b.denominator, b.numerator)


def exists(m: int, qmin: int, lo: Fraction, up: Fraction, vb: Fraction, primes: list[int]) -> bool:
    """Is there R = m prime powers, distinct primes > qmin, with lo < h(R) < up and
    h(R/t) < vb for every prime t | R (R/t: exponent of t lowered by one)?
    False only when certainly none; True when one exists or the prime list runs out."""
    if up <= 1 or vb <= 1:
        return False
    if lo <= 1:
        return True  # m huge primes: h(R) and every h(R/t) are just above 1
    w = min(up, vb)
    for idx, t in enumerate(primes):
        if t <= qmin:
            continue
        if idx + m > len(primes):
            return True  # out of primes: no conclusion
        bound = Fraction(1)
        for q in primes[idx : idx + m]:
            bound *= Fraction(q, q - 1)
        if bound <= lo:
            return False  # h(R) < bound for every R whose least prime is >= t
        if m == 1:
            f = 1
            while h_pow(t, f) <= lo:
                f += 1
            if h_pow(t, f) < up and h_pow(t, f - 1) < vb:
                return True
            continue
        if Fraction(t + 1, t) >= w:
            continue
        f = 1
        while True:
            h1, h0 = h_pow(t, f), h_pow(t, f - 1)
            if h1 >= up or h1 >= vb:
                break
            up2, vb2 = min(quo(vb, h0), quo(up, h1)), quo(vb, h1)
            if f >= 2 and not exists(m - 1, t, lo * Fraction(t - 1, t), up2, vb2, primes):
                break  # no exponent >= f of t can be completed
            if exists(m - 1, t, quo(lo, h1), up2, vb2, primes):
                return True
            f += 1
            if f > 400:
                return True
    return True


def count_uncapped(k: int, primes: list[int], hard_cap: int = 400) -> int:
    """Count odd primitive abundant N with k distinct primes and no exponent cap: every exponent
    loop ends by abundance of the prefix or by the stop rule exists(...) = False (STATEMENT.md /
    RESULT.md); reaching hard_cap is a failure, not a cap."""
    count = 0

    def is_opan_last(s, n, fac):
        # every prefix divisor test is done by the caller; check N/p deficient for all p
        for p, e in fac:
            sd = s // sig_pow(p, e) * sig_pow(p, e - 1)
            nd = n // p
            if sd == 2 * nd:
                raise Fail("perfect divisor met")
            if sd > 2 * nd:
                return False
        return True

    def rec(fac, s, n, start):
        nonlocal count
        r = k - len(fac)
        if r == 1:
            d = 2 * n - s
            for t in primes[start:]:
                if t * d >= 2 * n:
                    return
                f = 1
                while True:  # least f with N abundant; exists because t/(t-1) > 2n/s
                    a, b = s * sig_pow(t, f), 2 * n * t**f
                    if a == b:
                        raise Fail("perfect number met")
                    if a > b:
                        break
                    f += 1
                    if f > hard_cap:
                        raise Fail("last exponent cap reached")
                s2, n2 = s * sig_pow(t, f), n * t**f
                if is_opan_last(s2, n2, fac + [(t, f)]):
                    count += 1
            raise Fail("prime list too short")
        for idx in range(start, len(primes) - r):
            p = primes[idx]
            num, den = s, n
            for q in primes[idx : idx + r]:
                num *= q
                den *= q - 1
            if num <= 2 * den:
                return
            q_inf = Fraction(s * p, n * (p - 1))
            e = 1
            while True:
                s2, n2 = s * sig_pow(p, e), n * p**e
                if s2 == 2 * n2:
                    raise Fail("perfect prefix")
                if s2 > 2 * n2:
                    break
                if e >= 2 and not exists(r - 1, p, quo(Fraction(2), q_inf), Fraction(2 * n * p ** (e - 1), s * sig_pow(p, e - 1)),
                                         Fraction(2 * n2, s2), primes):
                    break
                rec(fac + [(p, e)], s2, n2, idx + 1)
                e += 1
                if e > hard_cap:
                    raise Fail("exponent cap reached")
        raise Fail("prime list too short")

    rec([], 1, 1, 0)
    return count


# ---------------- prime-count spot checks ----------------

def is_prime(n: int) -> bool:
    if n < 2:
        return False
    small = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
    for p in small:
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in small:  # deterministic for n < 3.3 * 10^24
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def check_counts_file(path: Path, expected_total: int) -> None:
    lines = [ln.split() for ln in path.read_text().splitlines() if ln.strip()]
    need(bool(lines) and lines[-1][0] == "TOTAL", f"{path.name}: missing TOTAL line")
    total = 0
    for parts in lines[:-1]:
        lo, hi, c = (int(x) for x in parts)
        need(0 <= lo < hi and c >= 0, f"{path.name}: bad interval")
        if hi - lo <= 300000:
            got = sum(1 for m in range(lo + 1, hi + 1) if (m & 1) and is_prime(m))
            need(got == c, f"{path.name}: ({lo},{hi}] has {got} primes, recorded {c}")
        total += c
    need(total == expected_total, f"{path.name}: total {total} != recorded {expected_total}")
    need(lines[-1][-1] == f"count={expected_total}", f"{path.name}: TOTAL line mismatch")


def check_v3_file(path: Path, slices: dict) -> None:
    """Round 6 interval file: lines 'e lo hi count' for the slice 3^e || N."""
    sums: dict[str, int] = {}
    nums: dict[str, int] = {}
    with gzip.open(path, "rt") as fh:
        for ln in fh:
            if not ln.strip():
                continue
            e, lo, hi, c = (int(x) for x in ln.split())
            need(0 <= lo < hi and hi > 2**32 and 0 <= c <= hi - lo, f"{path.name}: bad interval")
            if hi - lo <= 1000:
                got = sum(1 for m in range(lo + 1, hi + 1) if (m & 1) and is_prime(m))
                need(got == c, f"{path.name}: ({lo},{hi}] has {got} primes, recorded {c}")
            sums[str(e)] = sums.get(str(e), 0) + c
            nums[str(e)] = nums.get(str(e), 0) + 1
    for e, sl in slices.items():
        need(sl["pi_part"] == sums.get(e, 0), f"slice {e}: pi part differs from the data file")
        need(sl["big_intervals"] == nums.get(e, 0), f"slice {e}: interval count differs from the data file")
    need(set(sums) <= set(slices), "data file has an unrecorded slice")


MR_SAFE = 3317044064679887385961981  # bases 2..41: deterministic below this


def is_prime_41(n: int) -> bool:
    """Deterministic Miller-Rabin with bases 2..41 (valid for n < MR_SAFE)."""
    need(n < MR_SAFE, f"{n} is too large for the deterministic test")
    if n < 2:
        return False
    bases = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41)
    for p in bases:
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in bases:
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def check_witnesses(path: Path, rec: dict, last_slice: int, capped: dict | None = None, cap: int = 0) -> tuple[int, int]:
    """Round 8: explicit six-prime odd PAN with 3^e || N, e >= 10. Returns (number in no
    counted class, number inside a round-10 capped slice). A witness is in a counted class if
    e <= last_slice (uncapped slices) or e is a capped slice and every other exponent <= cap."""
    seen: set[tuple] = set()
    n_free = n_capped = 0
    prime_ok: dict[int, bool] = {}
    by_e: dict[str, int] = {}
    with gzip.open(path, "rt") as fh:
        for ln in fh:
            if not ln.strip():
                continue
            fac = []
            for tok in ln.split():
                b, x = tok.split("^")
                fac.append((int(b), int(x)))
            ps = [p for p, _ in fac]
            need(len(fac) == 6 and ps == sorted(set(ps)) and ps[0] == 3, f"witness {ln.strip()}: not 3 < p2 < ... < p6")
            need(all(x >= 1 for _, x in fac) and fac[0][1] >= 10, f"witness {ln.strip()}: exponent")
            for p in ps:
                if p not in prime_ok:
                    prime_ok[p] = is_prime_41(p)
                need(prime_ok[p], f"witness {ln.strip()}: composite base {p}")
            need(is_opan(fac), f"witness {ln.strip()}: not primitive abundant")
            key = tuple(fac)
            need(key not in seen, f"witness {ln.strip()}: repeated")
            seen.add(key)
            by_e[str(fac[0][1])] = by_e.get(str(fac[0][1]), 0) + 1
            e0 = fac[0][1]
            if e0 <= last_slice:
                continue
            if capped is not None and str(e0) in capped and max(x for _, x in fac[1:]) <= cap:
                n_capped += 1
            else:
                n_free += 1
    need(len(seen) == rec["count"], "witness count differs from the record")
    need(by_e == rec["count_by_v3"], "witness counts by e differ from the record")
    need(max(int(e) for e in by_e) == rec["max_v3"], "largest witness exponent differs from the record")
    return n_free, n_capped


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        r = json.loads(path.read_text())
        only_ints(r)
        need(r.get("problem") == "a303933_opan_six_primes", "wrong problem")
        need(r["published"] == PUBLISHED, "published values differ from the sources")
        a = PUBLISHED["A303933"]
        t1 = PUBLISHED["AHMP2019_table1_odd_squarefree_by_omega"]
        t2 = PUBLISHED["AHMP2019_table2_odd_by_Omega"]
        for rep in r["reproductions"]:
            need(rep["count"] == a[str(rep["k"])], f"reproduction k={rep['k']} wrong")
        need({rep["k"] for rep in r["reproductions"]} == {3, 4, 5}, "missing reproductions")
        g5 = r["exponent_cap_growth_k5"]
        caps = sorted(int(c) for c in g5)
        need(all(g5[str(x)] <= g5[str(y)] for x, y in zip(caps, caps[1:])), "k=5 caps not monotone")
        need(g5[str(caps[-1])] == a["5"], "k=5 largest cap is not a(5)")
        for w in ("5", "6", "7"):
            need(r["squarefree"][w] == t1[w], f"squarefree omega={w} wrong")
        split = r["by_omega_and_Omega"]
        for m in ("5", "6", "7"):
            need(sum(split[m].values()) == t2[m], f"Omega={m} split does not add up to Table 2")
        for w in ("5", "6", "7"):
            need(split[w][w] == t1[w], f"omega=Omega={w} entry is not the squarefree count")
        need(r["omega8_Omega8_from_table1"] == t1["8"], "omega=8 squarefree value")
        need(sum(split["8"].values()) + t1["8"] == t2["8"], "Omega=8 split does not add up")
        kp = r["k7_Omega8_parts"]
        need(kp["table_part"] + kp["pi_part"] == split["8"]["7"], "k=7 Omega=8 parts")
        cap = r["six_prime_exponent_cap"]
        es = sorted(int(e) for e in cap)
        need(es == list(range(1, len(es) + 1)), "six-prime caps not 1..E")
        for e in es:
            c = cap[str(e)]
            need(c["table_part"] + c["pi_part"] == c["count"], f"cap {e} parts")
        need(cap["1"]["count"] == t1["6"], "six-prime squarefree count")
        need(all(cap[str(x)]["count"] < cap[str(x + 1)]["count"] for x in es[:-1]), "caps not increasing")
        lbs = r["six_prime_lower_bounds"]
        prev = cap[str(es[-1])]["count"]
        for e in sorted(int(x) for x in lbs):
            lb = lbs[str(e)]
            need(lb["table_part"] + lb["capped_pi_part_2^34"] == lb["lower_bound"], f"lower bound {e} sum")
            need(lb["lower_bound"] >= prev, f"lower bound {e} below the previous count")
            prev = lb["lower_bound"]
        unc = r["uncapped"]
        need(set(unc) == {"3", "4", "5"}, "uncapped runs: k = 3, 4, 5 expected")
        for k, u in unc.items():
            need(u["count"] == a[k], f"uncapped k={k} differs from the published a({k})")
            need(u["caphit"] == 0, f"uncapped k={k}: a loop reached the safety cap")
        slices = r["six_prime_by_v3"]
        need(sorted(int(e) for e in slices) == list(range(1, len(slices) + 1)) and len(slices) >= 9, "slices e = 1..n (n >= 9) expected")
        tot = 0
        for e, sl in slices.items():
            need(sl["table_part"] + sl["pi_part"] == sl["count"], f"slice {e} parts")
            need(sl["caphit"] == 0, f"slice {e}: a loop reached the safety cap")
            tot += sl["count"]
        need(slices["1"]["pi_part"] == 0 and slices["1"]["big_intervals"] == 0, "slice 1 has no intervals")
        need(r["six_prime_v3_at_most_9"] == tot, "slices do not add up to the recorded total")
        need(tot >= prev, "the slice total is below the capped lower bound")
        need(tot < PUBLISHED["A303933_6_unverified_Liddy_2018"], "slice total above Liddy's value (would contradict it)")
        last = max(int(e) for e in slices)
        cs = r["six_prime_v3_capped"]
        ccap = cs["cap_other_exponents"]
        csl = cs["slices"]
        need(ccap >= 1 and sorted(int(e) for e in csl) == list(range(last + 1, last + 1 + len(csl))), "capped slices must follow the uncapped ones")
        ctot = 0
        for e, sl in csl.items():
            need(sl["table_part"] + sl["pi_part"] == sl["count"], f"capped slice {e} parts")
            need(sl["caphit"] == 0 and sl["s0_big"] == 0, f"capped slice {e}: incomplete run")
            need(int(e) <= ccap, f"capped slice {e}: the cap would cut the exponent of 3")
            ctot += sl["count"]
        need(cs["total"] == ctot, "capped slices do not add up to the recorded total")
        wit = r["explicit_v3_witnesses"]
        extra, inside = check_witnesses(HERE.joinpath("data", "witnesses_v3_ge10.txt.gz"), wit, last, csl, ccap)
        need(wit["beyond_counted_slices"] == extra, "witnesses beyond the counted classes: count differs")
        need(wit["inside_capped_slices"] == inside, "witnesses inside the capped slices: count differs")
        for e, sl in csl.items():
            need(sl["count"] >= wit["count_by_v3"].get(e, 0), f"capped slice {e} has fewer N than its witnesses")
        need(r["a6_lower_bound"] == max(prev, tot + ctot + extra), "a6_lower_bound is not the largest lower bound")
        need(r["a6_lower_bound_minus_liddy"] == r["a6_lower_bound"] - PUBLISHED["A303933_6_unverified_Liddy_2018"], "comparison with Liddy's value is wrong")

        data = HERE.joinpath("data")
        check_counts_file(data.joinpath("pi_counts_k6_E4.txt"), cap["4"]["pi_part"])
        check_counts_file(data.joinpath("pi_counts_k6_E5.txt"), cap["5"]["pi_part"])
        check_counts_file(data.joinpath("pi_counts_k6_E6.txt"), cap["6"]["pi_part"])
        check_counts_file(data.joinpath("pi_counts_k7_Omega8.txt"), kp["pi_part"])
        check_v3_file(data.joinpath("pi_counts_k6_v3_2to9.txt.gz"), slices)
        check_v3_file(data.joinpath("pi_counts_k6_v3_capped.txt.gz"), csl)

        primes = odd_primes(40000)
        need(count_uncapped(3, primes) == a["3"], "uncapped recount a(3)")
        need(count_uncapped(4, primes) == a["4"], "uncapped recount a(4)")
        need(recount(3, 60, None, primes) == a["3"], "recount a(3)")
        need(recount(4, 20, None, primes) == a["4"], "recount a(4) with cap 20")
        need(recount(5, 1, None, primes) == r["squarefree"]["5"], "recount squarefree k=5")
        need(recount(6, 1, None, primes) == r["squarefree"]["6"], "recount squarefree k=6")
        for m in ("5", "6", "7"):
            for kk in (3, 4, 5):
                got = recount(kk, int(m), int(m), primes)
                need(got == split[m][str(kk)], f"recount k={kk} Omega={m}: {got}")
    except Fail as exc:
        print(f"verify.py: FAIL: {exc}", file=sys.stderr)
        return 1
    except (KeyError, TypeError, ValueError, AttributeError, OSError) as exc:
        print(f"verify.py: FAIL: malformed record ({exc!r})", file=sys.stderr)
        return 1
    print("verify.py: all checks passed")
    for k in ("3", "4"):
        print(f"CLAIM: A303933({k}) = {r['uncapped'][k]['count']}")
    print(f"CLAIM: number of odd squarefree primitive abundant numbers with 6 prime factors = {r['squarefree']['6']}")
    wit = r["explicit_v3_witnesses"]
    print(f"CLAIM: number of odd primitive abundant N with 6 distinct primes and 3 to the power at least 10 >= {wit['count']}")
    print(f"CLAIM: there is an odd primitive abundant N with 6 distinct primes and 3^{wit['max_v3']} exactly dividing N")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
