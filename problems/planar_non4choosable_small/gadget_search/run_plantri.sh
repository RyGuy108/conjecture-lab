#!/bin/sh
# Full near-triangulated disk search (session 2026-12-20-plantri-full-disks).
# Every sphere triangulation G with minimum degree 4 on N vertices (plantri -m4 N), every vertex
# of G as the apex z, Q = G - z tested by tri_gadget.c in the palette model.
# Q has N - 1 vertices, so N <= 17 covers every forcing disk with at most 16 vertices.
# Needs plantri (4.5 was used: gcc -O3 -o plantri plantri.c) on PATH or in $PLANTRI.
# Usage (from this folder): sh run_plantri.sh [NMAX] [PARTS]   (default 17 3)
set -e
NMAX=${1:-17}; PARTS=${2:-3}
PLANTRI=${PLANTRI:-plantri}
cc -O3 -o tri_gadget tri_gadget.c
for N in $(seq 6 "$NMAX"); do
  for r in $(seq 0 $((PARTS-1))); do
    $PLANTRI -m4 "$N" "$r/$PARTS" 2>/dev/null | ./tri_gadget > "/tmp/tri_$N.$r.out" 2> "/tmp/tri_$N.$r.err" &
  done
  wait
  printf "N=%s: " "$N"; cat /tmp/tri_$N.*.err | tr '\n' ' '; echo
  cat /tmp/tri_$N.*.out
done
# Positive control (N = 18, apex of degree 12 only): prints Mirzakhani's block.
#   $PLANTRI -m4 18 | ./tri_gadget 12
