"""KRAS EP.1 Shorts (9:16) timeline: scene order, phrase segments, burned-in captions."""
import json, re, subprocess, sys
A, P = sys.argv[1], sys.argv[2]
ORDER = [('a', 's1', .1, .25), ('b', 's2', .2, .3), ('c', 's3', .2, .3), ('d', 's4', .2, .3),
         ('e', 's5', .2, .35), ('f', 's8', .2, .3), ('g', 's9', .25, .3), ('h', None, 0, 2.4)]
# (caption text, number of speech segments it spans). [[..]] = highlighted keyword
CAP = {
 's1': [("[[붓는 것]]과 [[뿌리는 것]],", 1), ("노출이 같을까요?", 1)],
 's2': [("작업환경측정 결과가 없으면", 1), ("KRAS는 [[하루 취급량]]과 [[휘발성]]으로\n노출수준을 정합니다", 1),
        ("그래서 같은 물질 [[1L]]면", 1), ("붓든 뿌리든\n[[같은 등급]]이 나옵니다", 1)],
 's3': [("하지만 현장은 다르죠", 1), ("[[분무]]하면 미스트가 퍼지고", 1), ("[[교반]]하면 증기가 올라오고", 1),
        ("[[붓]]으로 바르면\n넓은 면에서 증발합니다", 1)],
 's4': [("[[작업시간]], [[발생원과의 거리]],", 2), ("[[밀폐 정도]]도 노출을 바꿉니다", 1),
        ("그런데 작업방식·시간·거리는\n[[계산에 없고]]", 1), ("밀폐와 환기는\n[[단순 보정]]뿐입니다", 1)],
 's5': [("유럽의 [[ECETOC TRA]]는\n작업을 [[PROC]]으로 나눠", 1), ("분무 · 혼합 · 이송을\n따로 보고", 2),
        ("[[ART]]는 활동 유형과 에너지,\n거리까지 반영합니다", 1)],
 's8': [("[[SARA AI]]는 매일 TBM에서 근로자가 말한\n[[실제 작업 내용]]을 기록하고", 1), ("AI가 [[위험요인]]을 찾아", 1), ("[[위험성평가]]로 이어줍니다", 1)],
 's9': [("안전한 오늘을 위해,", 1), ("[[사라]]가 함께할게요!", 1)],
}
def dur(f): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]).decode())
def segs(path, d):
    out = subprocess.run(['ffmpeg', '-hide_banner', '-i', path, '-af', 'silencedetect=n=-38dB:d=0.2', '-f', 'null', '-'], capture_output=True, text=True).stderr
    ss = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', out)]; se = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', out)]
    res = []; cur = 0.0
    for a, b in zip(ss, se):
        if a < 0.05: cur = b; continue
        res.append((round(cur, 3), round(a, 3))); cur = b
        if b >= d - 0.05: cur = None; break
    if cur is not None: res.append((round(cur, 3), round(d, 3)))
    return res
t = 0; scenes = []; caps = []
for sid, au, pre, post in ORDER:
    if au is None:
        scenes.append(dict(id=sid, audio=None, start=round(t, 3), n0=round(t, 3), ndur=0, end=round(t + post, 3), segs=[])); t += post; continue
    f = f'{A}/{au}.mp3'; d = dur(f); sg = segs(f, d); n0 = t + pre
    need = sum(c for _, c in CAP[au]); assert len(sg) == need, (au, sg, need)
    j = 0
    for text, c in CAP[au]:
        caps.append(dict(t0=round(n0 + sg[j][0] - .05, 3), t1=round(n0 + sg[j + c - 1][1] + .12, 3), text=text, kind='bubble' if au == 's9' else 'cap')); j += c
    end = n0 + d + post
    scenes.append(dict(id=sid, audio=au, start=round(t, 3), n0=round(n0, 3), ndur=round(d, 3), end=round(end, 3), segs=[[round(n0 + a, 3), round(n0 + b, 3)] for a, b in sg]))
    t = end
T = dict(scenes=scenes, total=round(t, 3), map={s['id']: s for s in scenes}, captions=caps)
open(f'{P}/timing.js', 'w').write('window.TIMING=' + json.dumps(T, ensure_ascii=False) + ';')
json.dump(T, open(f'{P}/timing.json', 'w'), ensure_ascii=False, indent=1)
for s in scenes: print(s['id'], s['start'], s['n0'], s['end'], [round(a - s['n0'], 2) for a, _ in s['segs']])
print('TOTAL', T['total'], 'captions', len(caps))
