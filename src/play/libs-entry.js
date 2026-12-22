// What tools/build_play.sh bundles into libs.js: a WASI layer, an in-memory file system and threads.
globalThis.Buffer = require('buffer/').Buffer;
globalThis.memfs = require('memfs-browser');
globalThis.wasmUtil = require('@tybys/wasm-util');
globalThis.wasiThreads = require('@emnapi/wasi-threads');
