# A399762 and A398229: Mesirov-Sweet continuant counts over GF(2), terms for n = 23

- **Field:** math (continued fractions in function fields, enumerative combinatorics)
- **Source:** OEIS A399762 (D. Niedbala Giraudin, Sep 10 2026) and A398229 (same author,
  Aug 27 2026), both keyword "more"
- **Added:** 2026-12-18

## Statement

For a monic g in GF(2)[x] of degree n >= 1, let N(g) be the number of p in GF(2)[x] with
deg p < n and gcd(p, g) = 1 such that every partial quotient in the continued fraction of
g/p has degree at most 2 (all partial quotients have degree >= 1, so they have degree 1 or
2). Equivalently, N(g) is the number of finite sequences (a_1, ..., a_k) of polynomials of
degree 1 or 2 (x, x+1, x^2, x^2+1, x^2+x, x^2+x+1) whose continuant K(a_1, ..., a_k) is g.

- A399762(n) = min N(g) over the 2^n monic g of degree n.
- A398229(n) = sum N(g)^2 over the same g (pairs of sequences with equal continuant).

Also sum N(g) = 2^n Fibonacci(n+1) (the number of sequences). The Mesirov–Sweet conjecture
is that A399762(n) >= 1 for all n. The task here is only to extend both tables beyond n = 22.
No Lean challenge.

## Literature check

- **Searches (2026-12-18):** OEIS A399762 and A398229 pages (opened: data n = 1..22 for
  both, b-files n = 1..22, keyword "more", no "Extended by" line; A399762 comments say the
  conjecture is open and "checked for n <= 27"); web search "Niedbala Giraudin Mesirov Sweet
  conjecture continued fractions GF(2) partial quotients degree 2 arXiv" (found older
  function-field continued-fraction papers, e.g. arXiv:1704.02640 and arXiv:2204.01068; no
  table of these counts); web search '"Mesirov" "Sweet" conjecture verified degree 33
  function field Zaremba 2026' and "Mesirov-Sweet conjecture computational verification
  continuants partial quotients degree at most 2 binary polynomials preprint" (nothing with
  the counts); web search '"Niedbala Giraudin" arXiv 2026' (no relevant hit);
  DataCite API queries "Mesirov Sweet", "Zaremba function field continuant" and "A399762 OR
  A398229 OR A402762" (0 records each); GitHub code search for "A399762" and "A398229" (Irvine's
  joeis implementations of the definitions, and a dossier oneski/left-to-solve-dossiers
  dossiers/oeis-a398229.md, see Sources) and for "22663994150072096" (no hits).
- **Sources:** OEIS A399762, https://oeis.org/A399762, and A398229,
  https://oeis.org/A398229 (both read 2026-12-18). J. Mesirov and M. Sweet, J. Number Theory
  27 (1987) 144–148, and S. Blackburn, J. Number Theory 68 (1998) 99–111: cited from the
  OEIS pages, not opened. oneski/left-to-solve-dossiers, dossiers/oeis-a398229.md (raw file
  read 2026-12-18 through a summarizing reader): a Lean formalization status page for the
  conjecture (one reduction route open), with no counts, no terms for n >= 23 and no
  computational bound.
- **What is known:** both sequences known for n = 1..22 (OEIS). Per the A399762 comment the
  conjecture itself (min N(g) >= 1) has been checked for n <= 27; the coordinating notes for
  this round say a preprint by the same author checks it through degree 33. That preprint
  was not located by the searches above, so it was not read; it may contain min N(g) values
  for n >= 23, which would make the A399762 terms here a reproduction rather than new.
  Nothing found lists A398229 beyond n = 22.
- **Verdict:** open as a table extension. The conjecture is already checked well beyond the
  range here, so these terms add data, not evidence for the conjecture.

## Target screen

- **Why this target:** an OEIS extension of moderate interest: both sequences are marked
  "more", and the counts are cheap and exactly checkable.
- **Best known and the gap:** n = 1..22 on OEIS; the conjecture itself checked to n = 27
  (OEIS) or 33 (reported preprint).
- **What would count:** new terms for n >= 23 from two programs that agree and reproduce every
  published term, with the total matching 2^n Fibonacci(n+1).
- **First attack:** a full histogram of N(g) over the 2^n monic g, by enumerating all
  sequences once (2^n Fibonacci(n+1) of them).

## Plan

Two programs that fill the histogram differently (tail tables with carry-less multiplication
and an x -> x+1 symmetry fold; plain recursion), see search.py. verify.py checks agreement,
the totals, and the OEIS terms, and recounts n = 1..11 by a third method (the Euclidean
algorithm on every pair (g, p)).
