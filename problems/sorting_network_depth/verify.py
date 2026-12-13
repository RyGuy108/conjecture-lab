"""Independently re-check recorded sorting networks: Sorting networks: new depth or size records for 18 to 40 channels.

Run from the repo root:
    uv run python problems/sorting_network_depth/verify.py            # the recorded result
    uv run python problems/sorting_network_depth/verify.py PATH       # another input, e.g. a control

Input: JSON {"networks": [{"n": n, "depth": d, "size": s, "layers": [[[i, j], ...], ...]}, ...]}.
For each network this checks, with Python ints only:
  * every comparator is a pair of ints with 0 <= i < j < n, and no layer uses a channel twice;
  * the number of layers is "depth" and the number of comparators is "size";
  * it sorts every input in {0,1}^n (0-1 principle): each channel's values over a block of
    2^b inputs are held as one 2^b-bit int (b = min(n, 22)); the top n - b input bits are fixed
    per block, so all 2^n inputs are covered. A comparator (i, j) sets channel i to the AND and
    channel j to the OR; the output is sorted when no channel holds a 1 where the next holds a 0.
Exit 0 only if every network passes. Does not import search.py or other code in this folder.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")


def _pattern(k: int, bits: int) -> int:
    """2^bits-bit int whose bit x is bit k of x."""
    width = 1 << k
    x = ((1 << width) - 1) << width  # one period: 2^k zeros then 2^k ones
    length = 2 * width
    total = 1 << bits
    while length < total:
        x |= x << length
        length *= 2
    return x & ((1 << total) - 1)


def check_network(net: object) -> str | None:
    if not isinstance(net, dict):
        return "network is not an object"
    n, depth, size, layers = net.get("n"), net.get("depth"), net.get("size"), net.get("layers")
    for name, v in (("n", n), ("depth", depth), ("size", size)):
        if type(v) is not int:
            return f"{name} is not an int"
    if not 2 <= n <= 32:
        return "n out of range 2..32"
    if not isinstance(layers, list) or len(layers) != depth:
        return f"layer count != depth {depth}"
    comps = []
    for li, layer in enumerate(layers):
        if not isinstance(layer, list):
            return f"layer {li} is not a list"
        seen: set[int] = set()
        for p in layer:
            if not (isinstance(p, list) and len(p) == 2 and all(type(c) is int for c in p)):
                return f"layer {li}: bad comparator {p!r}"
            i, j = p
            if not 0 <= i < j < n:
                return f"layer {li}: comparator {p} out of order or range"
            if i in seen or j in seen:
                return f"layer {li}: channel used twice"
            seen.update((i, j))
            comps.append((i, j))
    if len(comps) != size:
        return f"comparator count {len(comps)} != size {size}"
    b = min(n, 22)
    full = (1 << (1 << b)) - 1
    low = [_pattern(k, b) for k in range(b)]
    for block in range(1 << (n - b)):
        ch = low + [full if (block >> (k - b)) & 1 else 0 for k in range(b, n)]
        for i, j in comps:
            x, y = ch[i], ch[j]
            ch[i], ch[j] = x & y, x | y
        for c in range(n - 1):
            if ch[c] & (ch[c + 1] ^ full):
                return f"does not sort (block {block}, channels {c}, {c + 1})"
    return None


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError) as e:
        print(f"verify.py: cannot read {path}: {e}", file=sys.stderr)
        return 1
    nets = data.get("networks") if isinstance(data, dict) else None
    if not isinstance(nets, list) or not nets:
        print("verify.py: no networks", file=sys.stderr)
        return 1
    for k, net in enumerate(nets):
        err = check_network(net)
        if err:
            print(f"verify.py: network {k}: {err}", file=sys.stderr)
            return 1
        print(f"network {k}: n={net['n']} depth={net['depth']} size={net['size']} sorts all 2^{net['n']} 0-1 inputs")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
