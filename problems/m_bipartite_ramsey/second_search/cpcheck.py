# second implementation of last stage: for each 7-row config C, CP-SAT maximises the link size (NO "C is maximum" constraint).
# usage: cpcheck.py file start stop [sample seed]
import sys,itertools as I
from ortools.sat.python import cp_model
from collections import Counter
F=sorted(l.strip() for l in open(sys.argv[1]));a,b=int(sys.argv[2]),int(sys.argv[3])
if len(sys.argv)>4:
    import random;random.Random(int(sys.argv[4])).shuffle(F)
S7=[frozenset(s) for r in (3,4) for s in I.combinations(range(7),r)]
S8=[frozenset(s) for r in (3,4) for s in I.combinations(range(8),r)]
h=Counter()
for n,s in enumerate(F[a:b]):
    m=cp_model.CpModel();d=dict(zip(S7,map(int,s)))
    z={R:(d[R] if R in d else m.NewIntVar(0,2,'')) for R in S8}
    for R in S8:
        if len(R)==3:m.Add(sum(z[Q] for Q in S8 if R<=Q)<=2)
        else:m.Add(sum(z[Q] for Q in S8 if Q<=R)<=3)
    m.Maximize(sum(z.values()))
    sv=cp_model.CpSolver();sv.parameters.num_workers=1;sv.parameters.max_time_in_seconds=300
    r=sv.StatusName(sv.Solve(m));h[(sum(map(int,s)),r,int(sv.ObjectiveValue()))]+=1
    if n%20==0 or n==len(F[a:b])-1:print(a+n+1,dict(h),flush=True)
