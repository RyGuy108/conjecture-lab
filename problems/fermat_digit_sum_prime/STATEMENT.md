# Prime digit sums of Fermat numbers beyond n = 11 (OEIS A108301)

- **Field:** math (elementary number theory, computation)
- **Source:** OEIS A108301 comment "a(0), a(1), a(5), a(6), a(7) and a(11) are primes. Are there
  any more?"; formalized in google-deepmind/formal-conjectures (clone at commit `fcc65ae9`), file
  `FormalConjectures/OEIS/108301.lean`, declaration `OeisA108301.conjecture`,
  `@[category research open, question, AMS 11]`.
- **Added:** 2026-12-12

## Statement

For n >= 0 let F_n = 2^(2^n) + 1 (the n-th Fermat number) and let a(n) be the sum of the decimal
digits of F_n. The Lean statement is

```lean
def a (n : ℕ) : ℕ := (Nat.digits 10 (2 ^ 2 ^ n + 1)).sum
theorem conjecture : ∃ n > 11, (a n).Prime
```

(`2 ^ 2 ^ n` is `2 ^ (2 ^ n)`, right-associative.) So the question is: **is there an n > 11 with
a(n) prime?** One n > 11 with a(n) prime settles it (affirmatively); no finite search can settle
it negatively, and a search with no hit gives only "no prime a(n) for 11 < n <= N".

Matching check: the Lean `a` is exactly the OEIS definition (digit sum of 2^(2^n)+1); the source
question "are there any more [primes]" beyond the listed indices 0, 1, 5, 6, 7, 11 is exactly
`∃ n > 11, (a n).Prime`, since a(8), a(9), a(10) = 377 = 13·29, 734, 1376 are composite. No
misformalization found.

## Literature check

- **Searches:**
  - 2026-12-12, WebSearch `A108301 digital sum of Fermat number 2^2^n+1 OEIS` -> the OEIS entry, related Fermat-number entries; nothing on primality of the digit sums.
  - 2026-12-12, WebSearch `"sum of digits" Fermat numbers prime "2^(2^n)+1" digit sum` -> OEIS A108301, MathWorld/Wikipedia Fermat number pages, unrelated arXiv papers; no study of this question.
  - 2026-12-12, `gh search repos "fermat digit sum"` -> nothing; `gh search code "A108301"` -> joeis (generator only), the formal-conjectures file, and Kuberwastaken/c5-k4 `results/expansion/oeis3_20260826/a108301.md` (an audit, see Sources).
  - 2026-12-12, grep of the formal-conjectures clone for `108301` -> only the file above.
  - 2026-12-13 (refresh), WebSearch `A108301 digit sum Fermat number 2^(2^n)+1` -> the OEIS entry and general Fermat-number pages (MathWorld, Wikipedia, other OEIS entries); nothing newer on these digit sums.
  - 2026-12-13, WebFetch of oeis.org/A108301 -> data and b-file still n = 0..27, same single comment, no terms beyond n = 27.
  - 2026-12-13, `gh search code "A108301"` -> the same three hits as on 2026-12-12 (joeis, formal-conjectures, c5-k4) plus unrelated commit-hash matches; `gh search repos "fermat digit sum"` -> nothing.
  - 2026-12-13 (second refresh, a(34) session), WebSearch `A108301 digital sum Fermat number 2^(2^n)+1` -> the OEIS entry, other Fermat-number OEIS entries (A000215, A080307, A136188), Wikipedia, two unrelated arXiv papers; nothing on these digit sums.
  - 2026-12-13, WebFetch of oeis.org/A108301 -> data and b-file still n = 0..27, the same single comment; no terms beyond n = 27.
  - 2026-12-13 (third refresh, a(35) session), WebSearch `A108301 digit sum of Fermat number 2^(2^n)+1` -> the OEIS entry, other Fermat-number OEIS entries (A000215, A080307, A080176, A136188), MathWorld and Wikipedia Fermat-number pages; nothing on these digit sums.
  - 2026-12-13, WebFetch of oeis.org/A108301 -> data and b-file still n = 0..27, the same single comment ("Are there any more?"); no terms beyond n = 27.
- **Sources (opened 2026-12-12):**
  - OEIS A108301, "Digital sum of the Fermat number 2^(2^n)+1" (via WebFetch): data and b-file for n = 0..27; a(27) = 181828850; only comment is the question above; no search bound stated.
  - formal-conjectures `FormalConjectures/OEIS/108301.lean` (clone `fcc65ae9`, read locally).
  - Kuberwastaken/c5-k4, `results/expansion/oeis3_20260826/a108301.md` and `a108301_run1.log` (raw GitHub, unreviewed repo): reports no prime a(n) for 11 < n <= 25 (two digit-sum methods); its run log stops with a str-conversion limit error.
- **What is known:** a(n) for n <= 27 (OEIS b-file); among them the primes are exactly n = 0, 1, 5, 6, 7, 11 (OEIS comment; the c5-k4 audit checks to n = 25; the n <= 27 values are re-checked here). Heuristic: a(n) ~ 4.5 · 0.30103 · 2^n, a(n) ≡ F_n ≡ 2 (mod 3), so a prime is expected now and then but nothing forces one.
- **Verdict:** open (re-checked twice on 2026-12-13). No published value of a(n) for n >= 28 was found. (The recheck of 2026-12-19 below found a(28..35) published.) A prime value would settle the formal-conjectures statement.

### Literature recheck 2026-12-19

"Nine Further Terms of OEIS A108301 and Their Compositeness" (anonymous, Pilcraft), Zenodo
doi:10.5281/zenodo.24083898 (10 Nov 2026), reports a(28..33) cross-checked (GMP and libmpdec)
and a(34..36) provisional, each with a nontrivial divisor. Its Table I values equal ours for n
= 28..35 (e.g. a(34) = 23272411850, a(35) = 46544510552). So our terms are not new; our two
chunked.py methods for a(34) and a(35) give the independent recomputation that preprint says is
missing. GitHub DicksonWu654/conjecture-attempts also reports a null search for n = 28..31.

## Target screen

- **Why this target:** an obscure `research open` existence question that one finite computation can settle: a(n) needs only one big-integer to decimal conversion, and a(n) itself is < 10^10, so its primality is proved by trial division.
- **Best known and the gap:** terms known to n = 27 with no prime for 11 < n <= 27. Gap: every n >= 28.
- **What would count:** full: an n > 11 with a(n) prime, re-checked exactly. Partial: the exact values a(28), ..., a(N) with "no prime a(n) for 11 < n <= N".
- **First attack:** CPython 3.13 int -> str is subquadratic (a(27) in ~10 s); run n = 28..32 (F_32 has 1.29e9 digits, memory a few GB), count digits, trial-divide the sum.

## Plan

search.py computes a(n) via `str(2**(2**n)+1)` and digit counts, tests primality by trial
division, and writes result.json (n, digit count, a(n), prime flag, smallest factor). verify.py
re-derives each recorded a(n) by a different route: it splits F_n by repeated `divmod` with
powers 10^(2^k) down to blocks (an independent conversion), sums digits, compares with the
record, checks the digit count against 10^(L-1) <= F_n < 10^L, and re-checks primality or the
recorded factor by trial division. For large n verify.py only needs to re-check the witness (one n).
No Lean work (Lean is not available locally).
