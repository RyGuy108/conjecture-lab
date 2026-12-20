"""Write a sphere triangulation, given by its oriented faces, in plantri's planar code.

Used to feed hand-built triangulations to tri_gadget.c (the positive control is Mirzakhani's
17-vertex block plus its apex). Faces are vertex triples, all oriented the same way; vertices are
0..n-1. The rotation at v lists its neighbours in the order the faces round v give.
"""

from __future__ import annotations

import sys


def rotation(n: int, faces: list[tuple[int, int, int]]) -> list[list[int]]:
    nxt: dict[tuple[int, int], int] = {}
    for a, b, c in faces:
        for x, y, z in ((a, b, c), (b, c, a), (c, a, b)):
            # in face (x, y, z) the neighbour after y round x is z
            if (x, y) in nxt:
                raise ValueError(f"directed edge {x}->{y} in two faces")
            nxt[(x, y)] = z
    rot = []
    for v in range(n):
        nbrs = [y for (x, y) in nxt if x == v]
        if not nbrs:
            raise ValueError(f"vertex {v} in no face")
        order = [nbrs[0]]
        while True:
            w = nxt[(v, order[-1])]
            if w == order[0]:
                break
            order.append(w)
        if sorted(order) != sorted(nbrs):
            raise ValueError(f"faces round {v} do not form one cycle")
        rot.append(order)
    return rot


def planar_code(graphs: list[tuple[int, list[tuple[int, int, int]]]]) -> bytes:
    out = bytearray(b">>planar_code<<")
    for n, faces in graphs:
        if n >= 255:
            raise ValueError("small format only")
        out.append(n)
        for order in rotation(n, faces):
            out.extend(w + 1 for w in order)
            out.append(0)
    return bytes(out)


def mirzakhani_block_with_apex() -> tuple[int, list[tuple[int, int, int]]]:
    """Boundary 12-cycle 0..11, central hub 12 on 0,3,6,9, side hubs 13..16, apex 17."""
    faces: list[tuple[int, int, int]] = []
    for i in range(12):
        faces.append((17, (i + 1) % 12, i))
    for k, hub in enumerate((13, 14, 15, 16)):
        a = 3 * k
        for i in range(3):
            faces.append((hub, (a + i) % 12, (a + i + 1) % 12))
        faces.append((hub, (a + 3) % 12, a % 12))
        faces.append((12, a % 12, (a + 3) % 12))
    return 18, faces


def octahedron() -> tuple[int, list[tuple[int, int, int]]]:
    """Negative control: Q = wheel with a 4-cycle rim, never a gadget."""
    faces = []
    for i in range(4):
        faces.append((4, i, (i + 1) % 4))
        faces.append((5, (i + 1) % 4, i))
    return 6, faces


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "mirzakhani"
    g = {"mirzakhani": mirzakhani_block_with_apex, "octahedron": octahedron}[which]()
    sys.stdout.buffer.write(planar_code([g]))
