"""Second check of the claims of problems/a083753_palindrome_divisors (account D, claude-opus-5-6).

    uv run python docs/review-d/a083753_palindrome_divisors_check.py

A083753(n) is the least palindrome with exactly n divisors. Let l be the largest prime factor of n. The
exponents of a number P with n divisors, each plus one, multiply to n, so one of them is at least l - 1:
P is a multiple of q^(l-1) for some prime q. For each q with q^(l-1) below the claimed value this lists
every smaller palindrome that is a multiple of q^(l-1) and counts its divisors with sympy.

Listing: the last k digits t of a palindrome fix its first k digits, so a palindrome of D digits lies in
an interval of length 10^(D-k), and it is t mod 10^k and 0 mod q^(l-1): one residue class modulo their
least common multiple. Each choice of t leaves about 10^(D-k) / lcm candidates.
"""

import tomllib
from math import gcd
from multiprocessing import Pool
from pathlib import Path

from sympy import divisor_count, factorint, primerange

CLAIMS = Path(__file__).parents[2] / "problems/a083753_palindrome_divisors/claims.toml"


def palindrome(x):
    return str(x) == str(x)[::-1]


def multiples(q, power, digits, below):
    """All palindromes with that many digits that are multiples of `power`, a power of q, below a bound."""
    if digits == 1:
        return [x for x in range(1, 10) if x % power == 0 and x < below]

    def cost(k):
        common = gcd(10**k, power)
        return 10**k // common * (1 + 10 ** (digits - k) * common // (10**k * power))

    k = min(range(1, digits // 2 + 1), key=cost)
    ten, common = 10**k, gcd(10**k, power)
    modulus = ten // common * power
    # x = power * y with power * y = t mod 10^k
    inverse = pow(power // common, -1, ten // common) if ten > common else 0
    width, found = 10 ** (digits - k), []
    for t in range(common, ten, common):
        if t % 10 == 0:
            continue
        low = int(str(t).zfill(k)[::-1]) * width
        if low >= below:
            continue
        x = power * (t // common * inverse % (ten // common))
        x += -((x - low) // modulus) * modulus
        while x < low:
            x += modulus
        while x < low + width and x < below:
            if palindrome(x):
                found.append(x)
            x += modulus
    return found


def job(task):
    return multiples(*task)


def tasks(n, below):
    power = max(factorint(n)) - 1
    for q in primerange(2, below):
        if q**power >= below:
            return
        for digits in range(len(str(q**power)), len(str(below)) + 1):
            yield q, q**power, digits, below


def main():
    for power, q in ((8, 2), (9, 3), (5, 5), (49, 7)):  # the listing against a plain scan
        for digits in range(1, 7):
            plain = [x for x in range(10 ** (digits - 1), 10**digits) if x % power == 0 and palindrome(x)]
            assert sorted(multiples(q, power, digits, 10**digits)) == plain, (power, digits)
    failed = False
    with Pool(6) as pool:
        for claim in tomllib.loads(CLAIMS.read_text())["claim"]:
            n, value = claim["parameters"]["n"], int(claim["value"])
            good = palindrome(value) and divisor_count(value) == n
            if claim["kind"] == "exact":
                smaller = {x for found in pool.imap_unordered(job, tasks(n, value)) for x in found}
                rivals = [x for x in smaller if divisor_count(x) == n]
                # the same listing must find the value itself when the bound lets it in
                seen = any(value in found for found in pool.imap_unordered(job, tasks(n, value + 1)))
                good = good and not rivals and seen
                note = f"{len(smaller)} smaller palindromes looked at, {len(rivals)} with {n} divisors"
            else:
                note = "a palindrome with that many divisors; not shown to be the least"
            failed |= not good
            print(f"{'ok  ' if good else 'FAIL'} A083753({n}) {'=' if claim['kind'] == 'exact' else '<='} {value}: {note}", flush=True)
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
