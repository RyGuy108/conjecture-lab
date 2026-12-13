"""Prefix tools: output sets of comparator prefixes as numpy uint64 arrays of 0-1 vectors (bit c = channel c)."""
import numpy as np, itertools, random

def all_inputs(n):
    return np.arange(1 << n, dtype=np.uint64)

def apply(vs, i, j):
    """comparator (i,j), i<j: min to i, max to j. 0-1: swap when bit i =1 and bit j =0."""
    if i > j: i, j = j, i
    bi = (vs >> np.uint64(i)) & np.uint64(1); bj = (vs >> np.uint64(j)) & np.uint64(1)
    sw = bi & (bj ^ np.uint64(1))
    return vs ^ ((sw << np.uint64(i)) | (sw << np.uint64(j)))

def run(vs, layers):
    for lay in layers:
        for i, j in lay: vs = apply(vs, i, j)
    return np.unique(vs)

def outputs(n, layers):
    return run(all_inputs(n), layers)

def product(sets_and_maps, n):
    """sets_and_maps: list of (outputs of a block as array over block channels, list global channel of each block channel)."""
    acc = np.zeros(1, dtype=np.uint64)
    for outs, gmap in sets_and_maps:
        # remap block vector bits to global positions
        g = np.zeros(len(outs), dtype=np.uint64)
        for b, gc in enumerate(gmap):
            g |= ((outs >> np.uint64(b)) & np.uint64(1)) << np.uint64(gc)
        acc = (acc[:, None] | g[None, :]).ravel()
    return np.unique(acc)

def is_sorted_mask(vs, n):
    """sorted = ones occupy the top channels."""
    pc = np.array([bin(int(v)).count("1") for v in vs])
    s = np.array([((1 << int(k)) - 1) << (n - int(k)) if k else 0 for k in pc], dtype=np.uint64)
    return vs == s

def refl(p, n):
    i, j = p
    return (n - 1 - j, n - 1 - i)
