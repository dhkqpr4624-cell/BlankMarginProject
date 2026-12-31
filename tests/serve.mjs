// minimal static server used by the browser tests: node tests/serve.mjs dir port
import { createServer } from 'http'; import { readFile } from 'fs/promises'; import { join, extname, normalize } from 'path';
const [dir = 'dist', port = '4173'] = process.argv.slice(2), T = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.png': 'image/png', '.json': 'application/json', '.mp3': 'audio/mpeg', '.woff2': 'font/woff2' };
createServer(async (q, r) => { const u = normalize(decodeURIComponent(q.url.split('?')[0])); try { const f = join(dir, u.endsWith('/') ? u + 'index.html' : u), b = await readFile(f); r.writeHead(200, { 'content-type': T[extname(f)] ?? 'application/octet-stream' }); r.end(b); } catch { r.writeHead(404); r.end(); } }).listen(+port, '127.0.0.1');
