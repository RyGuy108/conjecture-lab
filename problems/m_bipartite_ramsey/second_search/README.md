# Separate searches for BR_8(K_{3,3}, K_{4,4}) = 52

Run off-CI on 2026-12-24 by account B; they back up `verify_k8_exact.py`, which is the check in CI.

**ext.cpp**: adds one row at a time to whole colourings (columns with 3 or 4 red rows; x_T counts the columns with
red rows T, y_P those with red rows P). If 52 columns were possible, some 7 rows would carry at least 30 columns
contained in them, some 6 of these at least 16, some 5 at least 7.

    printf "0\n1\n2\n" > c3.txt; g++ -O3 -march=native -o ext ext.cpp
    ./ext 3 0 0 c3.txt c4.txt; ./ext 4 7 0 c4.txt c5.txt; ./ext 5 16 0 c5.txt c6.txt    # 10, 64, 2014 classes
    ./ext 6 30 0 c6.txt c7.txt                                                          # 96712 classes, 54 s
    ./ext 7 52 1 c7.txt found.txt                                                       # 0 found, 43 min

**cpcheck.py** (`python3 cpcheck.py c7.txt 0 96712`, needs OR-tools, 11 min): the largest extension of each of the
96712 by an integer program written from the two conditions. All solved to optimality; the largest is 51.

**naive.cpp** (run in this folder): the last step of verify_k8_exact.py with none of its pruning. Its input is one class per line, written by
`python3 dump.py 52 c52.txt`; then `g++ -O3 -o naive naive.cpp; ./naive 52 c52.txt 0 1 print` (512 s): 0 extend.

**labelled.cpp**: the numbers of classes 3, 20, 195, 25402 by counting the systems fixed by each type of permutation.
