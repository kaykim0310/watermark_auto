const { chromium } = require('playwright');
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1 });
  await p.goto('http://127.0.0.1:8765/thumb.html'); await p.waitForFunction(() => window.READY === true); await p.waitForTimeout(300);
  await p.screenshot({ path: 'thumbnail.png' }); await b.close(); })();
