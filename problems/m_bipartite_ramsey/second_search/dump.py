# dump the script's own class lists (35 multiplicities per 7-point system, colex-free: combinations order)
import sys, time
from itertools import combinations
sys.path.insert(0, '..')
import verify_k8_exact as k
n=int(sys.argv[1]); t=time.time()
c,l=k.systems(n)
T=list(combinations(range(7),3))
with open(sys.argv[2],'w') as f:
    for x in l:
        d=dict(x); f.write(''.join(str(d.get(t,0)) for t in T)+'\n')
print(n,k.thresholds(n),c,round(time.time()-t,1))
