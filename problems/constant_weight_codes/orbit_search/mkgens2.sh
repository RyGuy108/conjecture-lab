g(){ python3 groups.py "$2" gens/$1.txt; }
for x in 0 1; do
 g agl27m13fx$x "agl(27,mstep=13,frob=True,extra=$x)"; g agl27m13x$x "agl(27,mstep=13,extra=$x)"; g agl27m26fx$x "agl(27,mstep=26,frob=True,extra=$x)"; g agl27m2x$x "agl(27,mstep=2,extra=$x)"; g agl27m26x$x "agl(27,mstep=26,extra=$x)"
 g agl25m6fx$x "agl(25,mstep=6,frob=True,extra=$x)"; g agl25m4fx$x "agl(25,mstep=4,frob=True,extra=$x)"; g agl25m8x$x "agl(25,mstep=8,extra=$x)"; g agl25m3x$x "agl(25,mstep=3,extra=$x)"; g agl25m12fx$x "agl(25,mstep=12,frob=True,extra=$x)"
done
g c28m3 "cyclic(28,mult=3)"; g c28m9 "cyclic(28,mult=9)"; g c28m13 "cyclic(28,mult=13)"; g c27m10 "cyclic(27,mult=10)"; g c26m3 "cyclic(26,mult=3)"; g c26m9 "cyclic(26,mult=9)"; g c27m2 "cyclic(27,mult=2)"
g agl13x2 "agl(13,extra=2)"
