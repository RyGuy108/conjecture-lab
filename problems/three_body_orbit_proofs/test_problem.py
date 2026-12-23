"""Tests for problems/three_body_orbit_proofs: search.py records what verify.py certifies.

`conjecture-lab check` runs verify.py and its part scripts on every recorded orbit; these tests use the control
orbit (self-dual 1, about half a minute) and fast checks of the interval arithmetic.
"""

from __future__ import annotations

import json
import re
import random
from fractions import Fraction
from pathlib import Path

from problems.three_body_orbit_proofs import search, verify

HERE = Path(__file__).resolve().parent


def test_verify_accepts_recorded_control_orbit() -> None:
    assert verify.main([str(HERE / "result.json"), "selfdual_1"]) == 0


def test_search_reproduces_recorded_control_orbit() -> None:
    _, orb, _ = search.attempt("selfdual_1")
    recorded = [o for o in json.loads((HERE / "result.json").read_text())["orbits"] if o["name"] == "selfdual_1"]
    assert orb == recorded[0]


def test_verify_rejects_float_input(tmp_path: Path) -> None:
    bad = tmp_path / "bad.json"
    bad.write_text('{"orbits": [{"name": "a", "x": 0.5}]}')
    assert verify.main([str(bad)]) == 1


def _contains(iv, q: Fraction) -> bool:
    return Fraction(iv[0], verify.ONE) <= q <= Fraction(iv[1], verify.ONE)


def test_interval_operations_enclose_exact_results() -> None:
    verify.configure(64)
    rng = random.Random(3)
    for _ in range(2000):
        a = Fraction(rng.randrange(-10**6, 10**6), rng.randrange(1, 10**4))
        b = Fraction(rng.randrange(-10**6, 10**6), rng.randrange(1, 10**4))
        ia, ib = verify.iv_frac(a), verify.iv_frac(b)
        assert _contains(ia, a)
        assert _contains(verify.add(ia, ib), a + b)
        assert _contains(verify.sub(ia, ib), a - b)
        assert _contains(verify.mul(ia, ib), a * b)
        assert _contains(verify.sqr(ia), a * a)
        assert _contains(verify.div_int(ia, 7), a * Fraction(1, 7))
        if b > 0:
            assert _contains(verify.recip(ib), Fraction(b.denominator, b.numerator))
            r = verify.sqrt_iv(ib)
            lo, hi = Fraction(r[0], verify.ONE), Fraction(r[1], verify.ONE)
            assert lo * lo <= b <= hi * hi


def test_convolution_helpers_enclose_exact_results() -> None:
    verify.configure(64)
    rng = random.Random(7)
    for k in range(10):
        for _ in range(50):
            xs_q = [Fraction(rng.randrange(-200, 201), 16) for _ in range(k + 1)]
            ys_q = [Fraction(rng.randrange(-200, 201), 16) for _ in range(k + 1)]
            # Widen intervals so some straddle zero.
            xs = [(verify.iv_frac(q)[0] - rng.randrange(0, verify.ONE), verify.iv_frac(q)[1] + rng.randrange(0, verify.ONE)) for q in xs_q]
            ys = [(verify.iv_frac(q)[0] - rng.randrange(0, verify.ONE), verify.iv_frac(q)[1] + rng.randrange(0, verify.ONE)) for q in ys_q]
            exact_conv = sum(xs_q[i] * ys_q[k - i] for i in range(k + 1))
            exact_self = sum(xs_q[i] * xs_q[k - i] for i in range(k + 1))
            assert _contains(verify._conv(xs, ys, k), exact_conv)
            assert _contains(verify._self_conv(xs, k), exact_self)
            if k >= 1:
                for ci, ck in ((1, 2), (3, 2)):
                    exact_w = sum(-(ci * i + ck * k) * xs_q[i] * ys_q[k - i] for i in range(1, k + 1))
                    assert _contains(verify._wconv(xs, ys, k, ci, ck), exact_w)


def test_inverse_bound_encloses_inverse() -> None:
    verify.configure(96)
    rng = random.Random(5)
    n = 4
    # A rotation-like dyadic matrix: orthonormalise random columns.
    cols = [[rng.randrange(-verify.ONE, verify.ONE) for _ in range(n)] for _ in range(n)]
    q = verify.orthonormal(cols)
    B = [[q[j][i] for j in range(n)] for i in range(n)]
    inv = verify.inverse_bound(B)
    Bf = [[Fraction(v, verify.ONE) for v in row] for row in B]
    # Exact inverse by Gauss-Jordan over the rationals.
    M = [row[:] + [Fraction(int(i == j)) for j in range(n)] for i, row in enumerate(Bf)]
    for c in range(n):
        p = next(r for r in range(c, n) if M[r][c] != 0)
        M[c], M[p] = M[p], M[c]
        piv = M[c][c]
        M[c] = [v * Fraction(piv.denominator, piv.numerator) for v in M[c]]
        for r in range(n):
            if r != c and M[r][c] != 0:
                f = M[r][c]
                M[r] = [a - f * b for a, b in zip(M[r], M[c])]
    for i in range(n):
        for j in range(n):
            assert _contains(inv[i][j], M[i][n + j])


def _exact_sym(test: str, Z: list[Fraction]) -> tuple[list[Fraction], list[list[Fraction]]]:
    """_sym_values evaluated on point intervals, read back as exact rationals (the inputs are
    dyadic with few bits, so at 128 bits every operation is exact)."""
    verify.configure(128)
    g, dg = verify._sym_values(test, [verify.iv_frac(z) for z in Z])
    for iv in g + [v for row in dg for v in row]:
        assert iv[0] == iv[1]
    return [Fraction(v[0], verify.ONE) for v in g], [[Fraction(v[0], verify.ONE) for v in row] for row in dg]


def _reflect(line: tuple[Fraction, Fraction], v: tuple[Fraction, Fraction]) -> tuple[Fraction, Fraction]:
    a, b = line
    n2 = a * a + b * b
    d = (v[0] * a + v[1] * b) / n2
    return (2 * d * a - v[0], 2 * d * b - v[1])


def test_reflection_conditions_vanish_exactly_on_fixed_states() -> None:
    rng = random.Random(11)

    def r() -> Fraction:
        return Fraction(rng.randrange(-64, 65), 16)

    for _ in range(200):
        line = (r(), r())
        if line == (0, 0):
            continue
        # Syzygy: all bodies on the line through the origin, velocities perpendicular to it.
        a1, a2 = r(), r()
        q1, q2 = (a1 * line[0], a1 * line[1]), (a2 * line[0], a2 * line[1])
        b1, b2 = r(), r()
        v1, v2 = (-b1 * line[1], b1 * line[0]), (-b2 * line[1], b2 * line[0])
        g, _ = _exact_sym("syzygy", [*q1, *q2, *v1, *v2])
        assert g == [0, 0, 0]
        # Isosceles: q1 on the line, q3 = S q2, v1 perpendicular, v3 = -S v2.
        q1 = (a1 * line[0], a1 * line[1])
        n2 = line[0] * line[0] + line[1] * line[1]  # scale so the reflections stay dyadic
        q2 = (n2 * r(), n2 * r())
        sq2 = _reflect(line, q2)
        q1 = (-(q2[0] + sq2[0]), -(q2[1] + sq2[1]))  # q1 = -(q2 + q3), automatically on the line
        v2 = (n2 * r(), n2 * r())
        sv2 = _reflect(line, v2)
        v1 = (sv2[0] - v2[0], sv2[1] - v2[1])  # v1 = -(v2 + v3) with v3 = -S v2
        if q1 == (0, 0):
            continue
        g, _ = _exact_sym("isosceles", [*q1, *q2, *v1, *v2])
        assert g == [0, 0, 0]
        # Isosceles_12: q3 on the line, q2 = S q1, v3 perpendicular, v2 = -S v1.
        q1_12 = (n2 * r(), n2 * r())
        q2_12 = _reflect(line, q1_12)
        if (q1_12[0] + q2_12[0], q1_12[1] + q2_12[1]) == (0, 0):
            continue
        v1_12 = (n2 * r(), n2 * r())
        sv1_12 = _reflect(line, v1_12)
        v2_12 = (-sv1_12[0], -sv1_12[1])
        g, _ = _exact_sym("isosceles_12", [*q1_12, *q2_12, *v1_12, *v2_12])
        assert g == [0, 0, 0]


def test_reflection_conditions_detect_asymmetric_states_and_gradients_are_exact() -> None:
    rng = random.Random(13)

    def r() -> Fraction:
        return Fraction(rng.randrange(-64, 65), 16)

    for test in ("syzygy", "isosceles", "isosceles_12"):
        nonzero = 0
        for _ in range(100):
            Z = [r() for _ in range(8)]
            H = [r() * Fraction(1, 4) for _ in range(8)]
            g0, _ = _exact_sym(test, Z)
            g1, _ = _exact_sym(test, [z + h for z, h in zip(Z, H)])
            # G is quadratic, so G(Z + H) - G(Z) = DG(Z + H/2) H exactly.
            _, dgm = _exact_sym(test, [z + h * Fraction(1, 2) for z, h in zip(Z, H)])
            for k in range(3):
                assert g1[k] - g0[k] == sum(dgm[k][j] * H[j] for j in range(8))
            nonzero += any(v != 0 for v in g0)
        assert nonzero >= 95


def test_verify_rejects_malformed_reflection_inputs(tmp_path: Path) -> None:
    for name in ("syzygy_with_components.json", "unknown_test.json"):
        assert verify.main([str(HERE / "controls" / "verify" / "bad" / name)]) == 1


def test_dot_products_match_folded_mul() -> None:
    rng = random.Random(7)
    verify.configure(96)
    one = verify.ONE

    def iv() -> tuple[int, int]:
        a = rng.randrange(-4 * one, 4 * one)
        w = rng.choice([0, 1, rng.randrange(one), rng.randrange(8 * one)])
        kind = rng.randrange(3)
        return (a, a + w) if kind == 0 else (a - w, a) if kind == 1 else (a - w, a + w)

    for _ in range(300):
        n = rng.randrange(0, 12)
        xs = [iv() for _ in range(n)]
        ys = [iv() for _ in range(n)]
        ws = [rng.randrange(-60, 60) for _ in range(n)]
        acc, accw = verify.ZERO, verify.ZERO
        for x, y, w in zip(xs, ys, ws):
            acc = verify.add(acc, verify.mul(x, y))
            accw = verify.add(accw, verify.mul_int(verify.mul(x, y), w))
        assert verify.dot(xs, ys) == acc
        assert verify.dot_w(xs, ys, ws) == accw


def test_parts_cover_recorded_orbits_and_are_listed() -> None:
    import tomllib

    status = tomllib.loads((HERE.parents[1] / "status.toml").read_text(encoding="utf-8"))
    assert status["problems"]["three_body_orbit_proofs"]["verify"] == list(verify.PARTS)
    for script in verify.PARTS:
        path = HERE / script
        assert path.read_bytes() == (HERE / "verify.py").read_bytes()
        if script != "verify.py":
            assert path.is_symlink() and path.resolve() == (HERE / "verify.py").resolve()
    orbits = json.loads((HERE / "result.json").read_text())["orbits"]
    seen = [o["name"] for script in verify.PARTS for o in verify._part(orbits, script)]
    assert sorted(seen) == sorted(o["name"] for o in orbits)


def test_a_path_to_the_whole_record_checks_only_this_scripts_part(monkeypatch, capsys) -> None:
    ran: list[str] = []
    monkeypatch.setattr(verify, "_run_one", lambda o: (ran.append(o["name"]), True, o["name"]))
    monkeypatch.setattr(verify.os, "cpu_count", lambda: 1)  # no worker processes, so the stub is used
    record, control = str(HERE / "result.json"), str(HERE / "controls/verify/good/selfdual_15_syzygy.json")
    for args, names in (
        ([record], list(verify.PARTS["verify.py"])),
        ([record, "all"], [o["name"] for o in json.loads((HERE / "result.json").read_text())["orbits"]]),
        ([record, "sol_17"], ["sol_17"]),
        ([control], ["selfdual_15"]),
    ):
        ran.clear()
        assert verify.main(args) == 0
        assert ran == names
        claimed = re.findall(r"^CLAIM: for (?:each of the orbits|the orbit) (.*?) of the record", capsys.readouterr().out, re.M)
        assert sorted(", ".join(claimed).split(", ")) == sorted(names)


def test_a_record_with_a_broken_entry_is_refused(tmp_path, monkeypatch, capsys) -> None:
    monkeypatch.setattr(verify, "_run_one", lambda o: (o["name"], True, o["name"]))
    data = json.loads((HERE / "result.json").read_text())
    for entry in ({}, "selfdual_4", {"name": ["selfdual_4"]}):
        copy = tmp_path / "copy.json"
        copy.write_text(json.dumps({"orbits": [*data["orbits"], entry]}))
        assert verify.main([str(copy)]) == 1
        assert "CLAIM" not in capsys.readouterr().out


def test_part_rejects_incomplete_split() -> None:
    orbits = json.loads((HERE / "result.json").read_text())["orbits"]
    extra = dict(orbits[0], name="not_assigned")
    for bad in (orbits[1:], orbits + [extra], orbits + [orbits[0]]):
        try:
            verify._part(bad, "verify.py")
        except ValueError:
            continue
        raise AssertionError("an incomplete split was accepted")
    try:
        verify._part(orbits, "verify_other.py")
    except ValueError:
        return
    raise AssertionError("an unknown part script was accepted")
