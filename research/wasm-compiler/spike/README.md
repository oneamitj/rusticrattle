# Spike: AnTT, Rattle's proof checker, as WebAssembly

This is the experiment behind [the research note](../README.md). It builds AnTT for `wasm32-wasip1-threads` and runs it on Node and in Chromium. It is a proof of possibility, not something to ship.

## What is here

| File | What it is |
|---|---|
| `antt-wasm.patch` | The changes to `antt/` of [anthropics/rattle](https://github.com/anthropics/rattle) at commit `3237c14`. Apply with `patch -p1` inside `antt/`. |
| `run.js`, `worker.js` | Run the module on Node, with one worker per thread. |
| `libs-entry.js` | Entry file that esbuild bundles into `web/libs.js`: a WASI layer, an in-memory file system and the threads polyfill. |
| `web/` | The browser page, its two workers, a static server that sends the cross-origin isolation headers, and a Playwright driver. |

## What the patch does

- Adds a small crate, `wshim`, that answers the handful of POSIX calls AnTT makes (`mmap`, `munmap`, `mprotect`, `madvise`, `getrlimit`, `sysconf`) from Rust's allocator.
- Replaces `antt-process-sys` (signals, process groups, `prctl`) with stubs.
- Drops the mimalloc allocator from the `antt` binary.
- Shrinks the 1 GiB thread stacks to 64 MiB.
- Swaps `std::os::unix` file calls for their WASI twins, removes two compile-time size assertions that assume 64-bit pointers, and replaces `std::process::id()` with a constant.

The shim commits every reservation at once, which the native build does not. That is why the module holds over 1 GiB of memory where the native build holds about 100 MiB.

## Reproduce

```bash
git clone --depth 1 https://github.com/anthropics/rattle && cd rattle/antt
```

```bash
patch -p1 < /path/to/antt-wasm.patch
```

```bash
rustup target add wasm32-wasip1-threads && rustup component add rust-src
```

```bash
RUSTFLAGS="-Cpanic=unwind -Clink-arg=--max-memory=4294967296 -Clink-arg=-zstack-size=8388608" \
  cargo rustc -Zbuild-std=std,panic_unwind -p antt --bin antt --release --target wasm32-wasip1-threads \
  --config profile.release.lto=false --config profile.release.codegen-units=16 \
  -- -Clink-arg=--export=malloc -Clink-arg=--export=free
```

The build takes about 15 minutes on 4 cores. Then, in a folder with `run.js` and `worker.js`:

```bash
npm i @emnapi/wasi-threads @tybys/wasm-util memfs-browser buffer esbuild
```

```bash
node run.js target/wasm32-wasip1-threads/release/antt.wasm /path/to/rattle check -j 1 --no-cache /work/antt/lib/src
```

The second argument is mounted as `/work`. For the browser, bundle the libraries, bundle the sources, copy `antt.wasm` into `web/`, start the server and run the driver:

```bash
npx esbuild libs-entry.js --bundle --format=iife --platform=browser --outfile=web/libs.js
```

```bash
python3 web/bundle.py /path/to/sources web/bundle.json
```

```bash
node web/server.js
```

```bash
node web/drive.js '["check","-j","1","--no-cache","/work/antt/lib/src"]' 90
```

The browser's in-memory file system does not resolve `..` in a project file's mounts, so `bundle.py` rewrites them to absolute paths. Node's sandbox does not follow symbolic links that the clone has, such as `rattle/antt/lib`, so copy the sources with `cp -rL` first.

## License

The patch modifies code that is Copyright 2026 Anthropic PBC under the Apache License 2.0. The rest of this folder is part of this course's repository.
