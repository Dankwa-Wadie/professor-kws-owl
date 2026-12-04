// node render.mjs <shot> [fps=30] [--sheet]  → out/<shot>.mp4  (or out/<shot>_sheet.png: 8 frames)
import { chromium } from '/Users/dankwawadie/.claude/skills/cutaway/node_modules/playwright/index.mjs';
import http from 'node:http';
import { readFile, mkdir, rm } from 'node:fs/promises';
import { extname, join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { execFileSync } from 'node:child_process';

const dir = dirname(fileURLToPath(import.meta.url));
const [shot, fpsArg] = process.argv.slice(2);
const sheet = process.argv.includes('--sheet');
const fps = +(fpsArg && !fpsArg.startsWith('--') ? fpsArg : 30);
const types = { '.html': 'text/html', '.js': 'text/javascript' };
const srv = http.createServer(async (req, res) => {
  try { const p = join(dir, decodeURIComponent(req.url.split('?')[0])); const b = await readFile(p); res.writeHead(200, { 'content-type': types[extname(p)] || 'application/octet-stream' }); res.end(b); }
  catch { res.writeHead(404); res.end(); }
}).listen(0);
const out = join(dir, 'out'), frames = join(out, `${shot}_frames`);
await rm(frames, { recursive: true, force: true }); await mkdir(frames, { recursive: true });

const browser = await chromium.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', args: ['--use-angle=metal', '--enable-gpu'] });
const page = await browser.newPage({ viewport: { width: 1600, height: 900 }, deviceScaleFactor: 1.2 });
page.on('pageerror', (e) => console.error('PAGE ERROR', e.message));
await page.goto(`http://localhost:${srv.address().port}/index.html?shot=${shot}&t=0`);
await page.waitForFunction('window.ready === true');
const dur = await page.evaluate('window.DUR');
const times = sheet ? [...Array(8)].map((_, i) => (i + 0.5) * dur / 8) : [...Array(Math.round(dur * fps))].map((_, i) => i / fps);
for (let i = 0; i < times.length; i++) {
  await page.evaluate((t) => window.render(t), times[i]);
  await page.screenshot({ path: join(frames, `f${String(i).padStart(4, '0')}.png`) });
}
await browser.close(); srv.close();

if (sheet) {
  execFileSync('ffmpeg', ['-loglevel', 'error', '-y', '-i', join(frames, 'f%04d.png'), '-vf', 'scale=480:-1,tile=4x2', '-frames:v', '1', join(out, `${shot}_sheet.png`)]);
  console.log('sheet', join(out, `${shot}_sheet.png`), times.map((t) => t.toFixed(2)).join(' '));
} else {
  execFileSync('ffmpeg', ['-loglevel', 'error', '-y', '-framerate', String(fps), '-i', join(frames, 'f%04d.png'), '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', join(out, `${shot}.mp4`)]);
  console.log('video', join(out, `${shot}.mp4`), `${times.length} frames`);
}
