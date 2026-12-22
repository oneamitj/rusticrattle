#!/bin/sh
# Builds the three large files of the playground into site/play/: the proof checker as WebAssembly, the libraries
# that run it in a page, and AnTT's standard library as one file. Run it when one of those changes; the pages
# themselves come from tools/build_site.py.
#
#   tools/build_play.sh /path/to/a/clone/of/anthropics/rattle
#
# It needs rustup, Node and Python 3, and takes about 15 minutes on 4 cores. The clone is copied, not changed.
set -e
rattle=$(cd "${1:?give the path of a clone of https://github.com/anthropics/rattle}" && pwd)
root=$(cd "$(dirname "$0")/.." && pwd)
out=$root/site/play
work=${PLAY_WORK:-$root/.play-build}
mkdir -p "$out" "$work"

# 1. The checker. The patch says what changes; research/wasm-compiler has the story.
rm -rf "$work/antt"
cp -a "$rattle/antt" "$work/antt"
(cd "$work/antt" && patch -s -p1 < "$root/research/wasm-compiler/spike/antt-wasm.patch"
 rustup target add wasm32-wasip1-threads && rustup component add rust-src
 RUSTFLAGS="-Cpanic=unwind -Clink-arg=--max-memory=4294967296 -Clink-arg=-zstack-size=8388608" CARGO_TARGET_DIR="$work/target" \
   cargo rustc -Zbuild-std=std,panic_unwind -p antt --bin antt --release --target wasm32-wasip1-threads \
   --config profile.release.lto=false --config profile.release.codegen-units=16 \
   -- -Clink-arg=--export=malloc -Clink-arg=--export=free)
# (Not stripped: with --strip-all the module crashed Node 22 on most runs, and it saves only 2 MB.)
gzip -9 -n -c "$work/target/wasm32-wasip1-threads/release/antt.wasm" > "$out/antt.wasm.gz"

# 2. The JavaScript that stands in for an operating system.
(cd "$work" && { [ -f package.json ] || npm init -y > /dev/null; }
 npm install --no-audit --no-fund @emnapi/wasi-threads@2.3.0 @tybys/wasm-util@0.11.3 memfs-browser@3.5.10302 buffer@6 esbuild
 cp "$root/src/play/libs-entry.js" . && npx esbuild libs-entry.js --bundle --minify --format=iife --platform=browser --outfile="$out/libs.js")

# 3. The library, as { path: text }. The page's file system does not resolve `..`, so mounts become whole paths.
python3 - "$rattle/antt/lib" "$out/std.json" <<'PY'
import json, os, posixpath, sys
lib, dest = sys.argv[1:]
files = {}
for folder in ('', 'native'):
    top = os.path.join(lib, folder)
    names = [os.path.join(top, 'antt-project.json')] + [os.path.join(d, f) for d, _, fs in os.walk(os.path.join(top, 'src')) for f in fs if f.endswith('.antt')]
    for name in sorted(names):
        at = posixpath.join('/work/lib', os.path.relpath(name, lib).replace(os.sep, '/'))
        text = open(name, encoding='utf-8').read()
        if name.endswith('.json'):
            project = json.loads(text)
            project['mounts'] = {k: posixpath.normpath(posixpath.join(posixpath.dirname(at), v)) for k, v in project.get('mounts', {}).items()}
            text = json.dumps(project)
        files[at] = text
json.dump(files, open(dest, 'w', encoding='utf-8'), ensure_ascii=False)
print('std.json: %d files' % len(files))
PY
ls -l "$out/antt.wasm.gz" "$out/libs.js" "$out/std.json"
