"""Episode 2 "a carcinogen at 1 %": from 34.3 s on, four steps -> legal duty -> no "good enough" -> answer -> next episode."""
from PIL import Image
from endkit import *
FPS, CUT = 30, 1029 / 30                      # the old part ends on its own cut, right after "measure first, then invest"
MUSIC, TEMPO, LEVEL = 65.2164, 1.08, .1058    # the Short is the long form from second 65.2 on, played 1.08 times as fast
CALM, HUSH = 58.18, 34.12                     # calm frames without caption; the old sound stops here, in the pause after the sentence
# voice: file, from, to, speed, start
VOICE = [('k41', .02, 1.45, 1.08, 34.52), ('k41', 1.74, 3.16, 1.08, 36.02), ('k41', 3.24, 5.55, 1.08, 37.50), ('k41', 5.70, 7.02, 1.08, 39.78), ('k41', 7.18, 8.30, 1.08, 41.12),
         ('k42', .02, 4.46, 1.07, 42.52), ('k43', .02, 3.95, 1.05, 47.02), ('k43', 4.20, 6.72, 1.05, 51.06), ('k44', .02, 1.48, 1.05, 53.92), ('k44', 1.66, 3.24, 1.05, 55.42), ('k44', 3.48, 5.76, 1.05, 57.28), ('k45', .02, 4.70, 1.05, 60.02)]
TOTAL = 1970 / 30
say = talk(VOICE); f30 = lambda t: round(t * FPS) / FPS
S1, S2, S3, S4 = say(1, 1.80), say(2, 3.30), say(3, 5.78), say(4, 7.26)                                # the four steps
A, LID, C1, C2, D, F, G = map(f30, (S1 - .1, say(2, 4.22), say(4, 8.30) + .28, say(5, 2.47), say(6, .02) - .2, say(8, .02) - .2, say(11, .02) - .2))
E = dict(fps=FPS, next_no='03', next_text='③편에서 계속', next_x=1225, cut=CUT, total=TOTAL, A=A, C1=C1, C2=C2, D0=F, G=G, D=G, gauge=D, S=[S1, S2, S3, S4], four=say(0, .72), law=say(5, .90), enough=say(6, 1.52), no=say(6, 2.75), more=say(7, 4.33), more2=say(7, 5.55), stamp=say(9, 1.74), next=say(11, .07),
         caps=[[say(0, .05), A, '순서는 네 단계!'], [A + .02, S2 - .05, '바꿀 수 있나 보고,'], [S2 - .05, S3 - .05, '보호구와 용기 밀폐로 줄이고,'], [S3 - .05, S4 - .05, '작업별로 재고,'], [S4 - .05, C1, '그다음 투자!'],
               [C1 + .04, D, '단, 법이 정한 밀폐설비와<br>국소배기는 꼭 지키세요.'], [D + .1, say(7, 4.26), '발암물질에는,<br>‘이 정도면 됐지’가 없어요.'], [say(7, 4.26), F, '더 줄일 수 있으면,<br>더 줄이세요.'],
               [F + .1, say(9, 1.70), '그래서 정답은,'], [say(9, 1.70), say(10, 3.52), '무조건은 아닙니다!'], [say(10, 3.52), G, '위험은, 재봐야 압니다.'], [G + .1, TOTAL, '다음 편! 제품을 쓰는데,<br>왜 평가는 성분으로 할까요?']])
THIN, GAP = 166, 5


def walls(t):
    """right edges of the four pictures: the newest one is large, the earlier ones stay beside it as strips"""
    x = [CW, CW, CW, CW]
    for k, s in enumerate((S2, S3, S4)):
        q = ease((t - s + .12) / .34); x[k] = x[k] * (1 - q) + (THIN * (k + 1)) * q
    return [round(v) for v in x]


E['walls'] = [[round(f30(CUT) + i / FPS, 4), *walls(f30(CUT) + i / FPS + .001)] for i in range(round((C1 - CUT) * FPS) + 2)]
E['cw'] = CW
SFX = [(CUT - .03, 'swoosh', 1), *[(E['four'] + .11 * i, 'pop', .8) for i in range(4)], *[(s - .1, 'swish', 1) for s in (S1, S2, S3, S4)], (S4 + .1, 'ding', .7), (C1 - .05, 'swoosh', .9), (E['law'], 'stamp', .7), (D - .08, 'swoosh', .9), (E['enough'], 'pop', 1.2), (E['no'], 'buzz', 1.1), (E['more'], 'hiss', 1.2), (E['more2'] + .35, 'sprout', .8),
       (F - .08, 'swoosh', .9), (E['stamp'] - .02, 'stamp', 1.1), (E['stamp'] + .05, 'ding', .7), (G - .1, 'whoosh', .8), (say(11, 4.6) + .1, 'chime', .8)]


def picture(t):
    if t < A: return view('s1', bend(t, [(CUT, 1.42), (say(0, .05), 1.60), (say(0, 1.36), 3.15)]), CW, CH, 1.14 + .03 * (t - CUT), .36, .10)
    if t < C1:
        im = Image.new('RGB', (CW, CH), 'white'); x = [0] + walls(t); u = t - A
        for k in range(4):
            a, b = x[k] + (GAP if k else 0), x[k + 1]
            if b - a < 6: continue
            w = b - a; q = min(1, max(0, (w - THIN) / (CW - THIN)))
            if k == 0: f = view('b15', 1.30 + u * .62, w, CH, 1.0 + .05 * q, .545 - .02 * q, .46)
            elif k == 1: f = view('b11', .3 + (t - S2), w, CH, 1.25, .56, .36) if t < LID else view('b16', .35 + (t - LID) * .8, w, CH, 1.20 + .22 * (1 - q), .50, .50 + .06 * (1 - q))
            elif k == 2: f = view('b17', 1.0 + (t - S3) * .9, w, CH, 1.0 + .06 * q, .60 - .02 * q, .5)
            else: f = view('b18', .6 + (t - S4), w, CH, 1.0, .46, .5)
            im.paste(f, (a, 0))
        return bubble(im, u)
    if t < C2: return bubble(view('b13', .3 + (t - C1) * 1.05, CW, CH, 1.05 + .03 * (t - C1), .5, .45), t - A)
    if t < D: return view('s4', bend(t, [(C2, 2.70), (say(5, 3.32), 3.55), (say(5, 4.38), 4.28)]), CW, CH, 1.16, .56, .42)
    if t < F: return view('q2x', bend(t, [(D, 4.55), (say(6, .05), 4.68), (say(6, 1.25), 5.88), (say(6, 1.55), 6.05), (say(6, 3.81), 8.85), (say(7, 4.31), 8.93), (say(7, 5.36), 9.72), (say(7, 5.50), 9.80), (say(7, 5.62), 9.72), (say(7, 6.62), 8.88), (F, 8.72)]), CW, CH, 1.12, .40, .40)
    if t < G: return view('q5x', bend(t, [(F, 1.25), (say(8, .07), 1.38), (say(8, 1.36), 2.68), (say(9, 1.75), 2.80), (say(9, 3.13), 4.25), (say(10, 3.59), 4.70), (say(10, 5.67), 6.95)]), CW, CH, 1.12, .40, .40)
    return view('q3', bend(t, [(G, .72), (say(11, .07), .88), (say(11, .72), 1.62), (say(11, 1.17), 1.84), (say(11, 4.60), 4.10), (TOTAL, 4.95)]), CW, CH, 1.10, .30, .40)
