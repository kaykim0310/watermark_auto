/* KRAS EP.1 — transparent overlay (captions + labels) composited over live-action base.mp4. window.seek(t) */
(function () {
  const T = window.TIMING, M = T.map, TOTAL = T.total;
  const st = id => M[id].start, en = id => M[id].end, n0 = id => M[id].n0, sg = (id, k) => M[id].segs[k][0];
  const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
  const SFX = []; const fx = (t, type, vol = 1) => SFX.push({ t: +t.toFixed(3), type, vol });
  window.SFX = SFX; window.DURATION = TOTAL;

  /* shot cut times — must match build_base.py */
  const CUT = {
    a1: sg('a', 1) - .25,
    b1: st('b') + 4.75, b2: sg('b', 3) - .05,
    c1: sg('c', 2) - .15, c2: sg('c', 3) - .15,
    d1: sg('d', 1) - .1, d2: sg('d', 2) - .1, d3: sg('d', 3) - .2,
    e1: sg('e', 1) - .1, e2: sg('e', 1) + .45, e3: sg('e', 2) - .05, e4: sg('e', 3) - .1,
  };

  /* captions */
  const capEls = T.captions.map(c => {
    const d = document.createElement('div'); d.className = 'cap' + (c.kind === 'bubble' ? ' bubble' : '');
    const s = document.createElement('span');
    s.innerHTML = c.text.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/\[\[(.+?)\]\]/g, '<em>$1</em>').replace(/\n/g, '<br>');
    d.appendChild(s); $('#caps').appendChild(d); return d;
  });

  const tl = gsap.timeline({ paused: true, defaults: { ease: 'power3.out' } });
  const show = (sel, t0, t1, o = {}) => {
    tl.fromTo(sel, { autoAlpha: 0, y: o.y ?? 18, scale: o.s ?? .92 }, { autoAlpha: 1, y: 0, scale: 1, duration: o.d ?? .32, ease: o.e ?? 'back.out(1.7)' }, t0);
    if (t1 != null) tl.to(sel, { autoAlpha: 0, duration: .14, ease: 'power1.in' }, t1 - .14);
    if (o.sfx) fx(t0, o.sfx, o.vol ?? .6);
  };

  /* minimal on-screen text: hook title, one stamp, SARA badge, end card — the narration subtitles carry the rest */
  tl.to('#scrim', { opacity: 1, duration: .3 }, 0);
  tl.to('#scrim', { opacity: 0, duration: .3 }, en('a') - .2);

  /* A — hook */
  tl.fromTo('#hook .l1', { autoAlpha: 0, scale: 1.35 }, { autoAlpha: 1, scale: 1, duration: .3, ease: 'power4.out' }, n0('a'));
  fx(n0('a'), 'impact', .5);
  fx(CUT.a1 + .05, 'hiss', .75);
  tl.fromTo('#hook .l2', { autoAlpha: 0, scale: 1.35 }, { autoAlpha: 1, scale: 1, duration: .3, ease: 'power4.out' }, sg('a', 1));
  fx(sg('a', 1), 'impact', .85);
  tl.to('#hook', { autoAlpha: 0, duration: .15 }, en('a') - .15);

  /* B — same grade */
  fx(CUT.b2, 'swish', .45);
  tl.fromTo('#stamp', { autoAlpha: 0, scale: 2.2 }, { autoAlpha: 1, scale: 1, duration: .22, ease: 'power4.in' }, sg('b', 5) - .05);
  tl.to('#stamp', { autoAlpha: 0, duration: .14 }, en('b') - .14);
  fx(sg('b', 5) + .15, 'stamp', 1);

  /* C/E — spray ambience */
  fx(en('b') + .1, 'hiss', .55);
  fx(CUT.e1 + .05, 'hiss', .45);

  /* F/G — SARA */
  show('#saraLogo', st('f') + .12, st('h') - .05, { y: -14, s: 1, sfx: 'sprout', vol: .85 });

  /* H — end card */
  show('#endCard', st('h') - .1, null, { y: 60, s: .96, d: .5, e: 'power3.out', sfx: 'chime', vol: .8 });

  /* captions */
  T.captions.forEach((c, k) => {
    const el = capEls[k], nxt = T.captions[k + 1];
    tl.fromTo(el, { autoAlpha: 0, scale: .9, y: 12 }, { autoAlpha: 1, scale: 1, y: 0, duration: c.kind === 'bubble' ? .3 : .14, ease: c.kind === 'bubble' ? 'back.out(2)' : 'power2.out' }, c.t0);
    tl.set(el, { autoAlpha: 0 }, nxt ? Math.min(c.t1, nxt.t0 - .01) : c.t1);
  });
  tl.to({}, { duration: .01 }, TOTAL);

  async function boot() {
    const els = $$('i[data-i]'); const names = [...new Set(els.map(e => e.dataset.i))]; const map = {};
    await Promise.all(names.map(async n => { const r = await fetch('node_modules/lucide-static/icons/' + n + '.svg'); map[n] = await r.text(); }));
    els.forEach(e => { e.innerHTML = map[e.dataset.i]; e.classList.add('ic'); });
    await Promise.all([500, 700, 800, 900].map(w => document.fonts.load(`${w} 40px P`, '가나다ABC123위험성평가')));
    await document.fonts.ready;
    await Promise.all([...document.images].map(im => im.complete ? 1 : new Promise(r => { im.onload = im.onerror = r; })));
    window.seek = t => { tl.seek(t, true); };
    window.seek(0);
    return true;
  }
  window.READY = boot();
})();
