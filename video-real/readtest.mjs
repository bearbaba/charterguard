import { chromium } from 'playwright-core';
const exe = process.env.HOME + '/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome';
const browser = await chromium.launch({ executablePath: exe, args:['--no-sandbox'] });
const page = await (await browser.newContext({ viewport:{width:1280,height:900} })).newPage();
page.on('console', m=>console.log('console:', m.type(), m.text().slice(0,200)));
page.on('pageerror', e=>console.log('pageerror:', String(e).slice(0,300)));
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
  } catch(e){ console.log('route fail', req.url().slice(0,100), e.message); await route.abort(); }
});
await page.goto('http://127.0.0.1:8917', {waitUntil:'domcontentloaded'});
await page.click('[data-view="console"]');
await page.waitForTimeout(800);
await page.click('#readBtn');
for (let i=0;i<12;i++){ await page.waitForTimeout(5000);
  const t = await page.locator('#txlog').innerText();
  console.log('---', (i+1)*5, 's:', t.slice(0,400).replace(/\n/g,' | '));
  if (t.includes('charterguard') || t.includes('failed')) break;
}
await page.screenshot({path:'../screenshots/web-console-live-read.png'});
await browser.close();
