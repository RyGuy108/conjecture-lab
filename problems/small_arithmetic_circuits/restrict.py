"""Fix some inputs of a circuit to constants and simplify it.

Usage: python3 restrict.py IN.ckt OUT.ckt NAME=0|1 [NAME=0|1 ...] [--keep OUT1,OUT2,...]

Gates whose value becomes constant are removed, gates that become a copy or a negation of
one wire are removed and the negation is folded into the tables of their readers, and gates
no output reads are dropped. Outputs must stay non-constant and un-negated (the script stops
otherwise). Fixing one input of MAJ_{n+2} to 0 and another to 1 gives MAJ_n; fixing inputs of
SORT_n gives SORT_{n-k} after dropping the constant outputs with --keep. Check the result
with verify.py.
"""
import sys

try:
    from search import parse_ckt, topo
except ImportError:
    from .search import parse_ckt, topo


def restrict(ins, gates, outs, const, keep):
    rep = {x: (("c", const[x]) if x in const else ("w", x, 0)) for x in ins}
    alive = {}
    for g in topo(ins, gates):
        a, b, tt = gates[g]
        ra, rb = rep[a], rep[b]
        f = lambda p, q: int(tt[2 * p + q])
        if ra[0] == "c" and rb[0] == "c":
            rep[g] = ("c", f(ra[1], rb[1]))
        elif ra[0] == "c" or rb[0] == "c":
            if ra[0] == "c":
                h, w = [f(ra[1], q) for q in (0, 1)], rb
            else:
                h, w = [f(p, rb[1]) for p in (0, 1)], ra
            rep[g] = ("c", h[0]) if h[0] == h[1] else ("w", w[1], w[2] ^ h[0])
        elif ra[1] == rb[1]:
            h = [f(p ^ ra[2], p ^ rb[2]) for p in (0, 1)]
            rep[g] = ("c", h[0]) if h[0] == h[1] else ("w", ra[1], h[0])
        else:
            t2 = "".join(str(f(p ^ ra[2], q ^ rb[2])) for p in (0, 1) for q in (0, 1))
            rep[g] = ("w", g, 0)
            alive[g] = (ra[1], rb[1], t2)
    newouts = []
    for o in keep:
        r = rep[o]
        if r[0] == "c" or r[2]:
            sys.exit(f"output {o} becomes constant or negated")
        newouts.append(r[1])
    live, stack = set(), [o for o in newouts if o in alive]
    while stack:
        x = stack.pop()
        if x not in live:
            live.add(x)
            stack += [y for y in alive[x][:2] if y in alive]
    newins = [x for x in ins if x not in const]
    g2 = {g: alive[g] for g in live}
    order = topo(newins, g2)
    text = f"{len(newins)} {len(order)} {len(newouts)}\n" + " ".join(newins) + "\n"
    text += "".join(f"{g} {g2[g][0]} {g2[g][1]} {g2[g][2]}\n" for g in order)
    return text + " ".join(newouts) + "\n"


def main():
    args = sys.argv[1:]
    keep = None
    if "--keep" in args:
        i = args.index("--keep")
        keep = args[i + 1].split(",")
        del args[i:i + 2]
    src, dst, fixes = args[0], args[1], args[2:]
    ins, gates, outs = parse_ckt(open(src).read())
    const = {}
    for fx in fixes:
        name, v = fx.split("=")
        assert name in ins and v in ("0", "1"), fx
        const[name] = int(v)
    text = restrict(ins, gates, outs, const, keep or outs)
    open(dst, "w").write(text)
    print(f"size {text.split()[1]}")


if __name__ == "__main__":
    main()
