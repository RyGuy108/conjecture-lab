set -e
g(){ python3 groups.py "$2" gens/$1.txt; }
# n=29
g z29 "agl(29,mstep=28)"
for s in 2 13 26; do g agl27m${s}x2 "agl(27,mstep=$s,extra=2)"; g agl27m${s}fx2 "agl(27,mstep=$s,frob=True,extra=2)"; done
g psl25x3 "psl(25,extra=3)"; g agaml25x4 "agl(25,frob=True,extra=4)"
# n=30
g z29x1 "agl(29,mstep=28,extra=1)"
for m in 7 11 13 19 29; do g c30m$m "cyclic(30,mult=$m)"; done
for s in 1 2 13; do g agl27m${s}fx3 "agl(27,mstep=$s,frob=True,extra=3)"; done
g psl27x3 "psl(27,extra=2)"
g d15 "diag(cyclic(15,mult=2),cyclic(15,mult=2))"; g d15b "diag(cyclic(15,mult=4),cyclic(15,mult=4))"
# n=31
g z31 "agl(31,mstep=30)"
for s in 7 14 28; do g agl29m${s}x2 "agl(29,mstep=$s,extra=2)"; done
# n=32
g z31x1 "agl(31,mstep=30,extra=1)"
for m in 3 5 7 9 15 17 31; do g c32m$m "cyclic(32,mult=$m)"; done
for o in 3 5 6 7 15; do g a2o$o "aff2(5,[$o])"; done
g a2o3b "aff2(5,[3],seed=2)"; g a2o5b "aff2(5,[5],seed=2)"; g a2o7b "aff2(5,[7],seed=2)"
g d16 "diag(agl(16,mstep=5),agl(16,mstep=5))"; g d16f "diag(agl(16,mstep=3,frob=False),agl(16,mstep=3))"
# n=33
g z31x2 "agl(31,mstep=30,extra=2)"; g t32x1 "agl(32,mstep=31,extra=1)"
for m in 32 23; do g c33m$m "cyclic(33,mult=$m)"; done
for o in 3 5 6 7; do g a2o${o}x1 "aff2(5,[$o],extra=1)"; done
