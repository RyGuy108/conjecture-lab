import glob, json, os, re
rows=[]
for log in sorted(glob.glob("out/*.log")):
    base=log[:-4]; n,d,w,g,s=os.path.basename(base).split("_")
    txt=open(log).read()
    V=re.search(r"admissible V=(\d+)",txt); orb=re.search(r"orbits=(\d+)",txt)
    best=len(json.load(open(base+".json"))) if os.path.exists(base+".json") else 0
    tb=re.findall(r"\((\d+\.\d)s\)",txt)
    rows.append((int(n),int(d),int(w),g,orb.group(1) if orb else "?",V.group(1) if V else "?",best))
for r in sorted(rows): print("A(%d,%d,%d) group=%-12s orbits=%-6s admissible=%-6s best=%d"%r)
