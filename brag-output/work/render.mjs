// node render.mjs --stills 3,10,...  |  node render.mjs   (full: frames → video → mix)
import { chromium } from '/Users/dankwawadie/.claude/skills/cutaway/node_modules/playwright/index.mjs';
import http from 'node:http'; import { readFile, mkdir, rm } from 'node:fs/promises'; import { extname, join } from 'node:path';
const ROOT='/Volumes/Samsung_ssd/Demo_kws', W='/Volumes/Samsung_ssd/Demo_kws/brag-output/work';
const types={'.html':'text/html','.js':'text/javascript','.json':'application/json','.png':'image/png','.jpg':'image/jpeg'};
const srv=http.createServer(async(q,r)=>{try{const p=join(ROOT,decodeURIComponent(q.url.split('?')[0]));const b=await readFile(p);r.writeHead(200,{'content-type':types[extname(p)]||'application/octet-stream'});r.end(b);}catch{r.writeHead(404);r.end();}}).listen(0);
const br=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',args:['--use-angle=metal','--enable-gpu']});
const fi=process.argv.indexOf('--fmt'), FMT=fi>0?process.argv[fi+1]:'l';
const VP={l:[1920,1080],v:[1080,1920],p:[1080,1350]}[FMT];
const pg=await br.newPage({viewport:{width:VP[0],height:VP[1]}});
pg.on('pageerror',e=>console.error('PAGE ERROR',e.message));
await pg.goto(`http://localhost:${srv.address().port}/brag-output/composition/index.html?f=${FMT}`);
await pg.waitForFunction('window.ready===true',null,{timeout:60000});
const i=process.argv.indexOf('--stills');
if(i>0){ for(const t of process.argv[i+1].split(',')){await pg.evaluate(t=>window.render(t),+t); await pg.screenshot({path:`${W}/still_${FMT}_${t}.png`});} }
else{ // stream frames straight into ffmpeg (no PNGs on disk); frame 0 = poster (frame 120)
  const { spawn } = await import('node:child_process');
  const out=`${process.env.OUT_DIR||W+"/.."}/brag${FMT==='l'?'':'_'+FMT}.mp4`;
  const ff=spawn('ffmpeg',['-loglevel','error','-y','-f','image2pipe','-framerate','30','-i','-','-i',`${W}/mix.wav`,'-c:v','libx264','-crf','18','-preset','slow','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart',out],{stdio:['pipe','inherit','inherit']});
  const dur=await pg.evaluate('window.DUR'), n=Math.round(dur*30);
  await pg.evaluate(t=>window.render(t),120/30); const poster=await pg.screenshot({type:'png'});
  const write=b=>new Promise(r=>ff.stdin.write(b)?r():ff.stdin.once('drain',r));
  for(let f=0;f<n;f++){ if(f===0){await write(poster);continue;} await pg.evaluate(t=>window.render(t),f/30); await write(await pg.screenshot({type:'png'})); if(f%300==0)console.log(f,'/',n);}
  ff.stdin.end(); await new Promise(r=>ff.on('close',r)); console.log('wrote',out); }
await br.close(); srv.close();
