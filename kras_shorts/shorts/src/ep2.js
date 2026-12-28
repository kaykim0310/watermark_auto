// labels, step numbers, exposure bar and stamps of episode 2
const steps = ['바꾸기', '줄이기', '재기', '투자'];
export const html = `<style>
.st{height:128px;border-radius:99px;background:#fff;box-shadow:0 14px 40px rgba(10,25,50,.30);display:flex;align-items:center;top:40px;overflow:hidden;white-space:nowrap}.st i{flex:none;width:104px;height:104px;margin:0 12px;border-radius:50%;background:#0a9a3c;color:#fff;font:800 70px/108px NS;text-align:center;font-style:normal}.st b{font-size:76px;font-weight:800;color:#16202e;padding-right:48px;line-height:1}
.dot{width:176px;height:176px;border-radius:50%;background:#0a9a3c;color:#fff;font-weight:800;font-size:118px;line-height:182px;text-align:center;top:400px;box-shadow:0 0 0 10px #fff,0 18px 46px rgba(10,25,50,.35)}
#tube{left:1130px;top:150px;width:170px;height:700px;border-radius:40px;background:rgba(255,255,255,.82);border:9px solid #16202e;overflow:hidden}#tube div{position:absolute;left:0;right:0;bottom:0}
#line{left:1085px;width:760px;height:0;border-top:10px dashed #16202e}#lname{left:1500px;font-size:62px;font-weight:800;color:#16202e;text-align:center;white-space:nowrap}
#name{left:1215px;top:62px;font-size:66px;font-weight:800;color:#16202e;white-space:nowrap}
#ok{left:1590px;background:#fff;border-radius:34px;padding:26px 40px;font-size:70px;font-weight:800;line-height:1.1;color:#16202e;box-shadow:0 14px 40px rgba(10,25,50,.28);white-space:nowrap}#ok s{position:absolute;left:4%;top:50%;height:15px;border-radius:9px;background:#dc3c3d;transform:rotate(-5deg)}
#al{left:1590px;font-size:60px;font-weight:700;color:#0a7a30;white-space:nowrap}#dn{left:1590px}
</style>
${[1, 2, 3, 4].map(n => `<div class="o dot" id="d${n}" style="left:${790 + 218 * n}px">${n}</div><div class="o st" id="s${n}"><i>${n}</i><b>${steps[n - 1]}</b></div>`).join('')}
<div class="o stamp" id="law" style="padding:16px 48px 12px;font-size:112px;color:#1d4ed8;border-width:11px">법적 의무</div>
<div class="o" id="name">노출</div><div class="o" id="tube"><div></div></div><div class="o" id="line"></div><div class="o" id="lname">노출기준</div>
<div class="o" id="ok">이 정도면 됐지<s></s></div><div class="o" id="al">= ALARA 원칙</div>
<svg class="o" id="dn" width="190" height="210" viewBox="0 0 190 210" fill="none" stroke="#0a9a3c" stroke-width="30" stroke-linecap="round" stroke-linejoin="round"><path d="M30 25l65 55 65-55"/><path d="M30 85l65 55 65-55"/><path d="M30 145l65 55 65-55"/></svg>
<div class="o stamp" id="ask" style="left:1440px;top:390px;padding:12px 40px;font-size:104px;color:#dc3c3d">무조건 최고 위험?</div>
<div class="o stamp" id="ans" style="left:1492px;top:300px;padding:30px 52px 24px;font-size:152px;border-width:13px;border-radius:26px;color:#0a9a3c;text-align:center;line-height:1.12">무조건은<br>아닙니다!</div>`;
export function draw(t, E, { $, put, cl, out, inn, sm, back }) {
  const k = 1920 / E.cw, A = t < E.A, W = t >= E.A && t < E.C1, row = E.walls[Math.min(E.walls.length - 1, Math.max(0, Math.round((t - E.cut - .001) * E.fps)))];
  for (let n = 1; n <= 4; n++) {
    const u = (t - E.four - .11 * (n - 1)) / .3; put('#d' + n, A && u > 0 ? cl(u * 3) : 0, `scale(${.5 + .5 * back(u)})`);
    const l = n === 1 ? 0 : row[n - 1] * k + 9, r = row[n] * k, w = r - l, v = (t - E.S[n - 1] + .02) / .3, e = $('#s' + n), wide = sm((w - 330) / 330), full = e.querySelector('b').offsetWidth + 128, own = 128 + (full - 128) * wide;
    e.style.width = own + 'px'; e.style.left = (l + r - own) / 2 * (n < 4 ? 1 - wide : 1) + (n < 4 ? (l + 34) * wide : 0) + 'px'; e.style.padding = 0; put('#s' + n, W && v > 0 ? cl(v * 3) : 0, `scale(${.6 + .4 * back(v)})`);
  }
  const L = t >= E.C1 && t < E.gauge, h = t - E.law; $('#law').style.left = t < E.C2 ? '610px' : '1560px'; $('#law').style.top = t < E.C2 ? '64px' : '590px'; put('#law', L && h > -.15 ? cl((h + .15) / .08) : 0, `translateX(-50%) rotate(-4deg) scale(${h < 0 ? 1 + 1.1 * (1 - inn((h + .15) / .15)) : 1 + .04 * Math.exp(-h * 9) * Math.cos(h * 38)})`);
  // exposure: down to the limit ... and then further
  const Q = t >= E.gauge && t < E.D0, a = cl((t - E.gauge - .15) / .4), lim = 420, H = 682, f1 = sm((t - E.gauge - .55) / 1.35), f2 = sm((t - E.more) / (E.D0 - E.more - .55)), lv = .92 - .42 * f1 - .40 * f2, y = 159 + H * (1 - .50);
  const mix = (p, q, u) => p.map((v, i) => Math.round(v + (q[i] - v) * u)), col = f1 < 1 ? mix([220, 60, 61], [245, 158, 11], f1) : mix([245, 158, 11], [16, 160, 70], f2), b = $('#tube div').style; b.height = lv * 100 + '%'; b.background = `rgb(${col})`;
  put('#tube', Q ? a : 0, `translateY(${40 * (1 - out(a))}px)`); put('#name', Q ? a : 0, 'translateX(-50%)'); $('#line').style.top = y - 5 + 'px'; $('#line').style.width = 760 * out((t - E.gauge - .4) / .5) + 'px'; put('#line', Q ? 1 : 0); $('#lname').style.top = y + 22 + 'px'; $('#lname').style.left = '1590px'; put('#lname', Q ? cl((t - E.gauge - .7) / .3) : 0, 'translateX(-50%)');
  const o = (t - E.enough) / .3, x = (t - E.no) / .22, g = (t - E.more + .1) / .35; $('#ok').style.top = y - 178 + 'px'; $('#ok s').style.width = 92 * out(x) + '%'; put('#ok', Q && o > 0 ? cl(o * 3) * (1 - cl(g)) : 0, `translate(-50%,${60 * cl(g) ** 2}px) scale(${.6 + .4 * back(o)}) rotate(${x > 0 ? 1.6 * Math.exp(-x * .9) * Math.sin(x * 9) : 0}deg)`);
  const z = t - E.more - .1; $('#dn').style.top = y + 118 + 'px'; put('#dn', Q && z > 0 ? cl(z / .25) : 0, `translate(-50%,${10 * Math.sin(z * 7)}px)`); [...$('#dn').children].forEach((p, i) => p.style.opacity = (.35 + .65 * Math.max(0, Math.sin(z * 7 - i * .9))).toFixed(3));
  $('#al').style.top = y - 118 + 'px'; put('#al', Q ? cl((t - E.more2) / .3) : 0, 'translateX(-50%)');
  const P = t >= E.D0 && t < E.G, s = t - E.stamp; put('#ask', P ? cl((t - E.D0 - .1) / .2) * (1 - cl((s - .02) / .28)) : 0, `translate(-50%,${s > 0 ? 2700 * s * s : 0}px) rotate(${-4 + (s > 0 ? s * 40 : 0)}deg)`);
  put('#ans', P && s > -.18 ? cl((s + .18) / .08) : 0, `translate(-50%,0) rotate(-5deg) scale(${s < 0 ? 1 + 1.2 * (1 - inn((s + .18) / .18)) : 1 + .05 * Math.exp(-s * 9) * Math.cos(s * 38)})`);
}
