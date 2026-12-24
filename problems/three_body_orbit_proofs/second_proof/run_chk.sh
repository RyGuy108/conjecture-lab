#!/bin/bash
# usage: run_chk.sh OUTDIR name...   certificate from dump_cert (new cap.c code), then the python-flint checker
here=$(cd "$(dirname "$0")" && pwd); out=$1; shift; mkdir -p "$out"; export OMP_NUM_THREADS=1
for n in "$@"; do grep -qs "^VERIFIED " "$out/$n.txt" && continue
 IFS=$'\t' read -r _ t x y T < <(grep -P "^$n\t" "$here/seeds.tsv"); nice -n 10 "$here/dump_cert" $t $x $y $T -130 "$here/$n.cert"
 (sha256sum "$here/$n.cert"; nice -n 10 python3 "$here/chk.py" "$here/$n.cert") > "$out/$n.tmp" 2>&1; mv "$out/$n.tmp" "$out/$n.txt"; gzip -f "$here/$n.cert"; done
