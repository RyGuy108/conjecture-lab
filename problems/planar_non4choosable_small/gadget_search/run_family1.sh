#!/bin/sh
# Family 1 search: every m-gon dissection (faces of any size, one hub in each face of size >= 4),
# up to dihedral symmetry, with b = m + hubs <= 16 and every boundary vertex of degree >= 3.
# Prints, per boundary size m, how many instances gadget.c rejected ("none") or accepted.
# Usage (from this folder): sh run_family1.sh [BMAX]   (default 16; 17 finds Mirzakhani's block)
set -e
BMAX=${1:-16}
cc -O2 -o gadget gadget.c
for m in 4 5 6 7 8 9 10 11 12 13 14 15 16; do
  python3 dissect.py $m $BMAX $m > /tmp/fam1_$m.txt
  printf "m=%s: " $m
  ./gadget < /tmp/fam1_$m.txt | awk '{print $1}' | sort | uniq -c | tr '\n' ' '
  echo
done
