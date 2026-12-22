importScripts('libs.js');
// Each thread gets its own copy of the (read-only) sources, in memory.
async function makeWasi(args, say) {
  const files = await (await fetch('bundle.json')).json();
  const vol = memfs.Volume.fromJSON(files, '/');
  return new wasmUtil.WASI({ version: 'preview1', args: ['antt', ...args], env: { HOME: '/work' }, preopens: { '/work': '/work' }, returnOnExit: true,
    fs: memfs.createFsFromVolume(vol), print: s => say(s), printErr: s => say(s) });
}
