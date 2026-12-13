set -e
g(){ python3 groups.py "$2" gens/$1.txt; }
# n=29
for m in 2 4 7 14; do g c29m$m "agl(29,mstep=28//$m)"; done
g agl29 "agl(29)"
g psl27x2 "psl(27,extra=1)"; g pgl27x2 "psl(27,pgl=True,extra=1)"; g pgamma27x2 "psl(27,pgl=True,frob=True,extra=1)"
g agaml27x2 "agl(27,frob=True,extra=2)"; g agl27x2 "agl(27,extra=2)"
# n=30
g psl29 "psl(29)"; g pgl29 "psl(29,pgl=True)"
for s in 1 2 4 7 14; do g agl29m${s}x1 "agl(29,mstep=$s,extra=1)"; done
# n=31
for s in 1 2 3 5 6 10 15; do g agl31m$s "agl(31,mstep=$s)"; done
g psl29x1 "psl(29,extra=1)"; g pgl29x1 "psl(29,pgl=True,extra=1)"
for s in 1 2 4; do g agl29m${s}x2 "agl(29,mstep=$s,extra=2)"; done
# n=32
g agl32 "agl(32)"; g agaml32 "agl(32,frob=True)"; g t32f "agl(32,mstep=31,frob=True)"; g t32 "agl(32,mstep=31)"
for s in 1 2 3 5 6 10 15; do g agl31m${s}x1 "agl(31,mstep=$s,extra=1)"; done
g psl31 "psl(31)"; g pgl31 "psl(31,pgl=True)"
g psl29x2 "psl(29,extra=2)"
# n=33
g agl32x1 "agl(32,extra=1)"; g agaml32x1 "agl(32,frob=True,extra=1)"; g t32fx1 "agl(32,mstep=31,frob=True,extra=1)"
g psl32 "psl(32)"; g pgamma32 "psl(32,frob=True)"
for m in 2 4 5 7 10; do g c33m$m "cyclic(33,mult=$m)"; done
for s in 1 2 3 5 6 10 15; do g agl31m${s}x2 "agl(31,mstep=$s,extra=2)"; done
g psl31x1 "psl(31,extra=1)"; g pgl31x1 "psl(31,pgl=True,extra=1)"
