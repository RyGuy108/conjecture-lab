# Session: extend-beyond-27 (2026-12-12)

Problem: [Prime digit sums of Fermat numbers beyond n = 11 (OEIS A108301)](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** Is a(n) = digit sum of 2^(2^n)+1 prime for some n with 28 <= n <= 32 (past the OEIS b-file, n <= 27)?
- **Hypotheses:** a(n) as in STATEMENT.md and `OeisA108301.a`; target `∃ n > 11, (a n).Prime`; n ranges over naturals, one witness suffices.
- **Why it matters:** A prime a(n) settles the formal-conjectures `research open` question affirmatively; otherwise the new values extend the verified range 11 < n <= 27 with no prime.
- **First experiment:** CPython int -> str of 2^(2^n)+1 for n = 25..31 (re-check n = 25..27 against OEIS), digit counts, trial division of a(n) < 10^10; then n = 32 if memory allows.
- **Falsified if:** a(n) composite for every n in 28..32 (then the claim is only a range).
- **Stop when:** A prime a(n) re-checked by verify.py, or n = 32 done, or ~60 minutes.
- **Changed since earlier attempts:** first attempt (a timing probe for n = 20, 22, 24 and a first pass over n = 25..31 were run while writing STATEMENT.md; they are redone by search.py).

## Outcome

GMP search (`search.py 0 32`) and CPython (`verify.py`) agree on a(0..32); a(0..27) match OEIS.
No prime a(n) for 12 <= n <= 32; n <= 30 is the verify-backed claim, n = 31, 32 checked by hand
(`verify.py terms_31_32.json`, over the 600 s checker limit). Status `partial`. Details in RESULT.md.

## Next question

Is a(33) or a(34) prime? (F_33 has ~2.6e9 digits: needs a dedicated machine, ~30 min and ~10 GB with GMP.)
