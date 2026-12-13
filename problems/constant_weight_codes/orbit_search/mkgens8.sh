set -e
g(){ python3 groups.py "$2" gens/$1.txt; }
g d16fx1 "[p+[32] for p in diag(agl(16,mstep=3),agl(16,mstep=3))]"
g d16x1 "[p+[32] for p in diag(agl(16,mstep=5),agl(16,mstep=5))]"
g d14x1 "[p+[28] for p in diag(cyclic(14,mult=3),cyclic(14,mult=3))]"
g d14bx1 "[p+[28] for p in diag(cyclic(14,mult=9),cyclic(14,mult=9))]"
