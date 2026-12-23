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
  - 2026-12-21 (round 8), WebFetch of https://oeis.org/A002779 and its b-file
    /A002779/b002779.txt (palindromic squares; curl to oeis.org blocked, read through the fetch
    tool) -> b-file n = 1..1940, the last term has 45 digits; credited to Hans Havermann (via
    Feng Yuan) and T. D. Noe (from P. De Geest, to 485). No completeness claim on the page.
  - 2026-12-21, WebSearch `Feng Yuan "Palindromic Square Numbers" search digits complete list`
    -> Feng Yuan's MSDN blog post "A 53-digit Palindromic Square Number" (method not described,
    no completeness claim), an IIT Delhi preprint on palindromic squares of palindromes,
    ProofWiki, Wikipedia.
  - 2026-12-21, WebSearch `palindromic fifth powers sixth powers none search up to 10^ digits
    conjecture Simmons palindromic powers k>=5` -> Wikipedia "Palindromic number" (Simmons's
    conjecture, no search bound given), ProofWiki "Are there any Palindromic Fifth Powers?",
    OEIS A348429, A348319, A186080; no stated search bound for palindromic 6th powers found.
  - 2026-12-21, WebFetch https://oeis.org/A090315 for Wasserman's ranges (below).
- **Sources (opened 2026-12-21):**
  - OEIS A083753: data a(1..45), b-file n = 1..45 (synthesized from the data), author
    Murthy and Srikanth 2003; a(11)-a(42) Consiglio and Greathouse 2012; a(43)-a(45)
    Schoenfield 2014. Comments: the zeros at prime n are conditional on "no palindrome > 1 is
    a 5th or higher power" (checked to 10^48 by Wasserman, per A090315); a(21), a(33), a(35),
    a(39) are listed as 0 but "have not been proven to be 0; if positive they are >= 10^31".
  - OEIS A090315 (Wasserman's 2005 ranges, for a related sequence), read for the 10^48 figure.
    Re-read 2026-12-21: "I have checked for a(21) up to 10^13, a(46) up to 10^14, a(33) up to
    10^18, a(39) up to 10^20, a(35) up to 10^30 and the rest (7, 11, ..., 43) up to at least
    10^48" (D. Wasserman, Nov 01 2005); A090315 asks for k with k and its reversal both having
    n divisors, so this is not a search of palindromic 6th powers.
  - OEIS A002779 b-file (read 2026-12-21; above): lines 951..1940, its terms with 39..45 digits,
    transcribed to `data/a002779_b951_1940.txt`. Its cumulative positions at 32..38 digits
    (486, 639, 640, 738, 741, 950, 950) and its 39..40-digit terms agree exactly with
    palsq.c/palsq2.c here.
  - Feng Yuan, "A 53-digit Palindromic Square Number", MSDN blog archive
    (https://learn.microsoft.com/en-us/archive/blogs/fyuan/a-53-digit-palindromic-square-number),
    read 2026-12-21: a 53-digit palindromic square from a multicore search; no ranges claimed.
  - Wikipedia, "Palindromic number" (read 2026-12-21): Simmons's conjecture (no palindromic
    n^k, k > 4, n > 1), attributed to Klamkin, *Problems in applied mathematics* (1990), p. 520.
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
- **What is known (squares):** the A002779 b-file lists palindromic squares through 45 digits
  (no completeness statement on the page). Factoring its roots (here) gives no square with an
  open odd divisor count; completeness of that list is the b-file's, not checked here beyond 40
  digits.
- **Verdict:** open for n > 45. Terms found here would be absent from the OEIS entry (the eight small values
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
- `palsq2.c` (round 8): all palindromic squares with 33..44 digits by a depth-first search on
  the root's low digits (they fix the square's last digits, hence its first digits, hence an
  interval for the root), about 10^(L/4) nodes; roots factored in Python.
- `palpow.c` (round 8): the same search for k-th powers, k = 3..9; k = 6 covers n = 49, 91,
  whose every shape is a 6th power.
- verify.py re-derives each term's tau by its own factorisation (trial division,
  Miller-Rabin, Pollard rho on Python ints) and checks palindromicity. Minimality is either
  re-checked by an independent Python enumeration (all palindromes below the term when that
  is small; squares x^2 below the term for odd n; the forced shape for even n, by a different
  method from the C search) or rests on a recorded exhaustive C range, stated per term.
