import json, subprocess, sys
A, P = sys.argv[1], sys.argv[2]
ORDER = [  # (dom id, narration file, pre-pad, post-pad)
    ('s6', 'v3_a', .5, .9), ('s17', 'v3_b', .7, 1.6), ('s2', 'n02b', .5, .867938), ('s7', 'n07', .6, .45),
    ('s8', 'n08', .4, .45), ('s9', 'n09', .6, .45), ('s1', 'v2_opp', .8, .45), ('s15', 'v2_prog', .5, .5),
    ('s10', 'n10', .6, .45), ('s11', 'n11', .4, .45), ('s12', 'n12', .6, .6), ('s13', 'v2_cta', .6, .45),
    ('s16', 'v2_outro', .6, 2.8), ('s18', None, 0, 7.6)]
t = 0; out = []
for k, (sid, au, pre, post) in enumerate(ORDER):
    d = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'{A}/{au}.mp3']).decode()) if au else 0.0
    n0 = t + pre; end = n0 + d + post
    out.append(dict(i=k, id=sid, audio=au, start=round(t, 3), n0=round(n0, 3), ndur=round(d, 3), end=round(end, 3))); t = end
T = dict(scenes=out, total=round(t, 3), map={s['id']: s for s in out})
json.dump(T, open(f'{P}/timing.json', 'w'), indent=1, ensure_ascii=False)
open(f'{P}/timing.js', 'w').write('window.TIMING=' + json.dumps(T, ensure_ascii=False) + ';')
for s in out: print(s['id'], s['audio'], s['start'], s['n0'], s['end'])
print('TOTAL', T['total'])
