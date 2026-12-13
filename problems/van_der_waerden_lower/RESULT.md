# Result: Van der Waerden numbers: new lower bounds

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

No new bound. Reproduction only: W(4,4) > 1048 (Rabung's power-residue colouring for the
prime p = 349, as in Monroe's 2018 table, arXiv:1603.03301) is rebuilt by `search.py rabung`
and recorded in `result.json`, a 4-colouring of {1..1048} with no monochromatic 4-term
progression, re-checked by `verify.py`. W(5,4) > 2254 (p = 751) is also reproduced by the
coset SAT route (not recorded as a data file). Searches for W(4,4) > 1048 and
W(5,4) > 2254 in the families below found nothing; see Dead ends.

The three-term rows originally listed in STATEMENT.md (W(8,3) > 522, W(11,3) > 1193,
W(17,3) > 3620) were passed by other preprints before this work began (Literature check),
so they were not attacked here.

## How it was checked

All commands from the repo root (`export UV_SYSTEM_CERTS=1; unset UV_NATIVE_TLS` first on
this machine).

- `uv run python problems/van_der_waerden_lower/search.py rabung` writes `result.json`
  (well under a second): x -> (discrete log of x mod 349 to base 2, the least primitive
  root of 349) mod 4 on {0..1047}, with the colours of 0, 349, 698, 1047 found by brute force;
  point x is stored as position x + 1.
- `uv run python problems/van_der_waerden_lower/verify.py` re-checks it: integer records
  only (r, k, n ints, n colours in 0..r-1, bools and floats rejected), then every start a
  and difference d with a + 3d <= 1048 by plain loops (182,000-odd progressions, under a
  second). It imports nothing from search.py.
- Controls: `controls/verify/good/` holds the 1048 colouring and the colouring 00110011 of
  {1..8} (W(2,3) > 8). `controls/verify/bad/` holds the 1048 colouring extended to 1049 by
  each of the four colours (each has a monochromatic progression ending at 1049), the
  colouring with one point recoloured, a colour out of range, a float colour, bool colours,
  a truncated colouring, n not matching the list, a missing key, 00110011 extended to 9
  points, and a record that declares k = 2.
- `uv run pytest problems/van_der_waerden_lower`: verify accepts the record and every good
  control and rejects every bad one; search.py's Rabung colouring equals result.json; the
  coset SAT route finds a 2-colouring of {0..33} with no monochromatic 4-term progression
  (W(2,4) = 35, Rabung p = 11) and both one-point extensions fail.
- Solver: CaDiCaL 1.9.5 through python-sat 1.9.dev27 (uv environment). No UNSAT answer here
  has a proof certificate: every UNSAT below is computational evidence, not proof.

## Review

None yet. Status stays `open` (nothing new is claimed).

## Dead ends

All on 2026-12-13, one core, account B. UNSAT = CaDiCaL said unsatisfiable, no certificate.

1. **Periodic coset colourings for W(4,4)** (session w44-coset-sat). A colouring of Z_m
   (m prime) constant on the cosets of the index-t subgroup of (Z/mZ)^*, with 0 its own
   class, read periodically on {1..3m}: m = 353, t = 8, 11, 16, 22, 32, 44 UNSAT (t = 44
   took 98 s); m = 359, t = 179 UNKNOWN at 60 s; m = 367, t = 6 UNSAT, t = 61 UNKNOWN at
   60 s. Run stopped there in favour of 2.
2. **Coset colourings with free multiples at length exactly 1049** (W(4,4) > 1048 would
   follow). `search.py cosets --r 4 --k 4 --length 1049 --m <every prime in [263, 450)>
   --tmin 4 --tmax 120 --timeout 20`: 211 (m, t) instances, 181 UNSAT, 30 UNKNOWN, 0 SAT.
   UNKNOWN (m, t): (353,44), (353,88), (367,61), (373,62), (373,93), (379,42), (379,54),
   (379,63), (389,97), (397,44), (397,66), (397,99), (401,50), (401,80), (401,100),
   (409,51), (409,102), (421,60), (421,70), (421,84), (421,105), (431,86), (433,48),
   (433,54), (433,72), (433,108), (439,73), (449,56), (449,64), (449,112). Rabung's own
   prime m = 349 is UNSAT at 1049 for every t in {4, 6, 12, 29, 58, 87, 116}.
3. **The same for W(5,4) at length exactly 2255** (session w54-coset-sat).
   `search.py cosets --r 5 --k 4 --length 2255 --m <every prime in [563, 900)> --tmin 5
   --tmax 150 --timeout 20`: 328 instances, 278 UNSAT, 50 UNKNOWN, 0 SAT. UNKNOWN (m, t):
   (751,125), (751,150), (757,36), (757,54), (757,63), (757,84), (757,108), (757,126),
   (761,40), (761,76), (761,95), (769,48), (769,64), (769,96), (769,128), (787,131),
   (809,101), (811,45), (811,54), (811,81), (811,90), (811,135), (821,82), (823,137),
   (827,59), (827,118), (829,46), (829,69), (829,92), (829,138), (853,71), (853,142),
   (857,107), (859,39), (859,66), (859,78), (859,143), (877,73), (877,146), (881,44),
   (881,55), (881,80), (881,88), (881,110), (883,42), (883,49), (883,63), (883,98),
   (883,126), (883,147). Before that, a periodic-mode run at m = 757 (t = 6..28 and 42
   UNSAT; 36, 54, 63 UNKNOWN at 30 s) was stopped.
4. **Tabu local search** (`vdw_tabu.c`, tenure 4..8, 2% random moves) seeded with the
   record colouring plus new points: W(4,4) at N = 1049 (free moves, 120 s), W(5,4) at
   N = 2255 (free moves, 240 s) and N = 2256 (exact palindrome kept by twin moves, 240 s):
   each reached cost 1 or 2 (monochromatic progressions) at once and never improved.
5. **SAT repair of the record colouring with free end windows** (`search.py repair`): keep
   the record colouring in the middle and free the first and last w positions.
   W(4,4), N = 1049 (seed at positions 0..1047): w = 25, 50, 100, 150, 200, 300, 400, 450
   all UNSAT in about a second; w = 480 UNKNOWN at 420 s; w = 500, 510 UNKNOWN at 60 s;
   w = 524 (everything free) UNKNOWN at 60 s. N = 1050 (seed at 1..1048): w = 25, 50, 100,
   150, 200, 300 UNSAT. W(5,4), N = 2255: w = 25, 50, 100, 200, 300, 400, 600, 800, 950
   UNSAT, w = 1050 UNKNOWN at 45 s; N = 2256 (seed at 1..2254): w = 25, 50, 100, 200, 300
   UNSAT. So (as evidence) no colouring of {0..1048} agrees with Rabung's 1048 colouring on
   the middle 149 points 450..598, and none of {0..2254} agrees with the 2254 colouring on
   the middle 355 points 950..1304.

Next: the UNKNOWN instances above with a longer budget, other symmetry families (two
coset partitions, composite moduli, Heule-style reflection plus partial coset symmetry), or
an unrestricted CDCL run at 1049 with Rabung phases and a long budget. For W(4,4) note that
Rabung's construction is exact for W(2,4) = 35 and W(3,4) = 293.
