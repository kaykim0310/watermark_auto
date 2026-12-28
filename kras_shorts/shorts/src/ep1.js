// labels and stamps of episode 1
export const html = `<div class="o pill" id="pour" style="top:42px">Pour 1L</div><div class="o pill" id="spray" style="top:42px">Spray 1L</div>
<div class="o stamp" id="same" style="left:960px;top:400px;padding:8px 28px;font-size:130px;color:#dc3c3d">SAME GRADE</div>
<div class="o stamp" id="diff" style="left:960px;top:360px;padding:26px 60px 22px;font-size:200px;border-width:13px;border-radius:26px;color:#0a9a3c">다릅니다!</div>
<div class="o pill" id="much" style="font-size:92px;padding:24px 58px">얼마나</div>
<div class="o pill" id="how" style="font-size:112px;padding:26px 60px;background:#0a9a3c;color:#fff;font-weight:800">+ 어떻게</div>`;
export function draw(t, E, { $, put, cl, inn, sm, back }) {
  const B = t >= E.B && t < E.C1, w = .5 - .2 * sm((t - E.move) / 1.1), out2 = a => 1 - cl((t - a) / .2);
  for (const [q, x] of [['#pour', w / 2], ['#spray', (1 + w) / 2]]) { $(q).style.left = 1920 * x + 'px'; put(q, B ? 1 : 0, 'translateX(-50%)') }
  const s = E.stamp, hit = t - s; put('#same', B ? 1 - cl((hit - .02) / .28) : 0, `translate(-50%,${hit > 0 ? 900 * hit * hit * 3 : 0}px) rotate(${-5 + (hit > 0 ? hit * 40 : 0)}deg)`);
  put('#diff', B && hit > -.18 ? cl((hit + .18) / .08) * out2(E.move - .25) : 0, `translate(-50%,0) rotate(-5deg) scale(${hit < 0 ? 1 + 1.2 * (1 - inn((hit + .18) / .18)) : 1 + .05 * Math.exp(-hit * 9) * Math.cos(hit * 38)})`);
  const C = t >= E.C1 && t < E.C2, H = t >= E.C2 && t < E.D, a = (t - E.much) / .35, h = (t - E.how) / .35; $('#much').style.cssText += C ? ';left:960px;top:70px' : ';left:1400px;top:52px;';
  put('#much', C && a > 0 ? cl(a * 3) : H ? 1 : 0, C ? `translateX(-50%) scale(${.6 + .4 * back(a)})` : 'translateX(-50%) scale(.8)'); $('#how').style.left = '1400px'; $('#how').style.top = '232px'; put('#how', H && h > 0 ? cl(h * 3) : 0, `translateX(-50%) scale(${.6 + .4 * back(h)})`);
}
