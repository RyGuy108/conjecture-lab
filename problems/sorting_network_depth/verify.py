"""Independently re-check the claimed result: Sorting networks: new depth or size records for 18 to 40 channels.

Run from the repo root:
    uv run python problems/sorting_network_depth/verify.py            # the recorded result
    uv run python problems/sorting_network_depth/verify.py PATH       # another input, e.g. a control

Exit 0 only if the input re-verifies the claim. `conjecture-lab check` also runs this on
every file in controls/verify/good/ (must exit 0) and controls/verify/bad/ (must not).
Do not import search.py or any other code in this folder: re-check from the recorded data
with the simplest method that works, so a bug in the search cannot also hide in the check.
Use exact arithmetic only (int, fractions.Fraction, sympy); the check rejects floats.
"""

from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path
from typing import Any

RECORDED = Path(__file__).with_name("result.json")

# Best known (size, depth) Pareto pairs from Bert Dobbelaere's live table
# (https://bertdobbelaere.github.io/sorting_networks_extended.html,
# page updated Sat Dec 19 12:57:40 2026, checked live 2026-12-23), and the 15-layer networks for
# n = 35 and 36 of T. Akiba (https://hexagonmath.org/2612.05752v1, 2026-12-22, unrefereed).
BEST_KNOWN: dict[int, tuple[tuple[int, int], ...]] = {
    18: ((77, 12), (78, 11)),
    19: ((85, 12), (87, 11)),
    20: ((91, 12), (93, 11)),
    21: ((99, 15), (100, 12)),
    22: ((106, 13), (107, 12)),
    23: ((114, 14), (115, 13), (116, 12)),
    24: ((120, 13), (122, 12)),
    25: ((130, 15), (131, 13)),
    26: ((138, 15), (139, 14), (141, 13)),
    27: ((147, 16), (148, 14), (152, 13)),
    28: ((155, 14), (159, 13)),
    29: ((164, 15), (165, 14)),
    30: ((172, 14),),
    31: ((180, 14),),
    32: ((185, 14),),
    33: ((199, 15),),
    34: ((209, 16), (213, 15)),
    35: ((220, 16), (234, 15)),
    36: ((227, 18), (228, 16), (243, 15)),
    37: ((240, 17), (243, 16)),
    38: ((249, 18), (250, 17), (251, 16)),
    39: ((259, 17), (262, 16)),
    40: ((265, 17), (269, 16)),
}

CHUNK_BITS = 20


def _reject_float(token: str) -> Any:
    raise ValueError(f"float literal not allowed in exact data: {token}")


def _is_exact_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _check_no_floats(obj: Any) -> None:
    if isinstance(obj, dict):
        for k, v in obj.items():
            _check_no_floats(k)
            _check_no_floats(v)
    elif isinstance(obj, list):
        for item in obj:
            _check_no_floats(item)
    elif isinstance(obj, (int, str, bool)) or obj is None:
        return
    else:
        raise ValueError(f"unsupported value type: {type(obj).__name__}")


def _is_dominated(n: int, size: int, depth: int) -> bool:
    for ref_size, ref_depth in BEST_KNOWN[n]:
        if ref_size <= size and ref_depth <= depth:
            return True
    return False


def _matches_or_beats_table(n: int, size: int, depth: int) -> bool:
    if not _is_dominated(n, size, depth):
        return True
    for ref_size, ref_depth in BEST_KNOWN[n]:
        if size <= ref_size and depth <= ref_depth:
            return True
    return False


def _build_bit_masks(k: int) -> list[int]:
    """Return k bitmasks of length 2^k where bit x of mask[c] is (x >> c) & 1."""
    bits = 1 << k
    masks: list[int] = []
    for c in range(k):
        half = 1 << c
        m = ((1 << half) - 1) << half
        step = half << 1
        while step < bits:
            m |= m << step
            step <<= 1
        masks.append(m)
    return masks


def verify_zero_one_principle(n: int, layers: list[list[tuple[int, int]]]) -> tuple[bool, str]:
    """Verify by the 0-1 principle that layers sort every binary vector in {0, 1}^n.

    Uses exact bit-parallel Python integers. For n > CHUNK_BITS, selects disjoint
    pairs (a, b) from layer 0 to fix over {(0,0), (0,1), (1,1)} (exact because
    layer 0 maps {0,1}^2 onto {(0,0), (0,1), (1,1)} without touching other wires)
    and any remaining single fixed wires over {0, 1} so at most CHUNK_BITS wires
    remain bit-parallelized.
    """
    k = n if n <= CHUNK_BITS else CHUNK_BITS
    need_fix = n - k

    fixed_pairs: list[tuple[int, int]] = []
    used_fixed: set[int] = set()
    if need_fix > 0:
        for a, b in layers[0]:
            if need_fix >= 2:
                fixed_pairs.append((a, b))
                used_fixed.add(a)
                used_fixed.add(b)
                need_fix -= 2
            else:
                break

    fixed_singles: list[int] = []
    for c in range(n):
        if need_fix == 0:
            break
        if c not in used_fixed:
            fixed_singles.append(c)
            used_fixed.add(c)
            need_fix -= 1

    free_channels = [c for c in range(n) if c not in used_fixed]
    actual_k = len(free_channels)
    bits = 1 << actual_k
    all_ones = (1 << bits) - 1
    masks = _build_bit_masks(actual_k)

    pair_choices = ((0, 0), (0, all_ones), (all_ones, all_ones))
    single_choices = (0, all_ones)

    for p_vals in itertools.product(pair_choices, repeat=len(fixed_pairs)):
        for s_vals in itertools.product(single_choices, repeat=len(fixed_singles)):
            v = [0] * n
            for idx, ch in enumerate(free_channels):
                v[ch] = masks[idx]
            for (a, b), (va, vb) in zip(fixed_pairs, p_vals):
                v[a] = va
                v[b] = vb
            for ch, vs in zip(fixed_singles, s_vals):
                v[ch] = vs

            for layer in layers:
                for a, b in layer:
                    va = v[a]
                    vb = v[b]
                    v[a] = va & vb
                    v[b] = va | vb

            for i in range(n - 1):
                if (v[i] & v[i + 1]) != v[i]:
                    diff = v[i] & (v[i] ^ v[i + 1])
                    bad_bit = (diff & -diff).bit_length() - 1
                    witness = [0] * n
                    for idx, ch in enumerate(free_channels):
                        witness[ch] = (bad_bit >> idx) & 1
                    for (a, b), (va, vb) in zip(fixed_pairs, p_vals):
                        witness[a] = 1 if va else 0
                        witness[b] = 1 if vb else 0
                    for ch, vs in zip(fixed_singles, s_vals):
                        witness[ch] = 1 if vs else 0
                    w_str = "".join(str(bit) for bit in witness)
                    return False, f"unsorted output at channels ({i}, {i + 1}) for input {w_str}"

    return True, "ok"


def verify_network_record(record: Any) -> tuple[bool, str]:
    if not isinstance(record, dict):
        return False, "network record must be a JSON object"
    _check_no_floats(record)

    for key in ("n", "depth", "size", "layers"):
        if key not in record:
            return False, f"missing required field: {key}"

    n = record["n"]
    depth = record["depth"]
    size = record["size"]
    if not (_is_exact_int(n) and _is_exact_int(depth) and _is_exact_int(size)):
        return False, "n, depth, and size must be exact integers"
    if n not in BEST_KNOWN:
        return False, f"n={n} outside target range 18..40"
    if depth < 1 or size < 1:
        return False, f"invalid depth={depth} or size={size}"

    reproduction = record.get("reproduction", False)
    if not isinstance(reproduction, bool):
        return False, "reproduction must be a boolean"

    raw_layers = record["layers"]
    if not isinstance(raw_layers, list) or len(raw_layers) != depth:
        return False, f"layers must be a list of length depth={depth}"

    parsed_layers: list[list[tuple[int, int]]] = []
    total_comparators = 0
    for layer_idx, raw_layer in enumerate(raw_layers):
        if not isinstance(raw_layer, list) or len(raw_layer) == 0:
            return False, f"layer {layer_idx} must be a non-empty list of pairs"
        seen: set[int] = set()
        parsed_layer: list[tuple[int, int]] = []
        for pair in raw_layer:
            if not isinstance(pair, list) or len(pair) != 2:
                return False, f"layer {layer_idx} comparator must be a 2-element list"
            a, b = pair
            if not (_is_exact_int(a) and _is_exact_int(b)):
                return False, f"layer {layer_idx} comparator channels must be exact integers"
            if not (0 <= a < b < n):
                return False, f"layer {layer_idx} comparator ({a}, {b}) out of range for n={n}"
            if a in seen or b in seen:
                return False, f"layer {layer_idx} has overlapping channel in ({a}, {b})"
            seen.add(a)
            seen.add(b)
            parsed_layer.append((a, b))
            total_comparators += 1
        parsed_layers.append(parsed_layer)

    if total_comparators != size:
        return False, f"claimed size={size} does not match comparator count {total_comparators}"

    if reproduction:
        if not _matches_or_beats_table(n, size, depth):
            return False, f"reproduction (n={n}, size={size}, depth={depth}) does not match or beat the best known"
    else:
        if _is_dominated(n, size, depth):
            return (
                False,
                f"(n={n}, size={size}, depth={depth}) does not beat the best known {BEST_KNOWN[n]}",
            )

    ok, msg = verify_zero_one_principle(n, parsed_layers)
    if not ok:
        return False, msg

    kind = "reproduction" if reproduction else "NEW RECORD"
    return True, f"VERIFIED {kind}: n={n}, size={size}, depth={depth}"


def verify_path(path: Path) -> tuple[bool, str]:
    try:
        raw_text = path.read_text(encoding="utf-8")
        data = json.loads(raw_text, parse_float=_reject_float)
    except Exception as exc:
        return False, f"failed to parse exact JSON from {path}: {exc}"

    if not isinstance(data, dict):
        return False, "top-level JSON must be an object"

    if "networks" in data:
        networks = data["networks"]
        if not isinstance(networks, list) or len(networks) == 0:
            return False, "networks must be a non-empty list"
        messages: list[str] = []
        for idx, rec in enumerate(networks):
            ok, msg = verify_network_record(rec)
            if not ok:
                return False, f"networks[{idx}]: {msg}"
            messages.append(msg)
        return True, "; ".join(messages)

    return verify_network_record(data)


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    ok, msg = verify_path(path)
    if ok:
        print(msg)
        return 0
    print(f"FAIL: {msg}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
