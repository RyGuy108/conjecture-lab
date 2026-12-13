import glob, json, os, re, sys
LB={(29,5):336,(30,5):344,(31,5):372,(32,5):416,(33,5):462,(29,6):1205,(30,6):1319,(31,6):1457,(32,6):1643,(33,6):1870}
rows=[]
for log in sorted(glob.glob("out2/*.log")):
    base=log[:-4]; n,d,w,g,t,s=os.path.basename(base).split("_")
    txt=open(log).read()
    V=re.search(r"admissible V=(\d+)",txt); orb=re.search(r"orbits=(\d+)",txt)
    best=len(json.load(open(base+".json"))) if os.path.exists(base+".json") else 0
    rows.append((int(n),int(w),best,g,t,s,orb.group(1) if orb else "?",V.group(1) if V else "?"))
for r in sorted(rows):
    n,w,best=r[:3]; print("A(%d,6,%d) best=%-5d group=%-12s %s %s orbits=%-7s admissible=%-6s"%r, " LB=%d %s"%(LB[(n,w)], "<<<MEET/BEAT" if best>=LB[(n,w)] else ""))
