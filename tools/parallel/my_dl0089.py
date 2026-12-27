"""DL-0089『한여름에 내린 비』의 미얀마어 원서 『ပဏ္ဍိတာရာမ ရွှေတောင်ကုန်း သာသနာ့ရိပ်သာ ကျေးဇူးရှင်ဆရာတော်၏ အဆိုအမိန့်များ』(미얀마어·영어 합본, 2014년 12월 1쇄) → 원서 문단 목록 (운영자 요청, 2026-12-27)

원서 PDF(스캔본 178쪽, 글자층 없음)의 쪽 그림을 보며 미얀마어 글만 옮겨 적은 tools/parallel/dl0089_my/NNN.txt (NNN = PDF 쪽)가 원서 글이다.
같은 쪽 아래에 인쇄된 영어 글은 넣지 않음(영어 원서는 dl0089_en.md 로 따로 짝지음). 책 쪽 = PDF 쪽 − 18.
모양 — 문단으로 이어 적음(A 방식): '@ N' 책 쪽(번호 없는 쪽은 '@')  '## ' 제목  ':: ' 가운데(줄을 지킴)  '>> ' 서명  '| ' 줄을 지키는 줄(기억용 게송)  '%% 제목<TAB>쪽' 차례 줄  '❖ ' 인쇄된 글머리표
  python3 tools/parallel/my_dl0089.py
  → tools/out/parallel/DL-0089.my.paras.json · <원서 제목>__AI 필사.txt(운영자에게 보내는 글 파일, 사이트에는 올리지 않음)
"""
import os, re, json, glob
from collections import Counter
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(REPO, 'tools/out/parallel'); os.makedirs(OUT, exist_ok=True)
AR = str.maketrans('၀၁၂၃၄၅၆၇၈၉', '0123456789')
TITLE = 'ပဏ္ဍိတာရာမ ရွှေတောင်ကုန်း သာသနာ့ရိပ်သာ ကျေးဇူးရှင်ဆရာတော်၏ အဆိုအမိန့်များ'
orig, txt = [], []
for f in sorted(glob.glob(os.path.join(REPO, 'tools/parallel/dl0089_my/[0-9][0-9][0-9].txt'))):
    pdf = int(os.path.basename(f)[:3]); ls = open(f, encoding='utf-8').read().rstrip('\n').split('\n')
    pg = ls[0][1:].strip().translate(AR)
    assert not pg or int(pg) == pdf - 18, f
    txt.append(f"=== {pg + '쪽' if pg else '번호 없는 쪽'} (PDF {pdf}쪽) ===")
    for para in re.split(r'\n\s*\n', '\n'.join(ls[1:]).strip()):
        L = para.split('\n'); add = lambda k, t: (orig.append({'pg': pg, 'pdf': pdf, 'k': k, 't': t}), txt.append(t))
        if L[0].startswith('%% '):
            for l in L: add('h' if 'မာတိကာ' in l else 'toc', l[3:].replace('\t', ' '))
            continue
        if L[0].startswith('| '): add('pv', '\n'.join(l[2:] for l in L)); continue
        m = re.match(r'(## |:: |>> )', L[0])
        if m: L[0] = L[0][3:]
        assert len(L) == 1 or (m and m.group(1) == ':: '), (f, L)
        add('h' if m and m.group(1) == '## ' else 'p', '\n'.join(L))
json.dump(orig, open(os.path.join(OUT, 'DL-0089.my.paras.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
open(os.path.join(OUT, TITLE + '__AI 필사.txt'), 'w', encoding='utf-8').write(
    TITLE + ' — သာမဏေကျော် စုစည်း ပူဇော်သည်\n'
    '미얀마어 원서(미얀마어·영어 합본, 2014년 12월 1쇄 2,000부, 스캔본 PDF 178쪽, 글자층 없음) — 쪽 그림을 보며 미얀마어 글만 옮겨 적은 글. 인쇄된 글자 그대로(오식도 고치지 않음). 쪽 표시: 책 쪽 (PDF 쪽)\n\n' + '\n\n'.join(txt) + '\n')
print('원서 문단', len(orig), dict(Counter(p['k'] for p in orig)))
