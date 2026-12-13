import re, json, sys
s = open(sys.argv[1]).read()
out = {}
for m in re.finditer(r'id="N(\d+)L(\d+)D(\d+)"><td>Sorting network for (\d+) inputs, (\d+) CEs, (\d+) layers:<br>\s*<p class="mono">(.*?)</p>', s, re.S):
    n, size, depth = int(m.group(4)), int(m.group(5)), int(m.group(6))
    layers = []
    for lay in re.findall(r'\[(.*?)\]', m.group(7)):
        layers.append([[int(a), int(b)] for a, b in re.findall(r'\((\d+),(\d+)\)', lay)])
    assert len(layers) == depth and sum(map(len, layers)) == size, (n, size, depth)
    out["%d_%d_%d" % (n, size, depth)] = {"n": n, "size": size, "depth": depth, "layers": layers}
json.dump(out, open(sys.argv[2], "w"))
print(len(out))
