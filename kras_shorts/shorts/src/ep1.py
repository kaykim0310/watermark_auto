"""Episode 1 "pouring and spraying": answer -> what to do -> next episode, joined at 41.25 s."""
from PIL import Image
from endkit import *
FPS, CUT = 24, 990 / 24                       # the old part ends just before the next chapter's green slide
MUSIC, TEMPO, LEVEL = 23.0, 1, .1085          # the Short's second 0 is second 23 of the long form's music
CALM, HUSH = 41.19, 41.13                     # last frames without caption; the old sound stops here, just before the slide's whoosh
# voice: file, from, to, speed, start
VOICE = [('k31', .03, 1.48, 1.05, 41.51), ('k31', 1.72, 2.72, 1.05, 43.32), ('k31', 3.00, 7.62, 1.05, 44.46), ('k32', .03, 5.06, 1.0, 49.07), ('k33', .03, 4.59, 1.04, 54.38)]
TOTAL = 1435 / 24
say = talk(VOICE)
B, C1, C2, D = say(0, 1.4) + .05, say(2, 7.62) + .06, say(3, 2.80), 54.18
f24 = lambda t: round(t * FPS) / FPS
B, C1, C2, D = map(f24, (B, C1, C2, D))
E = dict(fps=FPS, next_no='02', next_text='②편에서 계속', cut=CUT, total=TOTAL, B=B, C1=C1, C2=C2, D=D, stamp=say(1, 1.74), move=say(2, 4.60), much=say(3, .60), how=say(3, 2.93), next=say(4, .05),
         caps=[[CUT + .2, B, '그래서 정답은,'], [say(1, 1.72), say(2, 3.0), '다릅니다!'], [say(2, 3.0), C1, '같은 1리터라도, 뿌리면<br>공기 중으로 훨씬 많이 퍼져요.'], [C1 + .04, C2, '그러니 얼마나 쓰는지만<br>보지 말고,'],
               [C2, D, '어떻게 쓰는지도<br>함께 보세요.'], [D + .1, TOTAL, '다음 편! 발암물질이면,<br>무조건 최고 위험일까요?']])
split = lambda t: .5 - .2 * ease((t - E['move']) / 1.1)                    # the spraying side takes over the picture
SFX = [(CUT - .03, 'swoosh', 1), (E['stamp'] - .02, 'stamp', 1.1), (E['stamp'] + .05, 'ding', .7), (E['move'], 'hiss', 1.4), (E['much'], 'pop', 1), (C2 - .05, 'swish', 1), (E['how'], 'pop', 1.2), (D - .1, 'whoosh', .8), (say(4, 4.39) + .1, 'chime', .8)]


def picture(t):
    if t < B: return view('q1', bend(t, [(CUT, 1.55), (say(0, .1), 1.72), (say(0, 1.4), 2.46), (B, 2.56)]), CW, CH, 1.30 + .05 * (t - CUT), .36, .36)
    if t < C1:
        im = Image.new('RGB', (CW, CH), 'white'); d = round(CW * split(t)); u = t - B; q = ease((t - E['move']) / 1.1)
        im.paste(view('b05', .4 + u * .8, max(2, d - 3), CH, 1.0, .475, .5), (0, 0)); im.paste(view('b01', 1.6 + u * .74, CW - d - 2, CH, 1.12 - .1 * q, .56 - .03 * q, .5), (d + 2, 0)); return bubble(im, t - B)
    if t < C2: return bubble(view('b03', 2.6 + (t - C1), CW, CH, 1.12 + .03 * (t - C1), .40, .5), t - B)
    if t < D: return view('s4', bend(t, [(say(3, 2.96), 1.72), (say(3, 4.94), 3.70)]), CW, CH, 1.16, .50, .42)
    return view('q2', bend(t, [(D, .55), (say(4, .1), .83), (say(4, .72), 1.46), (say(4, 1.2), 2.42), (say(4, 2.41), 3.05), (say(4, 2.61), 3.12), (say(4, 4.39), 4.05), (TOTAL, 5.0)]), CW, CH, 1.16, .30, .36)
