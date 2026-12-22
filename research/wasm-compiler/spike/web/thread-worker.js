importScripts('common.js');
let args = [];
const handler = new wasiThreads.ThreadMessageHandler({
  async onLoad({ wasmModule, wasmMemory }) {
    const wasi = await makeWasi(args, line => postMessage({ line }));
    const threads = new wasiThreads.WASIThreads({ wasi, childThread: true });
    const inst = await WebAssembly.instantiate(wasmModule, { env: { memory: wasmMemory }, wasi_snapshot_preview1: wasi.wasiImport, ...threads.getImportObject() });
    return { module: wasmModule, instance: threads.initialize(inst, wasmModule, wasmMemory) };
  } });
onmessage = e => { if (e.data && e.data.antt_args) { args = e.data.antt_args; return; } handler.handle(e); };
