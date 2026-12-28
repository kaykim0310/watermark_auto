"""Episode 3 "one can of thinner": from 21.04 s on, why by ingredient -> German method (EMKG only in the caption) -> a wrong MSDS -> three checks -> where it starts -> next episode."""
from PIL import Image
from endkit import *
FPS, CUT = 24, 505 / 24                       # the old part ends on its own cut, right after "an MSDS error becomes an assessment error"
MUSIC, TEMPO, LEVEL = 129.18, 1, .1074        # the Short's second 0 is second 129.18 of the long form's music
CALM, HUSH = 32.55, 20.88                     # calm frames without caption; the old sound stops here, in the pause after the sentence
# voice: file, from, to, speed, start          (n13 = the long form's own recording)
VOICE = [('k51', .02, 1.75, 1.04, 21.34), ('k51', 1.90, 6.48, 1.04, 23.10), ('k55', .02, 3.34, 1.04, 27.86), ('k55', 3.46, 6.44, 1.04, 31.16), ('n13', 7.54, 11.20, 1.0, 34.40),
         ('k52', .02, 3.05, 1.04, 38.44), ('k52', 3.28, 4.52, 1.04, 41.52), ('k52', 4.60, 7.60, 1.04, 42.86), ('k52', 7.84, 10.42, 1.04, 45.90), ('k53', .02, 4.78, 1.04, 48.84), ('k54', .02, 3.74, 1.04, 53.86)]
TOTAL = 1412 / 24
say = talk(VOICE); f24 = lambda t: round(t * FPS) / FPS
G1, G2, W, C1, C2, C3, D, G = map(f24, (say(2, .07) - .22, say(3, 3.58) - .10, say(4, 7.62) - .22, say(5, .08) - .22, say(7, 4.68) - .12, say(8, 7.95) - .12, say(9, .05) - .22, say(10, .07) - .22))
E = dict(fps=FPS, next_no='04', next_text='④편에서 계속', next_x=1215, cut=CUT, total=TOTAL, G1=G1, G2=G2, W=W, C1=C1, C2=C2, C3=C3, E=D, D=G,
         split=say(0, .30), limit=say(1, 3.15), diff=say(1, 4.55), product=say(2, .80), start=say(3, 5.11), bad=say(4, 8.45), bad2=say(4, 10.42), three=say(5, 1.30), c=[say(6, 3.39), say(7, 4.68), say(8, 7.95)], ok=[say(6, 4.10), say(7, 6.95), say(8, 9.75)], stamp=say(9, 2.35), next=say(10, .07),
         caps=[[say(0, .05), say(0, 1.72), '왜 성분으로 할까요?'], [say(1, 1.96), say(1, 4.44), '유해성도, 노출기준도,'], [say(1, 4.44), G1, '성분마다 다르기 때문이에요.'],
               [G1 + .12, G2, '독일에는 제품 단위로 관리하는<br>방법(EMKG)도 있지만,'], [G2, W, '출발점은 똑같이 MSDS예요.'], [W + .1, C1, 'MSDS가 틀리면,<br>위험성평가도 틀립니다.'],
               [C1 + .1, say(6, 3.34), '그러니 평가 전에,<br>세 가지만 확인하세요.'], [say(6, 3.34), C2, '최신본인지,'], [C2, C3, '성분과 함유량이<br>빠짐없이 적혔는지,'], [C3, D, '영업비밀이면<br>승인번호가 있는지!'],
               [D + .1, G, '시너는 한 통이어도,<br>평가는 MSDS에서 시작됩니다.'], [G + .1, TOTAL, '다음 편! 흡입하지만 않으면,<br>안전할까요?']])
SFX = [(CUT - .03, 'swoosh', 1), *[(E['split'] + .14 * i, 'pop', .9) for i in range(3)], (E['limit'], 'swish', .9), (E['diff'] - .02, 'stamp', 1.0), (E['diff'] + .05, 'ding', .7), (G1 - .06, 'whoosh', .6), (E['product'], 'pop', 1), (G2 - .05, 'swish', 1), (E['start'], 'pop', 1.2),
       (W - .06, 'swoosh', .9), (E['bad'], 'buzz', 1.1), (E['bad2'], 'buzz', 1.3), (C1 - .06, 'swoosh', .9), *[(x, 'pop', 1) for x in E['c']], *[(x, 'ding', .8) for x in E['ok']], (D - .06, 'swoosh', .9), (E['stamp'] - .02, 'stamp', 1.1), (E['stamp'] + .05, 'ding', .7), (G - .1, 'whoosh', .8), (say(10, 3.65) + .1, 'chime', .8)]


def picture(t):
    if t < G1: return view('q3', bend(t, [(CUT, .10), (say(0, .06), .26), (say(0, 1.5), 1.52), (say(1, 2.01), 1.86), (say(1, 4.14), 3.36), (say(1, 4.51), 3.56), (say(1, 5.15), 4.08), (say(1, 6.38), 2.80), (G1, 2.72)]), CW, CH, 1.10, .30, .40)
    if t < G2: return bubble(view('b19', .55 + (t - G1), CW, CH, 1.04 + .02 * (t - G1), .5, .5), t - G1)
    if t < W: return view('q6', bend(t, [(G2, .92), (say(3, 3.58), 1.02), (say(3, 4.96), 2.02), (say(3, 5.11), 2.12), (say(3, 6.36), 3.22)]), CW, CH, 1.10, .30, .36)
    if t < C1: return view('q3', bend(t, [(W, .10), (say(4, 7.62), .26), (say(4, 9.07), 1.52), (say(4, 9.36), 1.86), (say(4, 11.11), 3.44)]), CW, CH, 1.10, .30, .40)
    if t < C2: return view('s6', bend(t, [(C1, .62), (say(5, .08), .80), (say(5, 2.85), 3.24), (say(6, 3.39), 3.52), (say(6, 4.38), 4.55)]), CW, CH, 1.36, .86, .32)
    if t < C3: return bubble(view('b43', .7 + (t - C2) * .95, CW, CH, 1.30 + .02 * (t - C2), .66, .42), t - G1)
    if t < D: return view('s6', bend(t, [(C3, 4.92), (say(8, 7.95), 5.02), (say(8, 10.32), 7.02)]), CW, CH, 1.36, .86, .32)
    if t < G: return view('q1', bend(t, [(D, 1.98), (say(9, .05), 2.08), (say(9, 1.55), 3.40), (say(9, 1.66), 3.50), (say(9, 1.92), 3.48), (say(9, 3.25), 2.16), (say(9, 4.62), 3.42), (G, 3.62)]), CW, CH, 1.12, .40, .36)
    return view('q4', bend(t, [(G, 1.28), (say(10, .07), 1.46), (say(10, .72), 2.30), (say(10, 1.17), 2.70), (say(10, 2.63), 3.60), (say(10, 2.78), 3.70), (say(10, 3.65), 4.32), (TOTAL, 4.98)]), CW, CH, 1.12, .30, .38)
