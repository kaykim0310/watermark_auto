"""Shorts (9:16) timeline: scene order, phrase segments and burned-in captions."""
import json, re, subprocess, sys, os
A, P = sys.argv[1], sys.argv[2]
ORDER = [('v1', 's_hook', .2, .35), ('v2', 's_v3_a', .3, .45), ('v3', 's_n07', .35, .35),
         ('v4', 's_n08', .3, .45), ('v5', 's_v2_cta', .3, .45), ('v6', 's_v3_b', .45, 2.4)]
# caption text per clip; (text, number of speech segments it spans). [[..]] = highlighted keyword
CAP = {
 's_hook': [("2027년,", 1), ("[[중소기업]] 위험성평가에\n[[AI]]를 도입하면", 1), ("비용의 [[최대 80%]]를\n지원받을 수 있습니다", 1)],
 's_v3_a': [("[[주식회사 힐스]]가 만든\nAI 안전 코디네이터", 1), ("[[SARA AI]]입니다", 1)],
 's_n07': [("SARA AI는 매일 아침\n[[TBM]]에서 시작됩니다", 1), ("근로자는 [[TBM 시작하기]]\n버튼 하나만 누르고", 1), ("평소처럼 이야기하면 됩니다", 1),
           ("말로 하면\n[[기록은 자동으로]] 남고", 1), ("AI가 대화 속 [[위험요인]]을\n찾아 정리합니다", 1)],
 's_n08': [("관리자는 확인 현황을 살펴보고", 1), ("중요한 위험요인을 [[선별]]합니다", 1), ("그리고 [[AI 위험성평가]] 분석으로", 2), ("평가부터 [[개선활동]]까지\n한 번에 관리합니다", 1)],
 's_v2_cta': [("지원기간은 지원결정일부터\n[[10월 말]]까지", 1), ("2027 상생협력사업,", 1), ("지금 [[주식회사 힐스]]의\nSARA AI와 함께 준비하세요", 1)],
 's_v3_b': [("[[위험이 사라지다]]", 1)],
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
    f = f'{A}/{au}.mp3'; d = dur(f); sg = segs(f, d); n0 = t + pre
    need = sum(c for _, c in CAP[au]); assert len(sg) == need, (au, sg, need)
    j = 0
    for text, c in CAP[au]:
        caps.append(dict(t0=round(n0 + sg[j][0] - .05, 3), t1=round(n0 + sg[j + c - 1][1] + .12, 3), text=text)); j += c
    end = n0 + d + post
    scenes.append(dict(id=sid, audio=au, start=round(t, 3), n0=round(n0, 3), ndur=round(d, 3), end=round(end, 3), segs=[[round(n0 + a, 3), round(n0 + b, 3)] for a, b in sg]))
    t = end
T = dict(scenes=scenes, total=round(t, 3), map={s['id']: s for s in scenes}, captions=caps)
open(f'{P}/shorts_timing.js', 'w').write('window.TIMING=' + json.dumps(T, ensure_ascii=False) + ';')
os.makedirs(f'{P}/shorts_mix', exist_ok=True)
json.dump(T, open(f'{P}/shorts_mix/timing.json', 'w'), ensure_ascii=False, indent=1)
for s in scenes: print(s['id'], s['start'], s['n0'], s['end'], [round(a - s['n0'], 2) for a, _ in s['segs']])
print('TOTAL', T['total'], 'captions', len(caps))
