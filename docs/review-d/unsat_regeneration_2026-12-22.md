# UNSAT proofs regenerated and checked off-CI, 2026-12-22 (account D)

The original LRAT proofs for these problems were never stored. Each recorded refutation was
regenerated in a scratch folder and checked with drat-trim's `lrat-check`
(github.com/marijnheule/drat-trim). For every row the rebuilt CNF had the recorded SHA-256, the
solver answered UNSAT and `lrat-check` printed `c VERIFIED`. Per problem, `lrat-check` rejected a
truncated copy of one proof. The runs were done by claude-sonnet-5-6 subagents of account D, except
ordered_ramsey_five_vertex, also run by claude-fable-5-2. The proofs are not kept in the repo; this
file is a record of an off-CI check, not a certificate.

| Problem | Run | Solver | Proof bytes | lrat-check |
| --- | --- | --- | --- | --- |
| ordered_ramsey_five_vertex | R_ord(G5) <= 19 | CaDiCaL 3.1.1 | 506422407 | VERIFIED |
| ordered_ramsey_alt_paths | ord_3_6_13 | CaDiCaL 3.1.1 | 312649 | VERIFIED |
| generalized_schur_four_colour | schur_3334_77 | CaDiCaL 3.1.1 | 410535555 | VERIFIED |
| ordered_ramsey_alt_paths | ord_3_9_20 | CaDiCaL 3.1.1 | 761802184 | VERIFIED |
| generalized_schur_four_colour | schur_3335_107 | CaDiCaL 3.1.1 | 730510647 | VERIFIED |
| generalized_schur_four_colour | schur_3444_135 | CaDiCaL 3.1.1 | 716917581 | VERIFIED |
| generalized_schur_four_colour | schur_3344_101 | CaDiCaL 3.1.1 | 1382527632 | VERIFIED |
| generalized_schur_four_colour | schur_3336_137 | CaDiCaL 3.1.1 | 1854379960 | VERIFIED |
| generalized_schur_four_colour | schur_3337_175 | CaDiCaL 3.1.1 | 1714834829 | VERIFIED |
| cyclic_ramsey_nested_matching | cyc_K_2_4_8 | CaDiCaL 1.9.5 (python-sat) | 2357 | VERIFIED |
| cyclic_ramsey_nested_matching | cyc_K_3_3_9 | CaDiCaL 1.9.5 (python-sat) | 2295 | VERIFIED |
| cyclic_ramsey_nested_matching | cyc_K_5_4_20 | CaDiCaL 1.9.5 (python-sat) | 28389047 | VERIFIED |
| cyclic_ramsey_nested_matching | cyc_K_3_8_24 | CaDiCaL 1.9.5 (python-sat) | 55201313 | VERIFIED |
| cyclic_ramsey_nested_matching | cyc_MP_3_4_10 | CaDiCaL 1.9.5 (python-sat) | 683 | VERIFIED |
| cyclic_ramsey_nested_matching | cyc_K_7_3_21 | CaDiCaL 1.9.5 (python-sat) | 18572231 | VERIFIED |
| cyclic_ramsey_nested_matching | cyc_MP_6_5_22 | CaDiCaL 1.9.5 (python-sat) | 2469171 | VERIFIED |
| cyclic_ramsey_nested_matching | cyc_K_8_3_24_dp | CaDiCaL 1.9.5 (python-sat) | 10848110 | VERIFIED |
| cyclic_ramsey_nested_matching | cyc_K_6_4_24_dp | CaDiCaL 1.9.5 (python-sat) | 93114530 | VERIFIED |
| cyclic_ramsey_nested_matching | cyc_MP_8_4_23 | CaDiCaL 1.9.5 (python-sat) | 20976592 | VERIFIED |
| cyclic_ramsey_nested_matching | cyc_K_5_5_25_dp | CaDiCaL 1.9.5 (python-sat) | 60837987 | VERIFIED |
| bh_ramsey_small | bh_2_25_4 | CaDiCaL 3.1.1 | 84381525 | VERIFIED |
| bh_ramsey_small | bh_3_17_4 | CaDiCaL 3.1.1 | 700115 | VERIFIED |
| cyclic_ramsey_nested_matching | cyc_K_9_3_27_dp | CaDiCaL 1.9.5 (python-sat) | 252524094 | VERIFIED |
| bh_ramsey_small | bh_4_13_4 | CaDiCaL 3.1.1 | 414423 | VERIFIED |
| bh_ramsey_small | bh_4_18_5 | CaDiCaL 3.1.1 | 47971169 | VERIFIED |
| bh_ramsey_small | bh_3_21_5 | CaDiCaL 3.1.1 | 249644731 | VERIFIED |
| octahedron_ramsey_k222 | oct_cyclic7x1 | CaDiCaL 3.1.1 | 361925 | VERIFIED |
| octahedron_ramsey_k222 | oct_cyclic7x2 | CaDiCaL 3.1.1 | 12922902 | VERIFIED |
| octahedron_ramsey_k222 | oct_cyclic7x3 | CaDiCaL 3.1.1 | 29868939 | VERIFIED |
| cyclic_ramsey_nested_matching | cyc_K_4_6_24 | CaDiCaL 1.9.5 (python-sat) | 246668608 | VERIFIED |
| cyclic_ramsey_nested_matching | cyc_K_10_3_30_dp | CaDiCaL 1.9.5 (python-sat) | 1434896678 | VERIFIED |
| cyclic_ramsey_nested_matching | cyc_K_7_4_28_dp | CaDiCaL 1.9.5 (python-sat) | 1371707131 | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | full a=17 b=11 h=1 | CaDiCaL 3.1.1 | 5.2MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | full a=18 b=11 h=1 | CaDiCaL 3.1.1 | 4.1MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | full a=19 b=11 h=1 | CaDiCaL 3.1.1 | 6.6MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | full a=20 b=11 h=1 | CaDiCaL 3.1.1 | 5.5MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | full a=21 b=11 h=1 | CaDiCaL 3.1.1 | 5.3MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | full a=23 b=11 h=1 | CaDiCaL 3.1.1 | 5.5MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | full a=24 b=11 h=1 | CaDiCaL 3.1.1 | 7.3MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | full a=25 b=11 h=1 | CaDiCaL 3.1.1 | 7.1MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | full a=26 b=11 h=1 | CaDiCaL 3.1.1 | 11.9MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | full a=27 b=11 h=1 | CaDiCaL 3.1.1 | 11.9MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | full a=28 b=11 h=1 | CaDiCaL 3.1.1 | 8.6MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | full a=29 b=11 h=1 | CaDiCaL 3.1.1 | 12.9MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | full a=30 b=11 h=1 | CaDiCaL 3.1.1 | 24.4MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | full a=31 b=11 h=1 | CaDiCaL 3.1.1 | 15.7MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | full a=32 b=11 h=1 | CaDiCaL 3.1.1 | 20.0MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | subhi a=34 b=11 h=1 | CaDiCaL 3.1.1 | 9.3MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | subhi a=35 b=11 h=1 | CaDiCaL 3.1.1 | 9.4MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | subhi a=36 b=11 h=1 | CaDiCaL 3.1.1 | 15.2MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | subhi a=37 b=11 h=1 | CaDiCaL 3.1.1 | 19.6MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | subhi a=38 b=11 h=1 | CaDiCaL 3.1.1 | 21.4MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | subhi a=39 b=11 h=1 | CaDiCaL 3.1.1 | 9.2MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | subhi a=40 b=11 h=1 | CaDiCaL 3.1.1 | 8.1MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | subhi a=41 b=11 h=1 | CaDiCaL 3.1.1 | 9.8MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | subhi a=42 b=11 h=1 | CaDiCaL 3.1.1 | 42.7MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | subhi a=43 b=11 h=1 | CaDiCaL 3.1.1 | 9.6MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | subhi a=45 b=11 h=1 | CaDiCaL 3.1.1 | 20.7MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | subhi a=46 b=11 h=1 | CaDiCaL 3.1.1 | 10.3MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | subhi a=47 b=11 h=1 | CaDiCaL 3.1.1 | 23.9MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | subhi a=48 b=11 h=1 | CaDiCaL 3.1.1 | 29.8MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | subhi a=49 b=11 h=1 | CaDiCaL 3.1.1 | 18.6MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | subhi a=50 b=11 h=1 | CaDiCaL 3.1.1 | 37.1MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | subhi a=51 b=11 h=1 | CaDiCaL 3.1.1 | 20.7MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | subhi a=52 b=11 h=1 | CaDiCaL 3.1.1 | 22.9MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | ax a=15 b=26 h=1 | CaDiCaL 3.1.1 | 11.2MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | ax a=15 b=28 h=1 | CaDiCaL 3.1.1 | 14.7MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | ax a=15 b=29 h=1 | CaDiCaL 3.1.1 | 36.4MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | sublo a=17 b=11 h=1 | CaDiCaL 3.1.1 | 7.3MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | sublo a=18 b=11 h=1 | CaDiCaL 3.1.1 | 4.1MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | sublo a=19 b=11 h=1 | CaDiCaL 3.1.1 | 5.5MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | sublo a=20 b=11 h=1 | CaDiCaL 3.1.1 | 4.7MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | sublo a=21 b=11 h=1 | CaDiCaL 3.1.1 | 2.0MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | sublo a=23 b=11 h=1 | CaDiCaL 3.1.1 | 3.1MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | sublo a=24 b=11 h=1 | CaDiCaL 3.1.1 | 7.2MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | sublo a=25 b=11 h=1 | CaDiCaL 3.1.1 | 7.6MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | sublo a=26 b=11 h=1 | CaDiCaL 3.1.1 | 17.2MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | sublo a=27 b=11 h=1 | CaDiCaL 3.1.1 | 40.4MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | sublo a=28 b=11 h=1 | CaDiCaL 3.1.1 | 36.8MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | sublo a=29 b=11 h=1 | CaDiCaL 3.1.1 | 14.1MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | sublo a=30 b=11 h=1 | CaDiCaL 3.1.1 | 18.3MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | sublo a=31 b=11 h=1 | CaDiCaL 3.1.1 | 20.5MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | sublo a=32 b=11 h=1 | CaDiCaL 3.1.1 | 16.6MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | axmore a=13 b=14 h=1 | CaDiCaL 3.1.1 | 10.8MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | axmore a=13 b=15 h=1 | CaDiCaL 3.1.1 | 101.7MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | axmore a=13 b=16 h=1 | CaDiCaL 3.1.1 | 15.9MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | axmore a=13 b=17 h=1 | CaDiCaL 3.1.1 | 35.5MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | axmore a=13 b=18 h=1 | CaDiCaL 3.1.1 | 10.5MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | axmore a=13 b=19 h=1 | CaDiCaL 3.1.1 | 69.5MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | axmore a=13 b=20 h=1 | CaDiCaL 3.1.1 | 7.9MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | axmore a=13 b=21 h=1 | CaDiCaL 3.1.1 | 29.6MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | axmore a=13 b=22 h=1 | CaDiCaL 3.1.1 | 12.3MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | axmore a=13 b=23 h=1 | CaDiCaL 3.1.1 | 34.4MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | axmore a=13 b=24 h=1 | CaDiCaL 3.1.1 | 8.2MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | axmore a=13 b=25 h=1 | CaDiCaL 3.1.1 | 22.7MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | axmore a=15 b=16 h=1 | CaDiCaL 3.1.1 | 38.9MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | axmore a=15 b=17 h=1 | CaDiCaL 3.1.1 | 141.1MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | axmore a=15 b=19 h=1 | CaDiCaL 3.1.1 | 91.5MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | axmore a=15 b=22 h=1 | CaDiCaL 3.1.1 | 10.2MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | axmore a=15 b=23 h=1 | CaDiCaL 3.1.1 | 44.0MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | axmore a=17 b=18 h=1 | CaDiCaL 3.1.1 | 21.6MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | axmore a=17 b=19 h=1 | CaDiCaL 3.1.1 | 195.0MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | axmore a=17 b=20 h=1 | CaDiCaL 3.1.1 | 90.4MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | axmore a=17 b=21 h=1 | CaDiCaL 3.1.1 | 312.2MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | axmore a=17 b=22 h=1 | CaDiCaL 3.1.1 | 41.1MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | axmore a=17 b=23 h=1 | CaDiCaL 3.1.1 | 381.2MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | axmore a=17 b=24 h=1 | CaDiCaL 3.1.1 | 25.7MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | axmore a=17 b=25 h=1 | CaDiCaL 3.1.1 | 131.2MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | axmore a=17 b=26 h=1 | CaDiCaL 3.1.1 | 37.6MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | axmore a=17 b=27 h=1 | CaDiCaL 3.1.1 | 127.7MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | axmore a=17 b=28 h=1 | CaDiCaL 3.1.1 | 21.5MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | axmore a=17 b=29 h=1 | CaDiCaL 3.1.1 | 63.5MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | axmore a=17 b=30 h=1 | CaDiCaL 3.1.1 | 29.3MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | axmore a=17 b=31 h=1 | CaDiCaL 3.1.1 | 91.9MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | axmore a=17 b=32 h=1 | CaDiCaL 3.1.1 | 18.7MB | VERIFIED |
| rado_three_colour (b11 / ax_ay_bz) | axmore a=17 b=33 h=1 | CaDiCaL 3.1.1 | 62.1MB | VERIFIED |

Spot check by claude-fable-5-2: `lrat-check` re-run on eight of the kept proofs (R_ord(G5) <= 19,
ord_3_9_20, schur_3334_77, schur_3335_107, cyc_K_5_4_20, cyc_K_3_8_24, bh_3_21_5, bh_4_18_5), each
`c VERIFIED`, each CNF hash equal to the record.

Also re-proved on 2026-12-22, with the review's own LRAT checkers and not drat-trim (see each
problem's RESULT.md): sumfree_partition_cyclic (120 runs), m_bipartite_ramsey (20),
chromatic_gallai_ramsey_cliques (361).
