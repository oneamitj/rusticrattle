import json, os, posixpath, sys
root = sys.argv[1]; out = {}
for d, _, fs in os.walk(root):
    for f in fs:
        p = os.path.join(d, f)
        if not f.endswith(('.antt', '.json')): continue
        at = '/work/' + os.path.relpath(p, root); text = open(p, encoding='utf-8').read()
        if f == 'antt-project.json':
            # The in-memory file system does not resolve `..`, so mounts become absolute paths.
            project = json.loads(text)
            if 'mounts' in project:
                project['mounts'] = {k: posixpath.normpath(posixpath.join(posixpath.dirname(at), v)) for k, v in project['mounts'].items()}
                text = json.dumps(project)
        out[at] = text
json.dump(out, open(sys.argv[2], 'w')); print(len(out), 'files', sum(map(len, out.values())) // 1024, 'KiB')
