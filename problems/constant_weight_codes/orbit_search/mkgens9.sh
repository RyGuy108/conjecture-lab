set -e
g(){ python3 groups.py "$2" gens/$1.txt >/dev/null; }
x(){ echo "[p+list(range(len(p),len(p)+$2)) for p in $1]"; }
d2(){ echo "diag($1,$1)"; }
d3(){ echo "[a+[len(a)+y for y in b] for a,b in zip(diag($1,$1),$1)]"; }
# n=29
g c28x1 "cyclic(28,extra=1)"; g c28m27x1 "cyclic(28,mult=27,extra=1)"; g c27m26x2 "cyclic(27,mult=26,extra=2)"
# n=30
g c30 "cyclic(30)"; g c28m27x2 "cyclic(28,mult=27,extra=2)"; g d15m14 "$(d2 'cyclic(15,mult=14)')"; g d15p "$(d2 'cyclic(15)')"; g d10m3 "$(d3 'cyclic(10,mult=3)')"
# n=31
g c30m29x1 "cyclic(30,mult=29,extra=1)"; g c30m7x1 "cyclic(30,mult=7,extra=1)"; g c30m11x1 "cyclic(30,mult=11,extra=1)"
g d15x1 "$(x "$(d2 'cyclic(15,mult=2)')" 1)"; g d15bx1 "$(x "$(d2 'cyclic(15,mult=4)')" 1)"; g d10m3x1 "$(x "$(d3 'cyclic(10,mult=3)')" 1)"
# n=32
g c32 "cyclic(32)"; g c30m29x2 "cyclic(30,mult=29,extra=2)"; g d16t "$(d2 'agl(16,mstep=15)')"
g d16c31 "$(d2 'cyclic(16,mult=15)')"; g d16c3 "$(d2 'cyclic(16,mult=3)')"; g d16c5 "$(d2 'cyclic(16,mult=5)')"; g d16a "$(d2 'agl(16)')"
# n=33
g c33 "cyclic(33)"; g c32m31x1 "cyclic(32,mult=31,extra=1)"; g c32m15x1 "cyclic(32,mult=15,extra=1)"; g c32m17x1 "cyclic(32,mult=17,extra=1)"
g d16tx1 "$(x "$(d2 'agl(16,mstep=15)')" 1)"; g d16c31x1 "$(x "$(d2 'cyclic(16,mult=15)')" 1)"; g d11m10 "$(d3 'cyclic(11,mult=10)')"; g d11m3 "$(d3 'cyclic(11,mult=3)')"
g a2o3bx1 "aff2(5,[3],extra=1,seed=2)"; g c31x2m5 "cyclic(31,mult=5,extra=2)"
