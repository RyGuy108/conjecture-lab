#!/bin/bash
# usage: run_all.sh OUTDIR [options for cap]; one log per orbit = checkpoint; finished PROVED logs are kept
set -u; here=$(cd "$(dirname "$0")" && pwd); out=$1; shift; mkdir -p "$out"
sha256sum "$here/cap.c" > "$out/SOURCE_SHA256"
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-2} OMP_WAIT_POLICY=passive
while IFS=$'\t' read -r n t x y T; do
  f="$out/$n.log"; if [ -s "$f" ] && grep -q '"verdict":"PROVED"' "$f"; then continue; fi
  nice -n 10 "$here/cap" "$n" "$t" "$x" "$y" "$T" "$@" > "$f.tmp" 2>&1; echo "exit=$?" >> "$f.tmp"; mv "$f.tmp" "$f"
done < "$here/seeds.tsv"
echo finished > "$out/ALL_FINISHED"
