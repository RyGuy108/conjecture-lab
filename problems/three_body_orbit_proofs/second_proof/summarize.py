"""usage: summarize.py LOGDIR [expected=17].  Accepts only if LOGDIR has one PROVED log per line of seeds.tsv, made by the
present cap.c, centres within 2^-90 of the seeds, and the 17 values J = T|E|^{3/2} are pairwise disjoint balls."""
import sys, json, os, hashlib, itertools
from flint import arb, ctx
ctx.prec = 300
here = os.path.dirname(os.path.abspath(__file__)); D = sys.argv[1]; want = int(sys.argv[2]) if len(sys.argv) > 2 else 17
seedfile = os.environ.get('SEEDS', os.path.join(here, 'seeds.tsv'))
seeds = [l.rstrip('\n').split('\t') for l in open(seedfile) if l.strip()]
bad = []
if want < 1 or len(seeds) != want or len({s[0] for s in seeds}) != want or len({tuple(s[2:]) for s in seeds}) != want:
    bad.append('seed list is empty, short or has repetitions: %d lines, expected %d' % (len(seeds), want))
sha = hashlib.sha256(open(os.path.join(here, 'cap.c'), 'rb').read()).hexdigest()
try: ok = open(os.path.join(D, 'SOURCE_SHA256')).read().split()[0] == sha
except OSError: ok = False
if not ok: bad.append('logs were not made by this cap.c')
def ball(s): return arb(s)
J = {}; rows = []
for name, typ, x, y, T in seeds:
    try:
        L = [l for l in open(os.path.join(D, name + '.log')).read().split('\n')]
        r = [json.loads(l[7:]) for l in L if l.startswith('RESULT ')]
        assert len(r) == 1 and 'exit=0' in L; r = r[0]
        assert r['name'] == name and r['type'] == typ and r['verdict'] == 'PROVED' and r['least_period'] is True and r['within_2^-90_of_seed'] is True
        assert 0 <= r['seg_margin'] < 1 and 0 <= r['end_margin'] < 1 and r['dmin_lower'] > 0 and r['N'] >= 1
        X, Y, TT = (ball(r[k]) for k in 'xyT')
        lim = arb(2)**-90
        for a, b in ((X, x), (Y, y), (TT, T)): assert abs(a - arb(b)) < lim, 'far from seed'
        X += arb(0, 2.0**r['log2_radius_xy']); Y += arb(0, 2.0**r['log2_radius_xy']); TT += arb(0, 2.0**r['log2_radius_T'])
        E = 1 + ((X - arb(0.5))**2 + Y**2).rsqrt() + ((X + arb(0.5))**2 + Y**2).rsqrt()
        J[name] = TT * E * E.sqrt()
        assert J[name].overlaps(ball(r['J_T_absE_3_2']))
        rows.append((name, typ, r['idx'], r['N'], r['log2_radius_xy'], r['log2_radius_T'], r['dmin_lower'], r['seg_margin'], r['end_margin'], J[name].str(14, radius=False), r['sec_gen'], r['sec_check']))
    except Exception as e: bad.append('%s: %s %s' % (name, type(e).__name__, e))
print('name type idx N log2rho_xy log2rho_T dmin>= seg_margin end_margin J=T|E|^1.5 s_gen s_check')
for r in rows: print(*r)
gap = None
for a, b in itertools.combinations(J, 2):
    if J[a].overlaps(J[b]): bad.append('J of %s and %s overlap' % (a, b))
    d = float(abs(J[a] - J[b]).mid()); gap = (d, a, b) if gap is None or d < gap[0] else gap
print('smallest gap between two values of J:', gap)
print('proved: %d of %d' % (len(rows), want))
for b in bad: print('PROBLEM', b)
print('ALL PROVED, PAIRWISE DISTINCT' if not bad and len(rows) == want else 'NOT ACCEPTED'); sys.exit(0 if not bad and len(rows) == want else 1)
