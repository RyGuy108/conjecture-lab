# Session: corollaries-of-538 (2026-12-16)

Problem: [Weak Schur numbers WS(7), WS(8), WS(9): lower bounds from S(6) >= 538](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** Do the constructions WS(r+1) >= 4S(r)+2, WS(r+2) >= 13S(r)+8 and WS(r+3) >= 42S(r)+24, applied to a strongly sum-free 6-colouring of [1, 538], give checked colourings with WS(7) >= 2154, WS(8) >= 7002, WS(9) >= 22620?
- **Hypotheses:** Weakly sum-free: no x + y = z in a class with x != y; WS(k) is the largest n with [1, n] split into k such classes. The base is any strongly sum-free 6-colouring of [1, 538].
- **Why it matters:** The printed bounds (2146, 6976, 22536) rest on S(6) >= 536; explicit colourings make the corollaries checkable.
- **First experiment:** Build the three colourings from the first n = 538 word of evolve538/evolved_words.txt.gz and check each with a bitset checker.
- **Falsified if:** A recorded colouring has x < y and x + y in one class (a misread construction).
- **Stop when:** Three verified colourings, or 45 minutes.
- **Changed since earlier attempts:** First attempt.

## Outcome

All three colourings verify: WS(7) >= 2154, WS(8) >= 7002, WS(9) >= 22620. Rebuild with
`python3 problems/weak_schur_lower/search.py --out result.json`; check with
`python3 problems/weak_schur_lower/verify.py`.

## Next question

Does tabu search on the top of the WS(7) colouring extend it past 2154?
