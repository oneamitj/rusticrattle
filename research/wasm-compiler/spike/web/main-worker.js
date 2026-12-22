importScripts('common.js');
onmessage = async ({ data: { args, isolated } }) => {
  const say = line => postMessage({ line });
  try {
    say(`[page] crossOriginIsolated=${isolated}  ${navigator.userAgent.match(/Chrome\/[\d.]+/)}`);
    const wasi = await makeWasi(args, say);
    const threads = new wasiThreads.WASIThreads({ wasi, reuseWorker: { size: 6, strict: true }, waitThreadStart: false,
      onCreateWorker: () => { const w = new Worker('thread-worker.js'); w.addEventListener('message', e => e.data && e.data.line !== undefined && say(e.data.line)); w.postMessage({ antt_args: args }); return w; } });
    const t0 = performance.now();
    const module = await WebAssembly.compileStreaming(fetch('antt.wasm'));
    const mem = { minimum: 1024, maximum: 65536 };
    const memory = new WebAssembly.Memory({ initial: mem.minimum, maximum: mem.maximum, shared: true });
    const instance = await WebAssembly.instantiate(module, { env: { memory }, wasi_snapshot_preview1: wasi.wasiImport, ...threads.getImportObject() });
    threads.setup(instance, module, memory); await threads.preloadWorkers();
    const t1 = performance.now(); let code;
    try { code = wasi.start(instance); } catch (e) { say('TRAP ' + (e && e.stack || e)); code = 99; }
    const t2 = performance.now();
    say(`[page] exit ${code}; fetch+compile ${((t1 - t0) / 1000).toFixed(2)} s; run ${((t2 - t1) / 1000).toFixed(2)} s; wasm memory ${(memory.buffer.byteLength / 2 ** 20).toFixed(0)} MiB`);
    postMessage({ done: { code, run: (t2 - t1) / 1000, mem: memory.buffer.byteLength } });
  } catch (e) { say('ERROR ' + (e && e.stack || e)); postMessage({ done: { code: -2 } }); }
};
