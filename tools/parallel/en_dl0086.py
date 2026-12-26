#!/usr/bin/env python3
"""『위빳싸나 수행 방법 • 수행 보고 방법 길라잡이』(DL-0086) 둘째 글 원서 대조용 영어 글 (운영자 요청, 2026-12-26)

Paving the Way — Guidance for Yogis at Interview (Sayādaw U Paṇḍitābhivaṁsa, Vajirāvudhā 옮김, Inward Path Publisher, Penang, 2013년 5월)
스캔 PDF 63쪽, 글자층 없음, PDF 쪽 = 인쇄 쪽 + 3 — 쪽 그림을 보며 옮겨 적음: tools/parallel/dl0086_en/<PDF 쪽>.md
  '@ 쪽' 인쇄 쪽(비면 번호 없는 쪽) · 빈 줄 = 문단 · '+' = 앞 쪽 문단에 이어짐 · '# '·'## ' 제목 · '* ' 손으로만 짝짓는 글(속표지·서명)
  인쇄본 오식은 그대로(Mahasi(3쪽) · not according one’s wishes(46쪽) · use time one’s time(51쪽) · Don’ add(뒤표지) · thīti · patisamvedī …).
  넣지 않은 쪽: 앞표지(1)·판권(3)·보시자 명단과 추모(55~57)·메모(58~62). 기울임·검은 상자 꾸밈은 뺌(상자 글은 ● 줄로).
  python3 tools/parallel/en_dl0086.py → tools/out/parallel/DL-0086.en.paras.json
"""
import json, os, re, collections
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
paras = []; D = os.path.join(HERE, 'dl0086_en')
for f in sorted(os.listdir(D)):
    pdf = int(f[:3]); head, body = open(os.path.join(D, f), encoding='utf-8').read().split('\n', 1)
    assert head.startswith('@'); pg = head[1:].strip()
    for t in re.split(r'\n\s*\n', body.strip()):
        t = t.strip()
        if t[0] == '+': paras[-1]['t'] += ' ' + t[1:]; assert paras[-1]['k'] == 'p'; continue
        q = {'pg': pg, 'k': 'p', 't': t, 'pdf': pdf}
        if t.startswith('#'): q['k'] = 'h'; q['t'] = t.lstrip('# ')
        elif t.startswith('* '): q['k'] = 'pq'; q['t'] = t[2:]
        paras.append(q)
out = os.path.join(REPO, 'tools/out/parallel'); os.makedirs(out, exist_ok=True)
json.dump(paras, open(os.path.join(out, 'DL-0086.en.paras.json'), 'w'), ensure_ascii=False, indent=0)
print(len(paras), '문단', dict(collections.Counter(p['k'] for p in paras)))
