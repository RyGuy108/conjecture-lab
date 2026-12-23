import json, sys
from mpmath import mp, mpf, odefun
mp.dps = 30
d = json.load(open(sys.argv[1]))
names = sys.argv[2:]
def rhs(t, s):
    q = [(s[0], s[1]), (s[2], s[3]), (s[4], s[5])]
    a = []
    for i in range(3):
        ax = ay = 0
        for j in range(3):
            if i == j: continue
            dx, dy = q[j][0]-q[i][0], q[j][1]-q[i][1]
            r3 = (dx*dx+dy*dy)**mpf(1.5)
            ax += dx/r3; ay += dy/r3
        a += [ax, ay]
    return [s[6], s[7], s[8], s[9], s[10], s[11]] + a
for o in d["orbits"]:
    if o["name"] not in names: continue
    x, y, T = mpf(o["x"]), mpf(o["y"]), mpf(o["T"])
    s0 = [x, y, mpf(-1)/2, 0, mpf(1)/2, 0] + [0]*6
    f = odefun(rhs, 0, s0, tol=mpf(10)**-25, degree=30)
    s = f(T/4)
    q = [(s[0], s[1]), (s[2], s[3]), (s[4], s[5])]
    # Euler config: one body at midpoint of the other two
    eul = min(abs((q[a][0]+q[b][0])/2-q[c][0])+abs((q[a][1]+q[b][1])/2-q[c][1]) for a,b,c in [(0,1,2),(0,2,1),(1,2,0)])
    cross = (q[0][0]-q[1][0])*(q[2][1]-q[1][1])-(q[0][1]-q[1][1])*(q[2][0]-q[1][0])
    sT2 = f(T/2)
    vmax = max(abs(v) for v in sT2[6:])
    print(o["name"], "collinear|cross|=%.2e" % float(abs(cross)), "Euler-midpoint gap=%.3e" % float(eul), "max|v| at T/2=%.2e" % float(vmax), flush=True)
