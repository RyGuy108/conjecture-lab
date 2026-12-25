"""Number of invariant harmonics of T, O and I, and the orbit structures (k generic orbits + special orbits) to try."""
from itertools import product
gen={'T':(12,6,3,4,(4,4,6)),'O':(24,9,4,6,(6,8,12)),'I':(60,15,6,10,(12,20,30))}
def dims(G,t):
    _,e,a,b,_=gen[G]; s=[0]*(t+1)
    for i in range(0,t+1,a):
        for j in range(0,t+1-i,b):
            s[i+j]+=1
            if i+j+e<=t: s[i+j+e]+=1
    return s
def E(G,t): return sum(dims(G,t)[1:])
def opts(G,t):
    o=gen[G]; k=(E(G,t)+1)//2; r=[]
    for kk in (k,k+1):
        for a in product((0,1),repeat=3):
            r.append((o[0]*kk+sum(x*y for x,y in zip(a,o[4])),G,kk,a,2*kk-E(G,t)))
    return r
if __name__=='__main__':
    for t in range(1,125):
        b={G:(gen[G][0]*((E(G,t)+1)//2),E(G,t)) for G in gen}
        print(t,(t+1)**2/2,b)
