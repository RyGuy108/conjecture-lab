# plantri used by run_plantri.sh and the any-list search

- **Wanted source:** Brendan McKay's plantri page (users.cecs.anu.edu.au/~bdm/plantri/). On
  2026-12-20 and again on 2026-12-23 the lab's cloud machine could not reach it (its network
  settings refuse that host). Ubuntu 24.04 has no plantri package, and deb.debian.org is refused too.
- **Source used:** the public GitHub mirror https://github.com/mishun/plantri, commit
  `09745aeb09819bf200cfc77617f000258dba0a49` (2016-03-12, "Add plantri sources from
  http://users.cecs.anu.edu.au/~bdm/plantri/"), file `plantri.c`, `#define VERSION "4.5 - Sep 3, 2011"`.
  This is not McKay's own distribution, so it is unofficial; Ryan approved it on 2026-12-22.
- **Checksums (SHA-256):**
  - `plantri.c`: `1e5be747be18fc92e040d2ca5c442d9e5f66bc01223f9ae1cf7365f287ed9738`
  - binary built below: `a2a1d60976c75fc42c4c03248454907ab1ca506d436aea508474861a6145c854`
- **Build:** `gcc -O3 -o plantri plantri.c` with gcc 13.3.0 (Ubuntu 24.04), no warnings. The same
  checksums came out of a fresh clone and build on 2026-12-23 as on 2026-12-20.
- **Count check (rerun 2026-12-23 on this build, the check PR 93 used):** `plantri -u 10, 11, 12`
  give 233, 1249, 7595 triangulations; `plantri -pu 9` gives 2606 polytopes; `plantri -P -u 8`
  gives 132 disk triangulations; `plantri -m4 -u N` for N = 6..17 gives 1, 1, 2, 5, 12, 34, 130,
  525, 2472, 12400, 65619, 357504, the "m4 all" column of the table in plantri-guide.txt. The
  triangulation counts also match OEIS A000109.
