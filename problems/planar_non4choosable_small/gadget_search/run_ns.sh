#!/bin/sh
# Any-list search (session 2026-12-23-any-lists-nullstellensatz).
# 1. ns_disk.c: Nullstellensatz certificate for every apex z of every plantri -m4 triangulation
#    on 6..NMAX vertices ("m4"), and for every degree-3 apex of every plantri triangulation on
#    5..NMAX vertices whose other degrees are >= 4 ("deg3"). Uncertified pairs are printed.
# 2. hubsat.py decides every uncertified pair exactly (needs python-sat, in the lab's pyproject).
# Usage (from this folder): PLANTRI=/path/to/plantri sh run_ns.sh [NMAX] [PARTS]   (default 17 60)
# About 3.5 core-hours for NMAX = 17 (most of it m4 at 17 and deg3 at 17).
set -e
NMAX=${1:-17}; PARTS=${2:-60}; PLANTRI=${PLANTRI:-plantri}
cc -O3 -o ns_disk ns_disk.c
: > /tmp/ns_uncertified.txt
for N in $(seq 5 "$NMAX"); do
  for mode in m4 deg3; do
    [ "$mode" = m4 ] && [ "$N" -lt 6 ] && continue
    opt=; [ "$mode" = m4 ] && opt=-m4
    for r in $(seq 0 $((PARTS-1))); do
      $PLANTRI $opt "$N" "$r/$PARTS" 2>/dev/null | ./ns_disk $mode >> /tmp/ns_uncertified.txt 2>> "/tmp/ns_summary_${mode}_${N}.txt"
    done
    echo "N=$N $mode done"
  done
done
uv run python hubsat.py /tmp/ns_uncertified.txt
