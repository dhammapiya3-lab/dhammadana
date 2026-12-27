#!/usr/bin/env python3
"""python3 xlsx.py rows.json 결과.xlsx [docs.md] — 시트: 고친 곳 · 검토해볼 부분 · 검토할 부분 (원서와 다름) · 묶음별 합계 (만든 뒤 recalc). docs.md 는 같은 내용의 Docs 용 표"""
import json, sys
from openpyxl import Workbook
from openpyxl.cell.rich_text import CellRichText, TextBlock
from openpyxl.cell.text import InlineFont
from openpyxl.styles import Font, Alignment, PatternFill
R = json.load(open(sys.argv[1]))
CATS = ['조건 지어진', '오자·빠진 글자', '빠알리어 한글 표기', '조사·표현', '로마자 빠알리어 표기', '띄어쓰기·부호']
GRP = {'조건 지어진': [1,6,7,9,11,13,16,17,31,32], '빠알리어 한글 표기': [12,19,26,50,51,52,53,93,95], '조사·표현': [10,15,21,54,106]}
WHY = {**{k: '깨달음의 요인 목록의 ‘법을 조사함’과 같은 요인' for k in (22, 23, 24)}, 12: '33쪽 표기 ‘빳싸띠’로 고치고, 운영자 요청으로 로마자 원문을 더함 (이띠웃따까 49)', 80: '뒤 풀이가 ‘공덕행’이라 puñña(공덕)가 맞음 — paññā 는 지혜',
 93: '바로 뒤 ‘아놀리나욷띠따’의 반대말이므로 olīna(움츠러듦)가 맞음', 114: '몸·말·마음의 나쁜 행위이므로 duccarita 가 맞음 — duccasīlā 라는 꼴은 없음',
 3: '한글 파일의 글과 문맥으로 ‘법의’를 넣음', 25: '앞뒤 번호와 같은 꼴로', 18: '바로 뒤 ‘차원’의 뜻으로 정신적이 맞음', 60: '법구경 276번 게송의 6차 결집본 꼴', 61: '법구경 276번 게송의 6차 결집본 꼴',
 110: '법구경 27번 게송의 6차 결집본 꼴', 113: '법구경 32번 게송의 6차 결집본 꼴', 89: '책 안에서 많이 쓴 ṃ 로 통일', 21: '괄호 앞말 ‘담마’에 맞춤', 26: '책 이름 표기', 106: '우리말로 자연스러운 표현'}
DEF = {'조건 지어진': '운영자 결정 — ‘조건 지어진’으로 통일', '오자·빠진 글자': '인쇄본 오자', '빠알리어 한글 표기': '빤디따라마 표기로 통일', '조사·표현': '문장에 맞는 말로', '로마자 빠알리어 표기': '부호·붙임표·대소문자를 바르게 통일'}
import re
NEW = {'117쪽': ('빠알리어 한글 표기', '테리가타 27~28번 찓따(Cittā) 장로니의 게송과 주석서 이야기에 맞춤, 빤디따라마 표기(t 받침 ㄷ) — Gitta 라는 이름은 테리가타·주석서에 없음'), '12쪽': ('조사·표현', '문장에 맞는 말로'), '77쪽': ('오자·빠진 글자', '땅이름 오자')}
k = 0   # GRP·WHY 번호는 2026-12-26 첫 목록(115곳) 차례
for x in R:
    if set(x['src']) <= {'ed920b30', '9cf15dea'}:
        x['cat'], x['why'] = NEW.get(x['page'], ('오자·빠진 글자', '인쇄본 오자')); x['pdf'] = str(int(re.sub(r'\D', '', x['page'])) + 1) + '쪽'; continue
    if set(x['src']) == {'436424a8'}:   # 2026-12-27 운영자 요청 8곳
        x['cat'], x['why'] = '빠알리어 한글 표기', DEF['빠알리어 한글 표기']; x['pdf'] = str(int(re.sub(r'\D', '', x['page'])) + 1) + '쪽'; continue
    if set(x['src']) <= {'d202bb94', '24e29964'}:
        x['cat'], x['why'] = '띄어쓰기·부호', '쉼표 빠짐' if x['page'] == '120쪽' else '띄어쓰기'; x['pdf'] = str(int(re.sub(r'\D', '', x['page'])) + 1) + '쪽'; continue
    k += 1
    c = next((g for g, v in GRP.items() if k in v), None) or ('로마자 빠알리어 표기' if re.search('[A-Za-z]', x['before']) else '오자·빠진 글자')
    x['cat'] = c; x['why'] = WHY.get(k, DEF[c]); x['pdf'] = str(int(re.sub(r'\D', '', x['page'])) + 1) + '쪽'
R = [x for c in CATS for x in R if x['cat'] == c]
CHECK = [
 ('62쪽', ('숙달된 ', '인격의 도야로써', ' 수행자는'), '‘인격을 닦음으로써’라는 뜻이라 문장이 통합니다. 고치지 않고 두었습니다.', '그대로 두기를 추천'),
 ('91쪽', ('또한 ', '적절할 때', ', 스승은 수행자가 성취한 지혜들에 대해'), '‘적절한 때에’라는 뜻이라 문장이 통합니다. 고치지 않고 두었습니다.', '그대로 두기를 추천')]
# 영어 원서와 뜻이 다른 곳 (운영자 요청 2026-12-26 — 본문은 고치지 않고 따로 구분해 넣음). '*…*' 는 빨간 글자
CHECK2 = [
 ('63쪽', '명상 수행은 실제로 선과 악이라는 내부적 힘들 간의 싸움입니다. 대부분의 사람들은 악한 힘에 *관대합니다*.', 'Meditation is actually a battle between the inner forces of good and evil. Most people are *at the mercy of* the evil forces. — 1권 47쪽 (PDF 55쪽)', '명상은 실제로 선과 악이라는 내면의 힘들 사이의 싸움이다. 대부분의 사람들은 악한 힘에 *휘둘린다*.', '악한 힘에 휘둘립니다'),
 ('77쪽', '2002년 *8월* 15일', '*September* 15, 2002 — 2권 PDF 5쪽', '2002년 *9월* 15일', '2002년 9월 15일'),
 ('100쪽', '순간 순간 일어나는 모든 대상을 정확하게 주시하고 아는 능력이 곧 *바른 집중*입니다. *바른 집중*이 있다면 불선한 것들(akusala)이 일어날 수 없습니다.', 'The ability to note and know precisely whatever object arises from moment to moment is *Right Mindfulness* (sammā-sati). With *right mindfulness*, unwholesomeness (akusala) cannot arise. — 2권 25쪽 (PDF 30쪽)', '순간순간 일어나는 어떤 대상이든 정확하게 주시하고 아는 능력이 *바른 알아차림*(sammā-sati)이다. *바른 알아차림*이 있으면 불선(akusala)이 일어날 수 없다.', '바른 알아차림입니다. 바른 알아차림이 있다면')]
H2 = '검토할 부분 — 영어 원서와 뜻이 다른 곳 (3곳, 본문은 아직 그대로)'
I2 = '한국어판과 영어 원서를 대조하다 찾은 곳입니다. 고친 곳 수에는 들어 있지 않습니다. 원서 1권은 The Way to the Happiness of Peace, 2권은 Effort, Heedfulness & the Yogi 이고, 원서 번역은 AI가 옮긴 글입니다.'
def sheet2(wb, at):
    d = wb.create_sheet('검토할 부분 (원서와 다름)', at); d['A1'] = H2; d['A1'].font = T; d['A2'] = I2; d['A3'] = '빨간 글자가 살펴볼 곳입니다. ‘고친다면’은 제안이고, 정하신 내용은 노란 칸에 적으시면 됩니다.'
    for a in ('A2', 'A3'): d[a].font = F
    for j, v in enumerate(['번호', '책 쪽', 'PDF 쪽', '지금 글', '영어 원서', '원서 번역', '고친다면 (제안)', '정한 내용'], 1):
        x = d.cell(5, j, v); x.font = B; x.fill = H; x.alignment = W
    fn = InlineFont(rFont='Arial', sz=10); rd = InlineFont(rFont='Arial', sz=10, color='FFC00000', b=True)
    for r, (p, a, e2, t, fix) in enumerate(CHECK2, 6):
        rich = [CellRichText(*[TextBlock(rd if i % 2 else fn, y) for i, y in enumerate(v.split('*')) if y]) for v in (a, e2, t)]
        for j, v in enumerate([r - 5, p, f'{int(p[:-1]) + 1}쪽', *rich, fix, None], 1):
            x = d.cell(r, j, v); x.font = F; x.alignment = W
        d.cell(r, 8).fill = Y; d.row_dimensions[r].height = 16 + 14 * (len(e2) // 36)
    for a, w in zip('ABCDEFGH', [6, 9, 9, 42, 44, 42, 26, 24]): d.column_dimensions[a].width = w
TITLE = '『평화로운 행복으로 가는 길』(DL-0088) 최종 교정 목록'
N1 = '온라인으로 읽기 본문의 교정 전 글과 지금 글을 견주어 실제로 고친 곳만 모았습니다 (2026-12-27). 쪽은 인쇄된 책 쪽이고 PDF 쪽은 한 쪽 뒤입니다.'
N2 = '바로 붙은 낱말을 함께 고친 곳은 한 줄로 묶었고, 찾기 쉽게 앞뒤 낱말도 적었습니다. 아직 고치지 않은 곳은 ‘검토해볼 부분’과 ‘검토할 부분 (원서와 다름)’에 있습니다.'
F = Font(name='Arial', size=10); B = Font(name='Arial', size=10, bold=True); T = Font(name='Arial', size=13, bold=True)
H = PatternFill('solid', start_color='E8EEF7'); Y = PatternFill('solid', start_color='FFF6DC'); W = Alignment(vertical='top', wrap_text=True)
wb = Workbook(); ws = wb.active; ws.title = '고친 곳'
ws['A1'] = TITLE; ws['A1'].font = T; ws['A2'] = N1; ws['A3'] = N2
for a in ('A2', 'A3'): ws[a].font = F
ws.append([]); ws.append(['번호', '묶음', '책 쪽', 'PDF 쪽', '고치기 전', '고친 뒤', '근거'])
for c in ws[5]: c.font = B; c.fill = H; c.alignment = W
for k, x in enumerate(R, 1): ws.append([k, x['cat'], x['page'], x['pdf'], x['before'], x['after'], x['why']])
last = ws.max_row
for row in ws.iter_rows(min_row=6, max_row=last):
    for c in row: c.font = F; c.alignment = W
for a, w in zip('ABCDEFG', [6, 22, 9, 9, 42, 42, 44]): ws.column_dimensions[a].width = w
ws.freeze_panes = 'A6'; ws.auto_filter.ref = f'A5:G{last}'; ws.print_title_rows = '5:5'
c = wb.create_sheet('검토해볼 부분'); c['A1'] = '검토해볼 부분 — 본문은 아직 그대로입니다'; c['A1'].font = T
c['A2'] = '빨간 글자가 살펴볼 곳입니다. ‘고친다면’은 제안이고, 정하신 내용은 노란 칸에 적으시면 됩니다.'; c['A2'].font = F
c.append([]); c.append(['번호', '책 쪽', 'PDF 쪽', '지금 글', '살펴볼 점', '고친다면 (제안)', '정한 내용'])
for x in c[4]: x.font = B; x.fill = H; x.alignment = W
fn = InlineFont(rFont='Arial', sz=10); rd = InlineFont(rFont='Arial', sz=10, color='FFC00000', b=True)
for k, (p, (a, m, z), why, fix) in enumerate(CHECK, 1):
    c.append([k, p, f'{int(p[:-1]) + 1}쪽', None, why, fix, None]); r = c.max_row
    for x in c[r]: x.font = F; x.alignment = W
    c.cell(r, 4).value = CellRichText(TextBlock(fn, a), TextBlock(rd, m), TextBlock(fn, z)); c.cell(r, 7).fill = Y
    c.row_dimensions[r].height = 32
for a, w in zip('ABCDEFG', [6, 9, 9, 48, 52, 24, 26]): c.column_dimensions[a].width = w
sheet2(wb, 2)
s = wb.create_sheet('묶음별 합계'); s['A1'] = '묶음별 고친 곳 수'; s['A1'].font = T; s.append(['묶음', '고친 곳 수'])
for x in s[2]: x.font = B; x.fill = H
for k, n in enumerate(CATS, 3): s.append([n, f"=COUNTIF('고친 곳'!$B$6:$B${last},A{k})"])
e = 3 + len(CATS); s.append(['합계', f'=SUM(B3:B{e-1})'])
for row in s.iter_rows(min_row=3, max_row=e):
    for x in row: x.font = B if x.row == e else F
s.column_dimensions['A'].width = 40; s.column_dimensions['B'].width = 14
for w in wb: w.page_setup.orientation = 'landscape'; w.page_setup.paperSize = 9; w.page_setup.fitToWidth = 1; w.page_setup.fitToHeight = 0; w.sheet_properties.pageSetUpPr.fitToPage = True
wb.save(sys.argv[2])
if len(sys.argv) > 3:
    o = [f'# {TITLE}', '', N1, '', N2, '']; k = 0
    for n in CATS:
        rs = [x for x in R if x['cat'] == n]; o += [f'## {n} ({len(rs)}곳)', '', '| 번호 | 책 쪽 | 고치기 전 | 고친 뒤 | 근거 |', '|---|---|---|---|---|']
        for x in rs: k += 1; o.append(f"| {k} | {x['page']} | {x['before']} | {x['after']} | {x['why']} |")
        o.append('')
    o += ['## 검토해볼 부분 (본문은 아직 그대로)', '', '| 번호 | 책 쪽 | 지금 글 | 살펴볼 점 | 고친다면 (제안) |', '|---|---|---|---|---|']
    o += [f"| {i} | {p} | {a}**{m}**{z} | {w} | {f} |" for i, (p, (a, m, z), w, f) in enumerate(CHECK, 1)]
    o += ['', '## ' + H2, '', I2, '', '| 번호 | 책 쪽 | 지금 글 | 영어 원서 | 원서 번역 | 고친다면 (제안) |', '|---|---|---|---|---|---|']
    o += [f"| {i} | {' | '.join(x).replace('*', '**')} |" for i, x in enumerate(CHECK2, 1)]
    open(sys.argv[3], 'w').write('\n'.join(o) + '\n')
from collections import Counter; print(len(R), Counter(x['cat'] for x in R))
