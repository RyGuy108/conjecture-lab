# rational unit vectors near the two known states
import numpy as np, json; from fractions import Fraction as F; from num import *
def rat(S):
    out=[]
    for x,y,z in S:
        sg=1 if z<=0 else -1                      # project from the pole that is farther away
        p=F(int(round(x/(1-sg*z)*10**9)),10**9); q=F(int(round(y/(1-sg*z)*10**9)),10**9); r=1+p*p+q*q
        out.append([str(2*p/r),str(2*q/r),str(sg*(1-2/r))])
    return out
h=2.938069; _,S1,_=mini(2.5,tries=30); e1,S1,_=mini(h,starts=[S1]); _,S2,_=mini(3.3,tries=30); e2,S2,_=mini(h,starts=[S2])
print(e1,e2); json.dump(dict(edges=sorted(edges),low=rat(S1),high=rat(S2)),open('states.json','w'))
