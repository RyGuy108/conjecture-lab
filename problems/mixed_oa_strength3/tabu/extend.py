"""Exhaustive one-column extension of a regular-block solution.

    python3 tabu/extend.py BLOCKSJSON INDEX [depth]

For entry INDEX of a blocks.json-style file (g blocks of signed vectors of F_2^m), try every
choice of one new column per block (an unused nonzero vector and a sign) and report each
choice whose new triples cancel over the blocks; with depth 2, recurse on each extension.
"""
import itertools
import json
import sys


def extensions(g, m, blocks):
    a = len(blocks[0])
    opts = []
    for bl in blocks:
        usedv = {v for v, _ in bl}
        opts.append([(v, s) for v in range(1, 1 << m) if v not in usedv for s in (1, -1)])
    out = []
    pairs = list(itertools.combinations(range(a), 2))
    for choice in itertools.product(*opts):
        ok = True
        for k, l in pairs:
            t = 0
            for b in range(g):
                v, s = choice[b]
                if blocks[b][k][0] ^ blocks[b][l][0] == v:
                    t += s * blocks[b][k][1] * blocks[b][l][1]
            if t:
                ok = False
                break
        if ok:
            out.append([bl + [list(choice[b])] for b, bl in enumerate(blocks)])
    return out


def main():
    data = json.load(open(sys.argv[1]))["entries"][int(sys.argv[2])]
    depth = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    level = [data["blocks"]]
    for dpt in range(depth):
        nxt = []
        for bl in level:
            nxt += extensions(data["g"], data["m"], bl)
        print(f"a = {len(level[0][0]) + 1}: {len(nxt)} extensions")
        if not nxt:
            break
        level = nxt
        print(json.dumps(level[0]))


if __name__ == "__main__":
    main()
