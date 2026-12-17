import { chromium } from 'playwright-core';
const exe = process.env.HOME + '/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome';
const browser = await chromium.launch({ executablePath: exe, args:['--no-sandbox'] });
const page = await (await browser.newContext({ viewport:{width:1440,height:900} })).newPage();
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
  } catch(e){ await route.abort(); }
});
await page.goto(process.env.DEMO_URL || 'http://127.0.0.1:8917', {waitUntil:'domcontentloaded'});
await page.waitForTimeout(1800);
for (const v of ['overview','charter','proposals','guardrails','console']) {
  await page.click(`[data-view="${v}"]`); await page.waitForTimeout(900);
  await page.screenshot({path:`../screenshots/web-${v}.png`});
  console.log(v, await page.title());
}
await browser.close();
