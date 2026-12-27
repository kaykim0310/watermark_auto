"""Skit 1 "Isn't this yesterday's record?": what is said, how the clips follow it, where the camera jumps, captions and cues. Built by skit.py 4
voice: recording, pieces kept (seconds in the recording), pauses between them, tempo.   lips: (second in the recording, second in the clip)
zoom:  (where, second, size, centre x, centre y [, 'cut']) with where = v: second in the recording, s: after the start of the shot, e: before its end"""
TITLE = '회의록 복붙, <b>딱 걸림</b>'
SAY = [('오늘은 시너로 분무 도장! ', .06, 1.96), ('후드 흡입이 약하고, ', 2.60, 4.08), ('장갑이 얇아요.', 4.18, 5.38)]
SHOTS = [
    dict(clip='c1', soft=.35, lead=.06, hold=.30, voice=('k1', [(.12, .93), (1.21, 2.07), (2.46, 3.38)], [.10, .19], 1.04), lips=[(.14, .22), (.90, .92), (1.24, 1.04), (1.98, 1.52), (2.48, 1.56), (3.34, 2.2)],
         zoom=[('s', 0, 1, .5, .5), ('v', 2.46, 1.05, .5, .5), ('v', 2.46, 1.32, .46, .41, 'cut'), ('e', 0, 1.38, .46, .41)], cues=[('v', 3.42, 'impact', .6)],
         caps=[(.12, 3.38, 'Boss… isn’t this yesterday’s record?')]),
    dict(clip='c2', lead=.06, hold=.62, voice=('k3', [(.20, .60), (.92, 2.03), (2.27, 3.06)], [.12, .05], 1.12), lips=[(.22, .52), (.56, .78), (.94, 1.08), (2.0, 1.48), (2.30, 1.52), (3.02, 2.1)],
         zoom=[('s', 0, 1, .5, .5), ('e', .56, 1.03, .48, .45), ('e', .56, 1.16, .46, .60, 'cut'), ('e', 0, 1.18, .46, .60)], papers=.94, circle=2.34,
         caps=[(.20, 3.06, 'Uh… I changed the date?')]),
    dict(clip='c3', lead=.05, hold=.22, voice=('k5', [(.06, 1.17), (1.58, 3.05)], [.16], 1.06), lips=[(.08, .24), (1.14, 1.32), (1.60, 1.78), (3.02, 2.94)],
         zoom=[('s', 0, 1, .5, .5), ('v', 1.58, 1.02, .5, .5), ('v', 1.58, 1.24, .58, .42, 'cut'), ('e', 0, 1.27, .60, .42)], cues=[('v', 1.56, 'swish', 1)],
         caps=[(.06, 1.4, 'Yesterday was welding.'), (1.4, 3.05, 'Today is painting.')]),
    dict(clip='c4', dur=1.3, ss=.25, zoom=[('s', 0, 1, .5, .5), ('e', 0, 1.14, .5, .40)], silence=1, cues=[('s', 0, 'scratch', 1), ('s', .30, 'cricket', 1)]),
    dict(clip='c8', lead=.04, hold=.16, voice=('k6', [(.03, 1.16), (1.32, 2.63)], [.08], 1.08), lips=[(.04, .64), (1.14, 1.38), (1.34, 1.64), (2.60, 2.88)],
         zoom=[('s', 0, 1, .5, .5), ('v', 1.32, 1.02, .5, .5), ('v', 1.32, 1.2, .46, .46, 'cut'), ('e', 0, 1.23, .46, .46)], cues=[('s', .02, 'pop', 1), ('v', 1.32, 'ding', .8)],
         caps=[(.03, 1.25, 'Don’t write it.'), (1.25, 2.63, 'Just say it!')]),
    dict(clip='c5', lead=.10, hold=.10, voice=('k7', [(.05, 1.98), (2.58, 4.10), (4.16, 5.40)], [.14, .05], 1.18), lips=[(.06, .24), (1.96, 2.24), (2.60, 2.80), (4.08, 3.96), (4.18, 4.18), (5.38, 5.22)],
         zoom=[('s', 0, 1, .5, .5), ('e', 0, 1.04, .4, .42)], phone=.62,
         caps=[(.05, 2.2, 'Spray painting with thinner today!'), (2.5, 4.13, 'The hood barely pulls,'), (4.13, 5.40, 'and my gloves are thin.')]),
    dict(clip='c9', lead=.05, hold=.55, voice=('k8', [(.05, 1.06), (1.48, 3.19), (3.58, 4.97)], [.08, .10], 1.18), lips=[(.06, .02), (1.04, .98), (1.50, 1.28), (3.16, 2.86), (3.60, 3.10), (4.94, 4.26)],
         zoom=[('s', 0, 1, .5, .5), ('e', 0, 1.05, .15, .40)], app=1,
         caps=[(.05, 1.3, 'Speech becomes text,'), (1.3, 3.4, 'AI finds the hazards,'), (3.4, 4.97, 'sign it, and done!')]),
    dict(clip='c6', lead=.03, hold=.12, voice=('k9', [(.10, .88), (1.04, 3.18)], [.08], 1.06), lips=[(.12, .14), (.86, .54), (1.06, 1.04), (1.28, 1.24), (1.68, 1.68), (1.90, 1.82), (2.16, 2.0), (2.46, 2.22), (3.10, 2.85)],
         zoom=[('s', 0, 1, .5, .5), ('v', 1.90, 1.03, .5, .48), ('v', 1.90, 1.26, .47, .46, 'cut'), ('e', 0, 1.30, .47, .46)], cues=[('s', 0, 'pop', 1), ('v', 1.88, 'swish', 1)],
         caps=[(.10, 3.18, 'Why didn’t you tell me sooner?!')]),
    dict(clip='c7', lead=.36, hold=1.55, voice=('k10', [(.10, 1.52)], [], 1), lips=[(.12, .90), (1.48, 2.22)],
         zoom=[('s', 0, 1, .5, .5), ('v', 1.52, 1.02, .5, .5), ('e', 0, 1.14, .5, .52)], silence=1, bye=1, cues=[('v', 1.62, 'rim', 1)],
         caps=[(.10, 1.52, 'I did. Yesterday.')]),
]
# the phone: (second in the recording of the line, second in the app film)   app film: speaking starts at 10, results at 20
FAST = [(-.05, 21.9), (.95, 23.2), (1.45, 24.3), (2.1, 25.2), (2.5, 25.9), (3.1, 27.5), (3.45, 28.9), (3.8, 30.2), (4.3, 31.3), (4.55, 32.1), (4.72, 32.5), (5.7, 33.4)]
