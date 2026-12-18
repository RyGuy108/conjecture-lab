# Result: Multicolour Ramsey number R(C4, C4, K4, K4), lower bound

## Outcome

**R(C4, C4, K4, K4) >= 90**, beating the published 87 (Xu, Shao, Radziszowski 2009; survey
revision #18, April 2026). result.json holds an explicit colouring of K_89 with no
monochromatic 4-cycle in colours 0 and 1 and no monochromatic K4 in colours 2 and 3.

How it was checked:
- verify.py (pairwise common neighbourhoods for C4, edges inside common neighbourhoods for K4;
  integers and sets only): OK in under a second.
- Two further checkers outside the repo, written by different helpers: a brute force over all
  C(89, 4) 4-subsets in all three cyclic orders and for K4 (Python), and a C brute force.
  Both report 0 violations, and both flag randomly perturbed colourings.
- The 88-vertex colouring found first (data/n88_first.txt) and the classical 85-vertex blow-up
  are good controls.

Structure, as far as it was analysed: no non-trivial automorphism (colour refinement splits
every vertex). On the first 85 vertices the colour-2 and colour-3 edges agree with the
Paley(17) blow-up, so colours 2 and 3 there sit inside Paley(17)[5 independent vertices], whose
clique number is 3. Inside each 5-vertex block colours 0 and 1 form two pentagons or two "bulls"
(a triangle with two pendant edges). After reverting every edge that can go back to its
blow-up colour without creating a forbidden copy, about 50 to 60 cross-block pairs still need
colour 0 or 1, and the 4 added vertices see 8 to 10 of the 17 blocks in a single colour. So
the colouring is the blow-up, repaired, plus four vertices; it is not a closed-form rule.

## How to reproduce

```sh
uv run python problems/ramsey_c4c4k4k4/verify.py          # re-check result.json
uv run python problems/ramsey_c4c4k4k4/search.py build    # result.json from data/n89.txt
uv run python problems/ramsey_c4c4k4k4/search.py rerun    # recompute the 89-colouring, ~90 s
uv run pytest problems/ramsey_c4c4k4k4
```

`rerun` runs `REINIT=1 gsa 89 1 89 0 0,0,4,4 600 22 data/init89c.txt 0.5 0.08 3000000`
(gcc -O2, one core); it reproduced data/n89.txt byte for byte on 2026-12-18 (restart 36, 86 s).
data/init89c.txt is an 88-colouring found by gsa from the 85-vertex blow-up plus three random
vertices, with one random vertex added. The chain was: blow-up (85) -> 86 -> 87 -> 88 (seconds
to minutes each), then a fresh 88 (about 150 CPU s) -> 89 (about 40 CPU s on a loaded machine).

## Dead ends

- n = 90: two annealing chains from the 89-colouring plus one vertex (about 400 restarts,
  roughly 13 CPU minutes) reached 2 violations at best. Many independent chains grown from
  fresh colourings look more useful than long single chains.
- n = 89 from the blow-up plus 4 random vertices: 4 violations at best.
- A tabu search on violation count stalled near 20 violations even at n = 88; annealing
  restricted to the Paley skeleton got 2 violations at n = 88 where plain annealing succeeded.
- Z_17-symmetric colourings did badly (hundreds of violations at 85 vertices in an early run).
- Side target R(C4, K4, K4) >= 53 (published 52 = 3*17 + 1): seeded annealing and
  drop-r-add-(r+1) moves at n = 52 hit a floor of exactly 3 violations; C4-free polarity graph
  ER_7 as colour 0 was hopeless. Not recorded as a claim.

## Review

Not reviewed.
