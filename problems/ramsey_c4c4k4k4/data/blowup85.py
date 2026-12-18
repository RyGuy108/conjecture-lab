# Bevan/XSR blow-up: Paley(17) 2-colouring (colours 2,3) with each vertex replaced by the
# C5/C5 colouring of K5 (colours 0,1). Gives a (C4,C4,K4,K4)-colouring of K85.
import sys
Q={1,2,4,8,16,15,13,9}
n=85
M=[['-']*n for _ in range(n)]
for a in range(n):
    for b in range(n):
        if a==b: continue
        x,i=divmod(a,5); y,j=divmod(b,5)
        if x!=y: M[a][b]='2' if (x-y)%17 in Q else '3'
        else: M[a][b]='0' if (i-j)%5 in (1,4) else '1'
open(sys.argv[1],'w').write('\n'.join(''.join(r) for r in M)+'\n')
