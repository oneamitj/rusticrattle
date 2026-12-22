// Runs the proof checker, antt.wasm. The page starts one of these for each check. That worker is the program's
// main thread, and it starts more of itself (worker.js?thread) for the threads that the checker asks for.
importScripts('libs.js');

const ENV = { HOME: '/work' };

// Every thread has its own copy of the files in memory. The checker only reads them.
// What it prints goes to the page over a broadcast channel, since the main thread is busy until the run ends.
function makeWasi({ files, args, channel }) {
  const out = new BroadcastChannel(channel), say = text => out.postMessage({ text });
  const volume = memfs.Volume.fromJSON(files, '/');
  return new wasmUtil.WASI({ version: 'preview1', args: ['antt', ...args], env: ENV, preopens: { '/work': '/work' }, returnOnExit: true,
    fs: memfs.createFsFromVolume(volume), print: say, printErr: say });
}

if (self.location.search === '?thread') {
  let job = null;
  const handler = new wasiThreads.ThreadMessageHandler({
    async onLoad({ wasmModule, wasmMemory }) {
      const wasi = makeWasi(job);
      const threads = new wasiThreads.WASIThreads({ wasi, childThread: true });
      const instance = await WebAssembly.instantiate(wasmModule, { env: { memory: wasmMemory }, wasi_snapshot_preview1: wasi.wasiImport, ...threads.getImportObject() });
      return { module: wasmModule, instance: threads.initialize(instance, wasmModule, wasmMemory) };
    } });
  onmessage = event => { if (event.data && event.data.job) job = event.data.job; else handler.handle(event); };
} else {
  onmessage = async ({ data: { module, job } }) => {
    try {
      const wasi = makeWasi(job);
      const threads = new wasiThreads.WASIThreads({ wasi, reuseWorker: { size: 6, strict: true }, waitThreadStart: false,
        onCreateWorker: () => {
          const worker = new Worker('worker.js?thread');
          worker.postMessage({ job });
          return worker;
        } });
      let memory;
      for (const maximum of [32768, 16384]) {   // 2 GiB of address space, or 1 GiB where that is refused
        try { memory = new WebAssembly.Memory({ initial: 1024, maximum, shared: true }); break; } catch (error) { if (maximum === 16384) throw error; }
      }
      const instance = await WebAssembly.instantiate(module, { env: { memory }, wasi_snapshot_preview1: wasi.wasiImport, ...threads.getImportObject() });
      threads.setup(instance, module, memory);
      await threads.preloadWorkers();
      const started = performance.now();
      const code = wasi.start(instance);
      const done = { code, seconds: (performance.now() - started) / 1000, megabytes: memory.buffer.byteLength / 2 ** 20 };
      setTimeout(() => postMessage({ done }), 80);   // after the last of the output
    } catch (error) {
      postMessage({ failed: String(error && error.message || error) });
    }
  };
}
