# Busy beaver BB(6): deciding holdout machines

- **Field:** computer science (computability, busy beaver)
- **Source:** bbchallenge wiki, "BB(6)", https://wiki.bbchallenge.org/wiki/BB(6) (last
  edited 26 Nov 2026).
- **Added:** 2026-12-13

## Statement

Machines are 6-state, 2-symbol Turing machines in bbchallenge's standard text format, run
from a blank tape. A machine is a holdout if it is on the current BB(6) holdout list (mxdys's
list, pinned by commit or date when used). **Target (one machine or one batch at a time):**
prove that a named holdout machine never halts from the blank tape, or that it halts, with a
certificate that a short independent program can check.

## Literature check

- **Searches (2026-12-13):**
  - WebSearch "bbchallenge BB(6) cryptids Antihydra status 2025": found the BB(6), S(6),
    Cryptid and Hydra wiki pages and the monthly "This Month in Beaver Research" pages.
  - WebSearch "bbchallenge BB(2,5) BB(3,3) holdouts remaining 2026": found the BB(3,3) page
    (4 Collatz-like holdouts; not a target here).
- **Sources opened (read 2026-12-13, through a fetch tool's summary):**
  - bbchallenge wiki, BB(6): as of 30 Oct 2026, mxdys's list has 608 holdouts up to
    equivalence (1303 without); all simulated to 10^13 steps. Antihydra (June 2024) is the
    first Cryptid; 9 probviously non-halting and 10 probviously halting Cryptids listed.
    Deciders: higher-parameter Enumerate.py solved 11 of 2728; mxdys's FAR method decided 113
    of 1534 on first use. A partial Rocq proof exists; Wafel proved one machine
    non-halting (11 Nov 2026). Champion: S(6) > Σ(6) > 10↑↑10↑↑10↑↑8 (June 2025).
  - bbchallenge wiki, BB(3,3): 4 effective holdouts as of 29 Nov 2026.
- **What is known:** the holdout list shrinks as new deciders appear; Cryptids are believed
  out of reach (Collatz-like).
- **Verdict:** open per machine. Avoid the listed Cryptids.

## Target screen

- **Why this target:** each decided holdout is a checkable, credited result, and the work is
  method design, not raw compute. The lab already works the Fractran busy beaver
  (fractran_bbf24).
- **Best known and the gap:** 608 undecided machines (Oct 2026); existing deciders (cyclers,
  translated cyclers, closed tape language, FAR, and others) fail on them.
- **What would count:** a decider that proves a batch of holdouts non-halting with checkable
  certificates; or a proof for one named machine. Partial: a classification of the holdout
  list by behaviour, and recorded decider runs with parameters.
- **First attack:** pull the current holdout list, run the known deciders with larger
  parameters on 4 cores to see what is cheap, then build a finite-automaton (closed tape
  language) decider with larger automata, since its certificates are easy to check.

## Plan

search.py runs deciders and writes, for each decided machine, the machine string and its
certificate (for example an automaton recognizing a closed set of configurations that
contains the start and no halting configuration). verify.py re-checks each certificate
directly from the machine's transition table, without loading any decider code. Nothing goes
to bbchallenge without Ryan's yes (COLLAB.md).
