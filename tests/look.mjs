// Plays the built page in Chrome, in two sizes of window, and leaves pictures: pnpm site, then node tests/look.mjs OUT
// Set CHROME to its path if it is elsewhere. It stops with an error if anything is wrong.
import http from 'node:http'; import { fileURLToPath } from 'node:url'; import nodePath from 'node:path';
import { spawn } from 'node:child_process'; import fs from 'node:fs';
const out=process.argv[2];
const SIZES={wide:[1280,850],phone:[390,844]}, only=process.env.SIZE;
if(!only){const d=await Promise.all(Object.keys(SIZES).map(SIZE=>new Promise(r=>spawn(process.execPath,process.argv.slice(1),{stdio:'inherit',env:{...process.env,SIZE}}).on('exit',r))));process.exit(d.some(Boolean)?1:0)}
const [w,h]=SIZES[only], nap=n=>new Promise(r=>setTimeout(r,n)), dir=fs.mkdtempSync(out+'/chrome-');
const c=spawn(process.env.CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',['--headless=new','--remote-debugging-port=0','--user-data-dir='+dir,'--no-first-run','about:blank'],{stdio:['ignore','ignore','pipe']});
setTimeout(()=>{console.log('BAD  timeout');c.kill();process.exit(1)},55000).unref();
const url=await new Promise(r=>{let s='';c.stderr.on('data',d=>{s+=d;const m=s.match(/ws:\/\/\S+/);if(m)r(m[0])})}), base=url.replace('ws:','http:').replace(/\/devtools.*/,'');
let bad=0; const ok=(t,x)=>{console.log(t?'ok  ':'BAD ',only,x);if(!t)bad++};
const t=await(await fetch(base+'/json/new?about:blank',{method:'PUT'})).json(), ws=new WebSocket(t.webSocketDebuggerUrl); await new Promise(r=>ws.onopen=r);
let id=0; const wait=new Map(), errs=[]; ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.id)wait.get(m.id)?.(m);if(m.method==='Runtime.exceptionThrown')errs.push(m.params.exceptionDetails.exception?.description);if(m.method==='Runtime.consoleAPICalled'&&m.params.type==='error')errs.push(m.params.args.map(a=>a.value).join(' '))};
const send=(method,params={})=>new Promise(r=>{wait.set(++id,r);ws.send(JSON.stringify({id,method,params}))}), ev=async x=>{const r=await send('Runtime.evaluate',{expression:x,returnByValue:true,awaitPromise:true});return r.result.exceptionDetails?'ERR '+r.result.exceptionDetails.exception?.description:r.result.result?.value};
const shot=async n=>fs.writeFileSync(`${out}/${only}-${n}.png`,Buffer.from((await send('Page.captureScreenshot',{format:'png',captureBeyondViewport:true,clip:{x:0,y:0,width:w,height:await ev('document.documentElement.scrollHeight'),scale:1}})).result.data,'base64'));
const until=async(x,n=250)=>{for(let k=0;k<n;k++){if(await ev(x)===true)return true;await nap(150)}return false};
await send('Runtime.enable');await send('Page.enable');await send('Emulation.setDeviceMetricsOverride',{width:w,height:h,deviceScaleFactor:1,mobile:w<700});

const root=fileURLToPath(new URL(process.env.DIST??'../site/',import.meta.url)), KIND={'.html':'text/html','.js':'text/javascript','.css':'text/css','.svg':'image/svg+xml','.woff2':'font/woff2','.webp':'image/webp','.png':'image/png','.jpg':'image/jpeg'};
const server=http.createServer((q,r)=>{const f=nodePath.join(root,decodeURIComponent(new URL(q.url,'http://x').pathname).replace(/\/$/,'/index.html'));fs.readFile(f,(e,b)=>{r.writeHead(e?404:200,{'content-type':KIND[nodePath.extname(f)]??'application/octet-stream'});r.end(b)})});
await new Promise(r=>server.listen(0,'127.0.0.1',r)); const site=`http://127.0.0.1:${server.address().port}/`;
const fits=async x=>ok(await ev('document.documentElement.scrollWidth')<=w,x+' fits the window');
const has=async(t,x)=>ok(await until(`document.body.innerText.replace(/\\s+/g,' ').includes(${JSON.stringify(t)})`,20),x??t);
const press=t=>ev(`[...document.querySelectorAll('button')].find(b=>(b.ariaLabel||b.textContent.trim())===${JSON.stringify(t)}).click()`);
const go=async(u,x)=>{await send('Page.navigate',{url:'about:blank'});await send('Page.navigate',{url:u});await until(`!!document.querySelector('${x}')`);await nap(500)};
const faces=()=>ev(`Promise.all([...document.images].filter(i=>i.src.includes('/art/')).map(i=>{i.loading='eager';return i.decode().then(()=>1,()=>0)})).then(l=>l.every(Boolean)&&l.length)`);
// the welcome page
await go(site,'#three figure'); await has('Loving grandmother'); await fits('the welcome page'); ok(await faces()>3,'its portraits load');
await ev(`document.querySelector('#three').scrollIntoView()`); const seen=new Set(['Cheeky','Pirate captain','Loving grandmother']);
for(let i=0;i<3;i++){await press('Three more cards, three more readers');await nap(80);for(const n of await ev(`[...document.querySelectorAll('#three figcaption')].map(e=>e.textContent)`))seen.add(n)} ok(seen.size===12,'three presses bring nine others, and nobody twice '+seen.size);
// the seats
await go(site+'app/','.readers'); ok(await ev(`document.querySelectorAll('.readers label').length`)===14,'fourteen readers'); ok(await faces()>=15,'everybody has a portrait'); await fits('the seating page'); await shot('sit');
await ev(`[...document.querySelectorAll('.readers label')].find(l=>l.innerText.includes('Noir detective')).click()`); await nap(150); await has('They bring the Small Hours cards','the detective brings a pack');
// a link from the cartridge, and every reader at the same table
await go(site+'app/#2001088052000000','.telling'); ok((await ev(`document.querySelector('.faces [aria-pressed=true]').ariaLabel`))==='Cheeky','the cartridge’s code opens with its own reader'); const said=new Set(), names=await ev(`[...document.querySelectorAll('.faces button')].map(b=>b.ariaLabel)`);
for(const n of names){await press(n);await nap(60);said.add(await ev(`document.querySelector('.reader').innerText`));if(await ev('document.documentElement.scrollWidth')>w)ok(false,n+' fits')}
ok(names.length===14&&said.size===14,'fourteen readers say fourteen things '+said.size); ok(/^#\d{16}-dj$/.test(await ev('location.hash')),'the link names the last of them');
await press('Pirate captain'); const code=await ev('location.hash'); await nap(5600); await shot('pirate');
await go(site+'app/'+code,'.telling'); ok((await ev(`document.querySelector('.faces [aria-pressed=true]').ariaLabel`))==='Pirate captain','a pirate’s link opens with the pirate');
await ev(`document.querySelector('.keep .go').click()`); await nap(200); await ev(`document.querySelector('.brand').click()`); await nap(200); ok(await ev(`document.querySelectorAll('.shelf li').length`)===1,'and saves'); await ev(`document.querySelector('.shelf .open').click()`); await nap(300); ok((await ev(`document.querySelector('.faces [aria-pressed=true]').ariaLabel`))==='Pirate captain','and opens again with the pirate');
await press('Librarian'); await nap(200); await ev(`document.querySelectorAll('.table button')[1]?.click()`); await nap(300); await shot('librarian');
ok(!errs.length,'no errors '+errs.join('; ')); ws.close();c.kill();server.close();fs.rmSync(dir,{recursive:true,force:true,maxRetries:5});process.exit(bad?1:0);
