// what only the vertical edits have: hook title, chapter tag, closing card, captions on two lines
export default async ({ T, tl, el, $, $$, show }) => {
  const v = T.v, st = $('#stage'); if (v.only) return;   // only the phone is wanted (skit.js)
  show(el(`<div class="o hk">${v.title}</div>`, st), v.hook[0], v.hook[1], 'pop', 'pop');
  v.tags.forEach(([a, b, t]) => show(el(`<div class="o dm"><span class="pill"><b>DEMO</b>${t}</span></div>`, st), a, b, 'pop'));
  show(el('<div class="o nt">화면 속 내용은 시연용 예시</div>', st), v.tags[0][0], v.out, 'fade');
  tl.to(['#ph1', '#ph2', '#docs'], { autoAlpha: 0, duration: .22 }, v.out - .22);
  show(el('<div class="o by"><div class="card"><div class="lo"><img src="../../ep01/assets/logo_full.png" height="112"><img src="../../ep01/assets/healse_h.png" height="62"></div><div class="u">sara.ihealse.com</div></div></div>', st), v.bye + 1.2, null, 'up', 'chime');
  await document.fonts.load('800 46px NanumSquareOTF', '가A');
  $$('.cap span').forEach(s => { const r = document.createRange(); r.selectNodeContents(s); const w = Math.max(...[...r.getClientRects()].map(k => k.width)); if (s.offsetHeight > 100) s.style.width = Math.ceil(w) + 60 + 'px' });   // the box follows the longer line
};
