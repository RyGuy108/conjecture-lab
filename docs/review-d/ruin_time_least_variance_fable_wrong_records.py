#!/usr/bin/env python3
"""Reviewer's wrong records for verify_top_pair.py and verify_constrained.py (account D).
Reads the two recorded files only as data, writes near misses of its own to wrong_records/, runs each verify script on
each of them and on two sound partial records, and reports. Exit code 1 if a wrong record is accepted or a sound one refused.
Usage: python make_wrong_records.py <folder of the problem>   (run with the repo's interpreter)
"""
import copy
import json
import subprocess
import sys
from fractions import Fraction
from itertools import combinations
from pathlib import Path

folder = Path(sys.argv[1]).resolve()
import tempfile
out = Path(tempfile.mkdtemp(prefix="wrong_records_"))
out.mkdir(exist_ok=True)
top = json.loads((folder / "top_pair.json").read_text())
con = json.loads((folder / "constrained.json").read_text())
records = []  # (script, name, object or raw text, should be accepted?)


def entry(total):
    return copy.deepcopy(next(e for e in top if e["total"] == total))


def row_of(e, fortunes):
    return next(r for r in e["differences"] if r[0] == fortunes)


# ---------------- verify_top_pair.py
e = entry(8)
r = row_of(e, [3, 3, 2])
# the path "richest against poorest" instead of "richest against second richest"
st, diffs = [3, 3, 2], []
while len(st) > 1:
    st.sort(reverse=True)
    diffs.append(st[0] - st[-1])
    st[0] += 1
    st[-1] -= 1
    st = [v for v in st if v]
r[1] = diffs
records.append(("top", "t01_path_richest_against_poorest_332", [e], False))

e = entry(9)
r = row_of(e, [4, 3, 2])
d = sorted(r[1])
# same number of differences and same sum (so the same mean), another law: move 1 from the largest to the smallest
d[0] += 1
d[-1] -= 1
r[1] = d
records.append(("top", "t02_same_count_same_mean_432", [e], False))

e = entry(16)
r = row_of(e, [1] * 16)
d = sorted(r[1])
d[-1] += 1
d[-2] -= 1
r[1] = d
records.append(("top", "t03_two_largest_differences_changed_1x16", [e], False))

e = entry(16)
r = max((row for row in e["differences"] if len(set(row[1])) >= 2), key=lambda row: max(row[1]))
d = sorted(r[1])
assert d[0] + 1 != d[-1]  # so that the list really changes
d[-1] -= 1
d[0] += 1
r[1] = d
print("t04 changes the state", r[0], "to the list", d)
records.append(("top", "t04_largest_difference_of_total_16_changed", [e], False))

e = entry(7)
r = row_of(e, [3, 2, 2])
r[0] = [2, 3, 2]
records.append(("top", "t05_state_in_another_order", [e], False))

e = entry(6)
e["total"] = True
records.append(("top", "t06_total_true", [e], False))

e = entry(6)
records.append(("top", "t07_not_a_list", e, False))

e = entry(6)
row_of(e, [2, 2, 2])[1].append(0)
records.append(("top", "t08_one_more_zero_222", [e], False))

e = entry(6)
r = row_of(e, [4, 2])
r[1] = [x + 2 for x in r[1]]
records.append(("top", "t09_two_players_differences_plus_2", [e], False))

e = entry(5)
text = json.dumps([e]).replace("[[5], []]", "[[5], [NaN]]")
assert "NaN" in text
records.append(("top", "t10_nan", text, False))

e = entry(6)
e["differences"] = [r for r in e["differences"]] + [[[3, 3, 0], row_of(e, [3, 3])[1]]]
records.append(("top", "t11_state_with_a_zero_added", [e], False))

e = entry(10)
for r in e["differences"]:
    if r[0] == [4, 3, 3]:
        r[1] = row_of(entry(10), [4, 4, 2])[1]
records.append(("top", "t12_list_of_another_state_433", [e], False))

e = entry(12)
for r in e["differences"]:
    r[1] = [str(x) for x in r[1]]
records.append(("top", "t13_differences_as_strings", [e], False))

records.append(("top", "t14_sound_totals_1_2_3_5", [entry(1), entry(2), entry(3), entry(5)], True))
records.append(("top", "t15_sound_total_11", [entry(11)], True))

# ---------------- verify_constrained.py
def u(a, b):
    return Fraction(a * b * (a * a + b * b - 2), 3)


def merge(state, i, j):
    return tuple(sorted([state[i] + state[j]] + [v for q, v in enumerate(state) if q not in (i, j)], reverse=True))


def greedy(state, rule):
    tot = Fraction(0)
    state = tuple(state)
    while len(state) > 1:
        i, j = rule(state)
        tot += u(state[i], state[j])
        state = merge(state, i, j)
    return tot


def closest(state):
    return min(combinations(range(len(state)), 2), key=lambda p: (abs(state[p[0]] - state[p[1]]), state[p[0]]))


def smallest(state):
    return (len(state) - 2, len(state) - 1)


def least_entry(total):
    return copy.deepcopy(next(x for x in con["least"] if x["total"] == total))


def split_entry(m, b):
    return copy.deepcopy(next(x for x in con["splits"] if (x["sets"], x["sum"]) == (m, b)))


found = {}
for total in range(4, 15):
    for rule, name in ((closest, "closest"), (smallest, "smallest")):
        for row in least_entry(total)["values"]:
            g = greedy(row[0], rule)
            if g != row[1] and name not in found:
                found[name] = (total, row[0], int(g), row[1])
print("greedy rules that differ from the recorded least variance:", found)
n = 0
for name, (total, state, g, least) in found.items():
    e = least_entry(total)
    next(r for r in e["values"] if r[0] == state)[1] = g
    n += 1
    records.append(("con", f"c0{n}_value_of_the_rule_{name}_{'_'.join(map(str, state))}", {"least": [e], "splits": []}, False))

e = least_entry(9)
r = next(r for r in e["values"] if r[0] == [3, 3, 3])
r[1] = r[1] - 1
records.append(("con", "c03_one_less_333", {"least": [e], "splits": []}, False))

e = least_entry(8)
r = next(r for r in e["values"] if r[0] == [4, 4])
r[1] = 41  # U(4, 4) = 40
records.append(("con", "c04_duel_4_4_one_more", {"least": [e], "splits": []}, False))

e = least_entry(8)
r = next(r for r in e["values"] if r[0] == [3, 3, 2])
r[0] = [3, 2, 3]
records.append(("con", "c05_state_in_another_order", {"least": [e], "splits": []}, False))

e = least_entry(7)
for r in e["values"]:
    r[1] = str(r[1])
records.append(("con", "c06_values_as_strings", {"least": [e], "splits": []}, False))

e = split_entry(2, 3)
assert [4, 2] not in e["lists"]
e["lists"].append([4, 2])
records.append(("con", "c07_split_2_3_with_4_2_added", {"least": [], "splits": [e]}, False))

e = split_entry(2, 3)
assert [2, 2, 1, 1] in e["lists"]
e["lists"].remove([2, 2, 1, 1])
records.append(("con", "c08_split_2_3_without_2_2_1_1", {"least": [], "splits": [e]}, False))

e = split_entry(4, 2)
assert [3, 3, 1, 1] not in e["lists"]
e["lists"].append([3, 3, 1, 1])
records.append(("con", "c09_split_4_2_with_3_3_1_1_added", {"least": [], "splits": [e]}, False))

e = split_entry(2, 4)
e["sum"] = 9
records.append(("con", "c10_sum_9_not_in_the_list", {"least": [], "splits": [e]}, False))

e = split_entry(2, 4)
e["sets"], e["sum"] = 4, 2  # the lists that split into 2 sets of 4, offered as 4 sets of 2
records.append(("con", "c11_lists_of_2_4_as_4_2", {"least": [], "splits": [e]}, False))

records.append(("con", "c12_both_empty", {"least": [], "splits": []}, False))

e = least_entry(6)
e["total"] = 6.0
records.append(("con", "c13_total_float", {"least": [e], "splits": []}, False))

e = least_entry(10)
# the unconstrained least variance (result.json) where it is smaller than the constrained one
res = json.loads((folder / "result.json").read_text())
unc = {}
def walk(o):
    if isinstance(o, list):
        if len(o) == 2 and isinstance(o[0], list) and all(isinstance(v, int) for v in o[0]) and isinstance(o[1], int):
            unc[tuple(o[0])] = o[1]
        for v in o:
            walk(v)
    elif isinstance(o, dict):
        for v in o.values():
            walk(v)
walk(res)
changed = None
for r in e["values"]:
    k = tuple(r[0])
    if k in unc and unc[k] != r[1] and len(k) >= 3:
        changed = (r[0], r[1], unc[k])
        r[1] = unc[k]
        break
print("unconstrained value used:", changed)
if changed:
    records.append(("con", "c14_value_of_the_unconstrained_game", {"least": [e], "splits": []}, False))

records.append(("con", "c15_sound_least_12_and_split_2_5", {"least": [least_entry(12)], "splits": [split_entry(2, 5)]}, True))

# ---------------- run
bad = 0
for script, name, obj, sound in records:
    path = out / f"{name}.json"
    path.write_text(obj if isinstance(obj, str) else json.dumps(obj))
    prog = folder / ("verify_top_pair.py" if script == "top" else "verify_constrained.py")
    run = subprocess.run([sys.executable, str(prog), str(path)], capture_output=True, text=True)
    accepted = run.returncode == 0
    claim = "CLAIM" in run.stdout
    verdict = "as expected" if accepted == sound else "NOT AS EXPECTED"
    if accepted != sound:
        bad += 1
    last = (run.stderr.strip().splitlines() or run.stdout.strip().splitlines() or [""])[-1]
    last = last.split(".json: ")[-1][:110]
    print(f"{prog.name:24s} {name:50s} exit {run.returncode}  claim line: {claim}  {verdict}  | {last}")
print(f"{len(records)} records, {bad} not as expected")
sys.exit(1 if bad else 0)
