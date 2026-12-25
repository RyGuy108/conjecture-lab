# Self-avoiding polygons on the half-Manhattan lattice (OEIS A336742)

- **Field:** math (enumerative combinatorics, lattice statistics)
- **Source:** OEIS A336742 (S. A. Irvine, Aug 2020), data a(0..22), no "Extended by" line
- **Added:** 2026-12-21

## Statement

The half-Manhattan lattice has vertex set Z^2. Every vertical edge {(x, y), (x, y+1)} may be
used in either direction. The horizontal edge {(x, y), (x+1, y)} may be used only eastward
(from (x, y) to (x+1, y)) when y is even and only westward when y is odd ("E-W streets run
alternately E and W, but N-S streets are two way"). A self-avoiding cycle of length m >= 4
is a closed walk v_0, v_1, ..., v_m = v_0 along allowed edges with v_0..v_(m-1) distinct,
taken up to cyclic shift. a(n) is the number of such cycles of length 2n whose highest
vertex row is y = 0 and whose leftmost vertex in that row is the origin; this is the
normalisation of Irvine's program for OEIS A336742, and a(0) = 1, a(1) = 0 by convention
(offset 0). Equivalently (see "Reformulation"), a(n) is the number of self-avoiding
polygons of perimeter 2n on Z^2, counted up to all translations, that can be traversed
along the street directions after a suitable vertical shift. The task is to extend the
table beyond a(22). No Lean challenge.

### Reformulation used by the programs

A self-avoiding polygon P on Z^2 (a simple closed lattice curve) counted up to all
translations is valid when it can be traversed along the street directions after some
vertical shift. Traversed counterclockwise, P goes east along every horizontal edge with
P's interior above it and west along every edge with the interior below. So P, placed with
its bottom row at an even height, is traversable counterclockwise exactly when, numbering
rows from P's bottom row (row 0), every horizontal edge with the interior above lies on an
even row and every one with the interior below on an odd row. Equivalently: on every
vertical line x + 1/2, the horizontal edges of P crossing it, listed upward, lie on rows of
parity 0, 1, 0, 1, ... . (Placed with its bottom row odd, the same P is traversable
clockwise, so the count does not depend on placement; a polygon can never be traversable in
both directions, because its bottom edges have the interior above and its top edges below.)
So each valid shape, placed with its top row at y = 0 (the top row has the interior below,
so it is then traversed clockwise, eastward along y = 0), gives exactly one cycle counted
by a(n), and a(n) = number of polygon shapes of perimeter 2n with the parity property. Brute force
(search.py, `--brute`) confirms that this reproduces a(2..15) of OEIS A336742, and every
program here reproduces a(0..22).

## Literature check

- **Searches (2026-12-21):** OEIS A336742 page (opened: data a(0..22), b-file to n = 22,
  S. A. Irvine 2020, cross-references A336724, A006781, A006782, A002931, link to Irvine's
  Java program, no "Extended by" line, no references); OEIS A336724 (half-Manhattan
  self-avoiding walks, opened: a(0..33), no "Extended by"); Irvine's Java programs
  archmageirvine/joeis A336742.java, A336724.java (read: depth-first search with an A*
  distance bound, origin taken as the leftmost topmost vertex). Web search
  '"half-Manhattan" lattice self-avoiding polygons enumeration' (standard and extended):
  only square-lattice polygon enumerations (Jensen; Clisby–Jensen) and Enting–Guttmann's
  1985 paper on the square, L and Manhattan lattices; nothing on the half-Manhattan
  lattice. Web search for the run of terms "861952579, 3360043843, 13171307962" and
  "156, 520, 1762, 6110, 21713": no relevant hit. GitHub code search for "A336742",
  "half-Manhattan", "half_manhattan": only Irvine's joeis files (and unrelated hits).
  GitHub repository search for "A336742": nothing. The agent project
  Bonnie9981/project-discovery (cloned 2026-12-21) has a Manhattan-lattice record
  (A336662) but nothing on the half-Manhattan lattice.
- **Sources:** OEIS A336742 and A336724 (read 2026-12-21). S. A. Irvine, joeis
  A336742.java (read 2026-12-21). I. G. Enting and A. J. Guttmann, "Self-avoiding polygons
  on the square, L and Manhattan lattices", J. Phys. A 18 (1985) 1007 (title and venue
  from the search result only; not opened). I. Jensen, "A parallel algorithm for the
  enumeration of self-avoiding polygons on the square lattice", J. Phys. A 36 (2003) 5731
  (title from the search result; the finite-lattice transfer-matrix method used here is the
  standard one it describes; not relied on for any value).
- **What is known:** a(0..22) on OEIS, from Irvine's direct search (2020). No longer series
  found.
- **Verdict:** open as a table extension. This problem adds terms beyond a(22), each
  counted by at least two independently written transfer-matrix programs; no earlier source found
  (searches of 2026-12-21 and 2026-12-24).

## Target screen

- **Why this target:** an OEIS table untouched since 2020 and computed only by brute
  force; a transfer-matrix method (exponentially faster than direct search) applies with
  one local change, so many terms can be added and checked exactly.
- **Best known and the gap:** a(0..22) known; a(23) onward unknown.
- **What would count:** new terms confirmed by two independent programs that both
  reproduce every published term and the square-lattice polygon counts (OEIS A002931)
  when the street rule is switched off.
- **First attack:** finite-lattice transfer matrices (Enting 1980; Jensen 2003) with the
  parity rule applied to each horizontal edge as it is created.

## Plan

Program A (program_a_tm.cpp): vertex-by-vertex column sweep with parenthesis encoding,
top/bottom-touch flags, the parity rule in its "rows from the bottom" form, a completion
bound for pruning, and two sweeps (along x for polygons at least as wide as tall, along y
for taller ones). Program B (program_b_tm.cpp), written separately: the rule in its
absolute, directed form (each open end carries whether the traversal leaves or enters
through it), arc labels instead of parentheses, exact strip height by inclusion-exclusion
over strip heights instead of flags, a different wide/tall split, a weaker bound, 128-bit
counts. verify.py checks that the two agree on every new term, that both reproduce a(0..22),
and recounts a(0..LIMIT) by a third method (plain Python depth-first search on the directed
lattice). Since 2026-12-24 a program C (row sweep) repeats a(2..38), and verify.py recounts a(2..25) by its own transfer matrix.
