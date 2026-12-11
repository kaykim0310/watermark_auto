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
    b1: st('b') + 4.75, b2: sg('b', 2) - .05,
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

  /* global */
  tl.to('#scrim', { opacity: 1, duration: .3 }, 0);
  show('#pill', .35, st('f') - .05, { y: -10, s: 1 });

  /* A — hook */
  tl.fromTo('#hook .l1', { autoAlpha: 0, scale: 1.35 }, { autoAlpha: 1, scale: 1, duration: .3, ease: 'power4.out' }, n0('a'));
  fx(n0('a'), 'impact', .5);
  fx(CUT.a1 + .05, 'hiss', .75);
  tl.fromTo('#hook .l2', { autoAlpha: 0, scale: 1.35 }, { autoAlpha: 1, scale: 1, duration: .3, ease: 'power4.out' }, sg('a', 1));
  fx(sg('a', 1), 'impact', .85);
  tl.to('#hook', { autoAlpha: 0, duration: .15 }, en('a') - .15);

  /* B — KRAS method 3 */
  show('#bK', st('b') + .15, sg('b', 1) - .05, { sfx: 'pop' });
  show('#bF', sg('b', 1) + .2, CUT.b2, { sfx: 'pop' });
  tl.fromTo('#bF > *', { autoAlpha: 0, y: 14 }, { autoAlpha: 1, y: 0, duration: .26, stagger: .16, ease: 'back.out(1.8)' }, sg('b', 1) + .2);
  show('#hL', CUT.b2 + .08, en('b'), { sfx: 'swish', vol: .5 });
  show('#hR', CUT.b2 + .2, en('b'));
  tl.fromTo('#stamp', { autoAlpha: 0, scale: 2.2 }, { autoAlpha: 1, scale: 1, duration: .22, ease: 'power4.in' }, sg('b', 3) + .95);
  tl.to('#stamp', { autoAlpha: 0, duration: .14 }, en('b') - .14);
  fx(sg('b', 3) + 1.15, 'stamp', 1);

  /* C — field reality */
  fx(en('b') + .1, 'hiss', .55);
  show('#c1', sg('c', 1) + .05, CUT.c1, { sfx: 'pop' });
  show('#c2', sg('c', 2) + .02, CUT.c2, { sfx: 'pop' });
  show('#c3', sg('c', 3) + .02, en('c') - .02, { sfx: 'pop' });

  /* D — factors + checklist */
  show('#d1', sg('d', 0) + .05, CUT.d1, { sfx: 'pop' });
  show('#d2', sg('d', 1) + .02, CUT.d2, { sfx: 'pop' });
  show('#d3', sg('d', 2) + .02, CUT.d3, { sfx: 'pop' });
  show('#dCard', CUT.d3 + .06, en('d') - .02, { y: 30, s: .96, e: 'power3.out', sfx: 'swoosh', vol: .5 });
  const row = (id, t, type, vol) => { tl.fromTo(id, { autoAlpha: 0, x: -24 }, { autoAlpha: 1, x: 0, duration: .26, ease: 'back.out(1.6)' }, t); fx(t, type, vol); };
  row('#r1', CUT.d3 + .35, 'click', .6); row('#r2', CUT.d3 + .55, 'click', .6);
  row('#r3', sg('d', 3) + .55, 'buzz', .55); row('#r4', sg('d', 3) + 1.2, 'buzz', .55); row('#r5', sg('d', 3) + 1.75, 'buzz', .55);
  row('#r6', sg('d', 4) + .35, 'tap', .75);

  /* E — TRA / ART */
  show('#e1', sg('e', 0) + .05, CUT.e1, { sfx: 'pop' });
  show('#e2', sg('e', 0) + 1.7, CUT.e1, { sfx: 'pop', vol: .45 });
  show('#p1', CUT.e1 + .02, CUT.e2, { s: .8, d: .2, sfx: 'swish', vol: .55 });
  show('#p2', CUT.e2 + .02, CUT.e3, { s: .8, d: .2, sfx: 'swish', vol: .55 });
  show('#p3', CUT.e3 + .02, CUT.e4, { s: .8, d: .2, sfx: 'swish', vol: .55 });
  show('#eA', CUT.e4 + .06, en('e') - .02, { sfx: 'pop' });
  tl.set('#artTags', { autoAlpha: 1 }, CUT.e4); tl.set('#artTags', { autoAlpha: 0 }, en('e') - .02);
  $$('#artTags span').forEach((el, k) => {
    const t = sg('e', 3) + [.95, 1.7, 2.35][k];
    tl.fromTo(el, { autoAlpha: 0, scale: .6 }, { autoAlpha: 1, scale: 1, duration: .28, ease: 'back.out(2)' }, t); fx(t, 'click', .6);
  });

  /* F/G — SARA */
  show('#saraLogo', st('f') + .12, st('h') - .05, { y: -14, s: 1, sfx: 'sprout', vol: .85 });
  tl.set('#flow', { autoAlpha: 1 }, st('f')); tl.to('#flow', { autoAlpha: 0, duration: .2 }, en('f') - .05);
  const step = (id, t) => { tl.fromTo(id, { autoAlpha: 0, scale: .7 }, { autoAlpha: 1, scale: 1, duration: .32, ease: 'back.out(2)' }, t); fx(t, 'ding', .45); };
  step('#f1', n0('f') + .15);
  tl.fromTo('#fa1', { autoAlpha: 0 }, { autoAlpha: 1, duration: .2 }, sg('f', 1) - .15); step('#f2', sg('f', 1));
  tl.fromTo('#fa2', { autoAlpha: 0 }, { autoAlpha: 1, duration: .2 }, sg('f', 2) - .15); step('#f3', sg('f', 2));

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
