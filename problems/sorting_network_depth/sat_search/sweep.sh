# usage: bash sweep.sh KEY L   (re-optimise last L layers of table network KEY with one comparator fewer)
key=$1; L=$2
python3 -I - "$key" "$L" <<'PY'
import json, sys
t = json.load(open('table.json'))[sys.argv[1]]; L = int(sys.argv[2])
pre = t['layers'][:len(t['layers']) - L]; suf = sum(map(len, t['layers'][-L:]))
json.dump({"n": t['n'], "layers": pre}, open('sw_%s_%d.json' % (sys.argv[1], L), 'w'))
open('sw_%s_%d.K' % (sys.argv[1], L), 'w').write(str(suf - 1))
PY
K=$(cat sw_${key}_${L}.K)
timeout 900 python3 -I sat3.py sw_${key}_${L}.json $L --tail2 --K $K --timeout 600 --out swf_${key}_${L}.json > log_sw_${key}_${L}.txt 2>&1
echo "$key L=$L K=$K $(grep -h result log_sw_${key}_${L}.txt)"
