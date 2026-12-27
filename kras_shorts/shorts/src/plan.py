"""Edit plan of the vertical Shorts cut from the long-form video -> t<n>.json (voice, shots, captions, virtual anchors for ../../longform/src/overlay.js)
Usage: plan.py [n ...]"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); L = json.load(open(f'{HERE}/../../longform/src/timing.json')); V = {v['id']: v for v in L['voice']}

# Scene placement: the 16:9 clip is scaled to height h with its top at y; x = left edge of the visible part (0..1 of the clip width).
# Above and below, the picture goes on as a soft mirror image of itself, so nothing is stretched and 1280x720 clips stay sharp.
c = lambda src, ss=0, **k: dict(src=src, ss=ss, **k)
HOOK = dict(h=1200, y=330); SARA = dict(h=1260, y=170); GROUP = dict(h=940, y=130); DESK = dict(h=940, y=112); CUT = dict(h=900, y=60)      # under the title / SARA in full beside the phone / heads above the screen / inserts
FIX = {'Six: if everything comes out “medium,” where do you start?': 'If everything comes out “medium,” where do you start?', "여섯 번째. 결과가 전부 '중간'이면, 무엇부터 할까요?": "결과가 전부 '중간'이면, 무엇부터 할까요?"}      # lines whose first words are cut off
SPLIT = {      # captions too long for two lines: (seconds inside the recording, English, Korean)
    'With the site survey app, the safety manager gathers photos and voice notes as evidence.': [(0, 'With the site survey app, the safety manager walks the booth,', '안전담당자는 현장조사 앱으로 부스를 돌며,'), (3.55, 'gathering photos and voice notes as evidence.', '사진과 음성으로 증거를 모읍니다.')],
    'Work methods and glove condition, missing from the score sheet, are now on record.': [(13.45, 'Work methods and glove condition, missing from the score sheet,', '점수표에 없던 작업방식과 장갑 상태가,'), (17.1, 'are now on record.', '이렇게 기록이 됩니다.')]}
wave = lambda t: (t + 4.9, c('s8', 0, pp=1, h=1500, y=130, x=.29))


def build(n):
    p = PLAN[n](); S = {}; t = 0; voice = []; caps = []
    for i, a, b, gap in p['voice']:
        v = V[i]; b = v['dur'] if b is None else b; t += gap; S[i] = t - a
        voice.append(dict(id=i, file=v['file'], ss=round(v['ss'] + a, 3), start=round(t, 3), dur=round(b - a, 3)))
        for k in L['caps']:      # captions keep their place inside the recording
            r0, r1 = k['t0'] - v['start'], k['t1'] - v['start']
            if k['en'] in SPLIT and r0 > -.05 and r1 < v['dur'] + .3:
                q = SPLIT[k['en']]; caps += [dict(t0=round(S[i] + x, 3), t1=round(S[i] + (q[j + 1][0] if j + 1 < len(q) else r1), 3), en=e, ko=o) for j, (x, e, o) in enumerate(q)]
            elif r0 > -.05 and r1 < v['dur'] + .3 and (r0 + r1) / 2 > a and (r0 + r1) / 2 < b: caps.append(dict(t0=round(max(t, S[i] + r0), 3), t1=round(S[i] + r1, 3), en=FIX.get(k['en'], k['en']), ko=FIX.get(k['ko'], k['ko'])))
        t += b - a
    s = lambda i, x=0: S[i] + x
    keep, shots, extra = p['edit'](s, t); total = round(shots[-1][0], 2)
    A = {k: 9000 + v for k, v in L['S'].items()}; A.update({k: round(S[k], 3) for k in keep})   # unused parts of the long-form overlay lie far behind the end
    out = []; t0 = 0
    for t1, k in shots: out.append(dict(t0=round(t0, 3), t1=round(t1, 3), **k)); t0 = t1
    for a, b in zip(caps, caps[1:]): a['t1'] = min(a['t1'], b['t0'])
    json.dump(dict(total=total, lead=L['lead'], S=A, voice=voice, shots=out, caps=caps, chapters=[], v=extra), open(f'{HERE}/t{n}.json', 'w'), ensure_ascii=False, indent=1)
    print(n, 'total', total); [print(f"  {k['t0']:6.2f} {k['t1']:6.2f} {k['ko']}") for k in caps]; return out


# ---------------------------------------------------------------- 1: morning TBM
def tbm():
    def edit(s, end):
        bye = s('n30', -.13); go = s('n24', -3.05)
        return (['n24', 'n25'],
                [(s('m23b', .22), c('q6x', 0, x=0, **HOOK)), (go, c('s5', 0, x=.1, **SARA)),
                 (s('n24', -.14), c('s3', 0, x=.2, **GROUP)), (s('n24', 8.0), c('s2', 0, x=.17, **GROUP)), (bye, c('s3', 2.4, pp=1, x=.29, **SARA)), wave(bye)],
                dict(title='Meeting record<br>in <b>5 minutes</b>?', hook=[.05, s('m23b', .1)], tags=[[go, bye - .1, 'Morning TBM']], out=bye - .1, bye=bye))
    return dict(voice=[('n23', 0, None, .3), ('m23b', 0, 3.0, .3), ('n24', 0, None, 2.75), ('n25', 0, None, .9), ('n30', 0, None, .85)], edit=edit)


# ---------------------------------------------------------------- 2: site survey
def survey():
    def edit(s, end):
        bye = s('n30', -.13); go = s('n26', -1.0); a = s('m23b', 3.3)
        return (['n26'],
                [(a - .1, c('q4', 0, x=.02, pp=1, **HOOK)), (go, c('s5', 2.98, x=.1, **SARA)),
                 (s('n26', 6.0), c('s4', 0, slow=1.12, x=.07, **GROUP)), (s('n26', 9.9), c('s4', 5.4, x=.35, **SARA)), (s('n26', 13.35), c('b42', 0, x=.2, pip=0, h=900, y=130)), (bye, c('s4', 4.4, pp=1, x=.35, **SARA)), wave(bye)],
                dict(title='What your score<br><b>misses</b>', hook=[.05, a - .15], tags=[[go, bye - .1, 'Site survey']], out=bye - .1, bye=bye))
    return dict(voice=[('n16', 8.55, None, .3), ('m23b', 3.3, None, .3), ('n26', 0, None, .8), ('n30', 0, None, .85)], edit=edit)


# ---------------------------------------------------------------- 3: risk assessment and documents
def assess():
    def edit(s, end):
        bye = s('n30', -.13); go = s('n27', -.95); r = lambda x: s('n27', x)
        return (['n27', 'n28', 'm28b'],
                [(s('m23b', .22), c('q6', 1.845, slow=1.03, x=0, **HOOK)), (go, c('s5', 0, x=.1, **SARA)),
                 (r(9.0), c('s6', 0, x=.05, **DESK)), (r(11.5), c('s3', 3.4, x=.2, **GROUP)), (r(13.5), c('b15', 1.25, flip=1, pip=0, x=.1, **CUT)), (r(15.15), c('b18', 1.0, pip=2.0, x=.05, **CUT)), (r(16.6), c('b42', 1.6, pip=3.65, x=.2, **CUT)), (r(18.7), c('b26', 1.95, pip=5.1, x=.08, **CUT)),
                 (s('n28', -.6), c('s6', 6.4, pp=1, x=.05, **DESK)), (s('m28b'), c('s6', 1.0, x=.05, **DESK)), (bye, c('s7', 0, x=.0, **DESK)), wave(bye)],
                dict(title='All “medium”?<br>What’s <b>first</b>?', hook=[.05, s('m23b', .1)], tags=[[go, s('n28', -.6), 'Risk assessment'], [s('n28', -.6), bye - .1, 'Documents']], out=bye - .1, bye=bye))
    return dict(voice=[('n20', 1.5, None, .3), ('m23b', 0, 3.0, .3), ('n27', 0, None, .8), ('n28', 0, None, 1.0), ('m28b', 0, None, .5), ('n30', 0, None, .85)], edit=edit)


PLAN = {1: tbm, 2: survey, 3: assess}
if __name__ == '__main__':
    for n in [int(x) for x in sys.argv[1:]] or PLAN: build(n)
