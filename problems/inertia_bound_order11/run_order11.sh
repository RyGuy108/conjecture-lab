#!/bin/sh
# All connected alpha-critical graphs of order 11, twice. Needs gcc and nauty (nauty-geng, nauty-labelg).
#   sh run_order11.sh DIR      # DIR keeps one finished file per part, so the run can be resumed
set -eu
here=$(cd "$(dirname "$0")" && pwd)
dir=${1:?usage: run_order11.sh DIR}
mkdir -p "$dir/parts"
bin=$(mktemp -d)
gcc -O3 -o "$bin/cover" "$here/critical_cover.c"
gcc -O3 -o "$bin/extend" "$here/critical_extend.c"
# 1. every connected graph of order 11, in 40 parts
for r in $(seq 0 39); do
    [ -f "$dir/parts/$r.ok" ] && continue
    nauty-geng -cq 11 "$r/40" | "$bin/cover" > "$dir/parts/$r.txt" 2> "$dir/parts/$r.err"
    touch "$dir/parts/$r.ok"
done
cat "$dir"/parts/*.err | awk '{r += $2; k += $4} END {printf "cover: read %.0f critical %d\n", r, k; exit r != 1006700565}' ||
    { echo "not all 1006700565 connected graphs of order 11 were read"; exit 1; }
cat "$dir"/parts/*.txt | cut -d' ' -f1 | nauty-labelg -q | sort > "$dir/cover.g6"
# 2. one vertex added to every graph of order 10 (disconnected results are dropped below)
nauty-geng -q 10 | "$bin/extend" | nauty-labelg -q | sort -u > "$dir/extend_all.g6"
python3 - "$dir/extend_all.g6" > "$dir/extend.g6" <<'PY'
import sys
for line in open(sys.argv[1]):
    s = line.strip(); n = ord(s[0]) - 63
    bits = [(ord(c) - 63) >> k & 1 for c in s[1:] for k in (5, 4, 3, 2, 1, 0)]
    near = [0] * n; p = 0
    for j in range(1, n):
        for i in range(j):
            if bits[p]: near[i] |= 1 << j; near[j] |= 1 << i
            p += 1
    seen = 1
    for _ in range(n):
        for v in range(n):
            if seen >> v & 1: seen |= near[v]
    if seen == (1 << n) - 1: print(s)
PY
wc -l "$dir/cover.g6" "$dir/extend.g6"
cmp "$dir/cover.g6" "$dir/extend.g6" && echo "the two lists are the same"
# 3. the list in this folder
grep '^J' "$here/critical_graphs.g6" | nauty-labelg -q | sort | cmp - "$dir/cover.g6" && echo "critical_graphs.g6 is this list"
