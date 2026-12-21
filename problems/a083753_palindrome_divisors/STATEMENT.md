# OEIS A083753: smallest palindrome with exactly n divisors

- **Field:** number theory (elementary, computation)
- **Source:** OEIS A083753 (https://oeis.org/A083753), "Smallest palindromic number with
  exactly n divisors, or 0 if no such number exists"; also formalized as `OeisA83753.a` in
  google-deepmind/formal-conjectures, `FormalConjectures/OEIS/83753.lean` (that file's only
  open statement is the auxiliary conjecture "no palindrome > 1 is a k-th power, k >= 5").
- **Added:** 2026-12-21

## Statement

A positive integer P is a (decimal) palindrome if its base-10 digit string reads the same
both ways. tau(P) is the number of positive divisors of P. For n >= 1,

    a(n) = min { P >= 1 : P a palindrome, tau(P) = n },   a(n) = 0 if the set is empty.

This problem establishes **individual values a(n) for 46 <= n <= 100** (OEIS lists n <= 45)
and **lower bounds** for the n it cannot settle. A claimed value a(n) = P means: P is a
palindrome, tau(P) = n, and no palindrome P' < P has tau(P') = n. The minimality part is
claimed only where the search below P is exhaustive (over all palindromes, or over all
palindromes of a shape that every P' with tau(P') = n must have, see Plan). A claimed lower
bound "a(n) > B or a(n) = 0" means no palindrome P <= B has tau(P) = n. The zeros at prime n
rest on the open conjecture above and are **not** claimed here. Not claimed either: any value
with n > 100.

No Lean challenge: this is a finite computation, checked by verify.py.

## Literature check

- **Searches:**
  - 2026-12-21, WebSearch `A083753 smallest palindrome with exactly n divisors` -> the OEIS
    entry and neighbours (A083867, A083868, A087997, A090315, A355716, A378140); no extension.
  - 2026-12-21, WebFetch of https://oeis.org/A083753, /internal and /b083753.txt (curl to
    oeis.org is blocked here; read through the fetch tool).
  - 2026-12-21, WebSearch `"b083753" OR "A083753" palindrome divisors b-file extension` ->
    nothing beyond OEIS pages.
  - 2026-12-21, WebSearch `worldofnumbers palindromes number of divisors smallest palindrome
    with n divisors table` -> only OEIS pages and Wikipedia; no table found.
  - 2026-12-21, `gh search code "A083753"` -> joeis (Java program, marked Conjectural),
    formal-conjectures and copies (epoch-research/LeanOpenProblems and its results repo,
    BoltonBailey/formal-conjectures-ai-review audit "faithful", Aperturesurvivor/
    SolveEveryProblem import, JorgeOchoaReyes/Mack, Javiops/open-lemma,
    felixpernegger/Well-Defined-Attribute, competemath/emissary-archangel), and
    gfis/OEIS-mat `bfcheck/www_teo/bextra_combine.txt` (below). `gh search code
    "4015104 698896"` and `gh search repos "palindrome divisors"`: nothing relevant.
  - 2026-12-21, DataCite API (Zenodo, figshare): blocked here (proxy 403); not searched.
- **Sources (opened 2026-12-21):**
  - OEIS A083753: data a(1..45), b-file n = 1..45 (synthesized from the data), author
    Murthy and Srikanth 2003; a(11)-a(42) Consiglio and Greathouse 2012; a(43)-a(45)
    Schoenfield 2014. Comments: the zeros at prime n are conditional on "no palindrome > 1 is
    a 5th or higher power" (checked to 10^48 by Wasserman, per A090315); a(21), a(33), a(35),
    a(39) are listed as 0 but "have not been proven to be 0; if positive they are >= 10^31".
  - OEIS A090315 (Wasserman's 2005 ranges, for a related sequence), read for the 10^48 figure.
  - formal-conjectures `FormalConjectures/OEIS/83753.lean` (scratch copy from the earlier
    screen): defines `a` exactly as above; its only open theorem is the k >= 5 power conjecture.
  - gfis/OEIS-mat `bfcheck/www_teo/bextra_combine.txt` (raw GitHub, via fetch; the GitHub API
    is not enabled for that repo here): a `%9` line for A083753 from an outside b-file of
    unknown origin, "+ 65 more in b-file", which shows 0 for every value above about 10^6
    (e.g. a(14) = 2912192 shown as 0) and the values 27972 (48), 657756 (54), 63936 (56),
    882288 (60), 69696 (63), 63336 (64), 48384 (72), 405504 (78) among n <= 78; it shows
    4224 at n = 40 (tau(4224) = 32, so that entry looks wrong). Only the first ~125
    characters of the line were readable; treated as an unreviewed small search, not as a
    prior proof.
- **What is known:** a(1..45) (OEIS, with the conditional zeros). Nothing published for
  n > 45. The gfis/OEIS-mat line suggests someone tabulated small values (below ~10^6) for
  some n > 45; those values agree with this problem's search where they overlap.
- **Verdict:** open for n > 45. New terms here would be new to OEIS (the eight small values
  above may have been computed before in that unpublished table; recorded as possible
  prior computation).

## Target screen

- **Why this target:** an obscure OEIS "more terms" sequence, data stopped at n = 45 in 2014,
  no real b-file. Easy farming target with a twist: some n force rare shapes.
- **Best known and the gap:** a(1..45) on OEIS; a screen (exhaustive below 10^12) found 21
  values for 46 <= n <= 100. Open composite n <= 100 after the screen: 46, 49, 51, 55, 57,
  58, 62, 65, 69, 74, 75, 76, 77, 82, 85, 86, 87, 91, 92, 93, 94, 95, 99.
- **What would count:** each a(n) with exact minimality; for the rest, lower bounds of the
  form "no palindrome <= B has tau = n".
- **First attack:** (1) reproduce the exhaustive search below 10^12. (2) Every open even n
  is 2p or 4p with p prime >= 19, so any P with tau(P) = n is divisible by q^(p-1) for some
  prime q; enumerate palindromes divisible by q^(p-1) by meet-in-the-middle on digit
  residues. (3) Every odd n forces P to be a perfect square, so search palindromic squares
  (the top k digits of P fix the bottom k, which fix the root mod 10^k).

## Plan

- `paltau.c` (from the screen): all palindromes of <= 12 digits, full factorisation (trial
  division to 10^4, Miller-Rabin with the first 12 prime bases, deterministic below 3.3e24,
  Pollard rho), first palindrome for each tau.
- `palmod.c`: for a modulus M = q^e and a digit length L, all palindromes of length L
  divisible by M (meet in the middle: outer digits vs inner digits, residues mod M), each
  factored; reports the least with tau = n for the targets.
- `palsq.c`: all palindromic squares below 10^L, each root factored, tau = prod(2e+1).
- verify.py re-derives each term's tau by its own factorisation (trial division,
  Miller-Rabin, Pollard rho on Python ints) and checks palindromicity. Minimality is either
  re-checked by an independent Python enumeration (all palindromes below the term when that
  is small; squares x^2 below the term for odd n; the forced shape for even n, by a different
  method from the C search) or rests on a recorded exhaustive C range, stated per term.
