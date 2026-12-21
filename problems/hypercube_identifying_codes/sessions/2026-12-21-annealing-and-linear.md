# Session: annealing-and-linear (2026-12-21)

Problem: [Small r-identifying codes in the binary hypercube Q_n](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

- **Question:** for which cells 2 <= r <= 5, r+1 <= n <= 11 is there an r-identifying code in F^n smaller than the EJC 2010 table entry, and which cells can a linear code (2^k words) reach?
- **Hypotheses:** codes are subsets of F^n = {0,1}^n; every x in F^n must have a nonempty I_r(C;x) = B_r(x) ∩ C and the sets must be pairwise distinct; no symmetry assumed for annealing; linear codes are k-dimensional subspaces.
- **Why it matters:** the 2010 table (Charon-Cohen-Hudry-Lobstein, EJC 31) is the newest table read; Ranto (DCC 2011) improved some cells with linear codes that were not read, so a smaller code only counts as new where no linear code ties or beats it.
- **First experiment:** linear.c exhaustive over column multisets of k x n generator matrices for n <= 12, k <= 5; then search.c annealing at K = (table value - 1) in each cell, 20 to 60 s per run, seeds 1-3, under nice/timeout.
- **Falsified if:** annealing never reaches cost 0 below the table value in any cell, or every improvement is matched by a linear code.
- **Stop when:** about 45 minutes of total search compute, or every cell tried at table-1 and each improvement pushed until two sizes in a row fail.
- **Changed since earlier attempts:** the screening run (search code copied from the screen scratch) found M_3(10) <= 27, M_4(9) <= 13, M_5(10) <= 16, M_5(11) <= 16 against the 2007 arXiv table; this session compares with the 2010 journal table instead and adds the linear search.

## Outcome

- M_4(9) <= 13 (2010 table: 14) and M_5(11) <= 16 (2010 table: 17): `search.py anneal 9 4 13 6 1` and `search.py anneal 11 5 16 3 1`, both checked by verify.py. Neither is reachable by a linear code (13 is not a power of two; `linear.c 11 5 4` finds no 5-identifying [11,4] code).
- Linear [9,4] codes give M_3(9) <= 16 and M_5(9) <= 16 (table 17), probably already in Ranto (DCC 2011, abstract only read), so recorded as likely reproductions; linear [10,4] codes tie M_4(10) = M_5(10) <= 16.
- Every other cell tried at table - 1 failed (RESULT.md, Dead ends); about 50 minutes of compute in total.

## Next question

Does M_4(11) <= 19 or M_5(8) <= 20 hold (annealing reached cost 2 and 1)? A tabu or exact (ILP / SAT with symmetry breaking) search there, and reading Ranto's DCC 2011 tables, are the next steps.
