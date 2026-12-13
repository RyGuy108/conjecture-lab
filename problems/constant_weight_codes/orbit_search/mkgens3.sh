g(){ python3 groups.py "$2" gens/$1.txt; }
for m in 2 4 7 14; do g agl29m${m} "agl(29,mstep=$m)"; g agl29m${m}x1 "agl(29,mstep=$m,extra=1)"; done
for m in 2 3 5 6 10 15; do g agl31m${m} "agl(31,mstep=$m)"; g agl31m${m}x1 "agl(31,mstep=$m,extra=1)"; done
g agl32f "agl(32,frob=True)"; g agl32m31f "agl(32,mstep=31,frob=True)"; g agl32 "agl(32)"
g c30m7 "cyclic(30,mult=7)"; g c30m11 "cyclic(30,mult=11)"
