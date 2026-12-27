// node thumb.js : ../output/thumbnail.jpg (1920x1080)
const { chromium } = require('playwright');
(async () => { const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1920, height: 1080 } }); await p.goto('file://' + __dirname + '/thumb.html'); await p.evaluate(() => document.fonts.load('900 50px NanumSquareOTF', '가').then(() => document.fonts.ready)); await p.screenshot({ path: __dirname + '/../output/thumbnail.jpg', type: 'jpeg', quality: 92 }); await b.close() })();
