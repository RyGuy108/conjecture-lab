# usage: bash run.sh jobsfile secs   (lines: n d w gen)
secs=$2
cat $1 | xargs -P2 -L1 bash -c 'n=$0; d=$1; w=$2; g=$3; s=${4:-1}; o=out/${n}_${d}_${w}_${g}_s$s; timeout $((SECS*2+300)) ./orb $n $d $w gens/$g.txt $SECS $s $o.json 2>$o.log | tee -a results.txt' 
