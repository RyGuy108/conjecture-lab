# usage: bash run2.sh jobsfile   (lines: n d w gen secs seed)
cat $1 | xargs -P2 -L1 bash -c 'n=$0; d=$1; w=$2; g=$3; secs=$4; s=$5; o=out2/${n}_${d}_${w}_${g}_t${secs}_s$s; timeout $((secs*2+300)) ./orb64 $n $d $w gens/$g.txt $secs $s $o.json 2>$o.log >> $o.res; echo "$n $w $g t=$secs s=$s $(tail -1 $o.res)" >> results2.txt'
