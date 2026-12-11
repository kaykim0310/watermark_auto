"""KRAS EP.1 Shorts (9:16) timeline: scene order, phrase segments, burned-in captions."""
import json, re, subprocess, sys
A, P = sys.argv[1], sys.argv[2]
ORDER = [('a', 's1', .1, .25), ('b', 's2', .2, .3), ('c', 's3', .2, .3), ('d', 's4', .2, .3),
         ('e', 's5', .2, .35), ('f', 's1', .35, .45), ('g', 's9', .2, .3), ('h', None, 0, 2.4)]
# (caption text, number of speech segments it spans). [[..]] = highlighted keyword
CAP = {
 's1': [("[[Pouring]] vs. [[spraying]]:", 1), ("is the exposure the same?", 1)],
 's2': [("Without workplace measurement data,", 1),
        ("[[chemical risk assessment]] sets exposure\nby [[daily quantity]] and [[volatility]]", 2),
        ("So with 1L of the same substance,", 1), ("pour it or spray it,\nyou get [[the same grade]]", 2)],
 's3': [("But the shop floor is different.", 1), ("[[Spraying]] spreads mist,", 1), ("[[stirring]] releases vapor,", 1),
        ("and [[brushing]] evaporates\nfrom a wide surface.", 1)],
 's4': [("[[Task duration]],\n[[distance from the source]],", 2), ("and [[enclosure]] change exposure too.", 1),
        ("Yet work method, duration and distance\nare [[not in the calculation]],", 1),
        ("and enclosure and ventilation\nget only a [[simple correction]].", 1)],
 's5': [("Europe's [[ECETOC TRA]] sorts tasks\ninto [[PROC]] categories,", 1), ("treating spraying, mixing\nand transfer separately,", 2),
        ("and [[ART]] factors in activity type,\nenergy and distance.", 1)],
 's8': [("Every day at TBM, [[SARA AI]] records\nwhat workers [[actually do]],", 1), ("AI finds the [[hazards]],", 1),
        ("and links them to\nthe [[risk assessment]].", 1)],
 's9': [("For a safe day today,", 1), ("[[SARA]] is with you!", 1)],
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
