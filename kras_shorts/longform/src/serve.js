// static server for the overlay page: node serve.js <gsap.min.js>
const http = require('http'), fs = require('fs'), path = require('path'); const ROOT = path.resolve(__dirname, '../..'), G = process.argv[2];
const M = { html: 'text/html', js: 'text/javascript', css: 'text/css', json: 'application/json', png: 'image/png', woff2: 'font/woff2' };
http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]), f = u === '/gsap.min.js' ? G : path.join(ROOT, u); if (f !== G && !f.startsWith(ROOT)) return r.writeHead(403).end();
  fs.readFile(f, (e, d) => { if (e) return r.writeHead(404).end(); r.writeHead(200, { 'content-type': M[f.split('.').pop()] || 'application/octet-stream' }); r.end(d) }) }).listen(8766, '127.0.0.1');
