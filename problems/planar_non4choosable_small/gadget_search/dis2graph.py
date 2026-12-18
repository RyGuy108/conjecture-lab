def parse(path):
    out=[]; lines=open(path).read().split('\n'); i=0
    while i < len(lines):
        if not lines[i].strip(): i+=1; continue
        m,F=map(int,lines[i].split()); i+=1; faces=[]
        for _ in range(F):
            t=list(map(int,lines[i].split())); i+=1; faces.append(t[1:])
        out.append((m,faces))
    return out
def graph(m,faces):
    edges=set(); n=m
    for f in faces:
        for a,b in zip(f,f[1:]+f[:1]): edges.add((min(a,b),max(a,b)))
        if len(f)>=4:
            for a in f: edges.add((a,n))
            n+=1
    return n,sorted(edges)
