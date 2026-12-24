#!/bin/bash
# usage: negatives.sh OUTFILE ; every line says what must happen; the script fails if anything else happens
here=$(cd "$(dirname "$0")" && pwd); out=$1; export OMP_NUM_THREADS=${OMP_NUM_THREADS:-2} OMP_WAIT_POLICY=passive; : > "$out"; wrong=0
t(){ # expected(0=accept,1=reject) label seedname type(- = own) options...
  local want=$1 lab=$2 name=$3 ty=$4; shift 4; IFS=$'\t' read -r n t0 x y T < <(grep -P "^$name\t" "$here/seeds.tsv"); [ "$ty" = - ] && ty=$t0
  if [ "$name" = RAW ]; then x=$1; y=$2; T=$3; shift 3; fi
  r=$(nice -n 10 "$here/cap" "$lab" "$ty" "$x" "$y" "$T" "$@" 2>&1); e=$?; got=$([ $e -eq 0 ] && echo 0 || echo 1)
  s=ok; [ $got -ne $want ] && { s=WRONG; wrong=$((wrong+1)); }
  echo "$s want=$want exit=$e $lab $name type=$ty $* | $(echo "$r" | grep -E 'check:|NOT_PROVED' | grep -v RESULT | tail -1 | cut -c1-190)" >> "$out"; }
t 0 control selfdual_1 -
t 1 shift1e-10_same_radius selfdual_1 - shift=1e-10 newton=0
t 1 shift1e-10_same_radius table1_ic2 - shift=1e-10 newton=0
t 1 shift1e-10_same_radius selfdual_4 - shift=1e-10 newton=0
t 1 shift1e-35_same_radius selfdual_1 - shift=1e-35 newton=0
t 1 seed_not_refined selfdual_1 - newton=0
t 1 wrong_type table1_ic2 syzygy newton=0
t 1 wrong_type table1_ic2 isosceles newton=0
t 1 wrong_type_newton table1_ic2 syzygy maxn=20000
t 1 wrong_type selfdual_4 isosceles:1 newton=0
t 1 wrong_type selfdual_4 isosceles:2 newton=0
t 1 wrong_type selfdual_4 isosceles:3 newton=0
t 1 wrong_type selfdual_7 syzygy newton=0
t 1 right_apex_seed_not_refined selfdual_7 isosceles:1 newton=0
t 1 wrong_apex selfdual_7 isosceles:2 newton=0
t 1 wrong_apex selfdual_7 isosceles:3 newton=0
t 1 half_period selfdual_1 - scaleT=0.5 newton=0
t 1 half_period selfdual_4 - scaleT=0.5 newton=0
t 1 double_period selfdual_1 - scaleT=2
t 1 double_period selfdual_4 - scaleT=2 newton=0
t 1 collision_isosceles_fall RAW brake 0 0.5 2 newton=0 maxn=5000
t 1 collision_equilateral RAW brake 0 0.86602540378443864676 2 newton=0 maxn=5000
t 1 collision_collinear RAW brake 0.1 0 2 newton=0 maxn=5000
t 1 tampered_node selfdual_1 - tamper=300
t 1 tampered_last_node selfdual_1 - tamper=727
t 1 short_taylor selfdual_1 - n=40 nv=36
t 1 short_variational selfdual_1 - nv=6
t 1 low_precision selfdual_1 - prec=128
t 1 step_longer_than_H selfdual_1 - q=1.2
t 0 crosscheck_other_test selfdual_5 syzygy
t 1 wrong_type_newton selfdual_1 syzygy maxn=20000
t 1 equations_hold_but_apex_vector_zero selfdual_1 isosceles
t 0 crosscheck_other_test selfdual_4 brake
echo "unexpected: $wrong" >> "$out"
# the list checks
bad(){ if "$@" > /tmp/oc_neg.txt 2>&1; then echo "WRONG accepted: $*" >> "$out"; wrong=1; else echo "ok rejected: $* | $(grep PROBLEM /tmp/oc_neg.txt | head -1)" >> "$out"; fi; }
E0=$(mktemp -d); : > $E0/empty.tsv; head -16 "$here/seeds.tsv" > $E0/s16.tsv; (head -16 "$here/seeds.tsv"; head -1 "$here/seeds.tsv") > $E0/dup.tsv
for f in empty s16 dup; do bad env SEEDS=$E0/$f.tsv python3 "$here/summarize.py" "$here/logs"; done
bad env SEEDS=$E0/empty.tsv python3 "$here/summarize.py" "$here/logs" 0
mkdir $E0/none; bad python3 "$here/summarize.py" $E0/none
exit $wrong
