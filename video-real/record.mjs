import { chromium } from 'playwright-core';
import fs from 'fs';
const URL = process.env.DEMO_URL || 'http://127.0.0.1:8917';
const exe = process.env.HOME + '/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome';
const browser = await chromium.launch({ executablePath: exe, args:['--no-sandbox'] });
const ctx = await browser.newContext({ viewport:{width:1280,height:720} });
const page = await ctx.newPage();
fs.mkdirSync('raw/frames',{recursive:true});
const cdp = await ctx.newCDPSession(page);
let fi=0; const frameTs=[];
cdp.on('Page.screencastFrame', async ev=>{
  const idx=fi++; frameTs.push({idx,t:(Date.now()-t0ref)/1000});
  fs.writeFileSync(`raw/frames/${String(idx).padStart(6,'0')}.jpg`, Buffer.from(ev.data,'base64'));
  try{ await cdp.send('Page.screencastFrameAck',{sessionId:ev.sessionId}); }catch{}
});
const t0ref = Date.now();
await cdp.send('Page.startScreencast',{format:'jpeg',quality:88,maxWidth:1280,maxHeight:720,everyNthFrame:1});
await page.route('**/*', async route => {
  const req = route.request();
  if (req.url().startsWith('http://127.0.0.1')) return route.continue();
  try {
    const headers = { ...req.headers() }; delete headers['host']; delete headers['content-length'];
    const resp = await fetch(req.url(), { method: req.method(), headers,
      body: ['GET','HEAD'].includes(req.method()) ? undefined : req.postDataBuffer() });
    const body = Buffer.from(await resp.arrayBuffer());
    const rh = {}; resp.headers.forEach((v,k)=>{ if(!['content-encoding','content-length','transfer-encoding'].includes(k)) rh[k]=v; });
    await route.fulfill({ status: resp.status, headers: rh, body });
  } catch(e){ console.log('route fail', req.url().slice(0,90), e.message); await route.abort(); }
});
const t0 = t0ref; const scenes = [];
const mark = name => { scenes.push({t:(Date.now()-t0)/1000, name}); console.log(((Date.now()-t0)/1000).toFixed(1), name); };
const wait = ms => page.waitForTimeout(ms);
await page.addInitScript(() => {
  addEventListener('DOMContentLoaded', () => {
    const d = document.createElement('div'); d.id='cursor-dot';
    d.style.cssText='position:fixed;width:18px;height:18px;border-radius:50%;background:rgba(185,138,47,.9);border:2px solid #10241c;z-index:99999;pointer-events:none;transform:translate(-50%,-50%);left:-50px;top:-50px';
    document.body.appendChild(d);
    addEventListener('mousemove', e=>{ d.style.left=e.clientX+'px'; d.style.top=e.clientY+'px'; });
  });
});
async function moveClick(sel, label){
  const el = page.locator(sel).first();
  await el.scrollIntoViewIfNeeded().catch(()=>{});
  const box = await el.boundingBox();
  if(box) await page.mouse.move(box.x+box.width/2, box.y+box.height/2, {steps:25});
  await wait(450); await el.click(); await wait(700); mark(label);
}
async function smoothScroll(dy, ms=1600){
  await page.mouse.move(760,380,{steps:8});
  const steps=28;
  for(let i=0;i<steps;i++){ await page.mouse.wheel(0, dy/steps); await wait(ms/steps); }
}
mark('load');
await page.goto(URL, { waitUntil:'domcontentloaded', timeout:60000 });
await wait(2800); mark('overview'); await wait(4200);
await smoothScroll(560); mark('caps'); await wait(4200);
await moveClick('[data-view="charter"]','charter'); await wait(5200);
await moveClick('[data-view="proposals"]','ledger'); await wait(5600);
await smoothScroll(620); mark('negatives'); await wait(4600);
await moveClick('[data-view="guardrails"]','guardrails'); await wait(2600);
// run checker with an over-cap amount: must block
await page.fill('#ckAmt','0.09'); await wait(600);
await moveClick('#ckBtn','checker_block'); await wait(4200);
await page.fill('#ckAmt','0.02'); await wait(500);
await moveClick('#ckBtn','checker_pass'); await wait(4200);
await moveClick('[data-view="console"]','console'); await wait(3200);
const cb = page.locator('#connectBtn'); const cbb = await cb.boundingBox();
if(cbb) await page.mouse.move(cbb.x+cbb.width/2, cbb.y+cbb.height/2, {steps:25});
mark('connect_hover'); await wait(3000);
await moveClick('#readBtn','live_read'); await wait(26000);
await moveClick('[data-view="overview"]','final'); await wait(4600);
mark('end');
await cdp.send('Page.stopScreencast').catch(()=>{});
await wait(800);
fs.writeFileSync('raw/scenes.json', JSON.stringify(scenes,null,1));
fs.writeFileSync('raw/frames.json', JSON.stringify(frameTs));
console.log('frames',fi);
await ctx.close(); await browser.close();
