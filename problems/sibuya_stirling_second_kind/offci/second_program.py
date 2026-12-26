"""Second program for (3.5), written from the statement alone by a reader who had not opened this folder: python3 second_program.py N

S(n,m) = sum_j (-1)^(m-j) C(m,j) j^n / m!, cross-checked for n < 40 with S(n+1,m) = sum_k C(n,k) S(k,m-1).
"""
import sys
from math import comb, factorial
from fractions import Fraction
N=int(sys.argv[1])
def build(N):
    pw=[1]*(N+2); S=[]
    f=[factorial(m) for m in range(N+2)]
    C=[[comb(m,j)*(-1)**(m-j) for j in range(m+1)] for m in range(N+2)]
    pw=[1]*(N+2)
    for n in range(N+1):
        row=[]
        for m in range(n+2):
            s=sum(c*p for c,p in zip(C[m],pw)); q,r=divmod(s,f[m]); assert r==0; row.append(q)
        S.append(row); pw=[p*j for j,p in enumerate(pw)]
    return S
S=build(N)
for n in range(0,40):
    for m in range(1,n+2):
        assert S[n+1][m]==sum(comb(n,k)*S[k][m-1] for k in range(m-1,n+1))
assert all(S[n][n+1]==0 and S[n][n]==1 for n in range(N+1))
bad=0;cnt=0;best=None
for n in range(3,N+1):
    for m in range(2,n):
        L=(m-1)**2*(n-m)*S[n][m]**2; R=m*m*(n-m+1)*S[n][m-1]*S[n][m+1]; cnt+=1
        if L<=R: bad+=1; print("FAIL",n,m)
        if R:
            t=Fraction(L,R)
            if best is None or t<best[0]: best=(t,n,m)
print("N",N,"pairs",cnt,"failures",bad,"min ratio",float(best[0]),"at",best[1:])
