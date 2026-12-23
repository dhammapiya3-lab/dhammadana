"""DL-0086『위빳싸나 수행방법 • 수행보고 방법 길라잡이』 둘째 글 '수행 보고 방법 길라잡이'의 미얀마어 원서
『လမ်းခင်းစကားစု』(빤디따라마 쉐따웅꼰 사야도) 글 → 원서 문단 목록 (운영자 요청, 2026-12-24)

원서 PDF(스캔본 58쪽, 글자층 없음)는 쪽 그림을 보며 옮겨 적은 tools/parallel/dl0086_my/NNN.txt 가 원서 글이다(NNN = PDF 쪽).
책 쪽 n = PDF 쪽 n + 7. 옮겨 적은 파일 모양 — 인쇄 줄 그대로(줄 하나 = 인쇄 줄 하나):
  '@ N' 책 쪽(번호 없는 쪽은 '@')  '## ' 제목  ':: ' 가운데  '>> ' 서명  '| ' 줄을 지키는 줄  '%% 제목<TAB>쪽' 차례 줄  '❖' 경구
  빈 줄 = 문단 나눔,  '+ ' 앞 쪽 문단에 이어짐(빈칸),  '+-' 낱말 가운데에서 이어짐(빈칸 없이)
  줄 끝 '_' = 다음 줄과 띄어 이음(말마디가 끝난 곳 — 옮겨 적으며 판단), '၊' '။' ',' '”' '–' '=' 로 끝난 줄도 띄어 이음, 그 밖은 붙여 이음

  python3 tools/parallel/my_dl0086.py
  → tools/out/parallel/DL-0086.my.paras.json (align.py 입력)
  → tools/out/parallel/လမ်းခင်းစကားစု__AI 필사.txt (운영자에게 보내는 글 파일, 사이트에는 올리지 않음)
"""
import os, re, json, glob
from collections import Counter
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(REPO, 'tools/parallel/dl0086_my')
OUT = os.path.join(REPO, 'tools/out/parallel'); os.makedirs(OUT, exist_ok=True)
AR = str.maketrans('၀၁၂၃၄၅၆၇၈၉', '0123456789')
TITLE = 'လမ်းခင်းစကားစု'


def join(ls):
    t = ls[0]
    for l in ls[1:]:
        if t.endswith('_'): t = t[:-1] + ' ' + l
        elif re.search(r'[၊။,=–]$', t) and not re.search(r'=$', t): t += ' ' + l
        else: t += l
    return t   # 문단 끝의 '_' 는 다음 쪽 이음에 씀


orig, txt = [], []
for f in sorted(glob.glob(SRC + '/[0-9][0-9][0-9].txt')):
    pdf = int(os.path.basename(f)[:3])
    ls = open(f, encoding='utf-8').read().rstrip('\n').split('\n')
    pg = ls[0][1:].strip().translate(AR)
    txt.append(f"=== {pg + '쪽' if pg else '번호 없는 쪽'} (PDF {pdf}쪽) ===")
    for para in re.split(r'\n\s*\n', '\n'.join(ls[1:]).strip()):
        L = para.split('\n')
        add = lambda k, t: (orig.append({'pg': pg, 'pdf': str(pdf), 'k': k, 't': t}), txt.append(t))
        if L[0].startswith('+'):
            glue = '' if L[0].startswith('+-') else ' '
            L[0] = re.sub(r'^\+-?\s*', '', L[0]); t = join(L)
            orig[-1]['t'] = orig[-1]['t'].rstrip('_') + glue + t; txt.append(t); continue
        if L[0].startswith('%% '):
            for l in L:
                l = l[3:].replace('\t', ' ')
                add('pq' if re.match('မာတိကာ|စဉ် ', l) else 'toc', l)
            continue
        if L[0].startswith('| '): add('pq', '\n'.join(l[2:] for l in L)); continue
        m = re.match(r'(## |:: |>> )', L[0]); k = 'p'
        if m: k = {'## ': 'h'}.get(m.group(1), 'p'); L[0] = L[0][3:]
        if para.strip() == '❋': k = 'sep'
        add(k, '\n'.join(L) if m and m.group(1) == ':: ' else join(L))
bad = [p for p in orig if re.search('_', p['t'])]
assert not bad, bad[:3]
json.dump(orig, open(os.path.join(OUT, 'DL-0086.my.paras.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
open(os.path.join(OUT, TITLE + '__AI 필사.txt'), 'w', encoding='utf-8').write(
    TITLE + ' — ပဏ္ဍိတာရာမ ရွှေတောင်ကုန်းသာသနာ့ရိပ်သာဆရာတော်\n'
    '미얀마어 원서(스캔본 PDF 58쪽, 글자층 없음) — 쪽 그림을 보며 옮겨 적은 글. 인쇄된 글자 그대로 옮기되, 잘못 인쇄된 글자 15곳은 바르게 고침(2026-12-24 — 책 16·19·20·22·28·31·33·35·37·39·42·43·46·47쪽, 20쪽은 두 곳). 쪽 표시: 책 쪽 (PDF 쪽)\n\n'
    + '\n\n'.join(t.replace('_', '') for t in txt) + '\n')
print('원서 문단', len(orig), dict(Counter(p['k'] for p in orig)))
