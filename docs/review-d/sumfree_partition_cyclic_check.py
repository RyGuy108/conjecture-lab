"""Account D review checker for sumfree_partition_cyclic (written from STATEMENT.md).

S_k(n) = max |A|, A a subset of Z/nZ that is a union of k sum-free sets (no x, y, z in one set,
x = y allowed, with x + y = z mod n). Integers only. Does not import anything from problems/.

    python3 docs/review-d/sumfree_partition_cyclic_check.py
        static checks: every witness in result.json, the claim string in status.toml, the OEIS
        data as fetched 2026-12-22, 2*A211316(n) for odd n, divisor lifting, RESULT.md tables,
        brute force for small n.
    python3 docs/review-d/sumfree_partition_cyclic_check.py upper K N M WORKDIR [LRATD]
        builds this file's own CNF for "some M elements of Z/NZ split into K sum-free sets",
        runs cadical; SAT: decodes the model and checks it as a witness; UNSAT: if LRATD (the
        compiled sumfree_partition_cyclic_lrat.c) is given, checks cadical's LRAT proof with it.
        Prints one line: K N M SAT|UNSAT solve_s [VERIFIED|FAILED check_s lrat_bytes].

CNF of this file (different from verify_upper.py's: counts used elements, not unused ones, and
does not require the parts to be disjoint). N = n - 1.
  c(i,j), 1 <= i <= N, 0 <= j < k: "i is in part j".   u(i): "i is counted".
  t(i,j), 1 <= i <= N, max(1, m-(N-i)) <= j <= min(i, m): "at least j of u(1..i) are true".
  A. u(i) -> c(i,0) v ... v c(i,k-1).
  B. for every part j and every x <= y in 1..N with z = (x+y) mod n != 0: not all of
     c(x,j), c(y,j), c(z,j)  (duplicates in the clause merged; z = 0 cannot be in a part).
  C. t(i,j) -> t(i-1,j) v u(i);  t(i,j) -> t(i-1,j) v t(i-1,j-1);  where t(i',0) is true and
     t(i',j') with j' > i' is false, and t(i',j') with j' < m-(N-i') (too few left to reach m,
     so never needed) is not referenced because the band is closed under both steps; unit t(N,m).
  D. c(i,j) -> c(1,j-1) v ... v c(i-1,j-1) for j >= 1.
Soundness (UNSAT implies S_k(n) < m): let A be a union of k sum-free sets with |A| >= m. Make
the sets disjoint (drop repeats; subsets of sum-free sets are sum-free). Order the nonempty
sets by least element and put them first. Set c(i,j) iff i is in set j, u(i) iff i in A,
t(i,j) iff at least j of 1..i are in A.
A holds; B holds since a set with x, y, z = x + y would not be sum-free, and 0 is in no
sum-free set; C: if at least j of 1..i are in A then either at least j of 1..i-1 are, or i is
in A and at least j-1 of 1..i-1 are; t(N,m) holds as |A| >= m; D: the least element of set j-1
is below the least element of set j, which is <= i.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import time
import tomllib
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROB = ROOT / "problems" / "sumfree_partition_cyclic"

# OEIS %S/%T lines fetched by the reviewer on 2026-12-22 (oeis.org/search?q=id:A...&fmt=text).
OEIS = {
    2: "1,2,3,4,4,4,6,6,8,8,9,8,9,12,12,12,12,12,16,14,16,16,18,20,17,18,21,"
       "20,24,20,24,24,24,28,27,24,25,26,32,28",
    3: "1,2,3,4,5,6,7,8,9,10,11,12,13,13,14,14,16,16,18,18,20,20,22,22,24,24,"
       "26,26,27,26,28,30,29,30,33,32,33,36,36",
}
A211316 = ("1,1,2,2,3,2,4,3,5,4,6,4,7,6,8,6,9,6,10,7,11,8,12,10,13,9,14,10,15,10,"
           "16,12,17,14,18,12,19,13,20,14,21,14,22,18,23,16,24,16,25,18,26,18,27,"
           "22,28,19,29,20,30,20,31,21,32,26,33,22,34,24,35,24")


def oeis(k: int) -> dict[int, int]:
    return {n: int(v) for n, v in enumerate(OEIS[k].split(","), start=2)}


def s1_formula(n: int) -> int:
    """Diananda-Yap / Green-Ruzsa value of the largest sum-free subset of Z/nZ."""
    primes = [p for p in range(2, n + 1) if n % p == 0 and all(p % q for q in range(2, p))]
    for p in primes:
        if p % 3 == 2:
            return n * (p + 1) // (3 * p)
    return n // 3 if n % 3 == 0 else (n - 1) // 3


def is_sum_free(part: set[int], n: int) -> bool:
    return not any((x + y) % n in part for x in part for y in part)


def check_witness(k: int, n: int, value: int, classes: list[list[int]]) -> None:
    assert len(classes) == k, (k, n, "number of parts")
    seen: set[int] = set()
    for part in classes:
        assert all(type(x) is int and 0 <= x < n for x in part), (k, n, "range")
        s = set(part)
        assert len(s) == len(part) and not (s & seen), (k, n, "repeat")
        assert is_sum_free(s, n), (k, n, "not sum-free")
        seen |= s
    assert len(seen) == value, (k, n, "size")


def brute(k: int, n: int) -> int:
    """S_k(n) by trying every map {1..n-1} -> {unused, 0..k-1} (small n only)."""
    best = 0
    for colours in product(range(k + 1), repeat=n - 1):
        used = sum(1 for c in colours if c)
        if used <= best:
            continue
        if all(is_sum_free({i + 1 for i, c in enumerate(colours) if c == j}, n) for j in range(1, k + 1)):
            best = used
    return best


def build_cnf(k: int, n: int, m: int) -> tuple[int, list[list[int]]]:
    big = n - 1
    c = lambda i, j: (i - 1) * k + j + 1  # noqa: E731
    u = lambda i: k * big + i  # noqa: E731
    nxt = k * big + big
    tvar: dict[tuple[int, int], int] = {}
    for i in range(1, big + 1):
        for j in range(max(1, m - (big - i)), min(i, m) + 1):
            nxt += 1
            tvar[(i, j)] = nxt
    clauses: list[list[int]] = []
    for i in range(1, big + 1):
        clauses.append([-u(i)] + [c(i, j) for j in range(k)])
    for x in range(1, big + 1):
        for y in range(x, big + 1):
            z = (x + y) % n
            if z == 0:
                continue
            for j in range(k):
                clauses.append(sorted({-c(x, j), -c(y, j), -c(z, j)}))

    def t(i: int, j: int):  # True / False / variable
        if j <= 0:
            return True
        if j > i:
            return False
        return tvar[(i, j)]

    for (i, j), v in tvar.items():
        for other in (u(i), t(i - 1, j - 1)):
            a = t(i - 1, j)
            if a is True or other is True:
                continue
            clauses.append([-v] + [lit for lit in (a, other) if lit is not False])
    clauses.append([tvar[(big, m)]] if m >= 1 else [])
    for j in range(1, k):
        for i in range(1, big + 1):
            clauses.append([-c(i, j)] + [c(h, j - 1) for h in range(1, i)])
    return nxt, clauses


def upper(k: int, n: int, m: int, work: Path, lratd: str | None) -> str:
    assert 1 <= m <= n - 1
    nvars, clauses = build_cnf(k, n, m)
    work.mkdir(parents=True, exist_ok=True)
    cnf = work / f"k{k}_n{n}_m{m}.cnf"
    proof = work / f"k{k}_n{n}_m{m}.lrat"
    cnf.write_text(f"p cnf {nvars} {len(clauses)}\n" + "".join(" ".join(map(str, cl)) + " 0\n" for cl in clauses))
    t0 = time.monotonic()
    run = subprocess.run(["cadical", "--lrat=true", "--binary=false", str(cnf), str(proof)],
                         capture_output=True, text=True)
    solve = int(time.monotonic() - t0)
    out = f"{k} {n} {m} "
    if run.returncode == 10:
        model = {int(x) for line in run.stdout.splitlines() if line.startswith("v ") for x in line.split()[1:]}
        big = n - 1
        classes = [[i for i in range(1, big + 1) if (i - 1) * k + j + 1 in model] for j in range(k)]
        counted = [i for i in range(1, big + 1) if k * big + i in model]
        assert len(counted) >= m and all(any(i in p for p in classes) for i in counted)
        # parts may overlap in a model; make them disjoint, restrict to counted elements
        seen: set[int] = set()
        disjoint = []
        for p in classes:
            q = [i for i in p if i in counted and i not in seen]
            seen.update(q)
            disjoint.append(q)
        check_witness(k, n, len(counted), disjoint)
        out += f"SAT {solve}s model checked as a witness of size {len(counted)}"
    elif run.returncode == 20:
        out += f"UNSAT {solve}s"
        if lratd:
            t0 = time.monotonic()
            chk = subprocess.run([lratd, str(cnf), str(proof)], capture_output=True, text=True)
            ok = chk.returncode == 0 and chk.stdout.startswith("VERIFIED")
            out += f" {'VERIFIED' if ok else 'FAILED ' + chk.stderr.strip()} {int(time.monotonic() - t0)}s {proof.stat().st_size}"
    else:
        out += f"cadical exit {run.returncode}"
    proof.unlink(missing_ok=True)
    cnf.unlink(missing_ok=True)
    return out


def static_checks() -> None:
    rows = json.loads((PROB / "result.json").read_text())["witnesses"]
    val: dict[tuple[int, int], int] = {}
    for r in rows:
        check_witness(r["k"], r["n"], r["value"], r["classes"])
        assert (r["k"], r["n"]) not in val
        val[(r["k"], r["n"])] = r["value"]
    print(f"witnesses: {len(rows)} partitions are disjoint, in 1..n-1, sum-free, of the stated size")

    # OEIS data and the copy inside verify.py
    text = (PROB / "verify.py").read_text()
    for k in (2, 3):
        pub = oeis(k)
        assert all(val[(k, n)] == v for n, v in pub.items()), k
        flat = re.sub(r"\s+", "", text)
        assert re.sub(r"\s+", "", OEIS[k]).replace(",", ",") in flat.replace(",\n", ","), f"verify.py PUBLISHED[{k}]"
    print("OEIS: result.json equals A396815 (n = 2..41) and A396816 (n = 2..40) as fetched 2026-12-22;"
          " verify.py's PUBLISHED lists are the same")

    # A211316 formula against the OEIS data, and S_2 = 2 S_1 for odd n
    s1 = {n: int(v) for n, v in enumerate(A211316.split(","), start=2)}
    assert all(s1_formula(n) == v for n, v in s1.items())
    odd = [n for n in range(3, 73, 2) if (2, n) in val]
    assert odd == list(range(3, 66, 2)), odd
    assert all(val[(2, n)] == 2 * s1_formula(n) for n in odd)
    print(f"odd n: S_2(n) = 2*A211316(n) for every recorded odd n ({odd[0]}..{odd[-1]});"
          f" A211316 formula equals its OEIS data for n = 2..{max(s1)}")

    # claim string
    claim = tomllib.loads((ROOT / "status.toml").read_text())["problems"]["sumfree_partition_cyclic"]["claim"]
    m3 = re.search(r"n = 41\.\.70 = ([\d, ]+);", claim)
    m2 = re.search(r"even n = 42\.\.72 = ([\d, ]+)\.", claim)
    c3 = [int(x) for x in m3.group(1).split(",")]
    c2 = [int(x) for x in m2.group(1).split(",")]
    assert c3 == [val[(3, n)] for n in range(41, 71)], "claim k=3"
    assert c2 == [val[(2, n)] for n in range(42, 73, 2)], "claim k=2"
    print("claim: the 30 + 16 values in status.toml equal result.json")

    # RESULT.md tables
    res = (PROB / "RESULT.md").read_text()
    nums = [[int(x) for x in re.findall(r"\d+", line.split("|", 2)[2])] for line in res.splitlines()
            if line.startswith("| S_")]
    assert nums[0] + nums[1] == c3 and nums[2] == c2, "RESULT.md tables"
    oddline = re.search(r"\((28, 36[\d, ]+)\)", res).group(1)
    assert [int(x) for x in oddline.split(",")] == [val[(2, n)] for n in range(43, 66, 2)]
    print("RESULT.md: tables and the odd-n list equal result.json")

    # bounds every value must satisfy, and the lifting statements in RESULT.md
    for (k, n), v in val.items():
        assert v <= n - 1 and v <= k * s1_formula(n)
        if k == 3 and (2, n) in val:
            assert v >= val[(2, n)]
        for d in range(2, n):
            if n % d == 0:
                assert v >= (n // d) * val[(k, d)], ("lifting", k, n, d)
    lift = lambda k, n: max([(n // d) * val[(k, d)] for d in range(2, n) if n % d == 0], default=0)  # noqa: E731
    above3 = {n: (val[(3, n)], lift(3, n)) for n in range(41, 71)
              if any(n % d == 0 for d in range(2, n)) and val[(3, n)] > lift(3, n)}
    above2 = {n: (val[(2, n)], lift(2, n)) for n in range(42, 73, 2) if val[(2, n)] > lift(2, n)}
    print("lifting: every value is >= (n/d) S_k(d), <= n-1, <= k*A211316(n), and S_3 >= S_2")
    print(f"  composite n in 41..70 with S_3(n) above the lifting bound: {above3}")
    print(f"  even n in 42..72 with S_2(n) above the lifting bound: {above2}")
    tight = {(k, n) for (k, n), v in val.items() if v == k * s1_formula(n)}
    print(f"  new terms equal to the trivial bound k*A211316(n): "
          f"{sorted((k, n) for k, n in tight if (k == 3 and n >= 41) or (k == 2 and n >= 42 and n % 2 == 0))}")

    # upper_bounds.json covers every value below n - 1 with m = value + 1
    runs = json.loads((PROB / "upper_bounds.json").read_text())["runs"]
    have = {(r["k"], r["n"], r["m"]) for r in runs}
    need = {(k, n, v + 1) for (k, n), v in val.items() if v < n - 1}
    assert have == need and len(runs) == len(have), (have ^ need)
    print(f"upper_bounds.json: {len(runs)} runs = exactly the (k, n, value + 1) with value < n - 1;"
          f" solve {sum(r['solve_seconds'] for r in runs)} s, check {sum(r['check_seconds'] for r in runs)} s")

    for k, top in ((2, 11), (3, 9)):
        for n in range(2, top + 1):
            assert brute(k, n) == val[(k, n)], (k, n)
    print("brute force: S_2(n) for n <= 11 and S_3(n) for n <= 9 equal result.json")


if __name__ == "__main__":
    if len(sys.argv) >= 6 and sys.argv[1] == "upper":
        k, n, m = (int(x) for x in sys.argv[2:5])
        print(upper(k, n, m, Path(sys.argv[5]), sys.argv[6] if len(sys.argv) > 6 else None), flush=True)
    else:
        static_checks()
