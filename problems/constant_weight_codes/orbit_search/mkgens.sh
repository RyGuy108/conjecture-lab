set -e
g(){ python3 groups.py "$2" gens/$1.txt; }
g psl27 "psl(27)"; g pgl27 "psl(27,pgl=True)"; g pgamma27 "psl(27,pgl=True,frob=True)"; g psl27f "psl(27,frob=True)"
g agl27x1 "agl(27,extra=1)"; g agl27m2x1 "agl(27,mstep=2,extra=1)"; g agaml27x1 "agl(27,frob=True,extra=1)"; g agl27m2fx1 "agl(27,mstep=2,frob=True,extra=1)"
g agl27 "agl(27)"; g agl27m2 "agl(27,mstep=2)"; g agaml27 "agl(27,frob=True)"; g agl27m2f "agl(27,mstep=2,frob=True)"; g agl27m13f "agl(27,mstep=13,frob=True)"
g psl25x1 "psl(25,extra=1)"; g pgl25x1 "psl(25,pgl=True,extra=1)"
g psl25 "psl(25)"; g pgl25 "psl(25,pgl=True)"; g pgamma25 "psl(25,pgl=True,frob=True)"; g psl25f "psl(25,frob=True)"
g agl25x1 "agl(25,extra=1)"; g agaml25x1 "agl(25,frob=True,extra=1)"; g agl25m2fx1 "agl(25,mstep=2,frob=True,extra=1)"
g agl25 "agl(25)"; g agaml25 "agl(25,frob=True)"; g agl25m2 "agl(25,mstep=2)"; g agl25m2f "agl(25,mstep=2,frob=True)"; g agl25m3f "agl(25,mstep=3,frob=True)"
g psl23x1 "psl(23,extra=1)"; g psl23x2 "psl(23,extra=2)"; g agl23x2 "agl(23,extra=2)"; g agl23x1 "agl(23,extra=1)"
g psl23 "psl(23)"; g pgl23 "psl(23,pgl=True)"; g agl23 "agl(23)"; g agl23m2 "agl(23,mstep=2)"
g agl23m2x1 "agl(23,mstep=2,extra=1)"; g agl23m2x3 "agl(23,mstep=2,extra=3)"; g agl23x3 "agl(23,extra=3)"
g psl29 "psl(29)"; g agl29 "agl(29)"; g agl29m2 "agl(29,mstep=2)"
