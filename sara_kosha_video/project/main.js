/* SARA AI × 2027 상생협력사업 — deterministic motion timeline.
   window.seek(t) renders the exact frame for time t (seconds). */
(function () {
  const T = window.TIMING, SC = T.scenes, TOTAL = T.total, M = T.map;
  const key = i => (typeof i === 'number' ? 's' + i : i);
  const st = i => M[key(i)].start, en = i => M[key(i)].end, n0 = i => M[key(i)].n0;
  const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
  const SFX = []; const fx = (t, type, vol = 1) => SFX.push({ t: +t.toFixed(3), type, vol });
  window.SFX = SFX; window.DURATION = TOTAL;

  // seeded RNG
  let seed = 20270101;
  const rnd = () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };

  const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  const eOut = gsap.parseEase('power3.out'), eIO = gsap.parseEase('power2.inOut'), eOut2 = gsap.parseEase('power2.out');
  const prog = (t, t0, d, e = eOut) => e(clamp((t - t0) / d));

  /* ---------------- dynamic DOM ---------------- */
  // dust (S1)
  const dust = $('#dust'); const dusts = [];
  for (let i = 0; i < 46; i++) { const d = document.createElement('div'); d.className = 'dust';
    const sz = 2 + rnd() * 4; d.style.width = d.style.height = sz + 'px';
    dusts.push({ el: d, x: rnd() * 1920, y: rnd() * 1080, v: 8 + rnd() * 26, a: .12 + rnd() * .35, ph: rnd() * 6.28 }); dust.appendChild(d); }
  // particles (S6)
  const pts = $('#pts'); const parts = [];
  const pcol = ['#E5484D', '#FF6A3D', '#F0883E', '#FFB020', '#E5484D'];
  for (let i = 0; i < 90; i++) { const p = document.createElement('div'); p.className = 'pt';
    const sz = 6 + rnd() * 14; p.style.width = p.style.height = sz + 'px'; p.style.background = pcol[i % 5];
    const x = 690 + rnd() * 540, y = 360 + rnd() * 250; p.style.left = x + 'px'; p.style.top = y + 'px';
    parts.push({ el: p, dx: (rnd() - .35) * 520, dy: -120 - rnd() * 420, r: (rnd() - .5) * 540, d: .9 + rnd() * .7, dl: rnd() * .4 }); pts.appendChild(p); }
  // waveform (S7)
  const wave = $('#wave'); const bars = [];
  for (let i = 0; i < 26; i++) { const b = document.createElement('b'); wave.appendChild(b); bars.push(b); }
  // risk grid (S8)
  const grid = $('#grid'); const cells = [];
  for (let r = 5; r >= 1; r--) for (let c = 1; c <= 5; c++) { const i = document.createElement('i'); const v = r * c;
    i.style.background = v >= 12 ? '#F8B4B4' : v >= 8 ? '#FFD8A8' : v >= 4 ? '#FFF1B8' : '#CDEFD6';
    if (r === 3 && c === 4) { i.id = 'hotcell'; } grid.appendChild(i); cells.push(i); }
  // loop nodes (S9)
  const CX = 960, CY = 575, R = 340; const NODES = [
    { a: -90, t: 'TBM 음성 기록', i: 'mic', lp: 'top' }, { a: -18, t: '위험요인 자동 수집', i: 'triangle-alert', lp: 'right' },
    { a: 54, t: '관리자 확인·선별', i: 'user-check', lp: 'bottom' }, { a: 126, t: 'AI 위험성평가', i: 'brain-circuit', lp: 'bottom' },
    { a: 198, t: '개선활동 관리', i: 'wrench', lp: 'left' }];
  const lnodes = $('#lnodes');
  NODES.forEach((n, k) => { const rad = n.a * Math.PI / 180; n.x = CX + R * Math.cos(rad); n.y = CY + R * Math.sin(rad);
    const el = document.createElement('div'); el.className = 'abs'; el.style.left = (n.x - 69) + 'px'; el.style.top = (n.y - 69) + 'px'; el.style.width = '138px'; el.style.height = '138px'; el.style.opacity = 0; el.id = 'ln' + k;
    el.innerHTML = `<div class="c" style="position:relative;width:138px;height:138px;border-radius:50%;background:#fff;display:flex;align-items:center;justify-content:center;color:#1E63D6;box-shadow:0 0 0 10px rgba(255,255,255,.08)"><div class="gl" style="position:absolute;inset:0;border-radius:50%;background:linear-gradient(135deg,#1E63D6,#12A89D 55%,#3DB54A);opacity:0;box-shadow:0 0 50px rgba(61,181,74,.6)"></div><i class="ic" data-i="${n.i}" style="position:relative;width:62px;height:62px"></i></div>`;
    const lab = document.createElement('div'); lab.textContent = n.t; lab.style.cssText = 'position:absolute;font-size:31px;font-weight:800;color:#fff;white-space:nowrap;';
    if (n.lp === 'top') { lab.style.left = '69px'; lab.style.bottom = '160px'; lab.style.transform = 'translateX(-50%)'; }
    if (n.lp === 'bottom') { lab.style.left = '69px'; lab.style.top = '160px'; lab.style.transform = 'translateX(-50%)'; }
    if (n.lp === 'right') { lab.style.left = '164px'; lab.style.top = '69px'; lab.style.transform = 'translateY(-50%)'; }
    if (n.lp === 'left') { lab.style.right = '164px'; lab.style.top = '69px'; lab.style.transform = 'translateY(-50%)'; }
    el.appendChild(lab); lnodes.appendChild(el); n.el = el; n.gl = el.querySelector('.gl'); n.ic = el.querySelector('.ic'); });

  // HealSE network background (S18)
  const netSvg = $('#net'); const NN = []; const NL = [];
  for (let i = 0; i < 46; i++) { const c = document.createElementNS('http://www.w3.org/2000/svg', 'circle'); c.setAttribute('r', (1.6 + rnd() * 2.6).toFixed(1)); c.setAttribute('fill', '#5FD0EA');
    NN.push({ el: c, x: 60 + rnd() * 1800, y: 40 + rnd() * 1000, ax: 20 + rnd() * 40, ay: 15 + rnd() * 35, p: rnd() * 6.28, q: rnd() * 6.28, o: .25 + rnd() * .5 }); }
  for (let i = 0; i < 170; i++) { const l = document.createElementNS('http://www.w3.org/2000/svg', 'line'); l.setAttribute('stroke', '#4FC3E0'); l.setAttribute('stroke-width', '1'); netSvg.appendChild(l); NL.push(l); }
  NN.forEach(n => netSvg.appendChild(n.el));

  /* ---------------- timeline ---------------- */
  gsap.set('#wipe', { skewX: -14, xPercent: -130 });
  SC.forEach((s, k) => { $('#' + s.id).style.zIndex = k + 1; });
  const tl = gsap.timeline({ paused: true, defaults: { ease: 'power3.out', duration: .7 } });
  const inUp = (sel, t, o = {}) => tl.fromTo(sel, { autoAlpha: 0, y: o.y ?? 40, x: o.x ?? 0, scale: o.s ?? 1 }, { autoAlpha: 1, y: 0, x: 0, scale: 1, duration: o.d ?? .7, ease: o.e ?? 'power3.out', stagger: o.st ?? 0 }, t);
  const pop = (sel, t, o = {}) => tl.fromTo(sel, { autoAlpha: 0, scale: o.s ?? .6 }, { autoAlpha: 1, scale: 1, duration: o.d ?? .55, ease: 'back.out(1.8)', stagger: o.st ?? 0 }, t);

  // --- scene switching (in narration order)
  const MODE = { s17: 'fade', s2: 'fade', s7: 'wipe', s8: 'fade', s9: 'wipe', s1: 'fade', s15: 'wipe', s10: 'fade', s11: 'fade', s12: 'wipe', s13: 'fade', s16: 'fade', s18: 'fade' };
  tl.set('#' + SC[0].id, { autoAlpha: 1 }, 0);
  tl.set('#fadeblack', { autoAlpha: 0 }, 0);
  for (let k = 1; k < SC.length; k++) {
    const t = SC[k].start, prev = '#' + SC[k - 1].id, cur = '#' + SC[k].id;
    if (MODE[SC[k].id] === 'fade') {
      tl.fromTo(cur, { autoAlpha: 0 }, { autoAlpha: 1, duration: .6, ease: 'power1.inOut' }, t - .3);
      tl.set(prev, { autoAlpha: 0 }, t + .31); fx(t - .3, 'swoosh', .45);
    } else {
      tl.fromTo('#wipe', { xPercent: -130, autoAlpha: 1 }, { xPercent: -22, duration: .5, ease: 'power2.in', immediateRender: false }, t - .55);
      tl.set(prev, { autoAlpha: 0 }, t); tl.set(cur, { autoAlpha: 1 }, t);
      tl.to('#wipe', { xPercent: 65, duration: .6, ease: 'power2.out' }, t + .05);
      tl.set('#wipe', { autoAlpha: 0 }, t + .66); fx(t - .55, 'whoosh', .8);
    }
  }
  // chrome
  tl.fromTo('#chapter', { autoAlpha: 0, y: -20 }, { autoAlpha: 1, y: 0, duration: .5 }, st(2) + .6);
  tl.to('#chapter', { autoAlpha: 0, y: -20, duration: .3, ease: 'power2.in' }, st(16) - .2);
  tl.fromTo('#bug', { autoAlpha: 0, y: -20 }, { autoAlpha: 1, y: 0, duration: .5 }, st(2) + .7);
  tl.to('#bug', { autoAlpha: 0, duration: .3 }, st(16) - .2);

  /* S6 — OPENING: SARA AI logo (by 주식회사 힐스) */
  { const b = n0(6);
    tl.fromTo('#s6logo .ll', { scale: 0, transformOrigin: '470px 150px' }, { scale: 1, duration: .7, ease: 'back.out(2)' }, .05); fx(.05, 'sprout', .7);
    tl.fromTo('#s6logo .lw', { clipPath: 'inset(0% 100% 0% 0%)' }, { clipPath: 'inset(0% 0% 0% 0%)', duration: .9, ease: 'power3.inOut' }, .2); fx(.2, 'whoosh', .5);
    tl.fromTo('#s6logo .lf', { autoAlpha: 0, scale: .3, transformOrigin: '1045px 160px' }, { autoAlpha: 1, scale: 1, duration: .6, ease: 'back.out(2)' }, .95);
    inUp('#s6en', 1.05, { y: 20, d: .6 });
    tl.fromTo('#s6slo', { autoAlpha: 0, y: 20 }, { autoAlpha: 1, y: 0, duration: .6 }, 1.25);
    tl.fromTo('#s6slo .ln', { scaleX: 0 }, { scaleX: 1, duration: .6 }, 1.4);
    inUp('#s6by', b + .1, { y: 20, d: .7 });
    tl.fromTo('#s6co', { autoAlpha: 0, scale: .8 }, { autoAlpha: 1, scale: 1, duration: .55, ease: 'back.out(1.7)' }, b + 1.9); fx(b + 1.9, 'pop', .6);
    tl.to('#s6logo', { scale: 1.03, duration: .25, yoyo: true, repeat: 1, ease: 'power2.out' }, b + 3.8); fx(b + 3.8, 'chime', .7);
  }
  /* S17 — 위험이 사라지다 */
  { const b = n0(17);
    tl.fromTo('#riskw', { autoAlpha: 0, scale: 1.25 }, { autoAlpha: 1, scale: 1, duration: .4, ease: 'power3.out' }, st(17) + .2); fx(st(17) + .2, 'impact', .55);
    tl.to('#riskw', { autoAlpha: 0, scale: 1.06, filter: 'blur(16px)', duration: .6, ease: 'power2.in' }, b + .62);
    parts.forEach(p => {
      tl.fromTo(p.el, { opacity: 1, x: 0, y: 0, rotation: 0, scale: 1 }, { opacity: 0, x: p.dx, y: p.dy, rotation: p.r, scale: .3, duration: p.d, ease: 'power2.out', immediateRender: false }, b + .62 + p.dl);
      tl.set(p.el, { opacity: 0 }, 0);
    });
    fx(b + .58, 'dissolve', .9);
    tl.fromTo('#s17leaf', { scale: 0, transformOrigin: '50% 100%' }, { scale: 1, duration: .7, ease: 'back.out(2)' }, b + 1.1); fx(b + 1.1, 'sprout', .8);
    tl.fromTo('#s17slo', { autoAlpha: 0, y: 20 }, { autoAlpha: 1, y: 0, duration: .6 }, b + 1.4);
    tl.fromTo('#s17slo .ln', { scaleX: 0 }, { scaleX: 1, duration: .6 }, b + 1.55);
  }
  /* S2 — PROBLEM */
  { const b = n0(2);
    inUp('#s2 .head', st(2) + .3, { y: 20 });
    inUp('#bx1', b - .05, { y: 60 }); fx(b, 'pop', .5);
    inUp('#bx2', b + 2.35, { y: 60 }); fx(b + 2.4, 'pop', .5);
    tl.fromTo('#sp1 .dash', { scaleX: 0, transformOrigin: 'left center' }, { scaleX: 1, duration: .35, ease: 'power2.out' }, b + 2.55);
    pop('#sp1 .x', b + 2.8, { s: .2 }); fx(b + 2.8, 'buzz', .6);
    pop('#tg1', b + 3.0, { s: .5 });
    inUp('#bx3', b + 4.15, { y: 60 }); fx(b + 4.2, 'pop', .5);
    tl.fromTo('#sp2 .dash', { scaleX: 0, transformOrigin: 'left center' }, { scaleX: 1, duration: .35, ease: 'power2.out' }, b + 4.4);
    pop('#sp2 .x', b + 4.6, { s: .2 }); fx(b + 4.6, 'buzz', .6);
    pop('#tg2', b + 4.8, { s: .5 });
    inUp('#s2 .b1', b + 6.25, { y: 30 });
    tl.fromTo('#s2 .b2', { autoAlpha: 0, y: -110 }, { autoAlpha: 1, y: 0, duration: .5, ease: 'power4.in' }, b + 9.15);
    fx(b + 9.65, 'impact', 1.0);
    tl.to(['#bx1', '#bx2', '#bx3', '#sp1', '#sp2', '#tg1', '#tg2', '#s2 .b1'], { y: 8, duration: .06, yoyo: true, repeat: 5, ease: 'none' }, b + 9.65);
  }
  /* S7 — TBM */
  { const b = n0(7);
    inUp('#s7photo', st(7) + .15, { x: -50, y: 0, d: .9 });
    inUp('#phone', st(7) + .3, { y: 80, d: 1.0 });
    inUp('#s7 .rp .kicker', b - .1, { y: 20 }); inUp('#s7 .rp .h1', b + .1, { y: 30 });
    inUp('#s7 .rp .sub', b + 4.1, { y: 20 });
    tl.fromTo('#finger', { autoAlpha: 0, scale: 1.5 }, { autoAlpha: 1, scale: 1, duration: .4 }, b + 5.2);
    tl.to('#finger', { scale: .8, duration: .12, yoyo: true, repeat: 1, ease: 'power2.inOut' }, b + 5.75); fx(b + 5.8, 'tap', .9);
    tl.fromTo('#rip', { autoAlpha: .9, scale: 0 }, { autoAlpha: 0, scale: 14, duration: .7, ease: 'power2.out' }, b + 5.82);
    tl.to('#tbmbtn', { scale: .96, duration: .1, yoyo: true, repeat: 1 }, b + 5.8);
    tl.to('#finger', { autoAlpha: 0, duration: .3 }, b + 6.15);
    tl.to('#stA', { autoAlpha: 0, x: -40, duration: .4, ease: 'power2.in' }, b + 6.2);
    tl.fromTo('#stB', { autoAlpha: 0, x: 40 }, { autoAlpha: 1, x: 0, duration: .5 }, b + 6.45);
    inUp('#bb1', b + 7.0, { y: 24, d: .5 }); inUp('#bb2', b + 8.55, { y: 24, d: .5 }); inUp('#bb3', b + 10.0, { y: 24, d: .5 });
    inUp('#s7flow .fnode,#s7flow .farr', b + 9.9, { y: 16, st: .18, d: .5 });
    tl.to('#s7 mark', { backgroundColor: 'rgba(255,190,50,.55)', duration: .4, stagger: .25, ease: 'power1.out' }, b + 12.6);
    inUp('#s7ht', b + 12.6, { y: 15 });
    $$('#s7 .hz').forEach((el, k) => { inUp(el, b + 12.85 + k * .45, { x: 50, y: 0, d: .6 }); fx(b + 12.85 + k * .45, 'pop', .55);
      pop(el.querySelector('.ok'), b + 13.25 + k * .45, { s: .3 }); });
  }
  /* S8 — MANAGE */
  { const b = n0(8);
    inUp('#s8 .steps', st(8) + .2, { y: 20 });
    inUp('#win', st(8) + .25, { y: 50, d: .9 });
    tl.fromTo('#cur', { autoAlpha: 0, x: 1050, y: 900 }, { autoAlpha: 1, x: 1000, y: 860, duration: .3 }, b + 2.0);
    tl.to('#cur', { x: 427, y: 590, duration: .7, ease: 'power2.inOut' }, b + 2.3);
    const pick = (id, t) => {
      tl.to('#cur', { scale: .85, duration: .08, yoyo: true, repeat: 1 }, t); fx(t, 'click', .8);
      tl.to(id + ' .cb', { backgroundColor: '#12A89D', borderColor: '#12A89D', duration: .15 }, t + .05);
      tl.to(id + ' .cb .ic', { opacity: 1, duration: .15 }, t + .05);
      tl.to(id + ' .trhl', { opacity: 1, duration: .3 }, t + .05);
      tl.to(id + ' .star', { color: '#F5A524', duration: .2 }, t + .1);
      tl.fromTo(id + ' .star', { scale: 1 }, { scale: 1.35, duration: .15, yoyo: true, repeat: 1, immediateRender: false }, t + .1);
    };
    pick('#tr1', b + 3.0);
    tl.to('#cur', { y: 662, duration: .4, ease: 'power2.inOut' }, b + 3.25);
    pick('#tr2', b + 3.75);
    tl.to('#cur', { autoAlpha: 0, duration: .3 }, b + 4.6);
    tl.to('#stp2', { backgroundColor: '#E3E9F2', color: '#8A97AD', duration: .4 }, b + 5.6);
    tl.to('#stp3', { backgroundColor: '#0F1E3D', color: '#fff', duration: .4 }, b + 5.6);
    tl.fromTo('#aip', { autoAlpha: 0, x: 140 }, { autoAlpha: 1, x: 0, duration: .8, ease: 'expo.out' }, b + 5.8); fx(b + 5.8, 'whoosh', .6);
    tl.fromTo('#grid i', { scale: 0 }, { scale: 1, duration: .3, stagger: { each: .015, from: 'start' }, ease: 'back.out(2)' }, b + 6.2);
    tl.fromTo('#hotcell', { boxShadow: '0 0 0 0px rgba(229,72,77,0)' }, { boxShadow: '0 0 0 5px rgba(229,72,77,1)', backgroundColor: '#E5484D', duration: .35 }, b + 6.9); fx(b + 6.9, 'pop', .6);
    tl.fromTo('#aip .score', { autoAlpha: 0, x: 20 }, { autoAlpha: 1, x: 0, duration: .5 }, b + 7.0);
    inUp('#aip .ms', b + 8.3, { y: 15, st: .35, d: .5 });
    inUp('#trk', b + 9.1, { y: 20, d: .5 });
    tl.fromTo('#pbb', { width: 0 }, { width: '100%', duration: 1.4, ease: 'power1.inOut' }, b + 9.4); fx(b + 9.4, 'rise', .4);
    inUp('#done', b + 10.85, { y: 10, d: .4 }); fx(b + 10.85, 'ding', .8);
    tl.set('#aip .score', { autoAlpha: 0 }, 0);
  }
  /* S9 — LOOP */
  { const b = n0(9);
    inUp('#s9 .topt', b - .2, { y: 20 });
    tl.fromTo('#ring9', { attr: { 'stroke-dashoffset': 2136.3 } }, { attr: { 'stroke-dashoffset': 0 }, duration: 2.2, ease: 'power2.inOut' }, b + .0);
    NODES.forEach((n, k) => { tl.fromTo(n.el, { autoAlpha: 0, scale: .5 }, { autoAlpha: 1, scale: 1, duration: .55, ease: 'back.out(1.8)' }, b + .25 + k * .4); fx(b + .25 + k * .4, 'pop', .4); });
    tl.fromTo('#gdot', { opacity: 0 }, { opacity: 1, duration: .4 }, b + 2.4);
    tl.fromTo('#ctr9', { autoAlpha: 0, scale: .85 }, { autoAlpha: 1, scale: 1, duration: .8, ease: 'back.out(1.5)' }, b + 6.95); fx(b + 6.95, 'chime', .8);
  }
  /* S10 — REQUIREMENTS */
  { const b = n0(10);
    inUp('#s10 .kicker', b - .2, { y: 20 }); inUp('#s10 .h1', b, { y: 30 });
    inUp('.req .L', b + 2.2, { x: -40, y: 0, st: .18, d: .6 }); fx(b + 2.2, 'swoosh', .4);
    const tk = [5.5, 10.25, 14.45, 19.25];
    ['#rq1', '#rq2', '#rq3', '#rq4'].forEach((id, k) => { const t = b + tk[k];
      tl.fromTo(id + ' .A', { autoAlpha: 0, x: -20 }, { autoAlpha: 1, x: 0, duration: .4 }, t);
      tl.fromTo(id + ' .R', { autoAlpha: 0, x: 50 }, { autoAlpha: 1, x: 0, duration: .7 }, t + .15);
      tl.fromTo(id + ' .ck', { scale: 0 }, { scale: 1, duration: .5, ease: 'back.out(2.2)' }, t + .55); fx(t + .55, 'ding', .65);
      tl.to(id + ' .L', { backgroundColor: '#DFF3EA', duration: .4 }, t + .5);
    });
    tl.to('.req .ck', { scale: 1.18, duration: .2, yoyo: true, repeat: 1, stagger: .12 }, b + 24.0);
  }
  /* S11 — EVIDENCE */
  { const b = n0(11);
    inUp('#s11 .kicker', st(11) + .3, { y: 20 }); inUp('#s11 .h1', st(11) + .45, { y: 30 });
    inUp('#ev1', b + .1, { y: 50 }); inUp('#ev2', b + .3, { y: 50 }); inUp('#ev3', b + .5, { y: 50 }); fx(b + .1, 'swoosh', .4);
    const hs = [30, 44, 52, 66, 80, 96, 116];
    $$('#mch b').forEach((el, k) => tl.fromTo(el, { height: 0 }, { height: hs[k], duration: .5, ease: 'power2.out' }, b + 1.1 + k * .09));
    pop('#ev3 .auto', b + 1.6); fx(b + 1.6, 'pop', .5);
    tl.to('#ev3', { y: -12, duration: .5, ease: 'power2.out' }, b + 1.2);
    inUp('#stamp', b + 3.55, { y: 10, s: 1.2 }); fx(b + 3.55, 'ding', .8);
  }
  /* S12 — HUMAN */
  { const b = n0(12);
    inUp('#s12k', b - .1, { y: 20 }); inUp('#s12q', b + .15, { y: 30, d: .8 });
    const hf = $$('#s12 .hf'), ha = $$('#s12 .harr');
    inUp(hf[0], b + 3.6, { y: 15, d: .5 }); inUp(ha[0], b + 3.95, { x: -10, y: 0, d: .4 });
    inUp(hf[1], b + 4.2, { y: 15, d: .5 }); fx(b + 4.2, 'pop', .5); inUp(ha[1], b + 4.7, { x: -10, y: 0, d: .4 });
    inUp(hf[2], b + 5.0, { y: 15, d: .5 });
    inUp('#s12b', b + 7.6, { y: 40, d: .9 }); fx(b + 7.6, 'swoosh', .5);
    inUp('#s12c', b + 11.0, { y: 25, d: .8 }); fx(b + 11.0, 'chime', .6);
  }
  /* S1 — 2027 OPPORTUNITY */
  { const b = n0(1);
    tl.fromTo('#s1 .year', { autoAlpha: 0, y: 70, scale: .96 }, { autoAlpha: 1, y: 0, scale: 1, duration: 1.1, ease: 'expo.out' }, b - .1); fx(b - .15, 'whoosh', .6);
    inUp('#s1 .line .w', b + 2.1, { y: 50, st: .2, d: .6 });
    inUp('#s1 .chip', b + 5.4, { y: 20 });
    inUp('#s1 .badge', b + 8.0, { y: 20 }); fx(b + 8.0, 'pop', .5);
    tl.fromTo('#s1 .ring', { autoAlpha: 0, scale: .85 }, { autoAlpha: 1, scale: 1, duration: .8, ease: 'back.out(1.4)' }, b + 10.6);
    tl.fromTo('#s1arc', { attr: { 'stroke-dashoffset': 1646.2 } }, { attr: { 'stroke-dashoffset': 329.2 }, duration: 1.7, ease: 'power2.out' }, b + 10.9);
    fx(b + 10.9, 'rise', .7); fx(b + 12.55, 'impact', .9);
    tl.to('#s1 .ring .num', { scale: 1.08, duration: .18, yoyo: true, repeat: 1, ease: 'power2.out' }, b + 12.55);
  }
  /* S15 — PROGRAM SUMMARY */
  { const b = n0(15);
    inUp('#s15 .kicker', st(15) + .3, { y: 20 }); inUp('#s15 .h1', st(15) + .45, { y: 30 });
    inUp('#pc1', b - .1, { y: 50 }); fx(b - .1, 'pop', .55);
    inUp('#pc2', b + 2.7, { y: 50 }); fx(b + 2.7, 'pop', .55);
    inUp('#pc3', b + 5.45, { y: 50 }); fx(b + 5.45, 'pop', .55);
    inUp('#ty1', b + 5.9, { x: -20, y: 0, d: .5 }); inUp('#ty2', b + 7.1, { x: -20, y: 0, d: .5 });
    tl.to(['#ty1', '#ty2'], { backgroundColor: '#DFF3EA', duration: .35, stagger: .2 }, b + 8.75); fx(b + 8.75, 'ding', .7);
    tl.to('#pc3', { y: -12, duration: .5, ease: 'power2.out' }, b + 8.75);
  }
  /* S13 — CTA */
  { const b = n0(13);
    inUp('#s13 .kicker', st(13) + .3, { y: 20 });
    tl.fromTo('#s13f', { width: 0 }, { width: '100%', duration: 2.2, ease: 'power2.inOut' }, b + .2); fx(b + .2, 'rise', .45);
    pop('#s13d2', b + 2.35); inUp('#s13t2', b + 2.4, { y: 10 }); fx(b + 2.35, 'pop', .6);
    inUp('#s13a', b + 4.0, { y: 40, d: .8 }); inUp('#s13b', b + 6.6, { y: 40, d: .8 }); fx(b + 6.6, 'swoosh', .5);
    inUp('#s13ph', st(13) + .35, { y: 120, d: 1.1 });
    tl.fromTo('#s13u', { autoAlpha: 0, scale: .8 }, { autoAlpha: 1, scale: 1, duration: .6, ease: 'back.out(1.7)' }, b + 8.4); fx(b + 8.4, 'chime', .8);
  }
  /* S16 — OUTRO: ownership & contact */
  { const b = n0(16);
    tl.fromTo('#s16logo', { autoAlpha: 0, scale: .94 }, { autoAlpha: 1, scale: 1, duration: 1.0, ease: 'power3.out' }, st(16) + .2);
    inUp('#s16tag', b + .1, { y: 20 });
    tl.fromTo('#s16hr', { scaleX: 0 }, { scaleX: 1, duration: .7, ease: 'power2.inOut' }, b + 2.4);
    inUp('#s16own', b + 3.6, { y: 25, d: .8 }); fx(b + 3.6, 'chime', .7);
    inUp('#s16ct .cp', b + 4.6, { y: 20, st: .25, d: .55 }); fx(b + 4.6, 'pop', .45); fx(b + 4.85, 'pop', .45); fx(b + 5.1, 'pop', .45);
    inUp('#s16cp', b + 5.7, { y: 10 }); inUp('#s16fine', b + 6.1, { y: 10 });
  }
  /* S18 — HealSE sign-off: homepage hero message */
  { const b = st(18);
    tl.fromTo('#net', { autoAlpha: 0 }, { autoAlpha: 1, duration: 1.2, ease: 'power1.inOut' }, b);
    inUp('#s18eb', b + .35, { y: 20, d: .6 });
    inUp('#s18h1', b + .55, { y: 50, d: .9, e: 'expo.out' }); fx(b + .55, 'whoosh', .45);
    inUp('#s18h2', b + .95, { y: 50, d: .9, e: 'expo.out' });
    tl.fromTo('#s18coin', { autoAlpha: 0, scale: .82, rotation: -12 }, { autoAlpha: 1, scale: 1, rotation: 0, duration: 1.1, ease: 'expo.out' }, b + .8);
    inUp('#s18a', b + 1.6, { y: 25, d: .7 });
    tl.fromTo('#s18btn', { autoAlpha: 0, scale: .85 }, { autoAlpha: 1, scale: 1, duration: .55, ease: 'back.out(1.7)' }, b + 2.2); fx(b + 2.2, 'pop', .55);
    inUp('#s18url', b + 2.45, { x: -20, y: 0, d: .6 });
    inUp('#s18cov', b + 3.0, { y: 25, d: .8 }); fx(b + 3.0, 'chime', .75);
    inUp('#s18ko', b + 3.5, { y: 10, d: .6 });
  }
  tl.to({}, { duration: .01 }, TOTAL);

  /* ---------------- procedural layer ---------------- */
  const kb = (sel, i, s0 = 1.1, s1 = 1.0, dx = 0) => { const el = $(sel); const p = clamp((tNow - st(i)) / (en(i) - st(i)));
    el.style.transform = `translateX(${dx * p}px) scale(${s0 + (s1 - s0) * p})`; };
  let tNow = 0;
  const setTxt = (el, v) => { if (el._v !== v) { el.textContent = v; el._v = v; } };
  const num = (sel, t, t0, d, to) => setTxt($(sel), String(Math.round(prog(t, t0, d, eOut2) * to)));
  const chEls = ['#ch1', '#ch2', '#ch3', '#ch4'].map(s => $(s));
  function ambient(t) {
    tNow = t;
    // Ken Burns
    kb('#s1 .bgimg', 1, 1.12, 1.0, -30); kb('#s2 .bgimg', 2, 1.0, 1.1, 20); kb('#s12 .bgimg', 12, 1.12, 1.0, 25); kb('#s7photo .bgimg', 7, 1.12, 1.0, 0);
    // dust
    if (t > st(1) - 1 && t < en(1) + 1) dusts.forEach(d => { const y = ((d.y - d.v * t) % 1080 + 1080) % 1080; const x = d.x + Math.sin(t * .6 + d.ph) * 14;
      d.el.style.transform = `translate(${x}px,${y}px)`; d.el.style.opacity = d.a * (.6 + .4 * Math.sin(t * 1.3 + d.ph)); });
    // S1 counter
    num('#s1num', t, n0(1) + 10.9, 1.7, 80);
    // S7 timer + waveform
    const rs = n0(7) + 6.45; const el = Math.max(0, t - rs) + 2;
    setTxt($('#tmr'), '00:' + String(Math.floor(el)).padStart(2, '0'));
    if (t > st(7) && t < en(7) + .5) { const act = t > rs ? 1 : 0;
      bars.forEach((b, k) => { const v = act ? (.25 + .75 * Math.abs(Math.sin(t * 7.3 + k * .9) * Math.sin(t * 3.1 + k * 1.7) + .25 * Math.sin(t * 13 + k))) : .1; b.style.height = (10 + 86 * clamp(v)) + 'px'; }); }
    // S8 KPIs
    const k0 = n0(8) + .1; num('#kv1', t, k0, 1.2, 12); num('#kv2', t, k0 + .15, 1.2, 27); num('#kv3', t, k0 + .3, 1.2, 18); num('#kv4', t, k0 + .45, 1.2, 9);
    $('#kb3').style.width = (prog(t, k0 + .3, 1.2, eOut2) * 66.7) + '%';
    // S9 traveling dot + node glow
    if (t > st(9) - .5 && t < en(9) + .5) { const t9 = n0(9) + 2.4; const ang = -90 + Math.max(0, t - t9) * 90; const rad = ang * Math.PI / 180;
      const g = $('#gdot'); g.setAttribute('cx', CX + R * Math.cos(rad)); g.setAttribute('cy', CY + R * Math.sin(rad));
      NODES.forEach(n => { let dA = ((ang - n.a) % 360 + 360) % 360; const inten = t > t9 ? clamp(1 - dA / 70) : 0; // glows after the dot passes
        n.gl.style.opacity = inten; n.ic.style.color = inten > .45 ? '#fff' : '#1E63D6'; }); }
    // S13 button pulse
    if (t > st(13) && t < en(13) + .5) { const ph = (t * 1.1) % 1; $('#s13btn').style.boxShadow = `0 0 0 ${ph * 22}px rgba(61,181,74,${.45 * (1 - ph)})`; }
    // S18 network drift
    if (t > st(18) - .5) { const P = NN.map(n => [n.x + n.ax * Math.sin(t * .18 + n.p), n.y + n.ay * Math.cos(t * .14 + n.q)]);
      NN.forEach((n, i) => { n.el.setAttribute('cx', P[i][0].toFixed(1)); n.el.setAttribute('cy', P[i][1].toFixed(1)); n.el.setAttribute('opacity', (n.o * (.75 + .25 * Math.sin(t * 1.1 + n.p))).toFixed(2)); });
      let k = 0;
      for (let a = 0; a < P.length && k < NL.length; a++) for (let c = a + 1; c < P.length && k < NL.length; c++) {
        const dx = P[a][0] - P[c][0], dy = P[a][1] - P[c][1], d = Math.hypot(dx, dy);
        if (d < 250) { const l = NL[k++]; l.setAttribute('x1', P[a][0].toFixed(1)); l.setAttribute('y1', P[a][1].toFixed(1)); l.setAttribute('x2', P[c][0].toFixed(1)); l.setAttribute('y2', P[c][1].toFixed(1)); l.setAttribute('stroke-opacity', (.22 * (1 - d / 250)).toFixed(3)); }
      }
      for (; k < NL.length; k++) NL[k].setAttribute('stroke-opacity', '0');
    }
    // chapter label
    const ch = t < st(1) ? 0 : t < st(10) ? 1 : t < st(13) ? 2 : 3;
    chEls.forEach((e, k) => { e.style.opacity = k === ch ? 1 : 0; }); setTxt($('#chno'), String(ch + 1));
    // blobs drift
    $$('.blob').forEach((b, k) => { b.style.transform = `translate(${Math.sin(t * .25 + k) * 40}px,${Math.cos(t * .2 + k * 1.3) * 30}px)`; });
  }

  /* ---------------- boot ---------------- */
  async function loadIcons() {
    const els = $$('i[data-i]'); const names = [...new Set(els.map(e => e.dataset.i))]; const map = {};
    await Promise.all(names.map(async n => { const r = await fetch('node_modules/lucide-static/icons/' + n + '.svg'); map[n] = await r.text(); }));
    els.forEach(e => { e.innerHTML = map[e.dataset.i]; if (!e.classList.contains('ic')) e.classList.add('ic'); });
  }
  async function boot() {
    await loadIcons();
    const ws = [400, 500, 600, 700, 800, 900]; await Promise.all(ws.map(w => document.fonts.load(`${w} 40px P`, '가나다ABC123')));
    await document.fonts.ready;
    await Promise.all([...document.images].map(im => im.complete ? 1 : new Promise(r => { im.onload = im.onerror = r; })));
    const bgs = ['assets/bg_site.jpg', 'assets/bg_paper.jpg', 'assets/bg_tbm.jpg', 'assets/bg_manager.jpg'];
    await Promise.all(bgs.map(u => new Promise(r => { const im = new Image(); im.onload = im.onerror = r; im.src = u; })));
    window.seek = t => { tl.seek(t, true); ambient(t); };
    window.seek(0);
    return true;
  }
  window.READY = boot();
})();
