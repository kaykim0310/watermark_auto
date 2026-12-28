"""Episode 4 "not breathing it in": new title and first line; from 18.88 s on: the skin lets it in -> gloves: 480 or 8 minutes -> three things to do -> skin too -> next episode."""
from PIL import Image
from endkit import *
FPS, CUT = 24, 453 / 24                       # the old part ends on its own cut, right after "... can be high in the urine"
MUSIC, TEMPO, LEVEL = 162.94, 1, .1076        # the Short's second 0 is second 162.94 of the long form's music
CALM, REST, HUSH, HEAD = 3.84, 18.55, 18.74, 3.70   # frames without caption; frames before the cut; old sound ends / starts here
TITLE = dict(lines=['흡입하지만 않으면 <i>안전</i>할까요?', '<b>피부 흡수 함정</b> <i>(DMF)</i>'], size=74, top=[254, 346], shadow='0 4px 12px rgba(0,0,0,.6)')
CAP1 = (3.78, '네 번째, 흡입하지만 않으면 안전할까요?')
# voice: file, from, to, speed, start          (n16 = the long form's own recording)
VOICE = [('k61', .02, 1.00, 1.0, .02), ('k61', 1.27, 3.90, 1.05, 1.12), ('k62', .02, 3.05, 1.04, 19.14), ('k62', 3.46, 5.60, 1.04, 22.26), ('k63', .02, 2.25, 1.04, 24.72), ('k63', 2.63, 4.42, 1.04, 27.12), ('k63', 4.49, 6.72, 1.0, 28.98), ('k63', 6.92, 9.52, 1.04, 31.36),
         ('n16', 8.57, 12.05, 1.0, 34.36), ('k64', .02, 1.40, 1.04, 38.18), ('k64', 1.64, 4.30, 1.04, 39.70), ('k64', 4.43, 6.45, 1.04, 42.44), ('k64', 6.58, 10.62, 1.06, 44.56), ('k65', .02, 1.72, 1.04, 48.86), ('k65', 1.92, 4.26, 1.04, 50.66), ('k66', .02, 4.50, 1.04, 53.42)]
TOTAL = 1424 / 24
say = talk(VOICE); f24 = lambda t: round(t * FPS) / FPS
B, C, Q, E0, E2, E3, F, G = map(f24, (say(4, .08) - .2, say(5, 2.73) - .2, say(8, 8.67) - .2, say(9, .08) - .22, say(11, 4.54) - .12, say(12, 6.69) - .12, say(13, .06) - .22, say(15, .07) - .22))
E = dict(fps=FPS, next_no='05', next_text='⑤편에서 계속', next_x=1200, cut=CUT, total=TOTAL, B=B, C=C, Q=Q, E0=E0, E2=E2, E3=E3, F=F, D=G, air=say(2, .12), urine=say(2, 1.45), skin=say(3, 3.40), butyl=say(6, 4.62), nitrile=say(7, 7.04), passed=say(7, 8.45), nil=say(8, 10.45), three=say(9, .40), table=say(10, 1.62), mark=say(10, 2.86), ok2=say(11, 5.85), ok3=say(12, 9.75), half=say(13, .95), full=say(14, 2.04), next=say(15, .07),
         caps=[[say(2, .05), say(2, 3.0), '공기에는 적은데,<br>소변에는 많다?'], [say(3, 3.5), B, '피부로도 들어왔다는 신호예요.'], [B + .1, C, '그럼 장갑만 끼면 될까요?'], [C + .1, say(6, 4.52), 'DMF로 시험했더니,'], [say(6, 4.52), say(7, 6.95), '부틸고무는 480분,'], [say(7, 6.95), Q, '니트릴은 8분 만에<br>통과했습니다.'],
               [Q + .1, E0, '장갑 하나 잘못 고르면,<br>평가는 무의미합니다.'], [E0 + .1, say(10, 1.68), '그래서 세 가지!'], [say(10, 1.68), E2, '노출기준표에서<br>스킨(Skin) 표시를 찾고,'], [E2, E3, '물질에 맞는 장갑을 고르고,'], [E3, F, '소변 검사, 즉 생물학적<br>모니터링으로 확인하세요.'],
               [F + .1, say(14, 1.98), '코만 막으면 절반!'], [say(14, 1.98), G, '피부까지 막아야, 안전합니다.'], [G + .1, TOTAL, '다음 편! 측정까지 했는데,<br>왜 다시 점수를 매길까요?']])
SFX = [(CUT - .03, 'swoosh', 1), (E['air'], 'pop', .9), (E['urine'], 'swish', 1), (E['skin'], 'pop', 1), (B - .06, 'whoosh', .6), (C - .06, 'swoosh', .9), (E['butyl'], 'swish', 1), (E['nitrile'], 'pop', 1.1), (E['passed'], 'buzz', 1.2), (Q - .06, 'whoosh', .6), (E['nil'] - .02, 'stamp', 1.0),
       (E0 - .06, 'swoosh', .9), *[(E['three'] + .14 * i, 'pop', .9) for i in range(3)], (E['table'], 'swish', .9), (E['mark'], 'ding', .8), (E2 - .06, 'whoosh', .6), (E['ok2'], 'ding', .8), (E3 - .06, 'whoosh', .6), (E['ok3'], 'ding', .8), (F - .06, 'swoosh', .9), (E['half'], 'pop', 1), (E['full'] + .3, 'stamp', 1.1), (E['full'] + .36, 'ding', .7), (G - .1, 'whoosh', .8), (say(15, 4.41) + .1, 'chime', .8)]


def picture(t):
    if t < B: return view('s7', bend(t, [(CUT, .06), (say(2, .06), .28), (say(2, 2.87), 2.92), (say(3, 3.56), 3.22), (say(3, 5.52), 4.62), (B, 4.86)]), CW, CH, 1.30, .50, .42)
    if t < C: return view('q4', bend(t, [(B, .0), (say(4, .08), .06), (say(4, 2.09), 2.30), (C, 2.46)]), CW, CH, 1.12, .30, .38)
    if t < Q: return bubble(view('b23', .75 + (t - C) * .58, CW, CH, 1.20, .80, .5).transpose(Image.FLIP_LEFT_RIGHT), t - C)
    if t < E0: return bubble(view('b26', 1.95 + (t - Q) * .60, CW, CH, 1.04, .5, .62), t - Q)
    if t < E2: return view('s6', bend(t, [(E0, .62), (say(9, .08), .80), (say(9, 1.21), 1.95), (say(10, 1.75), 2.30), (say(10, 4.17), 4.70), (E2, 4.86)]), CW, CH, 1.36, .86, .32)
    if t < E3: return bubble(view('b26', 4.10 + (t - E2) * .85, CW, CH, 1.04, .5, .62), t - Q)
    if t < F: return bubble(view('b25', .15 + (t - E3) * .95, CW, CH, 1.06 + .015 * (t - E3), .5, .55), t - Q)
    if t < G: return view('s1', bend(t, [(F, .10), (say(13, .06), .30), (say(14, 4.15), 4.10), (G, 4.35)]), CW, CH, 1.30, .36, .30)
    return view('q5', bend(t, [(G, 2.20), (say(15, .07), 2.45), (say(15, 4.41), 5.00), (TOTAL, 5.98)]), CW, CH, 1.12, .34, .36)
