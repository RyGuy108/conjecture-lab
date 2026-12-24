import pickle, json, math
s=pickle.load(open('system.pkl','rb')); d=pickle.load(open('forms.pkl','rb')); sol=pickle.load(open('sol.pkl','rb'))
from sos import edges
# f was scaled by 20
D=1
for a,b in sol.values(): D=math.lcm(D,(a/20).denominator,(b/20).denominator)
out=dict(a=5,edges=[[int(x) for x in e] for e in edges],D=hex(D),decagon_azimuth_36deg={str(k):v for k,v in d['az'].items()},
 basis={'S':{str(c):b for c,b in d['BS'].items()},'L':{str(c):b for c,b in d['BL'].items()}},blocks=[])
Z={}
for t,(tag,bi,i,j,_) in enumerate(s['cols']):
    a,b=sol[t]; Z.setdefault((tag,bi),{})[i,j]=(int(a/20*D),int(b/20*D))
for tag in 'SL':
    for bi,b in enumerate(d[tag]):
        m=len(b['W']); z=Z[tag,bi]
        # forms: list of [monomial index, a, b] ;  Z lower triangle row by row, hex strings
        out['blocks'].append(dict(kind=tag,charge=b['ch'],irrep=f"{b['ir']}{'+' if b['par']>0 else '-'}{b['cp']}",forms=[[[i,x,y] for i,(x,y) in w.items()] for w in b['W']],
           Z=[[[hex(z[i,j][0]),hex(z[i,j][1])] for i in range(j+1)] for j in range(m)]))
json.dump(out,open('cert_branch.json','w'),separators=(',',':')); print('D bits',D.bit_length())
