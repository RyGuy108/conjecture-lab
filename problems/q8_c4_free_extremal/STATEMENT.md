# Largest C4-free subgraph of the 8-cube: ex(Q_8, C_4) in {682, 683}

- **Field:** math (extremal graph theory, Turán problems in the hypercube)
- **Source:** Z. Zhou, H. Ma, R. Yang, T. Ren, K. Yang, S. Li, "The Extremal Number
  ex(Q7,C4) and Further Bounds for C4-Free Hypercube Subgraphs", arXiv:2611.27284 (2026),
  Theorem 1.2 and Table 1.
- **Added:** 2026-12-14

## Statement

Q_n is the graph on {0, 1}^n (written as the integers 0, ..., 2^n - 1, bit i = coordinate i)
in which u and v are adjacent when they differ in exactly one coordinate; it has n 2^(n-1)
edges. ex(Q_n, C_4) is the largest number of edges of a subgraph of Q_n with no cycle of
length 4. Every 4-cycle of Q_n is a 2-dimensional face ("square"): the four vertices
x, x + e_i, x + e_j, x + e_i + e_j with i != j and bits i, j of x equal to 0. Q_8 has
1,024 edges and 28 * 64 = 1,792 squares, and each edge lies in 7 of them. So an edge set
S of Q_n is C4-free exactly when it contains no whole square, and
ex(Q_n, C_4) = n 2^(n-1) - tau_n, where tau_n is the least size of an edge set R meeting every
square.

**Target:** ex(Q_8, C_4). arXiv:2611.27284 proves 682 <= ex(Q_8, C_4) <= 683. The target is
a C4-free subgraph of Q_8 with 683 edges (it would settle ex(Q_8, C_4) = 683), equivalently an
edge set of size 341 meeting all 1,792 squares. A proof that none exists (ex = 682) is out of
scope here unless it is cheap.

## Literature check

- **Update (2026-12-17): the target is settled in the literature, pending review.**
  arXiv:2611.27284 v2 (submitted 2026-11-23, v2 2026-12-01; retitled "C_4-Free Subgraphs of
  Hypercubes: A Density Bound and Exact Turán Numbers for Q_7 and Q_8") states in its abstract
  computer-assisted proofs that ex(Q_7, C_4) = 304 and ex(Q_8, C_4) = 682: in dimension eight,
  contributions of missing edges are spread over empty squares, and local count bounds plus
  propositional refutations rule out 683 edges. Opened 2026-12-17 (abstract page, through a
  fetch tool's summary); the earlier version we read on 2026-12-14 proved only 682 <= ex <= 683.
  The companion repository (zhelizhou/hypercube-c4, said to hold q8/verify.py and the proof
  files) could not be opened from this machine, so the proof is not checked here. If it holds,
  the 683 target below has no solution and the lab's searches for 683 were bound to fail.

- **Searches (2026-12-14):**
  - WebSearch "ex(Q8, C4) C4-free subgraph hypercube 682 683": arXiv:2611.27284,
    arXiv:2603.29127 (v2 html and pdf), arXiv:2603.24515, ar5iv 1005.0582,
    arXiv:1201.0209, a Charles University note "c4free cube", arXiv:2402.19409 (C_10),
    arXiv:2611.05433 (k-ary n-cube). Nothing newer than arXiv:2611.27284 on Q_8 in the
    titles; only the three sources below were opened.
  - WebSearch "\"683\" C4-free subgraph Q8 hypercube extremal number 2026": the same papers,
    plus arXiv:2603.29127v4 html, emergentmind's page for 2603.29127, arXiv:2211.12842,
    arXiv:1406.1766. No 683-edge example and no proof of 682 among the titles.
  - WebSearch "Marinari Parisi Ritort fully frustrated hypercube ground state energy D=8":
    cond-mat/9410089 (Marinari, Parisi, Ritort, the source of the 682 value per the two
    papers below; not opened), arXiv:2611.14906 (opened), arXiv:2603.29127.
  - GitHub: the data repositories named in the papers (minamominamoto/c4free-hypercube,
    zhelizhou/hypercube-c4) could not be opened from this machine (no GitHub API access to
    them in this session); not checked.
  - Not searched: OEIS, DataCite, trackers of machine-found results.
- **Sources opened (2026-12-14, read through a fetch tool's summary):**
  - Zhou, Ma, Yang, Ren, Yang, Li, arXiv:2611.27284 (pdf; undated in the text, cites
    arXiv:2603.29127v5). Theorem 1.1: ex(Q_7, C_4) = 304 (SAT with DRAT). Theorem 1.2:
    682 <= ex(Q_8, C_4) <= 683. Table 1: ex(Q_n, C_4) = 1, 3, 9, 24, 56, 132, 304 for
    n = 1..7. The 682 lower bound is an odd-square set (every square keeps 1 or 3 edges)
    credited to the D = 8 fully frustrated ground state of Marinari, Parisi, Ritort and to
    Minamoto's certificates; no 682 edge list is printed. The upper bound is computer
    assisted: an inclusion-maximal C4-free subgraph with >= 684 edges has 684..688 edges;
    degree-profile counting (385, 170, 66, 20, 4 profiles), a one-sided Q_6 inequality by SAT
    refutations (Lemma 5.1) and an exact LP-type certificate over 13,150,453 four-face
    completions (Lemma 5.2) exclude them. The paper reports no search for 683 edges; the gap
    is left open. Also pi(C_4) < 0.59088405 in the cube.
  - M. Minamoto, "C4-Free Subgraphs of the Hypercubes Q6, Q7, and Q8: Odd Squares, Fully
    Frustrated Models, and Computational Structure", arXiv:2603.29127. Abstract page (served
    as v2, 1 Apr 2026, though its text is the later one): defines g(n), the largest
    odd-square edge set of Q_n, and proves g(6) = 132, g(7) = 304, g(8) = 682, so
    ex(Q_8, C_4) >= 682; credits the values to Derrida-Pomeau-Toulouse-Vannimenus (1979) and
    Marinari-Parisi-Ritort (1995, D = 8). The html of v2 (and a copy labelled v4) report an
    earlier stage: 680 edges for Q_8 by two-phase simulated annealing, and 1,076 annealing
    runs aimed at 681 edges that ended at one 4-cycle at best.
  - L. Wang, "The Frustration Index of Fully Frustrated Hypercubes", arXiv:2611.14906
    (11 Nov 2026): exact frustration index for n = r^2 + 1 and some nearby n, F_9 = 772,
    asymptotics; nothing specific to n = 8, no mention of 683.
- **What is known:** ex(Q_n, C_4) for n <= 7 (Table 1 of arXiv:2611.27284, n = 7 there);
  682 <= ex(Q_8, C_4) <= 683 (arXiv:2611.27284); the largest odd-square set of Q_8 has 682
  edges (arXiv:2603.29127, abstract), so a 683-edge example, if any, must have a square with
  0 or 2 of its edges.
- **Update 2026-12-18:** withdrawn. arXiv:2611.27284v2 (1 Dec 2026) claims a computer-assisted
  proof that ex(Q_8, C_4) = 682, which settles the target elsewhere (not checked here).
- **Verdict:** open as of 2026-12-14: ex(Q_8, C_4) is 682 or 683. This record adds an explicit
  682-edge witness found here by local search (a reproduction of the known lower bound, with
  an exact check) and the searches for 683 recorded in RESULT.md.

## Target screen

- **Why this target:** a one-edge gap left by a 2026 paper, with a trivially exact check for
  the lower side: 1,024 candidate edges and 1,792 squares.
- **Best known and the gap:** 682 <= ex(Q_8, C_4) <= 683 (arXiv:2611.27284); every odd-square
  set has <= 682 edges (arXiv:2603.29127), so 683 needs a square with an even number of edges.
- **What would count:** full: a 683-edge C4-free subgraph of Q_8 (settles ex = 683; status
  would become partial pending review). On the upper side a proof of 682 is out of scope; a
  recorded 682-edge witness with an exact check is a reproduction. Searches that find nothing
  are recorded as "no example found" with their scope.
- **First attack:** the hitting-set form (is tau_8 <= 341?) with a weighted local search
  (NuMVC-style square weights) in C, then exact 0-1 programs restricted to edge sets invariant
  under subgroups of Aut(Q_8). Screening probe (2026-12-14, before the session, about
  2 minutes, C code under /home/claude/runs/r5-q8-c4/): the local search reaches 24, 56, 132,
  304 for n = 4..7 in under a second and a 682-edge odd-square set of Q_8 in 0.1 s, but no
  683 in 300M steps (its 341-edge partial covers left at least 6 squares unmet).
- **Risk:** 682 may be the answer (the paper's upper bound may only be a limit of its method);
  the local search falls into odd-square sets, which are provably <= 682.

## Plan

search.py writes the recorded witnesses to result.json (a pure-Python weighted local search
for small n; the Q_8 witness comes from the C search described in RESULT.md and is re-found by
search.py with a fixed seed). verify.py reads result.json (entries with n, size and edges as
vertex pairs) and checks with integers only that each pair is an edge of Q_n, no edge
repeats, the count equals the stated size, and no square of Q_n has all four edges.
