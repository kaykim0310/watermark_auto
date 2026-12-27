// All overlay animation on one paused GSAP timeline; window.seek(t) renders the exact frame at time t.
const $ = q => document.querySelector(q), $$ = q => [...document.querySelectorAll(q)];
const el = (h, p) => { const d = document.createElement('div'); d.innerHTML = h.trim(); const n = d.firstChild; p.appendChild(n); return n };
const SFX = [];
window.READY = (async () => {
  const T = await (await fetch(new URLSearchParams(location.search).get('t') || 'timing.json')).json(), S = T.S, L = T.lead;   // ?t=...: another edit of the same screens (../../shorts)
  if (T.v) { const l = document.createElement('link'); l.rel = 'stylesheet'; l.href = '../../shorts/src/vertical.css'; await new Promise((a, b) => { l.onload = a; l.onerror = b; document.head.appendChild(l) }) }
  const tl = gsap.timeline({ paused: true }), A = (id, x = 0) => S[id] + x, sfx = (t, type, vol = 1) => SFX.push({ t: +t.toFixed(3), type, vol });
  // enter / leave helpers
  const IN = { up: { y: 40 }, pop: { scale: .6 }, right: { x: 160 }, left: { x: -160 }, fade: {}, stamp: { scale: 2.1 } };
  const show = (q, a, b, kind = 'pop', snd) => {
    const from = IN[kind], d = kind === 'stamp' ? .22 : kind === 'right' ? .55 : .4;
    tl.fromTo(q, { autoAlpha: 0, ...from }, { autoAlpha: 1, x: 0, y: 0, scale: 1, duration: d, ease: kind === 'stamp' ? 'power3.in' : kind === 'pop' ? 'back.out(1.8)' : 'power3.out', immediateRender: false }, a);
    if (b != null) tl.to(q, { autoAlpha: 0, duration: .22 }, b - .22);
    if (snd) sfx(kind === 'stamp' ? a + .2 : a, snd);
  };
  const type = (box, text, a, b) => { box.classList.add('ty'); box.innerHTML = [...text].map(c => `<i>${c === ' ' ? '&nbsp;' : c}</i>`).join('').replace(/<i>&nbsp;<\/i>/g, '<i> </i>'); tl.to(box.children, { visibility: 'visible', duration: .01, stagger: (b - a) / text.length }, a) };
  const tap = (wrap, x, y, t) => {   // finger comes in, presses, ripple
    const r = el('<div class="tap"></div>', wrap), h = el('<div class="hand">👆</div>', wrap);
    gsap.set(r, { left: x, top: y }); gsap.set(h, { left: x - 40, top: y - 4 });
    tl.fromTo(h, { autoAlpha: 0, x: 70, y: 110 }, { autoAlpha: 1, x: 0, y: 0, duration: .4, ease: 'power2.out', immediateRender: false }, t - .45)
      .to(h, { scale: .84, duration: .09, yoyo: true, repeat: 1 }, t - .03).to(h, { autoAlpha: 0, duration: .25 }, t + .4)
      .fromTo(r, { autoAlpha: 1, scale: .3 }, { scale: 1.25, autoAlpha: 0, duration: .5, ease: 'power1.out', immediateRender: false }, t);
    sfx(t, 'tap');
  };
  const press = (q, t) => tl.to(q, { scale: .94, duration: .09, yoyo: true, repeat: 1 }, t);

  // crisp crosses (the glyph falls back to a bitmap font)
  $$('.bad,.blk .x').forEach(e => e.innerHTML = '<svg viewBox="0 0 24 24" width=".66em" height=".66em"><path d="M4 4L20 20M20 4L4 20" stroke="currentColor" stroke-width="5" stroke-linecap="round"/></svg>');
  // ------------------------------------------------ captions
  for (const c of T.caps) { const d = el(`<div class="cap"><span>${c.en}</span></div>`, $('#caps')); tl.set(d, { visibility: 'visible' }, c.t0).set(d, { visibility: 'hidden' }, c.t1) }

  // ------------------------------------------------ chapter wipes and titles
  const wipe = t => {
    for (const [col, o] of [['#22c55e', 0], ['#1d4ed8', .07]]) {
      const w = el(`<div class="wipe" style="background:${col}"></div>`, $('#wipes'));
      tl.fromTo(w, { x: -3100, autoAlpha: 1 }, { x: -390, autoAlpha: 1, duration: .3, ease: 'power2.in', immediateRender: false }, t - .34 + o).to(w, { x: 2400, duration: .36, ease: 'power2.out' }, t + .03 + (.07 - o)).set(w, { autoAlpha: 0 }, t + .5);
    } sfx(t - .35, 'whoosh');
  };
  const CH = [['n02', 'Same 1L,<br>same risk?', 'n03', -.2], ['n06', 'Carcinogen<br>= top risk?', 'n07', -.2], ['n11', 'Products vs.<br>ingredients', 'n12', -.15], ['n14', 'Safe if you<br>don’t inhale?', 'n15', -.2], ['n17', 'Measured,<br>then re-scored?', 'n17', 4.55], ['n20', 'Everything<br>“medium”?', 'n21', -.2]];
  CH.forEach(([id, t, e, x], i) => {
    const a = A(id, -L), b = A(e, x), d = el(`<div class="o ch"><div class="n">0${i + 1}</div><div class="t">${t}</div><div class="u"></div></div>`, $('#chs')); wipe(a); gsap.set([d.children[0], d.children[1]], { autoAlpha: 0 }); gsap.set(d.children[2], { scaleX: 0 });
    tl.set(d, { autoAlpha: 1 }, a).set(d, { autoAlpha: 0 }, b)
      .fromTo(d.children[0], { x: 260, autoAlpha: 0 }, { x: 0, autoAlpha: 1, duration: .55, ease: 'power3.out', immediateRender: false }, a + .22)
      .fromTo(d.children[1], { x: 260, autoAlpha: 0 }, { x: 0, autoAlpha: 1, duration: .55, ease: 'power3.out', immediateRender: false }, a + .34)
      .fromTo(d.children[2], { scaleX: 0 }, { scaleX: 1, duration: .5, ease: 'power2.out', immediateRender: false }, a + .7);
  });
  wipe(A('n23', -.55)); wipe(A('n29', -1.12));

  // ------------------------------------------------ 1
  show('#f1', A('n03', 1.6), A('n03', 6.4), 'pop', 'pop');
  show('#pL', A('n03', 6.75), A('n04', -.2), 'pop', 'pop'); show('#pR', A('n03', 7.0), A('n04', -.2), 'pop');
  show('#same', A('n03', 9.95), A('n04', -.2), 'stamp', 'stamp');
  show('#mist', A('n04', 1.1), A('n04', 5), 'pop', 'pop'); show('#vap', A('n04', 3.4), A('n04', 5), 'pop', 'pop');
  [5.25, 6.15, 6.95].forEach((x, i) => show('#k' + (i + 1), A('n04', x), A('n05', -.25), 'pop', 'pop'));
  [9.3, 9.55, 9.8].forEach((x, i) => show('#x' + (i + 1), A('n04', x), A('n05', -.25), 'stamp', i ? null : 'buzz'));
  [2.3, 3.0, 3.7].forEach((x, i) => show('#pr' + (i + 1), A('n05', x), A('n05', 6.0), 'left', 'swish'));
  [7.2, 8.2, 9.0].forEach((x, i) => show('#ar' + (i + 1), A('n05', x), A('n06', -L - .3), 'left', 'swish'));

  // ------------------------------------------------ 2
  $('#cmrb').innerHTML = [1, 2, 3, 4].map(n => `<div style="position:relative;width:110px;height:110px;border-radius:20px;background:#eef1f5;color:#a5afbd;font-size:60px;font-weight:900;display:grid;place-items:center">${n}</div>`).join('');
  show('#cmr', A('n07', .5), A('n07', 3.65), 'pop', 'pop');
  tl.to([...$('#cmrb').children].slice(0, 3), { backgroundColor: '#fbd5d5', color: '#dc3c3d', duration: .12, stagger: .13 }, A('n07', 2.0)).to($('#cmrb').children[3], { backgroundColor: '#dc3c3d', color: '#fff', scale: 1.14, duration: .25, ease: 'back.out(2)' }, A('n07', 2.45)); sfx(A('n07', 2.45), 'impact', .5);
  gsap.set(['#sr1', '#sr2', '#sr3'], { autoAlpha: 0 }); gsap.set('#score .stamp', { autoAlpha: 0 });
  show('#score', A('n07', 3.75), A('n07', 16.95), 'right', 'swoosh');
  [['#sr1', 4.0, 6.05], ['#sr2', 6.75, 8.35], ['#sr3', 8.85, 15.15]].forEach(([q, a, b]) => {
    tl.fromTo(q, { autoAlpha: 0, x: 80 }, { autoAlpha: 1, x: 0, duration: .4, ease: 'power3.out', immediateRender: false }, A('n07', a)); sfx(A('n07', a), 'swish');
    tl.fromTo(q + ' .stamp', { autoAlpha: 0, scale: 2.2, rotation: -6 }, { autoAlpha: 1, scale: 1, rotation: -6, duration: .2, ease: 'power3.in', immediateRender: false }, A('n07', b)); sfx(A('n07', b + .18), 'stamp', q === '#sr3' ? 1.3 : .8);
  });
  tl.to('#sr3 .v', { scale: 1.12, duration: .45, yoyo: true, repeat: 5, ease: 'sine.inOut' }, A('n07', 11.6));
  show('#nc1', A('n07', 17.15), A('n07', 20.95), 'left', 'pop'); show('#nc2', A('n07', 17.9), A('n07', 20.95), 'left', 'pop');
  [1.75, 2.55, 3.65].forEach((x, i) => show('#lc' + (i + 1), A('n09', x), A('n09', 7.95), 'pop', 'pop'));
  show('#alara', A('n10', 7.9), A('n11', -L - .3), 'right', 'swoosh');

  // ------------------------------------------------ 3
  show('#msds', A('n12', 2.8), A('n12', 12.25), 'right', 'swoosh');
  ['#m1', '#m2', '#m3'].forEach((q, i) => { tl.fromTo(q, { autoAlpha: 0, x: 120 }, { autoAlpha: 1, x: 0, duration: .4, ease: 'power3.out', immediateRender: false }, A('n12', 3.9 + i * .75)); sfx(A('n12', 3.9 + i * .75), 'pop') });
  tl.to('#m3', { backgroundColor: '#fff2cc', duration: .25 }, A('n12', 7.4)).to('#m3', { backgroundColor: 'rgba(255,242,204,0)', duration: .25 }, A('n12', 9.7)); sfx(A('n12', 7.4), 'click');
  tl.to('#msds .c', { backgroundColor: '#ffe28a', color: '#16202e', scale: 1.08, duration: .25, stagger: .12 }, A('n12', 9.95));
  show('#dom', A('n13', 4.4), A('n14', -L - .3), 'pop', 'pop');
  [['#d1', 8.0], ['#d2', 9.75]].forEach(([q, x]) => { tl.fromTo([q + ' .red', q + ' .x'], { autoAlpha: 0, scale: 1.5 }, { autoAlpha: 1, scale: 1, duration: .22, ease: 'power3.in', immediateRender: false }, A('n13', x)); sfx(A('n13', x + .2), 'stamp') });
  tl.to('#dar', { color: '#dc3c3d', x: 12, duration: .25 }, A('n13', 9.0));

  // ------------------------------------------------ 4
  show('#dmf', A('n15', 6.6), A('n16', -.15), 'right', 'swoosh'); gsap.set(['#u1', '#u2'], { autoAlpha: 0 });
  [['#u1', 8.7, .5], ['#u2', 11.3, 1.1]].forEach(([q, x, d]) => { tl.to(q, { autoAlpha: 1, duration: .25 }, A('n15', x)).fromTo(q + ' i', { scaleX: 0 }, { scaleX: 1, duration: d, ease: 'power2.out', immediateRender: false }, A('n15', x + .1)); sfx(A('n15', x), 'pop') });
  show('#tra1', A('n16', .35), A('n16', 2.6), 'pop', 'pop'); show('#tra2', A('n16', 1.0), A('n16', 2.6), 'pop', 'pop');
  show('#glv', A('n16', 8.45), A('n17', -L - .3), 'pop', 'pop'); show('#glx', A('n16', 9.6), A('n17', -L - .3), 'stamp', 'buzz');

  // ------------------------------------------------ 5
  show('#gr', A('n18', -.1), A('n18', 9.45), 'fade'); gsap.set(['#va', '#vb', '#gr .hl'], { autoAlpha: 0 });
  tl.fromTo('#va', { autoAlpha: 0, scale: .5 }, { autoAlpha: 1, scale: 1, duration: .35, ease: 'back.out(2)', immediateRender: false }, A('n18', .9)).fromTo('#vb', { autoAlpha: 0, scale: .5 }, { autoAlpha: 1, scale: 1, duration: .35, ease: 'back.out(2)', immediateRender: false }, A('n18', 2.0));
  sfx(A('n18', .9), 'pop'); sfx(A('n18', 2.0), 'pop');
  tl.to('#va', { x: 96, y: 361, scale: .55, duration: .55, ease: 'power2.in' }, A('n18', 3.35)).to('#vb', { x: -284, y: 361, scale: .55, duration: .55, ease: 'power2.in' }, A('n18', 3.35)).to(['#va', '#vb'], { autoAlpha: 0, duration: .12 }, A('n18', 3.85))
    .to('#gr .hl', { autoAlpha: 1, duration: .1 }, A('n18', 3.85)).fromTo('#gr .hl', { scale: 1.35 }, { scale: 1, duration: .35, ease: 'back.out(2)', immediateRender: false }, A('n18', 3.85)); sfx(A('n18', 3.87), 'impact', .7);
  tl.to('#gr .hl', { scale: 1.08, duration: .4, yoyo: true, repeat: 3, ease: 'sine.inOut' }, A('n18', 6.4));
  // curve: log exposure axis, 2%..320% of the limit; the curve slides so that its 95th percentile sits in each band
  const W = 782, X = p => (Math.log10(p) - .3) / 2.2 * W, base = 340, SD = .235 / 2.2 * W, col = ['#0aac23', '#fbb315', '#f18a59', '#dc3c3d'];
  const g = x => 270 * Math.exp(-x * x / (2 * SD * SD)); let line = '', fill = '';
  for (let x = -3.2 * SD; x <= 3.2 * SD; x += 4) line += (line ? 'L' : 'M') + x.toFixed(1) + ' ' + (base - g(x)).toFixed(1);
  fill = line + `L${3.2 * SD} ${base}L${-3.2 * SD} ${base}Z`; const q = 1.645 * SD, edges = [2, 10, 50, 100, 320];
  $('#svg').innerHTML = `<defs><clipPath id="cp"><rect x="0" y="0" width="${W}" height="400"/></clipPath></defs>` +
    edges.slice(0, 4).map((e, i) => `<rect class="bd" x="${X(e) + 1}" y="${base + 6}" width="${X(edges[i + 1]) - X(e) - 2}" height="20" rx="4" fill="${col[i]}" opacity="0"/>`).join('') +
    `<line x1="0" x2="${W}" y1="${base}" y2="${base}" stroke="#c2c2c2" stroke-width="3"/>` +
    [10, 50, 100].map(p => `<text class="bt" x="${X(p)}" y="${base + 56}" font-size="27" font-weight="700" fill="#5b6776" text-anchor="middle" opacity="0">${p}%</text>`).join('') +
    `<g id="lim" opacity="0"><line x1="${X(100)}" x2="${X(100)}" y1="46" y2="${base}" stroke="#16202e" stroke-width="4" stroke-dasharray="10 8"/><text x="${X(100)}" y="32" font-size="28" font-weight="800" fill="#16202e" text-anchor="middle">Limit</text></g>` +
    `<g clip-path="url(#cp)"><g id="curve"><path d="${fill}" fill="#1d4ed8" opacity=".14" id="cf"/><path d="${line}" fill="none" stroke="#1d4ed8" stroke-width="6" stroke-linecap="round" id="cl" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/>` +
    `<g id="p95" opacity="0"><line x1="${q}" x2="${q}" y1="150" y2="${base}" stroke="#1d4ed8" stroke-width="6"/><circle cx="${q}" cy="150" r="11" fill="#1d4ed8" stroke="#fff" stroke-width="4"/><text x="${q - 20}" y="140" font-size="30" font-weight="850" fill="#0b1f4b" text-anchor="end" stroke="#fff" stroke-width="12" stroke-linejoin="round" paint-order="stroke">95th</text></g></g>` +
    `<g id="dots">${[...Array(12)].map((_, i) => { const u = [-1.3, .2, -.5, .9, -.1, 1.5, -.9, .5, 0, -.3, 1.1, .7][i]; return `<circle cx="${u * SD}" cy="${base - 14 - (i % 3) * 5}" r="10" fill="#1d4ed8" stroke="#fff" stroke-width="3" opacity="0"/>` }).join('')}</g></g>`;
  $('#bands').innerHTML = [['&lt; 10%', '✓', 'Keep'], ['≤ 50%', '!', 'Work methods + PPE'], ['≤ 100%', '!!', 'Engineering controls'], ['&gt; 100%', '✕', 'Substitute or enclose']].map((b, i) => `<div class="b"><div class="f" style="border-color:${col[i]};opacity:0"></div><span class="d" style="background:${col[i]}"></span><span class="k">${b[0]}</span><span>${b[2]}</span></div>`).join('');
  const at = p => X(p) - q; gsap.set(['#curve', '#dots'], { x: at(34) });
  show('#cv', A('n19', -.1), A('n20', -L - .3), 'right', 'swoosh');
  tl.fromTo('#dots circle', { opacity: 0, y: -230 }, { opacity: 1, y: 0, duration: .4, ease: 'bounce.out', stagger: .09, immediateRender: false }, A('n19', .35)); [.4, .7, 1.0, 1.3].forEach(x => sfx(A('n19', x), 'click', .6));
  tl.to('#cl', { strokeDashoffset: 0, duration: .9, ease: 'power1.inOut' }, A('n19', 1.55)).fromTo('#cf', { opacity: 0 }, { opacity: .14, duration: .5, immediateRender: false }, A('n19', 2.2)).to('#p95', { opacity: 1, duration: .3 }, A('n19', 2.5)).to('#lim', { opacity: 1, duration: .3 }, A('n19', 4.5)).to('.bt', { opacity: 1, duration: .3 }, A('n19', 4.7));
  sfx(A('n19', 2.5), 'ding'); sfx(A('n19', 4.5), 'click'); gsap.set('#bands .b', { opacity: .2 });
  [[6.0, 7], [8.6, 33], [12.5, 78], [15.0, 165]].forEach(([x, p], i) => {
    const t = A('n19', x), b = $$('#bands .b')[i];
    tl.to(['#curve', '#dots'], { x: at(p), duration: .6, ease: 'power2.inOut' }, t - .15).to($$('.bd')[i], { opacity: 1, duration: .2 }, t).to(b, { opacity: 1, duration: .25 }, t).to(b.children[0], { opacity: 1, duration: .2 }, t + .1); sfx(t, 'pop');
    if (i < 3) tl.to(b.children[0], { opacity: 0, duration: .2 }, A('n19', [8.6, 12.5, 15.0][i]));
  });
  tl.to($$('#bands .f')[3], { opacity: 0, duration: .2 }, A('n19', 17.9)); show('#alp', A('n19', 18.1), A('n20', -L - .3), 'pop', 'pop');

  // ------------------------------------------------ 6
  const cells = []; for (let e = 4; e >= 1; e--) for (let h = 1; h <= 4; h++) cells.push(e * h);
  $('#mxg').innerHTML = cells.map(v => `<div class="c"><i></i><b>${v}</b></div>`).join('');
  show('#mx', A('n21', -.1), A('n21', 7.0), 'right', 'swoosh');
  tl.fromTo('#mxg .c', { scale: 0 }, { scale: 1, duration: .3, ease: 'back.out(1.6)', stagger: .07, immediateRender: false }, A('n21', .3));
  const mid = $$('#mxg .c').filter((_, i) => cells[i] >= 3 && cells[i] <= 9);
  tl.to(mid.map(c => c.children[0]), { opacity: 1, duration: .18, stagger: .11 }, A('n21', 2.9)).to(mid.map(c => c.children[1]), { color: '#0b0b0b', duration: .18, stagger: .11 }, A('n21', 2.9)); mid.forEach((_, i) => sfx(A('n21', 2.9 + i * .11), 'click', .6));
  show('#mxn', A('n21', 4.2), A('n21', 7.0), 'pop', 'ding');
  [[1.6, '#s1'], [3.4, '#s2'], [8.85, '#s3']].forEach(([x, q]) => show(q, A('n22', x), A('n23', -.85), 'right', 'swoosh'));

  // ================================================ DEMO
  const steps = [[A('m23b', .5), 'A day in the paint shop'], [A('n24', -3.15), 'Morning TBM'], [A('n26', -1.25), 'Site survey'], [A('n27', -1.1), 'Risk assessment'], [A('n28', -.6), 'Documents']];
  $('#dl').innerHTML = steps.map((s, i) => `<span class="dl" style="display:none">${s[1]}</span>`).join('');
  show('#demo', steps[0][0], A('n29', -1.15), 'left', 'swish'); steps.forEach((s, i) => { if (i) tl.set($$('.dl')[i - 1], { display: 'none' }, s[0]); tl.set($$('.dl')[i], { display: 'inline' }, i ? s[0] : 0) });
  tl.set('#note', { autoAlpha: 1 }, A('n24', -2.9)).set('#note', { autoAlpha: 0 }, A('n29', -1.12));
  const page = (wrap, html) => el(`<div class="pg o">${html}</div>`, wrap), go = (from, to, t) => { if (from) tl.to(from, { x: -482, autoAlpha: 0, duration: .32, ease: 'power2.inOut' }, t); tl.fromTo(to, { x: 482, autoAlpha: 0 }, { x: 0, autoAlpha: 1, duration: .32, ease: 'power2.inOut', immediateRender: false }, t) };

  // ---- TBM app
  const tb = $('#tbm'), J = A('n24', -3.0); show('#ph1', J - .1, A('n26', -1.3), 'right', 'swoosh');
  const p1 = page(tb, `<div style="position:absolute;inset:0;background:linear-gradient(160deg,#fde4e1,#dcecf9 45%,#fdf1df)"></div><div class="box" style="position:relative;margin-top:180px;padding:40px 30px"><div style="font-size:36px;font-weight:850;color:#24564f;text-align:center;margin-bottom:30px">🎤 TBM 회의 참여</div><div class="inp" id="nm"></div><div class="inp" style="border-color:#dfe3e8;margin:20px 0;color:#9aa3ad" id="ses">세션 코드</div><div class="btnB" id="jb">참여하기</div></div>`);
  tl.set(p1, { autoAlpha: 1 }, J - .2); type($('#nm'), '김반장', J + .35, J + .95); sfx(J + .4, 'click', .5); sfx(J + .7, 'click', .5); tap(tb, 240, 590, J + 1.45); press('#jb', J + 1.45);
  const ss = el('<div class="o" style="left:36px;right:36px;top:650px;z-index:5"><div class="btnG" style="font-size:34px">✅ 세션 번호 4827</div></div>', tb); show(ss, J + 1.7, J + 2.35, 'pop', 'ding');
  const p2 = page(tb, `<div class="box" style="height:836px"><div class="h">🎤 음성으로 회의 진행</div><div style="background:#eef6f9;border-radius:22px;padding:22px;text-align:center"><div style="position:relative;width:170px;height:170px;margin:4px auto 0"><div id="pul" style="position:absolute;inset:0;border-radius:50%;background:#ef4444;opacity:0"></div><div id="mic" style="position:absolute;inset:0;border-radius:50%;background:#6fc274;display:grid;place-items:center;font-size:82px;box-shadow:0 10px 26px rgba(80,170,90,.4)">🎤</div></div><div style="font-size:25px;font-weight:700;margin:16px 0;height:34px"><span id="r0">버튼을 누르고 말하세요</span><span id="r1" class="o" style="left:0;right:0">🔴 녹음 중... 말씀하세요</span></div><div id="tx" style="background:#fff;border:3px solid #dfe6ec;border-radius:18px;text-align:left;font-size:28px;font-weight:600;line-height:1.5;padding:16px 18px;height:276px"></div></div><div class="btnB" id="ab" style="margin-top:22px;border-radius:99px">🤖 AI 분석 시작</div></div>`);
  go(p1, p2, A('n24', -.72)); tap(tb, 240, 250, A('n24', -.15)); press('#mic', A('n24', -.15));
  tl.to('#mic', { backgroundColor: '#ef4444', duration: .15 }, A('n24', -.12)).set('#r0', { autoAlpha: 0 }, A('n24', -.1)).set('#r1', { autoAlpha: 1 }, A('n24', -.1));
  for (let k = 0; k < 9; k++) tl.fromTo('#pul', { scale: 1, opacity: .45 }, { scale: 1.5, opacity: 0, duration: .9, immediateRender: false }, A('n24', k * .95));
  const tx = $('#tx'); (T.v && T.v.say || [['오늘은 부스에서 시너로 분무 도장합니다. ', .1, 2.9], ['후드 흡입이 좀 약하고, ', 3.0, 5.1], ['장갑이 얇아서 손에 자꾸 묻어요.', 5.15, 7.7]]).forEach(([s, a, b]) => type(el('<span></span>', tx), s, A('n24', a), A('n24', b)));
  tl.to('#mic', { backgroundColor: '#6fc274', duration: .2 }, A('n24', 8.2)).set('#r1', { autoAlpha: 0 }, A('n24', 8.2));
  tl.to('#tx', { borderColor: '#1d4ed8', duration: .2, yoyo: true, repeat: 3 }, A('n25', 2.8));
  tap(tb, 240, 752, A('n25', 4.35)); press('#ab', A('n25', 4.35));
  const p3 = page(tb, `<div class="box" style="background:#e8f5e9;height:836px"><div style="font-size:34px;font-weight:850;color:#1e6b2a;margin:6px 0 16px">✅ AI 분석 완료!</div><div style="font-size:27px;font-weight:650;line-height:1.4;margin-bottom:18px">위험요인 3건을 찾았습니다</div>${['유기용제 증기·미스트 흡입', '국소배기 후드 흡입 불량', '얇은 장갑, 피부 접촉'].map((s, i) => `<div class="hz" style="background:#fff;border-radius:16px;padding:20px 18px;font-size:27px;font-weight:750;margin-bottom:14px;display:flex;gap:12px"><b style="color:#dc3c3d">${i + 1}</b>${s}</div>`).join('')}<div style="background:#fff7e0;border:3px solid #f3dca0;border-radius:14px;padding:14px 14px;font-size:20px;letter-spacing:-.04em;font-weight:650;color:#8a6410;line-height:1.45;margin:18px 0 22px">⚠️ AI 분석 결과는 인공지능의 제안이며, 작성자의 정확한 판단을 대신할 수 없습니다.</div><div class="btnG" id="apb">결과 적용하기</div></div>`);
  go(p2, p3, A('n25', 4.65)); sfx(A('n25', 4.9), 'chime'); tl.fromTo('.hz', { autoAlpha: 0, x: 90 }, { autoAlpha: 1, x: 0, duration: .3, stagger: .28, immediateRender: false }, A('n25', 5.05)); [5.05, 5.33, 5.61].forEach(x => sfx(A('n25', x), 'pop', .8));
  tap(tb, 240, 748, A('n25', 6.75)); press('#apb', A('n25', 6.75));
  const p4 = page(tb, `<div class="box" style="height:836px"><div class="h">⚠️ 위험성 평가</div>${[['도장 부스', '분무 도장', '증기·미스트 흡입'], ['도장 부스', '국소배기', '후드 흡입 불량'], ['세척대', '부품 세척', '장갑 피부 접촉']].map((r, i) => `<div class="ar" style="border-radius:16px;background:#f4f9fb;border-left:9px solid #7fb4d8;padding:18px 18px;margin-bottom:16px"><div style="font-size:23px;color:#5b6776;font-weight:650">${i + 1}. ${r[0]} · ${r[1]}</div><div style="font-size:30px;font-weight:800;margin-top:6px">${r[2]}</div></div>`).join('')}<div class="btnG o" id="aok" style="left:48px;right:48px;top:600px">자동 입력 완료</div></div>`);
  go(p3, p4, A('n25', 6.95)); tl.fromTo('.ar', { autoAlpha: 0, y: 40 }, { autoAlpha: 1, y: 0, duration: .3, stagger: .2, immediateRender: false }, A('n25', 7.2)); show('#aok', A('n25', 7.95), null, 'pop', 'ding');
  const ppe = [['⛑️', '안전모'], ['🥽', '보안경'], ['😷', '방독마스크'], ['🧤', '안전장갑'], ['👞', '안전화']];
  const p5 = page(tb, `<div class="box" style="height:836px"><div class="h">🦺 개인보호구 체크리스트</div>${ppe.map(r => `<div class="chk"><span class="cb"></span>${r[0]} ${r[1]}<div class="on o"><span class="cb">✓</span>${r[0]} ${r[1]}</div></div>`).join('')}</div>`);
  go(p4, p5, A('n25', 8.6)); ppe.forEach((_, i) => { tl.set($$('.chk .on')[i], { autoAlpha: 1 }, A('n25', 9.0 + i * .22)); sfx(A('n25', 9.0 + i * .22), 'click') });
  const p6 = page(tb, `<div class="box" style="height:836px"><div class="h">👥 참석자 명단</div><div style="border:4px solid #4caf50;background:#e8f5e9;border-radius:20px;text-align:center;padding:20px"><div style="width:90px;height:90px;border-radius:50%;background:#7dbdc9;color:#fff;font-size:44px;font-weight:850;display:grid;place-items:center;margin:0 auto 8px">김</div><div style="font-size:30px;font-weight:800">김반장</div><div style="background:#fff;border:3px dashed #b9c3cd;border-radius:14px;margin:14px 0"><svg width="360" height="170" viewBox="0 0 360 170"><path id="sg" d="M60 60C90 30 110 40 96 84S70 130 92 120 140 60 150 70 138 118 160 106 196 60 206 76 190 124 214 112 250 84 300 74" fill="none" stroke="#16202e" stroke-width="7" stroke-linecap="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/></svg></div><div class="btnG o" style="position:relative;border-radius:99px;font-size:25px;padding:10px" id="sok">✓ 서명완료</div></div><div class="btnG" id="mdone" style="margin-top:40px">✅ 회의 완료</div></div>`);
  go(p5, p6, A('n25', 10.15)); tl.to('#sg', { strokeDashoffset: 0, duration: .75, ease: 'power1.inOut' }, A('n25', 10.45)); sfx(A('n25', 10.45), 'swish'); show('#sok', A('n25', 11.25), null, 'pop', 'ding');
  tap(tb, 240, 705, A('n25', 12.1)); press('#mdone', A('n25', 12.1));
  const dn = el('<div class="o" style="inset:0;background:rgba(15,30,45,.55);z-index:6;display:grid;place-items:center"><div class="box" style="text-align:center;width:400px;padding:44px 20px"><div style="font-size:110px;line-height:1.1">📋</div><div style="font-size:38px;font-weight:850;margin-top:14px;color:#1e6b2a">회의록 저장 완료</div></div></div>', tb); show(dn, A('n25', 12.4), null, 'fade', 'chime');

  // ---- site survey app
  const rs = $('#rs'), F = '../sara_stills/hood_photo.jpg'; show('#ph2', A('n26', -1.0), A('n27', -1.15), 'right', 'swoosh');
  el(`<div><div class="stripe"></div><div class="rsh"><b>위험성평가 현장기록</b><div class="s">㈜한길금속 1공장</div></div><div style="display:flex;gap:10px;padding:16px 20px"><span class="chip">전체<span class="on" id="c0">전체</span></span><span class="chip">프레스</span><span class="chip">도장<span class="on o" id="c1">도장</span></span></div><div class="bg4"><div id="bp"><s>📷</s>사진 촬영</div><div><s>🎥</s>동영상 촬영</div><div id="bv"><s>🎙️</s>음성 녹음</div><div><s>✍️</s>프리노트</div></div><div class="opn" id="bo">🗣️ 근로자 의견청취</div></div>`, rs);
  const rec = (y, h) => el(`<div class="rec o" style="top:${y}px">${h}</div>`, rs);
  const r1 = rec(574, `<img src="${F}" style="object-position:50% 25%"><div><small class="tg">[도장]</small>후드 흡입 약함</div><span class="lv">상</span>`), r2 = rec(688, `<span style="font-size:46px">🎙️</span><div><small class="tg">[도장]</small>음성 메모 0:12</div><svg width="120" height="50" style="margin-left:auto">${[...Array(12)].map((_, i) => `<rect class="wv" x="${i * 10}" y="${25 - [8, 14, 20, 11, 22, 9, 17, 23, 12, 18, 8, 13][i]}" width="6" height="${2 * [8, 14, 20, 11, 22, 9, 17, 23, 12, 18, 8, 13][i]}" rx="3" fill="#1b1d22"/>`).join('')}</svg>`);
  r2.style.borderLeftColor = '#fbb315';
  const ex = el('<div class="exp">📄 보고서 내보내기 <span id="cnt">(0건)</span></div>', rs); const cnt = (n, t) => tl.set('#cnt', { textContent: `(${n}건)` }, t); gsap.set('.tg', { autoAlpha: 0 });
  tap(rs, 130, 270, A('n26', 1.6)); press('#bp', A('n26', 1.6)); const fl = el('<div class="o" style="inset:0;background:#fff;z-index:8"></div>', rs); tl.fromTo(fl, { autoAlpha: 1 }, { autoAlpha: 0, duration: .35, immediateRender: false }, A('n26', 2.0)); sfx(A('n26', 2.0), 'click', 1.4);
  const vf = el(`<div class="o" style="inset:0;z-index:7;background:#000"><img src="${F}" style="width:100%;height:100%;object-fit:cover;object-position:50% 50%"><div style="position:absolute;left:50%;bottom:40px;width:96px;height:96px;margin-left:-48px;border-radius:50%;background:#fff;border:9px solid #cbd5e1"></div></div>`, rs); tl.set(vf, { autoAlpha: 1 }, A('n26', 1.75)).to(vf, { autoAlpha: 0, scale: .2, y: 180, duration: .4, ease: 'power2.in' }, A('n26', 2.5));
  show(r1, A('n26', 2.85), null, 'up', 'pop'); cnt(1, A('n26', 2.9)); tap(rs, 130, 392, A('n26', 4.0)); press('#bv', A('n26', 4.0)); show(r2, A('n26', 4.4), null, 'up', 'pop'); cnt(2, A('n26', 4.4));
  tl.fromTo('.wv', { scaleY: .2, transformOrigin: '50% 50%' }, { scaleY: 1, duration: .25, stagger: { each: .05, repeat: 4, yoyo: true }, immediateRender: false }, A('n26', 4.5));
  tap(rs, 362, 182, A('n26', 6.55)); tl.set('#c0', { autoAlpha: 0 }, A('n26', 6.6)).set('#c1', { autoAlpha: 1 }, A('n26', 6.6)); tl.fromTo('.tg', { autoAlpha: 0, x: 30 }, { autoAlpha: 1, x: 0, color: '#1d4ed8', duration: .35, stagger: .25, immediateRender: false }, A('n26', 8.0)); sfx(A('n26', 8.0), 'ding');
  tap(rs, 240, 507, A('n26', 10.3)); press('#bo', A('n26', 10.3));
  const op = el(`<div class="o" style="left:0;right:0;bottom:0;height:470px;background:#fff;border-radius:34px 34px 0 0;padding:30px 26px;z-index:6;box-shadow:0 -14px 40px rgba(0,0,0,.25)"><div style="font-size:31px;font-weight:850;margin-bottom:18px">🗣️ 의견청취</div><div style="display:flex;gap:12px;margin-bottom:16px"><div class="inp" style="border-color:#dfe3e8;width:180px;font-weight:850">W-03</div><div class="inp" style="border-color:#dfe3e8;flex:1">🔒 익명</div></div><div class="inp" id="opt" style="height:130px;line-height:1.4"></div></div>`, rs);
  show(op, A('n26', 10.55), A('n26', 13.5), 'up', 'swish'); type($('#opt'), '장갑이 얇아 손에 묻어요', A('n26', 11.0), A('n26', 12.6));
  const r3 = rec(574, '<span style="font-size:46px">🗣️</span><div><small style="color:#1d4ed8">[도장] W-03</small>장갑이 얇아 손에 묻어요</div>'); r3.style.borderLeftColor = '#1b1d22';
  tl.to(r1, { y: 0, autoAlpha: 0, duration: .2 }, A('n26', 13.35)).to(r2, { autoAlpha: 0, duration: .2 }, A('n26', 13.35)); show(r3, A('n26', 13.6), null, 'up', 'pop'); cnt(3, A('n26', 13.6));
  const r4 = rec(688, `<img src="${F}" style="object-position:50% 25%"><div><small style="color:#1d4ed8">[도장]</small>후드 흡입 약함</div><span class="lv">상</span>`); show(r4, A('n26', 13.8), null, 'up');
  tap(rs, 240, 845, A('n26', 15.4)); press(ex, A('n26', 15.4));
  const rp = el(`<div class="o" style="inset:0;background:#fff;z-index:7;padding:52px 26px"><div style="font-size:36px;font-weight:850;border-bottom:6px solid #ffc400;padding-bottom:12px">위험성평가 현장기록</div><div style="background:#1b1d22;color:#ffc400;border-radius:10px;font-size:26px;font-weight:800;padding:12px 18px;margin:18px 0">공정: 도장 (3건)</div><div style="border:3px solid #e3e6ea;border-left:9px solid var(--crit);border-radius:12px;padding:14px"><div style="font-size:26px;font-weight:800;margin-bottom:10px">위험성: 상 (즉시 조치)</div><img src="${F}" style="width:100%;height:250px;object-fit:cover;object-position:50% 30%;border-radius:8px"><div style="font-size:26px;font-weight:700;margin-top:10px">후드 흡입 약함</div></div><div style="border:3px solid #e3e6ea;border-left:9px solid #1b1d22;border-radius:12px;padding:14px;margin-top:14px;font-size:26px;font-weight:700">🗣️ W-03<br>장갑이 얇아 손에 묻어요</div></div>`, rs); show(rp, A('n26', 15.75), null, 'up', 'chime');

  // ---- risk assessment on PC
  $('#pc1').innerHTML = `<h2><u>◉</u>유해위험요인 분류 (공정별)</h2><div class="d">현장 사진을 올리고 [위험요인 분석]을 누르세요</div><div style="display:grid;grid-template-columns:1fr 1fr;gap:16px"><div class="ph"><img src="${F}" style="object-position:50% 25%"><div class="scan"></div></div><div class="ph"><img src="../sara_stills/map_photo.png"><div class="scan"></div></div></div><div style="text-align:right;margin-top:20px"><span class="btnL" id="anb">위험요인 분석</span></div>${['유기용제 증기·미스트 흡입', '국소배기 후드 흡입 불량', '얇은 장갑, 피부 접촉'].map(s => `<div class="row3 rk"><span class="cb"></span><span class="cb o ck" style="background:#4caf50;border-color:#4caf50;left:22px">✓</span>${s}</div>`).join('')}`;
  show('#pc1', A('n27', -.95), A('n27', 3.95), 'right', 'swoosh'); tap($('#pc1'), 670, 425, A('n27', .45)); press('#anb', A('n27', .45));
  tl.fromTo('.scan', { left: -120, autoAlpha: 1 }, { left: 380, autoAlpha: 1, duration: .6, repeat: 1, ease: 'none', immediateRender: false }, A('n27', .6)).set('.scan', { autoAlpha: 0 }, A('n27', 1.85)); sfx(A('n27', .6), 'rise', .6);
  tl.fromTo('.rk', { autoAlpha: 0, x: 30 }, { autoAlpha: 1, x: 0, duration: .3, stagger: .2, immediateRender: false }, A('n27', 1.75)); [2.5, 2.85, 3.2].forEach((x, i) => { tl.set($$('.ck')[i], { autoAlpha: 1 }, A('n27', x)); sfx(A('n27', x), 'click') });
  const RA = [['증기·미스트 흡입', 4, 4, '고위험', '#dc3c3d', 4.9], ['후드 흡입 불량', 4, 3, '고위험', '#dc3c3d', 6.0], ['장갑 피부 접촉', 3, 3, '중위험', '#fbb315', 6.9]];
  $('#pc2').innerHTML = `<h2><u>◉</u>위험성평가표 (공정별)</h2><div class="d">가능성과 중대성을 고르면 점수와 등급이 자동으로 나옵니다</div><div class="tb hd"><span></span><span>가능성</span><span>중대성</span><span>등급</span></div>${RA.map(r => `<div class="tb" style="border-top:3px solid #eef1f5;padding:32px 0"><span>${r[0]}</span><span class="se"><b class="v1">–</b></span><span class="se"><b class="v2">–</b></span><span class="gd o" style="position:relative;background:${r[4]};${r[4] === '#fbb315' ? 'color:#0b0b0b' : ''}">${r[1] * r[2]}점<br>${r[3]}</span></div>`).join('')}<div class="d" style="margin-top:26px;text-align:right">고위험 12–20 · 중위험 6–11 · 저위험 1–5</div>`;
  show('#pc2', A('n27', 3.9), A('n27', 9.0), 'fade'); RA.forEach((r, i) => { const t = A('n27', r[5]); tl.set($$('.v1')[i], { textContent: r[1] }, t).set($$('.v2')[i], { textContent: r[2] }, t + .35); sfx(t, 'click'); sfx(t + .35, 'click'); show($$('#pc2 .gd')[i], t + .65, null, 'pop', 'pop') });
  tap($('#pc2'), 455, 262, A('n27', 4.85));
  // control hierarchy
  const lad = $('#ladder'), RG = [['1', 'Eliminate / substitute', 11.53], ['2', 'Engineering', 13.55], ['3', 'Work rules', 15.2], ['4', 'PPE', 16.65]];
  RG.forEach((r, i) => { const d = el(`<div class="rung card" style="top:${60 + i * 206}px"><span class="n">${r[0]}</span>${r[1]}<span class="lit o"></span></div>`, lad), t = A('n27', r[2]); tl.fromTo(d, { x: 700 }, { x: 0, duration: .45, ease: 'power3.out', immediateRender: false }, A('n27', 9.3 + i * .16)); gsap.set(d, { x: 700 });
    tl.set(d.children[1], { autoAlpha: 1 }, t).to(d.children[0], { backgroundColor: '#16a34a', color: '#fff', duration: .15 }, t).to(d, { scale: 1.05, duration: .15, yoyo: true, repeat: 1 }, t); sfx(t, 'pop'); if (i < 3) tl.set(d.children[1], { autoAlpha: 0 }, A('n27', RG[i + 1][2])) });
  show('#ladder', A('n27', 9.05), A('n27', 18.7), 'fade', 'swoosh');
  // action plan
  $('#plan').innerHTML = `<h2 style="font-size:37px;font-weight:850;display:flex;gap:14px"><u style="text-decoration:none;color:#12a075">🛡</u>감소 대책 및 실행 계획서</h2><div style="display:grid;grid-template-columns:1fr 180px 160px;gap:12px;font-size:26px;font-weight:700;color:#64748b;margin:26px 0 6px"><span>대책</span><span>담당</span><span>기한</span></div>${[['후드 점검·보수', '설비팀', '1월 8일'], ['내화학 장갑 교체', '도장반', '1월 5일'], ['작업시간 조정·교육', '박안전', '1월 12일'], ['저독성 시너 검토', '구매팀', '1월 29일']].map((r, i) => `<div style="display:grid;grid-template-columns:1fr 180px 160px;gap:12px;align-items:center;height:158px;border-top:3px solid #eef1f5;font-size:33px;font-weight:800"><span class="pa">${r[0]}</span><span class="pb" style="background:#fffaeb;border-radius:14px;padding:18px 0;text-align:center;font-size:30px">${r[1]}</span><span class="pb" style="background:#fffaeb;border-radius:14px;padding:18px 0;text-align:center;font-size:30px">${r[2]}</span></div>`).join('')}`;
  show('#plan', A('n27', 18.7), A('n27', 21.95), 'fade'); tl.fromTo('.pa', { autoAlpha: 0, x: 40 }, { autoAlpha: 1, x: 0, duration: .25, stagger: .18, immediateRender: false }, A('n27', 18.85)).fromTo('.pb', { autoAlpha: 0, scale: .7 }, { autoAlpha: 1, scale: 1, duration: .25, stagger: .16, immediateRender: false }, A('n27', 19.35)); [0, 2, 4, 6].forEach(k => sfx(A('n27', 19.35 + k * .16), 'click'));
  // risk map
  const PIN = [['21.5%', '41%', 'R', 22.75], ['49.5%', '31%', 'R', 23.25], ['75%', '33%', 'Y', 24.35]];
  $('#pc3').innerHTML = `<h2>사업장 배치도 위험지도</h2><div class="map"><img src="../sara_stills/map_photo.png">${PIN.map((p, i) => `<div class="ring" style="left:${p[0]};top:${p[1]}"></div><div class="pin ${p[2]} o" style="left:${p[0]};top:${p[1]}">${i + 1}</div>`).join('')}</div>${[['R', '고위험', '분무 도장: 증기·미스트', '#fee2e2;color:#b91c1c'], ['R', '고위험', '국소배기: 후드 흡입 약함', '#fee2e2;color:#b91c1c'], ['Y', '중위험', '세척 작업: 얇은 장갑', '#fef3c7;color:#92400e']].map((r, i) => `<div class="li o" style="position:relative"><span class="n ${r[0]}">${i + 1}</span><span class="t" style="background:${r[3]}">${r[1]}</span>${r[2]}</div>`).join('')}`;
  show('#pc3', A('n27', 21.9), A('n28', -.65), 'fade'); PIN.forEach((p, i) => { const t = A('n27', p[3]); tl.fromTo($$('.pin')[i], { autoAlpha: 0, y: -160 }, { autoAlpha: 1, y: 0, duration: .32, ease: 'bounce.out', immediateRender: false }, t); sfx(t + .12, 'pop', 1.2); show($$('#pc3 .li')[i], t + .15, null, 'up');
    if (i < 2) for (let k = 0; k < 5; k++) tl.fromTo($$('.ring')[i], { autoAlpha: 1, scale: .6 }, { autoAlpha: 0, scale: 1.7, duration: .9, immediateRender: false }, t + .4 + k * .95) });
  tl.to([$$('#pc3 .li')[0], $$('#pc3 .li')[1]], { backgroundColor: '#fff1f1', duration: .25 }, A('n27', 24.9));
  // documents
  $('#pc4').innerHTML = `<h2>📋 위험성평가 실시계획서</h2><div class="d"></div>${[['사업장명', '㈜한길금속'], ['대표자', '김대표'], ['안전보건방침', '근로자의 생명과 건강을 최우선으로'], ['평가 조직', '박안전 외 4명']].map((r, i) => `<div style="font-size:26px;font-weight:700;color:#475569;margin:18px 0 8px">${r[0]}</div><div class="inp" style="border-color:#dfe6ec;background:#f9fbfd;font-weight:700" id="fi${i}"></div>`).join('')}<div style="text-align:center;margin-top:44px"><span class="btnL" id="mk" style="font-size:34px;padding:18px 40px">📄 완성 문서 만들기</span></div>`;
  show('#pc4', A('n28', -.45), A('n28', 2.45), 'right', 'swoosh'); [['㈜한길금속', 0], ['김대표', .4], ['근로자의 생명과 건강을 최우선으로', .7], ['박안전 외 4명', 1.35]].forEach(([s, a], i) => { type($('#fi' + i), s, A('n28', a), A('n28', a + (i === 2 ? .6 : .35))); sfx(A('n28', a), 'click', .7) });
  tap($('#pc4'), 410, 657, A('n28', 2.1)); press('#mk', A('n28', 2.1));
  const docs = $('#docs'), dp = (h, s) => el(`<div class="docp" style="${s}">${h}</div>`, docs), ln = n => [...Array(n)].map((_, i) => `<div style="height:14px;border-radius:7px;background:#e6eaf0;margin:16px 0;width:${[100, 92, 97, 70][i % 4]}%"></div>`).join('');
  const D3 = dp(`<div style="font-size:36px;font-weight:850;text-align:center;margin-bottom:36px">위험성평가 조직</div><div style="display:grid;place-items:center;gap:26px"><div style="background:#0b1f4b;color:#fff;border-radius:12px;padding:16px 40px;font-size:28px;font-weight:800">김대표</div><div style="background:#1d4ed8;color:#fff;border-radius:12px;padding:16px 40px;font-size:28px;font-weight:800">박안전</div></div><div style="margin-top:40px">${ln(10)}</div>`, 'left:170px;top:40px'),
    D2 = dp(`<div style="border:8px double #b8923a;height:100%;padding:40px 30px;text-align:center"><div style="font-size:42px;font-weight:900;margin-bottom:30px">안전보건방침</div>${ln(12)}</div>`, 'left:170px;top:40px'),
    D1 = dp(`<div class="apv"><div>담당</div><div>승인</div><div class="b">박안전</div><div class="b" id="apx"></div></div><div class="ttl">2027년<br>『위험성평가』 실시규정</div><div style="text-align:center;font-size:32px;font-weight:800;margin:90px 0 0">㈜한길금속</div><div style="margin-top:60px">${ln(4)}</div><svg id="apsv" width="170" height="110" viewBox="0 0 360 170" style="position:absolute;right:16px;top:66px"><path id="sg2" d="M60 60C90 30 110 40 96 84S70 130 92 120 140 60 150 70 138 118 160 106 196 60 206 76 190 124 214 112 250 84 300 74" fill="none" stroke="#1d4ed8" stroke-width="13" stroke-linecap="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/></svg>`, 'left:170px;top:40px');
  show('#docs', A('n28', 2.4), A('n29', -1.15), 'fade', 'whoosh'); tl.fromTo([D3, D2, D1], { y: 700, rotation: 0 }, { y: 0, duration: .5, ease: 'power3.out', stagger: .12, immediateRender: false }, A('n28', 2.4)).to(D3, { rotation: 11, x: 130, duration: .5, ease: 'back.out(1.4)' }, A('n28', 3.0)).to(D2, { rotation: 5, x: 65, duration: .5, ease: 'back.out(1.4)' }, A('n28', 3.0)); sfx(A('n28', 3.0), 'swish');
  const sb = el('<div class="o" style="left:579px;top:126px;z-index:5"><span class="btnL" style="font-size:25px;padding:9px 12px;border-radius:10px;white-space:nowrap;box-shadow:0 10px 26px rgba(0,0,0,.25)">✍️ 서명</span></div>', docs); show(sb, A('m28b', 2.2), A('m28b', 4.0), 'pop', 'pop'); tap(docs, 636, 160, A('m28b', 3.3));
  tl.to('#sg2', { strokeDashoffset: 0, duration: .7, ease: 'power1.inOut' }, A('m28b', 3.7)); sfx(A('m28b', 3.7), 'swish'); sfx(A('m28b', 4.45), 'chime');

  // ------------------------------------------------ ending
  show('#lgH', A('n29', 2.6), A('n29', 5.4), 'pop', 'pop'); show('#lgS', A('n29', 5.6), A('n29', 8.7), 'pop', 'pop'); show('#end', A('n29', 8.8), A('n30', -.13), 'right', 'swoosh');
  tl.fromTo('#end', { autoAlpha: 0, x: 160 }, { autoAlpha: 1, x: 0, duration: .6, ease: 'power3.out', immediateRender: false }, A('n30', 4.1)); sfx(A('n30', 4.0), 'chime');
  // things that enter later than the card they sit on start hidden
  gsap.set(['.hz', '.rk', '.ar', '#m1', '#m2', '#m3', '.pa', '.pb'], { autoAlpha: 0 }); gsap.set('#mxg .c', { scale: 0 }); gsap.set('#cf', { opacity: 0 }); gsap.set('.docp', { y: 760 });
  if (T.v) await (await import('../../shorts/src/vertical.js')).default({ T, S, A, tl, el, $, $$, show, sfx, type, tap });
  tl.set({}, {}, T.total);

  window.seek = t => { tl.time(t, false) };
  const kids = tl.getChildren(false).map(c => [c.startTime(), c.endTime()]); window.moved = (a, b) => kids.some(k => k[0] <= b + .002 && k[1] >= a - .002); window.SFX = SFX.sort((a, b) => a.t - b.t); window.TOTAL = T.total;
  // the font has no check mark: draw it
  { const w = document.createTreeWalker($('#stage'), NodeFilter.SHOW_TEXT), N = []; while (w.nextNode()) if (w.currentNode.data.includes('✓')) N.push(w.currentNode);
    for (const n of N) { const h = document.createElement('i'); h.style.cssText = 'font-style:normal'; h.innerHTML = n.data.replace(/✓/g, '<svg viewBox="0 0 24 24" width=".8em" height=".8em" style="vertical-align:-.06em"><path d="M3.5 12.8L9.5 19L20.5 5.5" fill="none" stroke="currentColor" stroke-width="4.4" stroke-linecap="round" stroke-linejoin="round"/></svg>'); n.replaceWith(h) } }
  for (const w of [300, 400, 700, 800]) if (!(await document.fonts.load(w + ' 30px NanumSquareOTF', '가A')).length) throw new Error('font ' + w); await document.fonts.ready; await Promise.all($$('img').map(i => i.decode().catch(() => { throw new Error('image ' + i.src) })));
  // captions must fit on one line (two in a vertical edit)
  $$('.cap').forEach(c => { c.style.visibility = 'visible'; if (T.v ? c.firstChild.offsetHeight > 150 : c.firstChild.offsetWidth > 1890) console.log('WIDE CAPTION', c.firstChild.offsetWidth, c.textContent); c.style.visibility = 'hidden' });
  tl.time(.001); tl.time(0);
})();
