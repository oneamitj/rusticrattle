// The playground page: an editor, and the proof checker in a worker.
(() => {
const $ = id => document.getElementById(id);
const source = $('pg-source'), output = $('pg-output'), status = $('pg-status'), check = $('pg-check'), stop = $('pg-stop'), picker = $('pg-example');
const FILE = '/work/play/src/Main.antt';
const PROJECT = { name: 'play', mounts: { std: '/work/lib', native: '/work/lib/native' }, 'native-extensions': ['nat'] };
const ARGS = ['check', '-j', '1', '--no-cache', '--allow-holes', FILE];
const KEEP = 'rr-play-source';
let examples = [], library = null, checker = null, worker = null, heard = null;

function say(state, text) { status.dataset.state = state; status.textContent = text; }

// Threads need a cross-origin isolated page. The service worker adds the headers, and takes effect after one reload.
async function isolate() {
  if (window.crossOriginIsolated) { try { sessionStorage.removeItem('rr-play-reloaded'); } catch (e) {} return true; }
  if (!('serviceWorker' in navigator) || !window.isSecureContext) return false;
  try {
    await navigator.serviceWorker.register('sw.js');
    await navigator.serviceWorker.ready;
    if (sessionStorage.getItem('rr-play-reloaded')) return false;
    sessionStorage.setItem('rr-play-reloaded', '1');
    location.reload();
    return new Promise(() => {});
  } catch (e) { return false; }
}

// The checker is one large download, fetched on the first check and then kept by the browser's cache.
async function loadChecker() {
  const response = await fetch('antt.wasm.gz');
  if (!response.ok) throw new Error('the checker could not be downloaded (' + response.status + ')');
  const total = +response.headers.get('Content-Length') || 0, reader = response.body.getReader(), parts = [];
  for (let got = 0;;) {
    const { done, value } = await reader.read();
    if (done) break;
    parts.push(value); got += value.length;
    say('busy', 'Downloading the checker: ' + (got / 1e6).toFixed(0) + (total ? ' of ' + (total / 1e6).toFixed(0) : '') + ' MB');
  }
  say('busy', 'Preparing the checker…');
  const packed = parts[0] && parts[0][0] === 0x1f && parts[0][1] === 0x8b;   // a server may have unpacked it already
  const bytes = packed ? new Blob(parts).stream().pipeThrough(new DecompressionStream('gzip')) : new Blob(parts).stream();
  return WebAssembly.compileStreaming(new Response(bytes, { headers: { 'Content-Type': 'application/wasm' } }));
}

function jump(line, column) {
  const lines = source.value.split('\n');
  let at = 0;
  for (let k = 0; k < line - 1 && k < lines.length; k++) at += lines[k].length + 1;
  at += Math.min(column - 1, (lines[line - 1] || '').length);
  source.focus(); source.setSelectionRange(at, at + 1);
  const height = parseFloat(getComputedStyle(source).lineHeight) || 24;
  source.scrollTop = Math.max(0, (line - 4) * height);
}

// The checker's own words, with the file's path cut down to a place that jumps there.
function show(text) {
  output.textContent = '';
  let verdict = null;
  for (const line of text.replace(/\n+$/, '').split('\n')) {
    const summary = line.match(/Main\.antt: (\d+) declaration\(s\) admitted, (\d+) rejected, (\d+) with holes/);
    if (summary) { verdict = summary.slice(1).map(Number); continue; }
    const place = line.match(/^(?:\/work\/play\/)?src\/Main\.antt:(\d+):(\d+): /) || line.match(/^\/work\/play\/src\/Main\.antt:(\d+):(\d+): /);
    if (place) {
      const link = document.createElement('button');
      link.type = 'button'; link.className = 'pg-at'; link.textContent = 'Line ' + place[1];
      link.title = 'Go to line ' + place[1] + ', column ' + place[2];
      link.addEventListener('click', () => jump(+place[1], +place[2]));
      output.append(link, ' ' + line.slice(place[0].length) + '\n');
    } else output.append(line + '\n');
  }
  return verdict;
}

function count(n, word) { return n + ' ' + word + (n === 1 ? '' : 's'); }

function finish(text, done) {
  const verdict = show(text), took = ' Checked in ' + done.seconds.toFixed(1) + ' s.';
  if (!verdict) say('bad', 'The checker stopped without a verdict.');
  else if (verdict[1]) say('bad', 'Rejected: ' + count(verdict[1], 'declaration') + ' did not check, ' + verdict[0] + ' admitted.' + took);
  else if (done.code) say('bad', 'Rejected: the text has an error, so not all of it was checked.' + took);
  else if (verdict[2]) say('open', 'Unfinished: ' + count(verdict[2], 'declaration') + ' with holes, ' + verdict[0] + ' admitted.' + took);
  else say('ok', 'Admitted: ' + count(verdict[0], 'declaration') + ' checked.' + took);
  if (verdict && !output.textContent.trim()) output.textContent = 'No messages.';
}

function idle() {
  if (worker) worker.terminate();
  if (heard) heard.close();
  worker = heard = null; check.disabled = false; stop.hidden = true;
}

async function run() {
  check.disabled = true;
  try {
    if (!await isolate()) throw new Error('this browser did not let the page use shared memory, which the checker needs. A current Chrome, Edge, Firefox or Safari should work');
    if (!checker) checker = loadChecker();
    if (!library) library = fetch('std.json').then(r => { if (!r.ok) throw new Error('the library could not be downloaded'); return r.json(); });
    const [module, std] = await Promise.all([checker, library]);
    const files = Object.assign({}, std, { '/work/play/antt-project.json': JSON.stringify(PROJECT), '/work/play/src/Lib.antt': 'mod Main\n', [FILE]: source.value });
    let text = '';
    say('busy', 'Checking…'); stop.hidden = false;
    const channel = 'rr-play-' + Date.now() + '-' + Math.random().toString(36).slice(2);
    heard = new BroadcastChannel(channel);
    heard.onmessage = ({ data }) => { if (data.text !== undefined) text += data.text + (data.text.endsWith('\n') ? '' : '\n'); };
    worker = new Worker('worker.js');
    worker.onmessage = ({ data }) => {
      if (data.done) { idle(); finish(text, data.done); }
      if (data.failed) { idle(); show(text); say('bad', 'The checker could not run: ' + data.failed + '.'); }
    };
    worker.onerror = event => { idle(); say('bad', 'The checker could not run: ' + (event.message || 'the worker failed to start') + '.'); };
    worker.postMessage({ module, job: { files, args: ARGS, channel } });
  } catch (error) {
    checker = null; idle();
    say('bad', 'The checker could not run: ' + (error && error.message || error) + '.');
  }
}

function insert(text) {
  const from = source.selectionStart, to = source.selectionEnd;
  source.setRangeText(text, from, to, 'end'); source.focus(); keep();
}
function keep() { try { localStorage.setItem(KEEP, source.value); } catch (e) {} }

check.addEventListener('click', run);
stop.addEventListener('click', () => { idle(); say('idle', 'Stopped.'); });
source.addEventListener('input', keep);
source.addEventListener('keydown', event => { if (event.key === 'Enter' && (event.ctrlKey || event.metaKey)) { event.preventDefault(); if (!check.disabled) run(); } });
document.querySelectorAll('.pg-keys button').forEach(key => key.addEventListener('click', () => insert(key.dataset.put || key.textContent)));
picker.addEventListener('change', () => {
  const example = examples[+picker.value];
  if (!example) return;
  source.value = example.source; keep(); output.textContent = ''; say('idle', 'Press Check to run the proof checker.');
});

fetch('examples.json').then(r => r.json()).then(list => {
  examples = list;
  list.forEach((example, k) => picker.add(new Option(example.title, k)));
  // An episode links to an example as play/#holes. That wins over the text kept from the last visit.
  const open = () => {
    const asked = list.findIndex(e => e.id === location.hash.slice(1));
    if (asked < 0) return false;
    picker.value = asked; picker.dispatchEvent(new Event('change'));
    history.replaceState(null, '', location.pathname);   // so that a reload keeps what the reader then writes
    return true;
  };
  addEventListener('hashchange', open);
  if (open()) return;
  let kept = null;
  try { kept = localStorage.getItem(KEEP); } catch (e) {}
  if (kept && kept.trim()) { source.value = kept; const same = list.findIndex(e => e.source === kept); picker.value = same < 0 ? '' : same; }
  else { source.value = list[0].source; picker.value = 0; }
}).catch(() => {});
isolate().then(ok => { if (!ok) say('bad', 'This browser did not let the page use shared memory, which the checker needs.'); });
})();
