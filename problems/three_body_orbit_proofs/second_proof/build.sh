#!/bin/bash
# needs gcc and libflint-dev (FLINT 3.x, which contains Arb)
cd "$(dirname "$0")" && gcc -O2 -march=native -fopenmp -Wall -Wextra -Wno-stringop-overread -o cap cap.c -lflint -lgmp -lm
