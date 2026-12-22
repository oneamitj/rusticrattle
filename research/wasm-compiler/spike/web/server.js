// Static server with the two headers that SharedArrayBuffer (wasm threads) needs.
const http = require('http'), fs = require('fs'), path = require('path');
const types = { '.html': 'text/html', '.js': 'text/javascript', '.wasm': 'application/wasm', '.json': 'application/json' };
http.createServer((q, r) => {
  const file = path.join(__dirname, path.normalize(q.url.split('?')[0]).replace(/^\/+/, '') || 'index.html');
  fs.readFile(file, (e, b) => {
    r.writeHead(e ? 404 : 200, { 'Content-Type': types[path.extname(file)] || 'text/plain',
      'Cross-Origin-Opener-Policy': 'same-origin', 'Cross-Origin-Embedder-Policy': 'require-corp' });
    r.end(e ? 'not found' : b);
  });
}).listen(8765, () => console.log('listening'));
