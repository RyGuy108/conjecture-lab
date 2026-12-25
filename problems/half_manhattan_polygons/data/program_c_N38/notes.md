# hm-recount: polygons on the half-Manhattan lattice by a row sweep (blind recount)

## State of the job
See "Runs" at the end. Work directory (scratch, checkpoints):  (run38_*/).
Restart a run: repeat the same command line; it continues from the last finished part file.

## 1. Definition and the region picture
Lattice: Z^2, vertical edges both ways, horizontal edge (x,y)-(x+1,y) eastward iff y even, westward iff y odd.
a(n) = number of directed self-avoiding cycles with 2n >= 4 edges, top row y=0, leftmost vertex of the top row = origin.

A vertex in the top row has only left, right and down neighbours on the cycle, so the top row y=0 holds a horizontal
edge of the cycle. It goes east and has the interior below it, so the cycle is clockwise. For a clockwise cycle an edge
goes east iff the interior is directly below it. Hence directed cycles counted by a(n) = polygons P (undirected) such that,
writing r=0,1,2,... for the row y=-r:
 (G) r even: every horizontal edge of P in row r has interior below, exterior above;
 (S) r odd : every horizontal edge of P in row r has interior above, exterior below;
each such polygon carries exactly one legal orientation. Let S_r be the set of columns x whose cell between rows r and r+1
is interior. A horizontal edge sits exactly where the cells above and below differ, so S_(r-1) is a subset of S_r for r even
("grow") and S_r is a subset of S_(r-1) for r odd ("shrink"). The polygon can only end (S_r empty) at an odd row. The rule is invariant
under x -> -x (as a rule on regions).

## 2. Algorithm (rowtm.cpp first version, rowtm2.cpp production version)
Sweep the rows from top to bottom; the cut crosses VERTICAL edges. A row-end state is the set of cut columns (translated so the
leftmost is 0) plus the non-crossing matching of the cut points given by the part of P above the cut. States that are mirror images are
merged (allowed: completions of a state and of its mirror image are in bijection). Within row r the vertices are added from left to
right; an in-row state has the lower vertical edges left of the cursor j, possibly the horizontal edge (j-1,j) ("kink"), and the upper
vertical edges at columns >= j. At a vertex the degree is 0 or 2 and a horizontal edge to the right is allowed iff the cell above it is exterior
(r even) / interior (r odd), the status being the parity of the number of cut points to the left. New components start in even
rows only: at the left of everything (all shifts d >= 1 are seeded), inside a gap, or at the right of everything ("pending"
states). First component: row 0. A loop is closed only when nothing else is left. No bounding box, width, height, touch flag
or inclusion-exclusion occurs anywhere. Each state carries the counts by number m of edges used (all with the same parity).
Rows are swept until no state is left, so all heights are included.
Memory: row-end states split into K parts by the positions of their last 3 points relative to the right end; parts are scanned
independently, results written to one file per part (= checkpoint, with checksums) and merged before the next row.
Overflow of the key (42 columns, 22 points), parity mismatch, checksum or record mismatch, memory limit: the program stops with an error.

## 3. Pruning bound and proof
A state with m edges used is dropped iff m + H + V > 2N, where H, V are lower bounds for the number of horizontal / vertical
edges still to be added in ANY completion. (Counts for a(n), n<=N, are then unaffected.)

Notation. gamma = the cut line (for an in-row state: under row r up to column j-1/2, up through the possible edge (j-1,j), then above
row r). The points of P on gamma, left to right, are p_1..p_2k; the k arcs of P above gamma split the region above gamma into k+1
regions, alternately exterior and interior; c = number of interior ones, P = number of ENCLOSED exterior ones ("pockets"), c+P=k (the
outer region is the other one). Gap i is the stretch of gamma between p_i and p_(i+1); it is interior iff i odd. An arc of even depth
(0,2,..) has an interior region directly under it, one of odd depth a pocket. Interior(P) and exterior(P) are connected (Jordan).

Lemma 1 (columns). For a strip z<x<z+1 let n_z be the number of horizontal edges of P in it below gamma. If the strip meets gamma in gap i then
n_z = i mod 2 (mod 2). Proof: walk down the strip from gamma, the status changes at each edge and ends as exterior. So n_z >= 1 in interior gaps, and
n_z is 0 or >= 2 in exterior gaps.

Lemma 2 (exterior gaps). Call a bounded exterior gap broken if some strip in it has n_z=0. Then no gap of the outer region is broken
and each pocket has at most one broken gap. Proof: if n_z=0, no interior cell of the strip lies below gamma, so a path in the interior of P cannot pass below gamma
through that strip. Take a broken gap g of the outer region: arcs left and right of g are disjoint sets, no region above gamma other than the
outer one meets both sides, so interior(P) would be disconnected. If a pocket e has two broken gaps, the arcs with endpoints between
them have both endpoints there (they cannot cross e), there is at least one, and the interior region under it cannot be joined to the interior region around e: contradiction.

Hence H := sum(lengths of interior gaps) + 2*[ sum(lengths of bounded exterior gaps) - sum over pockets of its largest gap ] is a valid
bound. It uses no direction rule, so it also holds for the square lattice. (Length: column distance; the kink counts as column j.)

Lemma 3 (persistence; direction rule needed). (a) In an even row, distinct exterior regions stay distinct and every one of them still meets
the cut at the end of the row. (b) In an odd row the same holds for interior regions, provided c>=2 or the polygon does not end in this row.
Proof of (a): S_(r-1) subset S_r, so below an exterior cell of the new line there is.. above it an exterior cell, and two adjacent exterior new cells x,x+1 have
exterior cells x,x+1 above them with no vertical edge between; so new exterior cells connect only what was connected. An exterior region without a cell on the new line would
be a bounded component of the exterior: impossible. Two different old regions are separated on the line by an interior cell of S_(r-1),
which is in S_r, so they lie in different new gaps. (b) is the same with interior/exterior exchanged (S_r subset S_(r-1)); an interior region that does not reach
the new line would be all of interior(P), so c=1 and the polygon has ended.

Row-end bound V (points of the present cut are already paid for).
 next row even: after it there are at least P pockets, c'>=1 interior regions, so at least P+1 arcs: V = 2P+2.
 next row odd : if c>=2 the next cut has >= c arcs (Lemma 3b), then the row after is even and its cut has >= 1 arc: V = 2c+2. If c=1: V=0.
In-row bound V, with L lower edges already laid in this row:
 odd row, c>=2 or L>0 (the polygon does not end in this row): let Pf = number of pockets whose enclosing arc has both ends among the L lower edges. These
 are not touched any more in this row. So the finished row has k'>=c+Pf arcs and P'>=Pf pockets: still max(0,2(c+Pf)-L) vertical edges in this row and 2Pf+2 in the next
 (row-end bound). Otherwise V=0.
 even row: let cf = number of interior regions whose outer arc has both ends among the L lower edges; they are final in this row. c1 = cf, plus 1 if cf<c (the other
 regions give at least one more). Finished row: >= c1+P arcs (Lemma 3a), so max(0,2(c1+P)-L) in this row, and 2*c1+2 in later rows if c1>=2.
Pending states (even row; only lower points left, last at column q, a new component has to start at column j'>=j): the new component is a further top-level interior
 region, so by Lemma 2 strips q..j' cost 2(j'-q) >= 2(j-q); its creation costs its top edge and one vertical edge, its first strip another horizontal edge
 (Lemma 1), and its cut number is even, one more vertical edge: +4. The finished row has >= c+1 interior regions: V=2(c+1)+2.
Horizontal and vertical edges are disjoint, and the vertical edges of different rows are disjoint, so the parts add up. For the square
lattice (rule off) V=0 is used and a new component may start in any row. QED

## 4. Tests done (all passed)
 brute.cpp (DFS from the definition, no region picture): n=2..19 agree with the row sweep; also agree row by row (counts by height) for n<=16.
 OEIS page A336742: its a(2..22) agree (page read through a text-extracting reader, value by value from its data line).
 Pruning off = pruning on: rule on N=7..10, rule off (square lattice) N=7..9.
 Two weaker bounds (V=0; and V=0 plus exterior gaps counted once): N=16,20,24 and N=14,17: same tables.
 Rule off, N=25: p(2..25) equal OEIS A002931 (last value 36556766640745936).
 K=1/16/32, chunk splitting forced, 1 and 3-4 workers, kill -9 three times + restart, modulus 2^64 and prime: same tables at N=26 or 28.

## 5. Runs
 N=36 mod p=2^62-57 (prime), rowtm2 v4, K=64, 6 workers: 3046 s wall on a loaded machine, peak 1.26 GB per worker. (runs/N36_*)
 N=38 mod 2^64, K=64, in several resumed pieces with v3, v4, v5 (runs/N38_mod_2pow64*). Pieces stopped several times on their own memory limit
  ("memory limit" lines in the log) and were restarted from part files; no result of a stopped part is used. Slow heavy parts were due to linear-probing clusters
  (records written in slot order of one table, read into a smaller one with the same hash); fixed in v5 by a salt per table. Speed problem only.
  a(2..36) of both runs agree. N=38 mod p=2^62-57 (24 and 25 Dec, 3 workers, in three pieces, resumed after a stopped machine and its memory limit; the log
  holds all pieces). The two residues fix a(37) and a(38) = residue + 3*2^64, since a(n) <= 3^(2n-1) < 2^64 p. Before that run: prediction of predict.py
  (approximants from a(2..36) only): a(37) 1.619645128892945e19 +- 1.7e8, a(38) 6.667777378334726e19 +- 3.1e9; exact minus predicted: -9.0e7, -2.4e9.
 Table: a336742_n2_38.txt. Source of all runs: rowtm2.cpp (= v5; v3, v4 differ only in memory handling / hash salt).

## 6. Series analysis (numerical estimates only) - series.py, predict.py
 Unbiased 2nd/3rd order differential approximants with up to 37 terms, a(2..38): mu = 2.097433(3), exponent 2-alpha = 1.5000(3), i.e. n^(-2.5000(3)).
 With the exponent fixed at 3/2: mu = 2.0974333(6). Amplitude (mu, exponent fixed): B = 0.2139(1). Quoted errors are judged from the spread over approximants
 and over the number of terms, not rigorous.
 Calibration: same program on 25 square-lattice terms: unbiased 2.638161, biased 2.6381585(4), known 2.63815853.
