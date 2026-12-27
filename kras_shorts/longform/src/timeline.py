"""Single source of truth for the long-form edit: voice placement, shots, captions -> timing.json (+ SRT files)."""
import json, os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); AUD = f'{ROOT}/audio'
OUT = os.environ.get('LF_OUT', HERE)


def dur(f):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))


# id, recording, from, to (None = end), silence before it
CH = 1.3
VOICE = [
    ('a1', 'n01', 0, 7.95, .6), ('a2', 'm01b', 0, None, .35), ('a3', 'n01', 14.40, None, .25),
    ('n02', 'n02', 0, None, CH), ('n03', 'n03', 0, None, .5), ('n04', 'n04', 0, None, .45), ('n05', 'n05', 0, None, .5),
    ('n06', 'n06', 0, None, CH), ('n07', 'n07', 0, None, .5), ('n08', 'n08', 0, None, .55), ('n09', 'n09', 0, None, .5), ('n10', 'n10', 0, None, .45),
    ('n11', 'n11', 0, None, CH), ('n12', 'n12', 0, None, .5), ('n13', 'n13', 0, None, .5),
    ('n14', 'n14', 0, None, CH), ('n15', 'n15', 0, None, .5), ('n16', 'n16', 0, None, .5),
    ('n17', 'n17', 0, None, CH), ('n18', 'n18', 0, None, .5), ('n19', 'n19', 0, None, .5),
    ('n20', 'n20', 0, None, CH), ('n21', 'n21', 0, None, .5), ('n22', 'n22', 0, None, .55),
    ('n23', 'n23', 0, 4.65, 1.2), ('m23b', 'm23b', 0, None, .45),
    ('n24', 'n24', 0, None, 3.3), ('n25', 'n25', 0, None, .9), ('n26', 'n26', 0, None, 1.7), ('n27', 'n27', 0, None, 1.5),
    ('n28', 'n28', 0, 3.6, 1.0), ('m28b', 'm28b', 0, None, .5),
    ('n29', 'n29', 0, None, 1.2), ('n30', 'n30', 0, None, .6),
]
ENDCARD = 5.2
S = {}; t = 0; voice = []
for i, f, a, b, gap in VOICE:
    d = (b if b is not None else dur(f'{AUD}/{f}.mp3')) - a
    t += gap; S[i] = t; voice.append(dict(id=i, file=f, ss=a, start=round(t, 3), dur=round(d, 3))); t += d
E = {v['id']: v['start'] + v['dur'] for v in voice}
TOTAL = round(t + ENDCARD, 2)
LEAD = .7                     # a question clip starts this long before SARA speaks
s = lambda i, x=0: S[i] + x

# Lip-synced clips: offset = how much later the voice sits inside the clip than in the clean recording (sync.py)
SYNC = {'s1': .29, 's2': .14, 's5': -.22, 's7': 0.0, 's8': .13}

# ---------------------------------------------------------------- shots: (end time, clip or panels, options)
# opts: ss start in clip, zoom (factor, x 0..1, y 0..1), slow factor, pp ping-pong, pan crop position for panels (0..1)
P = lambda *cl: dict(panels=list(cl))
c = lambda src, ss=0, **k: dict(src=src, ss=ss, **k)
SHOTS = [
    # opening
    (s('a1', 1.75), c('b01', .4)), (s('a1', 3.3), c('b02', .5)), (s('a1', 5.05), c('b03', 0)), (s('a2', -.29), c('b04', 1.55, slow=1.2)),
    (s('a3', -.05), c('s1', 0)),
    (s('a3', 1.9), c('s4', .3)), (s('a3', 3.7), c('s2', .6)), (s('n02', -LEAD), c('s6', .2)),
    # 1 same 1L
    (s('n03', -.2), c('q1', 0)),
    (s('n03', 3.3), c('b03', 2.0, slow=1.15)), (s('n03', 6.55), c('b05', .3)), (s('n04', -.2), P(c('b05', 0, pan=.38), c('b01', .4, pan=.56))),
    (s('n04', 5.0), P(c('ep1/v05', 0, slow=1.05), c('ep1/v06', 0, slow=1.05))),
    (s('n05', -.25), P(c('b08c', 0, slow=1.5), c('ep1/v09', 0, slow=1.5), c('b13', 0, pan=.52, slow=1.5))),
    (s('n05', 6.0), c('b07', 0, slow=1.05)), (s('n06', -LEAD), c('b06', 0, slow=1.12)),
    # 2 carcinogen
    (s('n07', -.2), c('q2', 0)),
    (s('n07', 3.65), c('b11', 0)), (s('n07', 16.95), c('q2x', 0, pp=1)), (s('n07', 20.95), c('b16', 0)), (s('n08', -.25), c('b12', .5)),
    (s('n08', 3.55), c('b14', 3.6, pp=1, slow=1.33)), (s('n09', -.2), c('b17', .4)),
    (s('n09', 1.6), c('b15', 1.25)), (s('n09', 7.95), P(c('b11', .5, pan=.56, slow=1.25), c('b16', .2, pan=.5, slow=1.35), c('b08c', 0, slow=1.4))),
    (s('n09', 10.5), c('b41', 0)), (s('n10', -.2), c('b18', 0)),
    (s('n10', 4.5), c('b13', .3)), (s('n11', -LEAD), c('q2x', 3.1)),
    # 3 product vs ingredients
    (s('n12', -.15), c('q3', 0, slow=1.05)),
    (s('n12', 2.6), c('b19', 0)), (s('n12', 7.15), c('b43n', 0)), (s('n12', 12.25), c('b43n', 4.55, pp=1, zoom=(1.2, .95, .02))), (s('n13', -.2), c('b20c', .5)),
    (s('n13', 4.1), c('b19', .7)), (s('n14', -LEAD), c('q3', .2, pp=1)),
    # 4 skin
    (s('n15', -.2), c('q4', 0)),
    (s('n15', 5.95), c('b23', 0, slow=1.25)), (s('n15', 11.05), c('b24', 0, slow=1.05)), (s('n16', -.15), c('b25', 1.6, slow=1.1)),
    (s('n16', 2.6), c('b30', 0)), (s('n16', 5.1), c('b29', 0)), (s('n16', 8.25), c('b26', 1.9, slow=1.4)), (s('n17', -LEAD), c('q4', .3)),
    # 5 measured, re-scored
    (s('n17', 4.55), c('q5', 0)), (s('n17', 6.5), c('b33', 0)), (s('n18', -.2), c('b28', 0, slow=1.2)),
    (s('n18', 9.45), c('b30', 0, pp=1)), (s('n19', -.2), c('b41', .9)), (s('n20', -LEAD), c('q5x', 0, pp=1)),
    # 6 all medium
    (s('n21', -.2), c('q6', 0, slow=1.03)),
    (s('n21', 7.0), c('q6x', 0)), (s('n21', 10.85), c('b32', 0)), (s('n22', -.25), c('b31n', 0)), (s('n23', -.55), c('q6x', 5.2, pp=1)),
    # demo 1
    (s('n23', 2.0), c('b32', 3.4)), (s('m23b', .22), c('b06', 1.6)),
    (s('m23b', 6.25), c('s5', 0)),
    # demo 2 TBM
    (s('n24', -.14), c('s3', 0)), (s('n24', 7.9), c('s2', 0)), (s('n26', -1.25), c('s3', 2.4, pp=1)),
    # demo 3 site survey
    (s('n26', 9.9), c('s4', 0, slow=1.12)), (s('n26', 13.35), c('b42', 0)), (s('n27', -1.1), c('s4', 4.4, pp=1)),
    # demo 4 risk assessment
    (s('n27', 9.0), c('s6', 0)), (s('n27', 11.5), c('s3', 3.4)), (s('n27', 13.5), c('b15', 1.25, flip=1)), (s('n27', 15.15), c('b18', 1.0)), (s('n27', 16.6), c('b42', 1.6)), (s('n27', 18.7), c('b26', 1.95)),
    (s('n28', -.6), c('s6', 6.4, pp=1)),
    # demo 5 paperwork
    (s('m28b'), c('s6', 1.0)), (s('n29', -1.12), c('s7', 0)),
    # ending
    (s('n29', 1.35), c('b33', 0, slow=1.25)), (s('n29', 2.5), c('b43n', 1.0)), (s('n29', 5.4), c('b29', 0)), (s('n29', 8.7), c('b45', 1.2)), (s('n30', -.13), c('s1', 0)),
    (s('n30', 3.92), c('s8', 0)), (TOTAL, c('s1', .05, loop=1.1, slow=1.5)),
]

# ---------------------------------------------------------------- captions (voice id, from, to, English, Korean)
CAPS = [
    ('a1', 0, 3.3, 'You run a chemical risk assessment every year.', '화학물질 위험성평가, 매년 하고 계시죠?'),
    ('a1', 3.45, 7.95, 'But does that score really reflect the risk on the shop floor?', '그런데 그 점수, 정말 현장의 위험을 말해주고 있을까요?'),
    ('a2', 0, 3.0, "I'm SARA, your AI safety coordinator.", '저는 AI 안전 코디네이터 사라예요.'),
    ('a2', 3.15, 6.77, "Let's look at six blind spots in today's assessment.", '현행 평가의 여섯 가지 사각지대를 짚어보고,'),
    ('a3', 0, 5.8, "Then I'll show you live how SARA AI changes the shop floor.", '마지막에는 SARA AI로 현장을 바꾸는 과정을 직접 시연해 드릴게요.'),
    ('n02', 0, 4.7, 'One: pouring vs. spraying. Is the exposure really the same?', '첫 번째. 붓는 것과 뿌리는 것, 노출이 같을까요?'),
    ('n03', 0, 6.55, 'Without measurement data, exposure is set by daily quantity and volatility.', '측정 결과가 없으면, 현행 평가는 하루 취급량과 휘발성으로 노출수준을 정합니다.'),
    ('n03', 6.75, 11.3, 'One liter gets the same grade, poured or sprayed.', '같은 물질 1리터면, 붓든 뿌리든 같은 등급이죠.'),
    ('n04', 0, 4.95, 'But spraying spreads mist, and stirring releases vapor.', '하지만 분무는 미스트를 흩뿌리고, 교반은 증기를 끌어올립니다.'),
    ('n04', 5.1, 8.9, 'Time, distance and enclosure change exposure too,', '작업시간과 거리, 밀폐 정도도 노출을 바꾸는데,'),
    ('n04', 8.95, 12.1, 'but none of that is in the calculation.', '이런 정보는 계산에 들어가지 않습니다.'),
    ('n05', 0, 5.95, "Europe's ECETOC TRA sorts tasks by process category, or PROC.", '유럽의 ECETOC TRA는 작업을 PROC, 즉 공정 범주로 나눠 보고,'),
    ('n05', 6.05, 11.0, 'ART adds activity type, energy and distance.', 'ART는 활동 유형과 에너지, 거리까지 반영합니다.'),
    ('n06', 0, 4.5, 'Two: is every carcinogen automatically top risk?', '두 번째. 발암물질이면 무조건 최고 위험일까요?'),
    ('n07', 0, 3.6, 'CMR substances automatically get hazard grade 4.', 'CMR 물질은 유해성이 자동으로 4등급입니다.'),
    ('n07', 3.8, 6.45, "With exposure grade 3, that's 12 points.", '노출수준 3이면 12점.'),
    ('n07', 6.65, 10.25, 'Add local exhaust: 8. Add enclosure: 4.', '국소배기를 달면 8점, 밀폐하면 4점.'),
    ('n07', 10.4, 16.85, "But in the KOSHA guide's example criteria, a CMR scoring 4 is still “not acceptable.”", "그런데 공단 해설서의 예시 기준에서는, CMR이면 4점도 '허용 불가'입니다."),
    ('n07', 17.05, 20.8, "PPE and shorter task time aren't even counted.", '보호구나 작업시간 단축은 점수에 들어가지도 않죠.'),
    ('n07', 21.05, 24.2, 'The verdict never changes, so the spending repeats.', '판정이 그대로이니, 투자가 반복됩니다.'),
    ('n08', 0, 3.55, 'Tens of millions of won on exhaust for a product with 1% carcinogen?', '발암물질 1% 제품에 수천만 원 배기장치?'),
    ('n08', 3.65, 6.7, 'Measure first, then invest.', '먼저 재고, 그다음 투자하세요.'),
    ('n09', 0, 1.5, 'Check substitution first.', '대체를 먼저 검토하고,'),
    ('n09', 1.55, 7.9, 'Apply low-cost fixes now: PPE, closed containers, shorter task time.', '보호구와 용기 밀폐, 작업시간 단축 같은 저비용 대책은 바로 적용합니다.'),
    ('n09', 8.1, 14.1, 'Then measure task by task, and size further controls to the results.', '그다음 작업 단위로 측정하고, 결과에 맞는 수준으로 추가 대책을 정합니다.'),
    ('n10', 0, 4.45, 'Legal duties for enclosure and local exhaust still apply.', '법이 정한 밀폐설비와 국소배기 의무는 그와 별개로 지키고,'),
    ('n10', 4.5, 10.7, 'For non-threshold carcinogens, keep to ALARA even below the exposure limit.', '역치가 없는 발암물질은 노출기준 미만이라도 ALARA 원칙을 유지합니다.'),
    ('n11', 0, 4.15, 'Three: you use products, so why assess ingredients?', '세 번째. 제품을 쓰는데, 평가는 성분으로?'),
    ('n12', 0, 2.55, 'Sites work with a can of thinner,', '현장은 시너 한 통 단위로 쓰는데,'),
    ('n12', 2.65, 7.05, 'but the assessment takes the MSDS apart, ingredient by ingredient.', '평가는 MSDS 속 성분을 하나씩 꺼내서 따로 합니다.'),
    ('n12', 7.2, 12.2, 'Trade secrets get substitute data, and contents are only given as ranges.', '영업비밀 성분은 대체자료로, 함유량은 범위로만 적혀 있고,'),
    ('n12', 12.5, 15.95, 'Any MSDS error becomes an assessment error.', 'MSDS의 오류는 그대로 평가 오류가 됩니다.'),
    ('n13', 0, 4.1, "Germany's EMKG sets the control level per product.", '독일의 EMKG는 제품 단위로 관리 수준을 정합니다.'),
    ('n13', 4.2, 7.1, 'But it still starts from the MSDS.', '그래도 출발점은 MSDS.'),
    ('n13', 7.35, 11.15, 'If the MSDS is wrong, the risk assessment is wrong.', 'MSDS가 틀리면, 위험성평가도 틀립니다.'),
    ('n14', 0, 3.5, "Four: safe as long as you don't breathe it in?", '네 번째. 숨만 쉬면 안전할까요?'),
    ('n15', 0, 5.85, 'Assessment centers on inhalation, so skin-absorbed substances are underestimated.', '현행 평가는 흡입 경로가 중심이라, 피부로 흡수되는 물질은 과소평가됩니다.'),
    ('n15', 6.35, 14.3, 'With solvents like DMF, urinary metabolites can run high even when air levels are low.', 'DMF처럼 피부로 잘 흡수되는 용제는, 공기 중 농도가 낮아도 소변 속 대사물질이 높게 나올 수 있습니다.'),
    ('n16', 0, 2.6, 'Estimate dermal exposure with TRA,', 'TRA로 피부 노출을 따로 산출하고,'),
    ('n16', 2.65, 8.15, 'confirm it with biomonitoring, and match the glove material to the substance.', '생물학적 모니터링으로 확인하고, 물질에 맞는 장갑 재질을 고르세요.'),
    ('n16', 8.4, 12.0, 'Pick the wrong glove, and the assessment means nothing.', '장갑 하나 잘못 고르면, 평가는 무의미합니다.'),
    ('n17', 0, 4.4, 'Five: you measured it, so why turn it back into a score?', '다섯 번째. 측정해놓고 왜 다시 점수를 매길까요?'),
    ('n17', 4.7, 9.6, "Measurement labs will tell you: that's not how to use the number.", '측정기관이 말합니다. 그 숫자, 그렇게 쓰면 안 됩니다.'),
    ('n18', 0, 5.4, "Whether it's 11% or 49% of the exposure limit, it's the same grade 2.", '노출기준의 11%든 49%든, 똑같이 2등급.'),
    ('n18', 5.5, 9.4, 'Hard-won numbers get flattened into four grades,', '힘들게 얻은 정량값이 네 칸짜리 등급으로 뭉개지고,'),
    ('n18', 9.45, 13.2, "and a single day's sample isn't representative.", '하루 측정값 하나로는 대표성도 부족합니다.'),
    ('n19', 0, 5.9, 'Sample repeatedly, estimate the 95th percentile, and compare it with the limit.', '여러 번 측정해 95퍼센타일 노출 추정치를 구하고, 노출기준과 비교하세요.'),
    ('n19', 6.0, 8.5, 'Under 10%: keep current controls.', '10% 미만은 현행 유지,'),
    ('n19', 8.6, 12.35, 'Up to 50%: better work methods and PPE.', '50%까지는 작업방법 개선과 보호구,'),
    ('n19', 12.5, 14.95, 'Up to 100%: engineering controls.', '100%까지는 공학적 대책,'),
    ('n19', 15.0, 17.8, 'Over 100%: substitute or enclose immediately.', '넘으면 대체나 밀폐를 즉시.'),
    ('n19', 17.95, 22.0, 'CMR substances follow the same criteria, plus ALARA.', 'CMR 물질도 이 기준에, ALARA를 더하면 됩니다.'),
    ('n20', 0, 5.05, 'Six: if everything comes out “medium,” where do you start?', "여섯 번째. 결과가 전부 '중간'이면, 무엇부터 할까요?"),
    ('n21', 0, 6.95, 'In a 4×4 grid, 10 of the 16 cells land in “medium” or “high.”', "4단계 곱하기 4단계, 열여섯 칸 중 열 칸이 '보통'과 '높음'에 몰립니다."),
    ('n21', 7.1, 10.75, 'Nothing stands out, so it ends as paperwork.', '우선순위를 못 가리니, 평가는 서류로 끝납니다.'),
    ('n21', 10.95, 14.9, "Assessed, but nothing changed? Then it's just paperwork.", '평가는 했는데 바뀐 게 없다면, 그건 서류입니다.'),
    ('n22', 0, 1.5, 'The fix has three steps.', '해법은 세 단계.'),
    ('n22', 1.55, 3.4, 'Screen with the current method.', '현행 평가로 선별하고,'),
    ('n22', 3.45, 8.8, 'Model the top substances with Stoffenmanager, TRA or ART.', '상위 물질은 Stoffenmanager, TRA, ART로 정량 추정하고,'),
    ('n22', 8.85, 12.7, 'Confirm by measurement and statistics, then choose controls.', '측정과 통계로 확정한 뒤 대책을 정합니다.'),
    ('n23', 0, 4.65, 'Even good controls are just paper if they never reach the shop floor.', '대책이 정해져도, 현장에서 실행되지 않으면 그것도 서류입니다.'),
    ('m23b', 0, 2.85, 'So now, let me show you myself.', '그럼 이제, 제가 직접 보여드릴게요.'),
    ('m23b', 3.05, 5.88, "Let's follow the paint shop through its day.", '도장반의 하루를 같이 따라가 볼까요?'),
    ('n24', 0, 2.72, "“Today we're spray painting with thinner in the booth.", '(반장) 오늘은 부스에서 시너로 분무 도장합니다.'),
    ('n24', 2.75, 4.9, 'The hood suction is a bit weak,', '(반장) 후드 흡입이 좀 약하고,'),
    ('n24', 4.92, 8.1, 'and the gloves are thin, so it keeps getting on my hands.”', '(반장) 장갑이 얇아서 손에 자꾸 묻어요.'),
    ('n25', 0, 2.72, 'The foreman taps the button and talks as usual.', '반장님이 버튼을 누르고 평소처럼 말하면,'),
    ('n25', 2.75, 4.5, 'Speech becomes text,', '말이 글이 되고,'),
    ('n25', 4.75, 8.8, 'and AI picks out the hazards and fills in the assessment table.', 'AI가 위험요인을 골라 위험성평가표에 넣어줍니다.'),
    ('n25', 8.95, 11.5, 'Check the PPE, sign with a fingertip,', '보호구 체크와 손가락 서명까지,'),
    ('n25', 11.6, 14.3, 'and the meeting record is done in five minutes.', '아침 5분이면 회의록 완성.'),
    ('n26', 0, 6.0, 'With the site survey app, the safety manager gathers photos and voice notes as evidence.', '안전담당자는 현장조사 앱으로 부스를 돌며, 사진과 음성으로 증거를 모읍니다.'),
    ('n26', 6.2, 10.2, 'Set the process to “Painting,” and records sort themselves.', "공정을 '도장'에 맞춰두면 기록이 알아서 분류되고,"),
    ('n26', 10.25, 13.3, "Workers' comments stay anonymous.", '근로자의 한마디는 익명으로 남습니다.'),
    ('n26', 13.45, 18.7, 'Work methods and glove condition, missing from the score sheet, are now on record.', '점수표에 없던 작업방식과 장갑 상태가, 이렇게 기록이 됩니다.'),
    ('n27', 0, 3.95, 'AI reviews the photos again and finds hazards.', '모은 사진은 AI가 다시 분석해서 위험요인을 찾아주고,'),
    ('n27', 4.0, 8.8, 'Pick likelihood and severity, and the grade is calculated for you.', '가능성과 중대성만 고르면 등급은 자동으로 계산됩니다.'),
    ('n27', 9.0, 11.5, 'Controls follow a set order.', '감소대책은 정해진 순서대로.'),
    ('n27', 11.53, 13.5, 'Eliminate or substitute.', '없애거나 바꾸기,'),
    ('n27', 13.55, 15.15, 'Engineer it out.', '설비로 막기,'),
    ('n27', 15.2, 16.6, 'Set work rules.', '규칙으로 막기,'),
    ('n27', 16.65, 18.7, 'PPE is the last resort.', '보호구는 마지막 보루.'),
    ('n27', 18.8, 21.98, 'Who does what by when goes into the action plan,', '누가 언제까지 할지 실행계획으로 남기고,'),
    ('n27', 22.02, 24.5, 'and on the risk map, red pins come first.', '위험지도에는 빨간 핀부터.'),
    ('n27', 24.7, 27.6, 'You see at a glance what to fix first.', '무엇을 먼저 할지 한눈에 보입니다.'),
    ('n28', 0, 3.6, 'For the regulation and annual plan, just fill in the blanks.', '실시규정과 계획서는 빈칸만 채우면 완성.'),
    ('m28b', 0, 2.0, 'Of course, I only make suggestions.', '물론 저는 제안만 해요.'),
    ('m28b', 2.1, 4.99, 'Always let a person make the final check!', '마지막 확인은 꼭 사람이 해주세요!'),
    ('n29', 0, 5.35, 'For measurement, MSDS and quantitative assessment: THE HEALSE experts.', '작업환경측정과 MSDS, 정량 노출평가는 힐스 전문가와.'),
    ('n29', 5.4, 8.7, 'For every day on site: me, SARA AI.', '매일의 현장은 저, SARA AI와.'),
    ('n29', 8.75, 11.3, 'Contact THE HEALSE.', '주식회사 힐스에 문의하세요.'),
    ('n30', 0, 3.32, 'For a safe day today, SARA is with you!', '안전한 오늘을 위해, 사라가 함께할게요!'),
]
caps = [dict(t0=round(s(i, a), 3), t1=round(min(s(i, b), E[i] + .3), 3), en=en, ko=ko) for i, a, b, en, ko in CAPS]
for a, b in zip(caps, caps[1:]): assert a['t1'] <= b['t0'] + .001, (a, b)

CHAPS = [(0, '오프닝: 그 점수, 현장의 위험을 말해주나요?'), (s('n02', -LEAD), '1. 같은 1L, 같은 위험?'), (s('n06', -LEAD), '2. 발암물질이면 무조건 최고 위험?'),
         (s('n11', -LEAD), '3. 제품을 쓰는데 평가는 성분으로?'), (s('n14', -LEAD), '4. 숨만 쉬면 안전?'), (s('n17', -LEAD), '5. 측정해놓고 왜 다시 점수를?'),
         (s('n20', -LEAD), "6. 전부 '중간'이면 무엇부터?"), (s('n23', -.55), 'SARA AI 시연: 도장반의 하루'), (s('n29', -1.12), '마무리: 힐스 전문가와 SARA AI')]

if __name__ == '__main__':
    prev = 0; shots = []
    for t1, k in SHOTS:
        assert t1 > prev + .3, (t1, prev, k); shots.append(dict(t0=round(prev, 3), t1=round(t1, 3), **k)); prev = t1
    # wherever SARA is not in the picture she stays on screen as a small talking bubble (not over the opening hook)
    run = None
    for sh in shots:
        if all(k['src'][0] in 'be' for k in sh.get('panels', [sh])) and sh['t0'] > S['a2'] and sh['t0'] < S['n29'] + 8.6:
            run = sh['t0'] if run is None else run; sh['pip'] = round(sh['t0'] - run, 3)
        else: run = None
    json.dump(dict(total=TOTAL, lead=LEAD, S={k: round(v, 3) for k, v in S.items()}, E={k: round(v, 3) for k, v in E.items()}, voice=voice, shots=shots, caps=caps,
                   chapters=[dict(t=round(a, 2), title=b) for a, b in CHAPS]), open(f'{OUT}/timing.json', 'w'), ensure_ascii=False, indent=0)
    ts = lambda x: '%02d:%02d:%02d,%03d' % (x // 3600, x % 3600 // 60, x % 60, round(x % 1 * 1000) % 1000)
    for lang in ('en', 'ko'):
        open(f'{OUT}/subs_{lang}.srt', 'w').write('\n'.join(f"{n}\n{ts(k['t0'])} --> {ts(k['t1'])}\n{k[lang]}\n" for n, k in enumerate(caps, 1)))
    print('total', TOTAL, '%d:%02d' % divmod(TOTAL, 60), 'shots', len(shots), 'caps', len(caps))
    # source coverage: warn when a shot needs more footage than the clip holds
    for sh in shots:
        for k in sh.get('panels', [sh]):
            f = f"{ROOT}/../ep01/clips/{k['src'][4:]}.mp4" if k['src'].startswith('ep1/') else f"{ROOT}/clips/{k['src']}.mp4"
            need = (sh['t1'] - sh['t0']) / k.get('slow', 1); have = dur(f) - k['ss']
            if k.get('pp'): have = have + dur(f)
            if k.get('loop'): have = 99
            if need > have + .05: print(f"  short: {k['src']} at {sh['t0']:.1f}s needs {need:.2f}s has {have:.2f}s")
    print(' / '.join('%d:%02d %s' % (a // 60, a % 60, b) for a, b in CHAPS))
