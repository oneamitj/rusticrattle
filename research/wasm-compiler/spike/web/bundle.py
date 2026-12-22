import json, os, sys
root = sys.argv[1]; out = {}
for d, _, fs in os.walk(root):
    for f in fs:
        p = os.path.join(d, f)
        if f.endswith(('.antt', '.json')): out['/work/' + os.path.relpath(p, root)] = open(p, encoding='utf-8').read()
json.dump(out, open(sys.argv[2], 'w')); print(len(out), 'files', sum(map(len, out.values())) // 1024, 'KiB')
