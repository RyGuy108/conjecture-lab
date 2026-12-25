"""Tests for problems/cyclic_ramsey_nested_words: the two ways to compute M(w), the families, the
finite check of Theorem 9, the blow-up lemma, and the numbers quoted in PROOF.md."""

from __future__ import annotations

import itertools
import json
import random
from pathlib import Path

import pytest

from problems.cyclic_ramsey_nested_words import search, verify, verify_lowgroup

HERE = Path(verify.__file__).parent


# ---- the definitions, taken literally ----


def literal_largest_nested(n, red):
    """The largest k such that some 2k-subset of the circle, read from some point of it once around
    as x_1 < ... < x_k < y_k < ... < y_1, has all k chords {x_i, y_i} red."""
    best = 0
    for k in range(1, n // 2 + 1):
        found = any(
            all(red(v[i], v[2 * k - 1 - i]) for i in range(k))
            for s in itertools.combinations(range(n), 2 * k)
            for v in (s[turn:] + s[:turn] for turn in range(2 * k))
        )
        if not found:
            break
        best = k
    return best


def linear_largest_nested(n, red):
    """The same without going around the circle (x_1 < ... < y_1 as integers): too small in general."""
    best = 0
    for k in range(1, n // 2 + 1):
        if any(
            all(red(s[i], s[2 * k - 1 - i]) for i in range(k))
            for s in itertools.combinations(range(n), 2 * k)
        ):
            best = k
    return best


def table_largest_nested(n, red):
    """For any colouring: interval table for every cut (used for the blow-ups, which are longer)."""
    best = 0
    for cut in range(n):
        f = [[0] * n for _ in range(n)]
        for width in range(1, n):
            for a in range(n - width):
                b = a + width
                f[a][b] = max(
                    f[a + 1][b],
                    f[a][b - 1],
                    (f[a + 1][b - 1] if width > 1 else 0) + (1 if red((cut + a) % n, (cut + b) % n) else 0),
                )
        best = max(best, f[0][n - 1])
    return best


def has_blue_clique(n, red, size):
    return any(
        all(not red(a, b) for a, b in itertools.combinations(s, 2)) for s in itertools.combinations(range(n), size)
    )


def test_both_methods_match_the_definition():
    rng = random.Random(36)
    around = 0
    for _ in range(400):
        n, letters = rng.randint(1, 9), rng.randint(1, 4)
        word = [rng.randrange(letters) for _ in range(n)]
        want = literal_largest_nested(n, lambda a, b: word[a] == word[b])
        assert verify.max_nested_red(word) == want, word
        assert search.largest_nested(word) == want, word
        around += linear_largest_nested(n, lambda a, b: word[a] == word[b]) < want
    assert around >= 10  # words where a wrong, linear reading would give a smaller number


def test_letters_bound_the_blue_cliques():
    """At most l - 1 letters means no blue K_l, and as many letters as occur form a blue clique."""
    rng = random.Random(10)
    for _ in range(100):
        n = rng.randint(2, 8)
        word = [rng.randrange(3) for _ in range(n)]
        used = len(set(word))
        assert has_blue_clique(n, lambda a, b: word[a] == word[b], used)
        assert not has_blue_clique(n, lambda a, b: word[a] == word[b], used + 1)


# ---- the record ----


def recorded():
    return json.loads((HERE / "result.json").read_text())["entries"]


def test_recorded_words(capsys):
    assert verify.main([]) == 0
    lines = capsys.readouterr().out.splitlines()
    for e in recorded():
        assert f"CLAIM: R_cyc(NM_{2 * e['k']},K_{e['l']}) >= {e['n'] + 1}" in lines


def test_recorded_words_by_the_second_method():
    for e in recorded():
        word = search.points(e["runs"])
        assert len(word) == e["n"] >= e["k"] * e["l"]
        assert len(set(word)) == e["l"] - 1
        assert search.largest_nested(word) == e["k"] - 1


def test_files_are_what_search_builds():
    assert (HERE / "result.json").read_text(encoding="utf-8") == search.result_text()
    assert (HERE / "families.json").read_text(encoding="utf-8") == search.families_text()


@pytest.mark.parametrize("change", [("n", 1), ("k", -1), ("l", -1)])
def test_one_better_is_rejected(tmp_path, change):
    """The headline word does not show a longer word, a smaller k or a smaller l."""
    key, step = change
    doc = json.loads((HERE / "result.json").read_text())
    doc["entries"] = doc["entries"][:1]
    doc["entries"][0][key] += step
    path = tmp_path / "result.json"
    path.write_text(json.dumps(doc))
    assert verify.main([str(path)]) == 1


@pytest.mark.parametrize("module", [verify, verify_lowgroup])
def test_controls(module):
    folder = HERE / "controls" / Path(module.__file__).stem
    good, bad = sorted((folder / "good").iterdir()), sorted((folder / "bad").iterdir())
    assert good and bad
    for path in good:
        assert module.main([str(path)]) == 0, path.name
    for path in bad:
        assert module.main([str(path)]) == 1, path.name


# ---- the families of PROOF.md ----


def test_theorem_1_family():
    """Rebuilt here from the construction in PROOF.md, not taken from search.py."""
    for r in range(4, 13):
        length = {0: 7, 1: 2, r: 4}
        runs = [[s % r, length.get(s % (r + 1), 1)] for s in range(r * (r + 1))]
        word = [letter for letter, c in runs for _ in range(c)]
        assert runs == search.family(1, r)
        assert len(word) == r * (r + 11)
        most = verify.max_nested_red(word)
        assert most <= r + 8  # Theorem 1
        assert most == r + 8 == search.largest_nested(word)  # "computed, not needed"
        # l = r + 1, k = l + 8: the bound of Theorem 1 beats kl exactly from l = 10 on
        l, k = r + 1, r + 9
        assert len(word) + 1 == l * l + 9 * l - 9 == k * l + l - 9


@pytest.mark.parametrize("j,last,n,most", [
    (1, 12, lambda r: r * (r + 11), lambda r: r + 8),
    (2, 11, lambda r: r * (2 * r + 19), lambda r: 2 * r + 14),
    (3, 9, lambda r: r * (3 * r + 27), lambda r: 3 * r + 20),
])
def test_theorem_9_families(j, last, n, most):
    for r in range(4, last + 1):
        word = search.points(search.family(j, r))
        assert len(word) == n(r)
        assert search.largest_nested(word) == most(r)


def group_maximum(runs, r, levels):
    """The most chords of a red nested system that use only levels q in `levels`, where a chord that
    joins the points a < b of the unrolled circle has q = (run of b - run of a) / r."""
    run_of = [s for s, (_, c) in enumerate(runs) for _ in range(c)]
    n = len(run_of)
    run_of += [s + len(runs) for s in run_of]
    before, last = [0] * (n + 1), [0] * (n + 1)
    for m in range(2, n + 1):
        now = []
        for a in range(n):
            gap = run_of[a + m - 1] - run_of[a]
            now.append(max(last[a], last[a + 1], before[a + 1] + (gap % r == 0 and gap // r in levels)))
        now.append(now[0])
        before, last = last, now
    return max(last)


@pytest.mark.parametrize("j", [1, 2, 3])
def test_low_and_high_groups(j):
    """The bound that verify_lowgroup.py computes is attained, on both sides, and every level between
    has at most one chord."""
    family = json.loads((HERE / "families.json").read_text())["families"][j - 1]
    top, bound = family["D"], family["low_group_max"]
    for r in range(4, 8):
        runs, p = search.family(j, r), j * r + 1
        assert group_maximum(runs, r, range(top + 1)) == bound
        assert group_maximum(runs, r, range(p - top, p + 1)) == bound
        for q in range(top + 1, p - top):
            assert group_maximum(runs, r, (q,)) == 1


def test_pattern_for_even_r():
    """PROOF.md, Section 4: computed for these r only, no proof for others."""
    for r in range(4, 17, 2):
        word = search.points(search.pattern(r))
        assert len(word) == 5 * r * (r + 8) // 2
        assert search.largest_nested(word) == 5 * r // 2 + 14
    for r in range(5, 16, 2):
        word = search.points(search.pattern(r))
        assert len(word) < (search.largest_nested(word) + 1) * (r + 1)


# ---- blow-ups ----


def test_blow_up_lemma():
    """Lemma 4 for arbitrary colourings, words included, with equality for some t of each parity."""
    rng = random.Random(4)
    tight = set()
    for trial in range(250):
        n, t = rng.randint(2, 5), rng.randint(1, 4)
        if trial % 2:
            letters = [rng.randrange(3) for _ in range(n)]
            red = {(a, b): letters[a] == letters[b] for a in range(n) for b in range(n)}
        else:
            red = {}
            for a, b in itertools.combinations(range(n), 2):
                red[a, b] = red[b, a] = rng.random() < 0.5
        small = table_largest_nested(n, lambda a, b: red[a, b])
        if n * t <= 8:
            assert small == literal_largest_nested(n, lambda a, b: red[a, b])

        def blown(a, b):
            return a // t == b // t or red[a // t, b // t]

        large = table_largest_nested(n * t, blown)
        if n * t <= 8:
            assert large == literal_largest_nested(n * t, blown)
        assert large <= t * small + 2 * (t // 2)
        if t > 1 and large == t * small + 2 * (t // 2):
            tight.add(t % 2)
    assert tight == {0, 1}


def test_thresholds_of_corollary_7():
    """k_0(l) = T k_0 + 1 with T = ceil(l k_0 / (n_0 - l k_0)), from the pairs named in PROOF.md."""
    table = {
        7: (6299, 67, 474), 8: (50143, 137, 1099), 9: (2206, 35, 320), 10: (3631, 33, 333),
        11: (1761, 40, 450), 12: (2369, 37, 451), 13: (1756, 45, 600),
    }
    known = {(e["k"], e["l"]): e["n"] for e in recorded()}
    for l, (threshold, k, n) in table.items():
        assert known[k, l] == n
        assert -(-l * k // (n - l * k)) * k + 1 == threshold
    for l in range(14, 200):  # from Theorem 1
        k, n = l + 8, (l - 1) * (l + 10)
        assert n - l * k == l - 10
        assert -(-l * k // (n - l * k)) * k + 1 == (l + 8) * -(-l * (l + 8) // (l - 10)) + 1
    # Theorem 9 alone for l = 9 (j = 3)
    k, n = 3 * 9 + 18, 8 * (3 * 8 + 27)
    assert -(-9 * k // (n - 9 * k)) * k + 1 == 6076


def test_check_lemmas_from_the_definitions():
    """PROOF.md's statements on small cases (METHOD.md section 7), and that the check can fail."""
    from problems.cyclic_ramsey_nested_words import check_lemmas

    assert check_lemmas.main([]) == 0
    assert check_lemmas.main(["--self-test"]) == 0
