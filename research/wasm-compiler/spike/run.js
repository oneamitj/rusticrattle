// Runs a wasm32-wasip1-threads module on V8 (Node): node run.js FILE.wasm DIR ARGS...
const { WASI } = require('wasi'); const { Worker } = require('worker_threads');
const { WASIThreads } = require('@emnapi/wasi-threads'); const fs = require('fs');
const [file, dir, ...args] = process.argv.slice(2);
(async () => {
  const wasi = new WASI({ version: 'preview1', args: ['antt', ...args], env: { HOME: '/work', ANTT_CACHE_DIR: '/work/.cache' }, preopens: { '/work': dir } });
  const wasiThreads = new WASIThreads({ wasi, reuseWorker: false, waitThreadStart: 5000,
    onCreateWorker: () => new Worker(__dirname + '/worker.js', { workerData: { dir, args }, resourceLimits: { stackSizeMb: 64 } }) });
  const module = await WebAssembly.compile(fs.readFileSync(file));
  const mem = WebAssembly.Module.imports(module).find(i => i.kind === 'memory');
  const memory = new WebAssembly.Memory({ initial: mem.type?.minimum ?? 1024, maximum: mem.type?.maximum ?? 65536, shared: true });
  const instance = await WebAssembly.instantiate(module, { env: { memory }, wasi_snapshot_preview1: wasi.wasiImport, ...wasiThreads.getImportObject() });
  wasiThreads.setup(instance, module, memory);
  const t = Date.now(); let code;
  try { code = wasi.start(instance); } catch (e) { console.error('TRAP', e && e.stack || e); code = 99; }
  console.error(`[run.js] exit ${code}, ${((Date.now() - t) / 1000).toFixed(2)} s, wasm memory ${(memory.buffer.byteLength / 2 ** 20).toFixed(0)} MiB`);
  process.exit(code);
})();
