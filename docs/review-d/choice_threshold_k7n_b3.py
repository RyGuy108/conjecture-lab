"""Exact cov_4 of the canonical block family B_3 (paper states 104). HiGHS only proposes; the packing and
the cover are then checked with integers and Fractions.

    uv run --no-project --with highspy python docs/review-d/choice_threshold_k7n_b3.py
"""
from itertools import product, combinations
from fractions import Fraction
import highspy
# colour (i,j): row i, block j
blocks=[[4*j+i for i in range(4)] for j in range(4)]
centres=[[4*j+i for j in range(4)] for i in range(3)]
L=blocks+centres
M=[sum(1<<c for c in x) for x in L]
H=[m for m in range(1<<16) if all(m&x for x in M) and all(any(m&x==1<<c for x in M) for c in range(16) if m>>c&1)]
forced=[m for m in H if bin(m).count('1')==4]; assert min(bin(m).count('1') for m in H)==4
rest=[m for m in H if bin(m).count('1')>4 and not any(f&m==f for f in forced)]
print(len(H),len(forced),len(rest))
cand={}
rows=[]
for t in rest:
    r=[]
    for s in combinations([c for c in range(16) if t>>c&1],4):
        m=sum(1<<c for c in s)
        r.append(cand.setdefault(m,len(cand)))
    rows.append(r)
def solve(integer):
    h=highspy.Highs(); h.setOptionValue("output_flag",False); h.setOptionValue("time_limit",300.0)
    n=len(cand)
    for _ in range(n): h.addVar(0,1)
    h.changeColsCost(n,list(range(n)),[1.0]*n)
    if integer: h.changeColsIntegrality(n,list(range(n)),[highspy.HighsVarType.kInteger]*n)
    for r in rows: h.addRow(1,highspy.kHighsInf,len(r),r,[1.0]*len(r))
    h.run(); return h
h=solve(False)
obj=h.getObjectiveValue(); print("LP",obj)
y=[Fraction(v).limit_denominator(1000) for v in h.getSolution().row_dual]
load=[Fraction(0)]*len(cand)
for r,v in zip(rows,y):
    assert v>=0
    for c in r: load[c]+=v
print("exact packing: max load",max(load),"total",sum(y))
h=solve(True)
x=h.getSolution().col_value
chosen=[m for m,i in cand.items() if x[i]>0.5]
assert all(any(c&t==c for c in chosen) for t in rest)
print("cover",len(chosen),"total",len(chosen)+len(forced),h.getModelStatus())
