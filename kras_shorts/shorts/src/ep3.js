// ingredients of the can, German flag, cards, checklist and stamps of episode 3
const parts = [['톨루엔', '#dc3c3d', 60], ['크실렌', '#f08a00', 120], ['아세톤', '#1d4ed8', 300]], checks = ['최신본', '성분·함유량', '영업비밀 승인번호'], CAN = [985, 330];
export const html = `<style>
.pt{height:120px;border-radius:26px;color:#fff;font-size:68px;font-weight:800;line-height:124px;text-align:center;width:226px;top:60px;box-shadow:0 0 0 7px #fff,0 16px 40px rgba(10,25,50,.35)}.bar{width:120px;border-radius:14px 14px 0 0;box-shadow:0 0 0 6px #fff}
#lim{left:1462px;top:548px;font-size:58px;font-weight:800;color:#16202e;background:#fff;border-radius:99px;padding:8px 40px 4px;line-height:1.2;box-shadow:0 12px 34px rgba(10,25,50,.28);white-space:nowrap}#base{left:1090px;top:540px;width:744px;height:9px;border-radius:9px;background:#16202e;transform-origin:50% 50%}
#prod{left:960px;top:56px;display:flex;align-items:center;gap:30px;font-size:84px;font-weight:800;padding:22px 52px 20px 34px}#prod i{width:136px;height:88px;border-radius:12px;overflow:hidden;background:linear-gradient(#000 33.3%,#dd0000 33.3% 66.6%,#ffce00 66.6%)}
#doc{left:1330px;top:250px;font-size:170px;font-weight:800;color:#fff;background:#1d4ed8;border-radius:34px;padding:34px 66px 22px;line-height:1.05;box-shadow:0 0 0 9px #fff,0 20px 50px rgba(10,25,50,.35);white-space:nowrap}
.cd{left:1500px;width:640px;height:260px;border-radius:30px;background:#fff;border:10px solid #fff;font-weight:800;font-size:104px;line-height:246px;text-align:center;color:#16202e;box-shadow:0 18px 46px rgba(10,25,50,.32);white-space:nowrap}.cd u{position:absolute;right:-46px;top:-46px;width:124px;height:124px;border-radius:50%;background:#dc3c3d;box-shadow:0 0 0 9px #fff;text-decoration:none}.cd u:before,.cd u:after{content:'';position:absolute;left:24px;top:54px;width:76px;height:16px;border-radius:9px;background:#fff;transform:rotate(45deg)}.cd u:after{transform:rotate(-45deg)}
.ck{left:1010px;width:850px;height:176px;border-radius:34px;background:#fff;font-size:86px;font-weight:800;color:#16202e;line-height:182px;padding-left:176px;white-space:nowrap;box-shadow:0 14px 40px rgba(10,25,50,.28)}.ck i,.ck svg{position:absolute;left:30px;top:30px;width:116px;height:116px;border-radius:50%;font:800 74px/120px NS;text-align:center;color:#fff;background:#1d4ed8}.ck svg{background:#0a9a3c}
</style>
${parts.map(([n, c], i) => `<div class="o bar" id="b${i}" style="background:${c}"></div><div class="o pt" id="p${i}" style="background:${c}">${n}</div>`).join('')}<div class="o" id="base"></div><div class="o" id="lim">노출기준</div>
<div class="o stamp" id="ans" style="left:1440px;top:668px;padding:20px 38px 12px;font-size:92px;border-width:12px;border-radius:24px;color:#0a9a3c">성분마다 다르니까!</div>
<div class="o pill" id="prod"><i></i>제품 단위</div><div class="o" id="doc">MSDS</div>
<div class="o cd" id="c0" style="top:110px">MSDS<u></u></div><svg class="o" id="dn" style="left:1500px;top:404px" width="150" height="130" viewBox="0 0 150 130" fill="#16202e"><path d="M50 0h50v58h42L75 128 8 58h42z" stroke="#fff" stroke-width="8"/></svg><div class="o cd" id="c1" style="top:562px">위험성평가<u></u></div>
${checks.map((n, i) => `<div class="o ck" id="k${i}" style="top:${150 + 226 * i}px${i === 2 ? ';font-size:78px;letter-spacing:-.02em' : ''}"><i>${i + 1}</i><svg viewBox="0 0 116 116" fill="none" stroke="#fff" stroke-width="15" stroke-linecap="round" stroke-linejoin="round"><path d="M32 61l19 19 35-42"/></svg>${n}</div>`).join('')}
<div class="o stamp" id="st" style="left:1455px;top:300px;padding:30px 56px 24px;font-size:158px;border-width:13px;border-radius:26px;color:#0a9a3c;text-align:center;line-height:1.12">시작은<br>MSDS!</div>`;
export function draw(t, E, { $, put, cl, out, inn, sm, back }) {
  const hit = (q, on, s, turn = -5) => put(q, on && s > -.18 ? cl((s + .18) / .08) : 0, `translate(-50%,0) rotate(${turn}deg) scale(${s < 0 ? 1 + 1.2 * (1 - inn((s + .18) / .18)) : 1 + .05 * Math.exp(-s * 9) * Math.cos(s * 38)})`);
  // 1 the can opens into its ingredients, every one with its own limit
  const A = t < E.G1;
  parts.forEach(([, , h], i) => { const u = (t - E.split - .14 * i) / .55, v = out(u), x = 1210 + 252 * i, g = out((t - E.limit - .1 * i) / .6), p = $('#p' + i).style, b = $('#b' + i).style;
    p.left = CAN[0] + (x - CAN[0]) * v + 'px'; p.top = CAN[1] + (60 - CAN[1]) * v - 120 * Math.sin(Math.PI * cl(u)) * (1 - v) + 'px'; put('#p' + i, A && u > 0 ? cl(u * 4) : 0, `translateX(-50%) scale(${.25 + .75 * v})`);
    b.left = x + 'px'; b.height = h * g + 'px'; b.top = 540 - h * g + 'px'; put('#b' + i, A && g > 0 ? 1 : 0, 'translateX(-50%)') });
  const l = (t - E.limit + .1) / .35; put('#base', A && l > 0 ? 1 : 0, `scaleX(${out(l)})`); put('#lim', A && l > 0 ? cl(l * 2) : 0, 'translateX(-50%)'); hit('#ans', A, t - E.diff, -3);
  // 2 by product, still from the MSDS
  const a = (t - E.product) / .35, d = (t - E.start) / .35; put('#prod', t >= E.G1 && t < E.G2 && a > 0 ? cl(a * 3) : 0, `translateX(-50%) scale(${.6 + .4 * back(a)})`); put('#doc', t >= E.G2 && t < E.W && d > 0 ? cl(d * 3) : 0, `translateX(-50%) scale(${.6 + .4 * back(d)})`);
  // 3 wrong sheet, wrong assessment
  const W = t >= E.W && t < E.C1; [[0, E.bad, .2], [1, E.bad2, .45]].forEach(([i, s, w]) => { const e = $('#c' + i), x = t - s, c = (t - E.W - w) / .35, r = x > 0 ? 3.4 * Math.exp(-x * 5) * Math.sin(x * 34) - (i ? 3 * out(x / .3) : 0) : 0; e.style.borderColor = e.style.color = x > 0 ? '#dc3c3d' : ''; if (x <= 0) e.style.borderColor = '#fff';
    put('#c' + i, W && c > 0 ? cl(c * 3) : 0, `translateX(-50%) rotate(${r}deg) scale(${.7 + .3 * back(c)})`); const m = e.querySelector('u').style; m.opacity = x > 0 ? 1 : 0; m.transform = `scale(${x > 0 ? back(x / .25) : 0})` });
  put('#dn', W ? cl((t - E.W - .4) / .25) : 0, 'translateX(-50%)');
  // 4 three checks
  const C = t >= E.C1 && t < E.E; checks.forEach((_, i) => { const q = (t - E.three - .13 * i) / .35, on = cl((t - E.c[i] + .05) / .15), k = (t - E.ok[i]) / .25, e = $('#k' + i), past = t >= E.c[i] - .05; put('#k' + i, C && q > 0 ? cl(q * 3) * (past ? 1 : .8) : 0, `translateX(${60 * (1 - out(q))}px) scale(${1 + .05 * on * (1 - cl((t - E.c[i] - .9) / .3))})`);
    e.style.boxShadow = past ? '0 0 0 8px #1d4ed8,0 14px 40px rgba(10,25,50,.28)' : ''; if (k > 0) e.style.boxShadow = '0 0 0 8px #0a9a3c,0 14px 40px rgba(10,25,50,.28)'; const m = e.querySelector('svg').style; m.opacity = k > 0 ? 1 : 0; m.transform = `scale(${k > 0 ? back(k) : 0})` });
  hit('#st', t >= E.E && t < E.D, t - E.stamp);
}
