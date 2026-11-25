/* SARA AI — YouTube Shorts (1080x1920). Deterministic timeline: window.seek(t). */
(function () {
  const T = window.TIMING, SC = T.scenes, M = T.map, TOTAL = T.total;
  const st = id => M[id].start, en = id => M[id].end, n0 = id => M[id].n0, sg = (id, k) => M[id].segs[k][0];
  const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
  const SFX = []; const fx = (t, type, vol = 1) => SFX.push({ t: +t.toFixed(3), type, vol });
  window.SFX = SFX; window.DURATION = TOTAL;
  let seed = 20271125;
  const rnd = () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  const eOut2 = gsap.parseEase('power2.out');
  const prog = (t, t0, d, e = eOut2) => e(clamp((t - t0) / d));

  /* ---------- dynamic DOM ---------- */
  const dusts = [];
  for (let i = 0; i < 40; i++) { const d = document.createElement('div'); d.className = 'dust'; const sz = 2 + rnd() * 4; d.style.width = d.style.height = sz + 'px';
    dusts.push({ el: d, x: rnd() * 1080, y: rnd() * 1920, v: 10 + rnd() * 30, a: .12 + rnd() * .35, ph: rnd() * 6.28 }); $('#dust').appendChild(d); }
  const parts = []; const pcol = ['#E5484D', '#FF6A3D', '#F0883E', '#FFB020', '#E5484D'];
  for (let i = 0; i < 80; i++) { const p = document.createElement('div'); p.className = 'pt'; const sz = 7 + rnd() * 15; p.style.width = p.style.height = sz + 'px'; p.style.background = pcol[i % 5];
    p.style.left = (270 + rnd() * 540) + 'px'; p.style.top = (590 + rnd() * 240) + 'px';
    parts.push({ el: p, dx: (rnd() - .4) * 480, dy: -150 - rnd() * 480, r: (rnd() - .5) * 540, d: .8 + rnd() * .6, dl: rnd() * .3 }); $('#vpts').appendChild(p); }
  const bars = []; for (let i = 0; i < 26; i++) { const b = document.createElement('b'); $('#vwave').appendChild(b); bars.push(b); }
  for (let r = 5; r >= 1; r--) for (let c = 1; c <= 5; c++) { const i = document.createElement('i'); const v = r * c;
    i.style.background = v >= 12 ? '#F8B4B4' : v >= 8 ? '#FFD8A8' : v >= 4 ? '#FFF1B8' : '#CDEFD6'; if (r === 3 && c === 4) i.id = 'vhot'; $('#vgrid').appendChild(i); }
  const capEls = T.captions.map(c => { const d = document.createElement('div'); d.className = 'cap';
    const s = document.createElement('span'); s.innerHTML = c.text.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/\[\[(.+?)\]\]/g, '<em>$1</em>').replace(/\n/g, '<br>');
    d.appendChild(s); $('#caps').appendChild(d); return d; });

  /* ---------- timeline ---------- */
  gsap.set('#wipe', { skewX: -14, xPercent: -130 });
  SC.forEach((s, k) => { $('#' + s.id).style.zIndex = k + 1; });
  const tl = gsap.timeline({ paused: true, defaults: { ease: 'power3.out', duration: .6 } });
  const inUp = (sel, t, o = {}) => tl.fromTo(sel, { autoAlpha: 0, y: o.y ?? 40, x: o.x ?? 0, scale: o.s ?? 1 }, { autoAlpha: 1, y: 0, x: 0, scale: 1, duration: o.d ?? .6, ease: o.e ?? 'power3.out', stagger: o.st ?? 0 }, t);
  const pop = (sel, t, o = {}) => tl.fromTo(sel, { autoAlpha: 0, scale: o.s ?? .6 }, { autoAlpha: 1, scale: 1, duration: o.d ?? .5, ease: 'back.out(1.8)', stagger: o.st ?? 0 }, t);

  const MODE = { v2: 'wipe', v3: 'fade', v4: 'fade', v5: 'wipe', v6: 'fade' };
  gsap.set(['#v1', '#v1chip', '#v1t1', '#v1t2'], { autoAlpha: 1 });
  tl.set('#v1', { autoAlpha: 1 }, 0);
  for (let k = 1; k < SC.length; k++) {
    const t = SC[k].start, prev = '#' + SC[k - 1].id, cur = '#' + SC[k].id;
    if (MODE[SC[k].id] === 'fade') {
      tl.fromTo(cur, { autoAlpha: 0 }, { autoAlpha: 1, duration: .35, ease: 'power1.inOut' }, t - .18);
      tl.set(prev, { autoAlpha: 0 }, t + .2); fx(t - .18, 'swoosh', .45);
    } else {
      tl.fromTo('#wipe', { xPercent: -130, autoAlpha: 1 }, { xPercent: -22, duration: .38, ease: 'power2.in', immediateRender: false }, t - .42);
      tl.set(prev, { autoAlpha: 0 }, t); tl.set(cur, { autoAlpha: 1 }, t);
      tl.to('#wipe', { xPercent: 65, duration: .45, ease: 'power2.out' }, t + .04);
      tl.set('#wipe', { autoAlpha: 0 }, t + .5); fx(t - .42, 'whoosh', .75);
    }
  }
  // brand pill (hidden while the logo itself is on screen)
  tl.fromTo('#topbar', { autoAlpha: 0, y: -20 }, { autoAlpha: 1, y: 0, duration: .4 }, .35);
  tl.to('#topbar', { autoAlpha: 0, duration: .2 }, st('v2') - .3);
  tl.to('#topbar', { autoAlpha: 1, duration: .35 }, st('v3') + .1);
  tl.to('#topbar', { autoAlpha: 0, duration: .2 }, st('v6') - .25);

  /* V1 — hook */
  { const b = n0('v1');
    tl.set(['#v1chip', '#v1t1', '#v1t2'], { autoAlpha: 1 }, 0);
    tl.fromTo('#v1t2', { scale: 1.06 }, { scale: 1, duration: .6, ease: 'power3.out' }, 0);
    tl.fromTo('#v1ring', { autoAlpha: 0, scale: .8 }, { autoAlpha: 1, scale: 1, duration: .6, ease: 'back.out(1.5)' }, .1);
    tl.fromTo('#v1arc', { attr: { 'stroke-dashoffset': 1734.2 } }, { attr: { 'stroke-dashoffset': 346.8 }, duration: 1.4, ease: 'power2.out' }, .3);
    fx(.3, 'rise', .6); fx(1.7, 'impact', .9);
    tl.to('#v1ring .num', { scale: 1.08, duration: .16, yoyo: true, repeat: 1 }, 1.7);
    tl.fromTo('#v1t1', { color: '#ffffff' }, { color: '#7FF0DE', duration: .3, immediateRender: false }, b + sg('v1', 1) - b);
    pop('#v1tag', b + (sg('v1', 2) - b) + .1); fx(b + (sg('v1', 2) - b) + .1, 'pop', .55);
    tl.to('#v1ring .num', { scale: 1.1, duration: .18, yoyo: true, repeat: 1 }, sg('v1', 2) + .9); fx(sg('v1', 2) + .9, 'ding', .7);
  }
  /* V2 — SARA AI by 주식회사 힐스 */
  { const s = st('v2'), b = n0('v2');
    tl.fromTo('#v2logo .ll', { scale: 0, transformOrigin: '470px 150px' }, { scale: 1, duration: .6, ease: 'back.out(2)' }, s + .1); fx(s + .1, 'sprout', .6);
    tl.fromTo('#v2logo .lw', { clipPath: 'inset(0% 100% 0% 0%)' }, { clipPath: 'inset(0% 0% 0% 0%)', duration: .8, ease: 'power3.inOut' }, s + .2);
    tl.fromTo('#v2logo .lf', { autoAlpha: 0, scale: .3, transformOrigin: '1045px 160px' }, { autoAlpha: 1, scale: 1, duration: .5, ease: 'back.out(2)' }, s + .85);
    inUp('#v2by', b + .05, { y: 20 });
    inUp('#v2en', s + .95, { y: 15, d: .5 });
    tl.fromTo('#v2slo', { autoAlpha: 0, y: 20 }, { autoAlpha: 1, y: 0, duration: .5 }, s + 1.1);
    tl.fromTo('#v2slo .ln', { scaleX: 0 }, { scaleX: 1, duration: .5 }, s + 1.2);
    tl.fromTo('#v2co', { autoAlpha: 0, scale: .8 }, { autoAlpha: 1, scale: 1, duration: .5, ease: 'back.out(1.7)' }, b + 1.7); fx(b + 1.7, 'pop', .6);
    fx(sg('v2', 1), 'chime', .7);
  }
  /* V3 — voice TBM */
  { const s = st('v3'), b = n0('v3');
    inUp('#v3head', s + .1, { y: 30 });
    inUp('#vphone', s + .15, { y: 90, d: .8 });
    const tap = sg('v3', 1) + 1.5;
    tl.fromTo('#vfinger', { autoAlpha: 0, scale: 1.5 }, { autoAlpha: 1, scale: 1, duration: .35 }, tap - .6);
    tl.to('#vfinger', { scale: .8, duration: .1, yoyo: true, repeat: 1 }, tap); fx(tap, 'tap', .9);
    tl.fromTo('#vrip', { autoAlpha: .9, scale: 0 }, { autoAlpha: 0, scale: 14, duration: .6 }, tap + .02);
    tl.to('#vtbmbtn', { scale: .96, duration: .1, yoyo: true, repeat: 1 }, tap);
    tl.to('#vfinger', { autoAlpha: 0, duration: .25 }, tap + .3);
    tl.to('#vstA', { autoAlpha: 0, x: -40, duration: .35, ease: 'power2.in' }, tap + .35);
    tl.fromTo('#vstB', { autoAlpha: 0, x: 40 }, { autoAlpha: 1, x: 0, duration: .45 }, tap + .55);
    inUp('#vbb1', sg('v3', 2) - .2, { y: 24, d: .45 }); inUp('#vbb2', sg('v3', 2) + 1.2, { y: 24, d: .45 }); inUp('#vbb3', sg('v3', 3) + .4, { y: 24, d: .45 });
    tl.to('#vphone mark', { backgroundColor: 'rgba(255,190,50,.55)', duration: .35, stagger: .2 }, sg('v3', 4) - .2);
    inUp('#v3ht', sg('v3', 4), { y: 15 });
    $$('#v3haz .hz').forEach((el, k) => { const t = sg('v3', 4) + .25 + k * .4; inUp(el, t, { x: 60, y: 0, d: .5 }); fx(t, 'pop', .55); pop(el.querySelector('.ok'), t + .35, { s: .3 }); });
    window._rs = tap + .55;
  }
  /* V4 — manager + AI risk assessment */
  { const s = st('v4'), b = n0('v4');
    inUp('#v4head', s + .1, { y: 30 });
    inUp('#v4dash', s + .2, { y: 60, d: .7 });
    const pick = (id, t) => { fx(t, 'click', .8);
      tl.to(id + ' .cb', { backgroundColor: '#12A89D', borderColor: '#12A89D', duration: .15 }, t);
      tl.to(id + ' .cb .ic', { opacity: 1, duration: .15 }, t);
      tl.to(id + ' .trhl', { opacity: 1, duration: .25 }, t);
      tl.to(id + ' .star', { color: '#F5A524', duration: .2 }, t + .05);
      tl.fromTo(id + ' .star', { scale: 1 }, { scale: 1.35, duration: .14, yoyo: true, repeat: 1, immediateRender: false }, t + .05); };
    pick('#vtr1', sg('v4', 1) + .3); pick('#vtr2', sg('v4', 1) + 1.0);
    tl.fromTo('#v4ai', { autoAlpha: 0, y: 240 }, { autoAlpha: 1, y: 0, duration: .75, ease: 'expo.out' }, sg('v4', 2) + .4); fx(sg('v4', 2) + .4, 'whoosh', .6);
    tl.fromTo('#vgrid i', { scale: 0 }, { scale: 1, duration: .28, stagger: .013, ease: 'back.out(2)' }, sg('v4', 2) + .7);
    tl.fromTo('#vhot', { boxShadow: '0 0 0 0px rgba(229,72,77,0)' }, { boxShadow: '0 0 0 6px rgba(229,72,77,1)', backgroundColor: '#E5484D', duration: .3 }, sg('v4', 3) + .5); fx(sg('v4', 3) + .5, 'pop', .6);
    tl.fromTo('#vscore', { autoAlpha: 0, x: 20 }, { autoAlpha: 1, x: 0, duration: .45 }, sg('v4', 3) + .6);
    inUp('#v4ai .ms', sg('v4', 4) - .1, { y: 15, st: .3, d: .45 });
    inUp('#vtrk', sg('v4', 4) + .6, { y: 20, d: .45 });
    tl.fromTo('#vpbb', { width: 0 }, { width: '100%', duration: 1.2, ease: 'power1.inOut' }, sg('v4', 4) + .85); fx(sg('v4', 4) + .85, 'rise', .4);
    inUp('#vdone', sg('v4', 4) + 2.1, { y: 10, d: .35 }); fx(sg('v4', 4) + 2.1, 'ding', .8);
    window._k0 = s + .5;
  }
  /* V5 — CTA + contact */
  { const s = st('v5'), b = n0('v5');
    inUp('#v5tl .kicker', s + .15, { y: 20 });
    tl.fromTo('#v5f', { width: 0 }, { width: '100%', duration: 2.0, ease: 'power2.inOut' }, b + .1); fx(b + .1, 'rise', .45);
    pop('#v5d2', b + 2.1); inUp('#v5t2', b + 2.15, { y: 10 }); fx(b + 2.1, 'pop', .6);
    inUp('#v5a', sg('v5', 1) - .05, { y: 40, d: .6 });
    inUp('#v5b', sg('v5', 2) - .05, { y: 40, d: .6 }); fx(sg('v5', 2), 'swoosh', .5);
    inUp('#v5ct', sg('v5', 2) + .9, { y: 50, d: .6 }); fx(sg('v5', 2) + .9, 'chime', .75);
    inUp('#v5ct .row', sg('v5', 2) + 1.15, { x: -20, y: 0, st: .18, d: .4 });
  }
  /* V6 — 위험이 사라지다 (loop-friendly end) */
  { const s = st('v6'), b = n0('v6');
    tl.fromTo('#vrisk', { autoAlpha: 0, scale: 1.25 }, { autoAlpha: 1, scale: 1, duration: .35 }, s + .12); fx(s + .12, 'impact', .55);
    tl.to('#vrisk', { autoAlpha: 0, scale: 1.06, filter: 'blur(16px)', duration: .5, ease: 'power2.in' }, b + .5);
    parts.forEach(p => { tl.fromTo(p.el, { opacity: 1, x: 0, y: 0, rotation: 0, scale: 1 }, { opacity: 0, x: p.dx, y: p.dy, rotation: p.r, scale: .3, duration: p.d, ease: 'power2.out', immediateRender: false }, b + .5 + p.dl);
      tl.set(p.el, { opacity: 0 }, 0); });
    fx(b + .45, 'dissolve', .9);
    tl.fromTo('#v6logo', { autoAlpha: 0, y: 30 }, { autoAlpha: 1, y: 0, duration: .7 }, b + 1.0); fx(b + 1.0, 'chime', .75);
    tl.fromTo('#v6slo', { autoAlpha: 0, y: 20 }, { autoAlpha: 1, y: 0, duration: .5 }, b + 1.25);
    tl.fromTo('#v6slo .ln', { scaleX: 0 }, { scaleX: 1, duration: .5 }, b + 1.35);
    inUp('#v6by', b + 1.6, { y: 15 });
  }
  /* captions (burned-in) */
  T.captions.forEach((c, k) => {
    const el = capEls[k], nxt = T.captions[k + 1];
    tl.fromTo(el, { autoAlpha: 0, scale: .9, y: 12 }, { autoAlpha: 1, scale: 1, y: 0, duration: .14, ease: 'power2.out' }, c.t0);
    tl.set(el, { autoAlpha: 0 }, nxt ? Math.min(c.t1, nxt.t0 - .01) : c.t1);
  });
  tl.to({}, { duration: .01 }, TOTAL);

  /* ---------- procedural layer ---------- */
  const setTxt = (el, v) => { if (el._v !== v) { el.textContent = v; el._v = v; } };
  const num = (sel, t, t0, d, to) => setTxt($(sel), String(Math.round(prog(t, t0, d) * to)));
  function ambient(t) {
    const p1 = clamp(t / en('v1')); $('#v1 .bgimg').style.transform = `scale(${1.14 - .1 * p1})`;
    if (t < en('v1') + .5) dusts.forEach(d => { const y = ((d.y - d.v * t) % 1920 + 1920) % 1920; d.el.style.transform = `translate(${d.x + Math.sin(t * .6 + d.ph) * 14}px,${y}px)`; d.el.style.opacity = d.a; });
    num('#v1num', t, .3, 1.4, 80);
    const rs = window._rs; setTxt($('#vtmr'), '00:' + String(Math.floor(Math.max(0, t - rs) + 2)).padStart(2, '0'));
    if (t > st('v3') && t < en('v3') + .4) bars.forEach((b, k) => { const v = t > rs ? (.25 + .75 * Math.abs(Math.sin(t * 7.3 + k * .9) * Math.sin(t * 3.1 + k * 1.7) + .25 * Math.sin(t * 13 + k))) : .1; b.style.height = (10 + 86 * clamp(v)) + 'px'; });
    const k0 = window._k0; num('#vk1', t, k0, 1.1, 12); num('#vk2', t, k0 + .15, 1.1, 27); num('#vk3', t, k0 + .3, 1.1, 18); num('#vk4', t, k0 + .45, 1.1, 9);
    $('#vkb3').style.width = (prog(t, k0 + .3, 1.1) * 66.7) + '%';
    $$('.blob').forEach((b, k) => { b.style.transform = `translate(${Math.sin(t * .25 + k) * 30}px,${Math.cos(t * .2 + k * 1.3) * 30}px)`; });
  }

  /* ---------- boot ---------- */
  async function boot() {
    const els = $$('i[data-i]'); const names = [...new Set(els.map(e => e.dataset.i))]; const map = {};
    await Promise.all(names.map(async n => { const r = await fetch('node_modules/lucide-static/icons/' + n + '.svg'); map[n] = await r.text(); }));
    els.forEach(e => { e.innerHTML = map[e.dataset.i]; if (!e.classList.contains('ic')) e.classList.add('ic'); });
    await Promise.all([400, 500, 600, 700, 800, 900].map(w => document.fonts.load(`${w} 40px P`, '가나다ABC123')));
    await document.fonts.ready;
    await Promise.all([...document.images].map(im => im.complete ? 1 : new Promise(r => { im.onload = im.onerror = r; })));
    await new Promise(r => { const im = new Image(); im.onload = im.onerror = r; im.src = 'assets/bg_site.jpg'; });
    window.seek = t => { tl.seek(t, true); ambient(t); };
    window.seek(0);
    return true;
  }
  window.READY = boot();
})();
