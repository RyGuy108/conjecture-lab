"""Review by account D (model claude-fable-5-2): near-miss inputs for
problems/inertia_bound_order11/verify.py, written to a scratch directory.

    uv run python docs/review-d/inertia_bound_order11_fable_nearmiss.py OUTDIR

Each file is the recorded result.json with one change. All but the three marked "harmless" state
something false or malformed and must be rejected. The script that judges whether a changed
matrix still attains the bound is this review's own (inertia_bound_order11_fable_check.py).
"""

from __future__ import annotations

import copy
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("fable_check", HERE / "inertia_bound_order11_fable_check.py")
fc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fc)

RECORD = HERE.parents[1] / "problems" / "inertia_bound_order11" / "result.json"


def main() -> int:
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    base = json.loads(RECORD.read_text(encoding="utf-8"))
    made: list[tuple[str, str]] = []

    def save(name: str, data, expect: str, raw: str | None = None) -> None:
        (out / f"{name}.json").write_text(raw if raw is not None else json.dumps(data), encoding="utf-8")
        made.append((name, expect))

    def crit_index(order: int, skip_none: bool = True, which: int = 0) -> int:
        hits = [i for i, e in enumerate(base["critical"]) if ord(e["g6"][0]) - 63 == order and (e["w"] is not None or not skip_none)]
        return hits[which]

    # 1. a wrong value: one weight of an order-10 matrix changed so that nn(W) != alpha (judged by my own inertia)
    d = copy.deepcopy(base)
    i = crit_index(10, which=5)
    e = d["critical"][i]
    adj = fc.decode(e["g6"])
    for pos in range(len(e["w"])):
        w = list(e["w"])
        w[pos] = -w[pos]
        if fc.nn(fc.matrix(adj, w)) != e["alpha"]:
            e["w"] = w
            break
    else:
        raise SystemExit("no breaking sign change found")
    save("01_wrong_weight_order10", d, "reject")

    # 2. the same for an order-11 matrix, by adding 1 to a weight
    d = copy.deepcopy(base)
    i = crit_index(11, which=100)
    e = d["critical"][i]
    adj = fc.decode(e["g6"])
    for pos in range(len(e["w"])):
        for delta in (1, -1, 2, -2, 5, -5, 40, -40):
            w = list(e["w"])
            w[pos] += delta
            if fc.nn(fc.matrix(adj, w)) != e["alpha"]:
                break
        else:
            continue
        e["w"] = w
        break
    else:
        raise SystemExit("no breaking change found")
    save("02_wrong_weight_order11", d, "reject")

    # 3. a dropped item: one graph one edge above the exceptions
    d = copy.deepcopy(base)
    del d["one_edge_more"][7]
    save("03_dropped_one_edge_more", d, "reject")

    # 4. a dropped item: the Hermitian matrix of C
    d = copy.deepcopy(base)
    del d["hermitian"][2]
    save("04_dropped_hermitian", d, "reject")

    # 5. a duplicated item under critical (order 11): 574 entries
    d = copy.deepcopy(base)
    d["critical"].append(copy.deepcopy(d["critical"][crit_index(11, which=3)]))
    save("05_duplicated_critical", d, "reject")

    # 6. one order-11 graph replaced by a relabelled copy of another: still 573 entries, one class missing
    d = copy.deepcopy(base)
    a, b = crit_index(11, which=10), crit_index(11, which=11)
    adj = fc.decode(d["critical"][a]["g6"])
    perm = [10, 9, 8, 7, 6, 5, 4, 3, 2, 1, 0]
    new = fc.from_edges(11, [(perm[x], perm[y]) for x, y in fc.edge_list(adj)])
    M = fc.matrix(adj, d["critical"][a]["w"])
    bits = [new[x] >> y & 1 for y in range(11) for x in range(y)]
    bits += [0] * (-len(bits) % 6)
    g6 = "J" + "".join(chr(63 + int("".join(map(str, bits[k:k + 6])), 2)) for k in range(0, len(bits), 6))
    assert fc.decode(g6) == new
    inv = {perm[x]: x for x in range(11)}
    d["critical"][b] = {"g6": g6, "alpha": d["critical"][a]["alpha"], "w": [M[inv[x]][inv[y]] for x, y in fc.edge_list(new)]}
    assert fc.nn(fc.matrix(new, d["critical"][b]["w"])) == d["critical"][a]["alpha"]
    save("06_relabelled_copy_replaces_a_graph", d, "reject")

    # 7. a truncated record: one weight list one short
    d = copy.deepcopy(base)
    d["critical"][crit_index(9, which=4)]["w"].pop()
    save("07_truncated_weight_list", d, "reject")

    # 8. a truncated file
    text = json.dumps(base)
    save("08_truncated_file", None, "reject", raw=text[: len(text) // 2])

    # 9. an out-of-range entry: vertex 11 in a set
    d = copy.deepcopy(base)
    d["not_attained"][1]["sets"][0][-1] = 11
    save("09_vertex_out_of_range", d, "reject")

    # 10. a float in a vertex set, and 11. a float with exponent as a top-level value
    text = json.dumps(base)
    needle = json.dumps(base["not_attained"][0]["sets"][0])
    assert needle in text
    save("10_float_vertex", None, "reject", raw=text.replace(needle, "[0, 1, 2.0, 3, 4]", 1))
    assert '"least_order": 11' in text
    save("11_float_exponent_value", None, "reject", raw=text.replace('"least_order": 11', '"least_order": 11e0', 1))

    # 12. a boolean where a weight 1 is recorded
    d = copy.deepcopy(base)
    done = False
    for e in d["critical"]:
        if e["w"] and 1 in e["w"]:
            e["w"][e["w"].index(1)] = True
            done = True
            break
    assert done
    save("12_boolean_weight", d, "reject")

    # 13. the Hermitian matrix of the Groetzsch complement with its imaginary part set to 0
    d = copy.deepcopy(base)
    d["hermitian"][0]["im"] = [0] * len(d["hermitian"][0]["im"])
    save("13_hermitian_made_real", d, "reject")

    # 14. C given a 'weight matrix' under critical in place of B (C is not alpha-critical)
    d = copy.deepcopy(base)
    k = next(i for i, e in enumerate(d["critical"]) if e["w"] is None and e["alpha"] == 3)
    d["critical"][k] = {"g6": "JA]E`iqrAm?", "alpha": 3, "w": [1] * 24}
    save("14_C_in_place_of_B", d, "reject")

    # 15. B claimed to attain: a matrix of all ones in place of null
    d = copy.deepcopy(base)
    d["critical"][k]["w"] = [1] * 23
    save("15_B_with_all_ones", d, "reject")

    # 16. C dropped from the exceptions, count set to 2
    d = copy.deepcopy(base)
    del d["not_attained"][2]
    del d["hermitian"][2]
    d["order_11_exceptions"] = 2
    save("16_C_not_listed", d, "reject")

    # 17. one vertex dropped from a set of B
    d = copy.deepcopy(base)
    d["not_attained"][1]["sets"][3].remove(3)
    save("17_set_one_vertex_short", d, "reject")

    # 18. a matrix replaced by its negative (n+ and n- swapped)
    d = copy.deepcopy(base)
    for e in d["critical"]:
        if e["w"] and ord(e["g6"][0]) - 63 == 11:
            adj = fc.decode(e["g6"])
            w = [-x for x in e["w"]]
            if fc.nn(fc.matrix(adj, w)) != e["alpha"]:
                e["w"] = w
                break
    save("18_negated_matrix", d, "reject")

    # 19. alpha recorded one too large
    d = copy.deepcopy(base)
    d["critical"][crit_index(10, which=30)]["alpha"] += 1
    save("19_wrong_alpha", d, "reject")

    # 20. hermitian_up_to_order raised to 12
    d = copy.deepcopy(base)
    d["hermitian_up_to_order"] = 12
    save("20_hermitian_order_12", d, "reject")

    # 21. duplicate JSON key: least_order 11 first and 10 after it (the last one counts in Python)
    save("21_duplicate_key_last_wrong", None, "reject", raw=text[:-1] + ', "least_order": 10}')

    # harmless duplicates: state nothing false; listed to show what verify.py does with them
    d = copy.deepcopy(base)
    d["one_edge_more"].append(copy.deepcopy(d["one_edge_more"][0]))
    save("22_harmless_duplicated_one_edge_more", d, "harmless")
    d = copy.deepcopy(base)
    d["hermitian"].append(copy.deepcopy(d["hermitian"][0]))
    save("23_harmless_duplicated_hermitian", d, "harmless")
    save("24_harmless_duplicate_key_last_right", None, "harmless", raw='{"least_order": 10, ' + text[1:])

    (out / "expect.txt").write_text("".join(f"{n} {x}\n" for n, x in made), encoding="utf-8")
    print(f"{len(made)} files in {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
