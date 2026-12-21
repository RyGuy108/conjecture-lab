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
   interval of length <= 300000 is recounted with a deterministic Miller-Rabin test.
Exact integer arithmetic only.
"""

from __future__ import annotations

import json
import math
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


def recount(k: int, ecap: int, omega_total: int | None, primes: list[int]) -> int:
    """Count odd primitive abundant N with k distinct primes, exponents <= ecap
    (and Omega(N) = omega_total if given), scanning every candidate."""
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
                rec(fac + [(p, e)], s2, n2, idx + 1)
        raise Fail("prime list too short in recount")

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
        need(r["a6_lower_bound"] == prev, "a6_lower_bound is not the largest lower bound")

        data = HERE.joinpath("data")
        check_counts_file(data.joinpath("pi_counts_k6_E4.txt"), cap["4"]["pi_part"])
        check_counts_file(data.joinpath("pi_counts_k6_E5.txt"), cap["5"]["pi_part"])
        check_counts_file(data.joinpath("pi_counts_k6_E6.txt"), cap["6"]["pi_part"])
        check_counts_file(data.joinpath("pi_counts_k7_Omega8.txt"), kp["pi_part"])

        primes = odd_primes(40000)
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
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
