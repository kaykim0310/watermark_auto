// overlay of a skit: Korean title, copied papers, silence bubble, the app film in a frame (bent in time), English captions, closing card. window.seek(t) draws time t.
const $ = q => document.querySelector(q), el = (h, p = $('#stage')) => { const d = document.createElement('div'); d.innerHTML = h.trim(); const n = d.firstChild; p.appendChild(n); return n };
window.READY = (async () => {
  const f = new URLSearchParams(location.search).get('t'), T = await (await fetch(f)).json(), SFX = [], tl = gsap.timeline({ paused: true }), sfx = (t, type, vol = 1) => SFX.push({ t: +t.toFixed(3), type, vol }), F = { immediateRender: false };
  const show = (n, a, b, from = { scale: .6 }, d = .3, ease = 'back.out(1.8)') => { tl.fromTo(n, { autoAlpha: 0, ...from }, { autoAlpha: 1, x: 0, y: 0, scale: 1, duration: d, ease, ...F }, a); if (b != null) tl.to(n, { autoAlpha: 0, duration: .14 }, b - .14) };
  // the app film: the phone of the long-form demo, only its time runs differently
  const A = T.app, ap = el(`<iframe src="../../longform/src/overlay.html?t=../../shorts/src/${f.replace('t', 'app')}"></iframe>`), W = A.warp, w = t => { let i = 0; while (i < W.length - 2 && t >= W[i + 1][0]) i++; const [a, x] = W[i], [b, y] = W[i + 1]; return x + (y - x) * Math.min(1, Math.max(0, (t - a) / (b - a))) };
  await new Promise(r => ap.onload = r); await ap.contentWindow.READY; gsap.set(ap, { visibility: 'hidden' });
  tl.set(ap, { visibility: 'visible' }, A.on).fromTo(ap, { x: 760 }, { x: 0, duration: .45, ease: 'back.out(1.1)', ...F }, A.on).set(ap, { visibility: 'hidden' }, A.off); sfx(A.on, 'swoosh', 1.6);
  let last = -1; for (const s of ap.contentWindow.SFX) for (let i = 0; i < W.length - 1; i++) { const [a, x] = W[i], [b, y] = W[i + 1]; if (s.t >= x && s.t < y && y - x > .01) { const t = a + (s.t - x) / (y - x) * (b - a); if (t > A.on + .2 && t < A.off - .1 && t - last > .085) { sfx(t, s.type, s.vol); last = t } } }
  const nt = el('<div class="o nt">화면 속 내용은 시연용 예시 · 빠르게 재생</div>'); show(nt, A.on + .3, A.off, {}, .2, 'none');
  // title: there from the very first picture
  const ti = el(`<div class="o ti">${T.title}</div>`); gsap.set(ti, { autoAlpha: 1 }); tl.to(ti, { scale: 1.06, duration: .12, yoyo: true, repeat: 1 }, .12).set(ti, { autoAlpha: 0 }, T.titleOff);
  // two papers, the same but for the date
  if (T.papers) {
    const [a, c, b] = T.papers, paper = (x, tag, col, d) => el(`<div class="o pp" style="left:${x}px"><div class="tag o" style="background:${col};display:block;height:auto;border:0">${tag}</div><h3>TBM 회의록</h3><div><i>날짜</i>${d}</div><div><i>작업</i>용접</div><div><i>위험</i>화재</div><div style="border:0"><i>대책</i>조심</div></div>`);
    const p1 = paper(74, '어제', '#5b6776', '6월 3일'), p2 = paper(570, '오늘', '#1d4ed8', '6월 4일');
    [[p1, a, -5, -500], [p2, a + .42, 4, 500]].forEach(([p, t, r, x]) => { tl.set(p, { autoAlpha: 1 }, t).fromTo(p, { x, y: 260, rotation: r * 5 }, { x: 0, y: 0, rotation: r, duration: .24, ease: 'power3.out', ...F }, t).set(p, { autoAlpha: 0 }, b); sfx(t + .13, 'stamp', .7) });
    const ci = el('<svg class="o" style="left:104px;top:102px;overflow:visible" width="300" height="100" viewBox="0 0 300 100"><path d="M46 78C-14 52 30 8 150 8S310 34 282 62 120 104 34 74" fill="none" stroke="#e5322d" stroke-width="10" stroke-linecap="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/></svg>', p2);
    tl.set(ci, { autoAlpha: 1 }, c).to(ci.firstChild, { strokeDashoffset: 0, duration: .3, ease: 'power1.inOut' }, c); sfx(c, 'swish', 1.4);
  }
  // silence
  if (T.dots) { const [a, b] = T.dots, u = el('<div class="o bub"></div>'); show(u, a + .22, b, { scale: .3 }, .2); [0, 1, 2].forEach(i => { show(el(`<div class="o dot" style="left:${70 + i * 73}px"></div>`, u), a + .34 + i * .26, b, { scale: .2 }, .16); sfx(a + .34 + i * .26, 'click', .7) }) }
  for (const c of T.caps) { const d = el(`<div class="cap"><span>${c.en}</span></div>`); tl.set(d, { visibility: 'visible' }, c.t0).set(d, { visibility: 'hidden' }, c.t1) }
  show(el('<div class="o by"><div class="lo"><img src="../../ep01/assets/logo_full.png" height="104"><img src="../../ep01/assets/healse_h.png" height="56"></div><div class="u">sara.ihealse.com</div></div>'), T.bye, null, { y: 60 }, .35, 'power3.out');
  T.cues.forEach(c => sfx(c.t, c.type, c.vol)); tl.set({}, {}, T.total);

  window.seek = t => { tl.time(t, false); if (t >= A.on - .05 && t <= A.off + .05) ap.contentWindow.seek(w(t)) };
  const kids = tl.getChildren(false).map(c => [c.startTime(), c.endTime()]); window.moved = (a, b) => kids.some(k => k[0] <= b + .002 && k[1] >= a - .002) || b >= A.on && a <= A.off && w(b) !== w(a) && ap.contentWindow.moved(w(a), w(b));
  window.SFX = SFX.sort((a, b) => a.t - b.t); window.TOTAL = T.total;
  for (const x of [300, 400, 700, 800]) if (!(await document.fonts.load(x + ' 30px NanumSquareOTF', '가A')).length) throw new Error('font ' + x);
  await document.fonts.ready; await Promise.all([...document.querySelectorAll('img')].map(i => i.decode().catch(() => { throw new Error('image ' + i.src) })));
  document.querySelectorAll('.cap').forEach(c => { if (c.firstChild.offsetHeight > 160) console.log('WIDE CAPTION', c.textContent) }); if (ti.scrollWidth > 1080) console.log('WIDE TITLE', ti.scrollWidth);
  tl.time(.001); tl.time(0);
})();
