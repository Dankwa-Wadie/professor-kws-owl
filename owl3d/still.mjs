// node still.mjs out.png [t] [az]  — serves this folder and screenshots index.html at time t
import { chromium } from '/Users/dankwawadie/.claude/skills/cutaway/node_modules/playwright/index.mjs';
import http from 'node:http';
import { readFile } from 'node:fs/promises';
import { extname, join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const dir = dirname(fileURLToPath(import.meta.url));
const [out = 'still.png', t = '0.4', az = '18', extra = ''] = process.argv.slice(2);
const types = { '.html': 'text/html', '.js': 'text/javascript' };
const srv = http.createServer(async (req, res) => {
  try { const p = join(dir, decodeURIComponent(req.url.split('?')[0])); const b = await readFile(p); res.writeHead(200, { 'content-type': types[extname(p)] || 'application/octet-stream' }); res.end(b); }
  catch { res.writeHead(404); res.end(); }
}).listen(0);
const port = srv.address().port;
const browser = await chromium.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', args: ['--use-angle=metal', '--enable-gpu'] });
const page = await browser.newPage({ viewport: { width: 1600, height: 900 }, deviceScaleFactor: 1.2 });
page.on('pageerror', (e) => console.error('PAGE ERROR', e.message));
await page.goto(`http://localhost:${port}/index.html?t=${t}&az=${az}${extra}`);
await page.waitForFunction('window.ready === true', null, { timeout: 15000 });
await page.screenshot({ path: out });
await browser.close(); srv.close();
console.log('wrote', out);
