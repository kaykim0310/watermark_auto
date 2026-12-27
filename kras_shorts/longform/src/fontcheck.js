// node fontcheck.js : every text on the overlay page in the current font against Pretendard: changed line breaks, text leaving its box, characters used
const open = require('./page');
(async () => {
  const { b, p } = await open();
  const measure = () => p.evaluate(() => {
    const out = [], w = document.createTreeWalker(document.querySelector('#stage'), NodeFilter.SHOW_TEXT); let n;
    while ((n = w.nextNode())) {
      if (!n.textContent.trim()) continue; const e = n.parentElement; if (['STYLE', 'SCRIPT'].includes(e.tagName)) continue;
      const r = document.createRange(); r.selectNodeContents(n); const R = [...r.getClientRects()].filter(k => k.width > 0); if (!R.length) { out.push({ x: n.textContent.trim(), none: 1 }); continue }
      const u = { l: Math.min(...R.map(k => k.left)), r: Math.max(...R.map(k => k.right)), t: Math.min(...R.map(k => k.top)), b: Math.max(...R.map(k => k.bottom)) };
      let a = e, over = ''; while (a && a.id !== 'stage') { const c = getComputedStyle(a), k = a.getBoundingClientRect(); if ((c.backgroundColor !== 'rgba(0, 0, 0, 0)' || c.backgroundImage !== 'none' || c.overflow === 'hidden' || parseFloat(c.borderTopWidth) > 0) && k.width) { const d = Math.max(k.left - u.l, u.r - k.right); if (d > 1) over = `${d.toFixed(0)}px outside <${a.tagName.toLowerCase()} ${a.id || a.className}>`; break } a = a.parentElement }
      const lines = new Set(R.map(k => Math.round(k.top / 6))).size, id = e.closest('[id]'); out.push({ x: n.textContent.trim().slice(0, 60), full: n.textContent, lines, w: u.r - u.l, over, id: id && id.id, wt: getComputedStyle(e).fontWeight, frame: u.r > 1920 || u.l < 0 });
    } return out });
  const now = await measure();
  await p.addStyleTag({ content: "@font-face{font-family:P;src:url(../ui/PretendardVariable.woff2);font-weight:100 900} #stage{font-family:P,'Noto Color Emoji',sans-serif!important}" });
  await p.evaluate(async () => { await document.fonts.load('700 30px P', '가A'); await document.fonts.ready }); const old = await measure();
  let c = 0; now.forEach((k, i) => { const o = old[i], m = []; if (k.none) return; if (k.lines !== o.lines) m.push(`lines ${o.lines} -> ${k.lines}`); if (k.over && k.over !== o.over) m.push(k.over + (o.over ? ` (before: ${o.over})` : '')); if (k.frame && !o.frame) m.push('outside the frame'); if (m.length) { c++; console.log(`#${k.id} "${k.x}" ${m.join('; ')}`) } });
  const g = now.filter(k => !k.none); console.log(`${g.length} texts, ${c} changed; mean width x${(g.reduce((s, k, i) => s + k.w, 0) / old.filter(k => !k.none).reduce((s, k) => s + k.w, 0)).toFixed(3)}; weights ${[...new Set(g.map(k => k.wt))].sort()}`);
  if (process.argv[2]) require('fs').writeFileSync(process.argv[2], g.map(k => k.full).join('\n')); await b.close();
})();
