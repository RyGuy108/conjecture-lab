import json, sys
t = json.load(open(sys.argv[1])); key = sys.argv[2]; net = t[key]
with open(sys.argv[3], "w") as f:
    f.write("%d\n" % net["n"])
    for lay in net["layers"]:
        for a, b in lay: f.write("%d %d\n" % (a, b))
