"""Does inverse_thue_morse_primes_fable_check.py notice wrong statements?  Each mutation should give failures."""
import io, contextlib, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import inverse_thue_morse_primes_fable_check as rc

def run(name, patch):
    saved = {k: getattr(rc, k) for k in ("formula_6", "model_next", "apply")}
    patch()
    rc.FAILS.clear(); rc.NOTES.clear()
    with contextlib.redirect_stdout(io.StringIO()):
        for p in (5, 7):
            rc.check_prime(p, 500, 3, 2 * p + 4)
    kinds = sorted({f.split(": ", 1)[1][:38] for f in rc.FAILS})
    print(f"{name}: {len(rc.FAILS)} failures; e.g. {kinds[:3]}")
    for k, v in saved.items():
        setattr(rc, k, v)

run("no mutation", lambda: None)
f6, mn = rc.formula_6, rc.model_next
def m1():
    rc.formula_6 = lambda p, r, i: f6(p, r, i) if not (i >= 2 * r + 1) else [0] + f6(p, r, i)[1:][::1][:-1] if False else ([x * 2 % p for x in f6(p, r, i)] if i >= 2 * r + 1 else f6(p, r, i))
run("(6) second line times 2", m1)
def m2():
    def nxt(Op, p, state, r, h):
        if not isinstance(state, list) and state[0] == "V" and r != p - 1:
            return rc.scal(rc.apply(Op, p, r + 1, rc.poly(p, 0, -(state[1] + 1), 1)), -1, p)
        return mn(Op, p, state, r, h)
    rc.model_next = nxt
run("V_k leaves with z(z-k-1)", m2)
def m3():
    def nxt(Op, p, state, r, h):
        if not isinstance(state, list) and state[0] == "U" and r != 0:
            return rc.scal(rc.apply(Op, p, r, h[state[1] - 1]), -1, p)
        return mn(Op, p, state, r, h)
    rc.model_next = nxt
run("U_k leaves with h_(k-1)", m3)
def m4():
    def nxt(Op, p, state, r, h):
        if not isinstance(state, list) and state[0] == "start" and 0 < r < p - 1:
            return rc.scal(rc.apply(Op, p, r, rc.poly(p, 1)), -1, p)
        return mn(Op, p, state, r, h)
    rc.model_next = nxt
run("start leaves with -L_i(1), no 1/(i+1)", m4)
def m5():
    def nxt(Op, p, state, r, h):
        if not isinstance(state, list) and state[0] == "start" and 0 < r < p - 1:
            return rc.scal(rc.apply(Op, p, r + 1, rc.poly(p, 1)), -rc.inv(r + 1, p), p)
        return mn(Op, p, state, r, h)
    rc.model_next = nxt
run("start leaves with L_(i+1)(1) (index off by one)", m5)
