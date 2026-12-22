const { WASI } = require('wasi'); const wt = require('worker_threads');
const { ThreadMessageHandler, WASIThreads } = require('@emnapi/wasi-threads');
const { dir, args } = wt.workerData;
globalThis.self = globalThis; globalThis.postMessage = m => wt.parentPort.postMessage(m);
const handler = new ThreadMessageHandler({
  async onLoad({ wasmModule, wasmMemory }) {
    const wasi = new WASI({ version: 'preview1', args: ['antt', ...args], env: { HOME: '/work', ANTT_CACHE_DIR: '/work/.cache' }, preopens: { '/work': dir } });
    const wasiThreads = new WASIThreads({ wasi, childThread: true });
    const instance = await WebAssembly.instantiate(wasmModule, { env: { memory: wasmMemory }, wasi_snapshot_preview1: wasi.wasiImport, ...wasiThreads.getImportObject() });
    return { module: wasmModule, instance: wasiThreads.initialize(instance, wasmModule, wasmMemory) };
  } });
wt.parentPort.on('message', data => handler.handle({ data }));
