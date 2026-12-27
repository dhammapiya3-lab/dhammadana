#!/usr/bin/env python3
"""『한여름에 내린 비』(DL-0089) 원서 대조용 영어 원서 글 (운영자 요청, 2026-12-27)
원서 = Raindrops in Hot Summer (Malaysian Buddhist Meditation Centre, Penang, 1994) — 글자층 없는 스캔 PDF 181쪽.
쪽 그림을 보며 옮겨 적음 — tools/parallel/dl0089_en.md
  '@ PDF 쪽 | 인쇄 쪽'(번호 없는 쪽은 비움) · 빈 줄 = 문단 · '+' = 앞 쪽 문단에 이어짐 · '# ' 제목 · '~ ' 게송(줄마다) · '* ' 짝짓지 않거나 손으로만 짝짓는 글 · '= ' 차례 줄 · '[^N]: ' 각주
쪽: PDF = 인쇄 쪽 + 12(1~123쪽), + 14(124~155쪽), + 13(157~163쪽), 머리말 vii~xi = PDF 6~10. PDF 136·137 은 122·123쪽이 한 번 더 스캔된 것이라 넣지 않음. 156쪽(빈 쪽)은 스캔에 없음.
인쇄본 오식은 그대로: 'Crops Ups'(21쪽) · 'Of, if he wants'(123쪽) · 'Diving Abidings'(73쪽) · 'Parrita'(각주 16) · 'Shew Dagon'(131쪽) · inseparately(31쪽) · lakkhana(79쪽) · upekkha(139쪽).
  python3 tools/parallel/en_dl0089.py → tools/out/parallel/DL-0089.en.paras.json"""
import json, os, re, collections
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
paras = []
for blk in re.split(r'^@ ', open(os.path.join(HERE, 'dl0089_en.md'), encoding='utf-8').read(), flags=re.M)[1:]:
    head, body = blk.split('\n', 1); pdf, pg = [x.strip() for x in head.split('|')]
    for t in re.split(r'\n\s*\n', body.strip()):
        t = t.strip()
        if t[0] == '+':
            prev = [q for q in paras if q['k'] == 'p'][-1]; prev['t'] += ' ' + t[1:]; continue
        q = {'pg': pg, 'k': 'p', 't': t, 'pdf': int(pdf)}
        if t.startswith('# '): q['k'] = 'h'; q['t'] = t[2:]
        elif t.startswith('~ '): q['t'] = t[2:]; q['v'] = 1
        elif t.startswith('* '): q['k'] = 'pq'; q['t'] = t[2:]
        elif t.startswith('= '): q['k'] = 'toc'; q['t'] = t[2:].replace(' | 1 - 155', ' 1-155').replace(' | ', ' ')
        elif re.match(r'\[\^\d+\]:', t): q['k'] = 'fn'
        paras.append(q)
out = os.path.join(REPO, 'tools/out/parallel'); os.makedirs(out, exist_ok=True)
json.dump(paras, open(os.path.join(out, 'DL-0089.en.paras.json'), 'w'), ensure_ascii=False, indent=0)
print(len(paras), '문단', dict(collections.Counter(p['k'] for p in paras)))
