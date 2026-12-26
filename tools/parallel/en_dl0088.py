#!/usr/bin/env python3
"""『평화로운 행복으로 가는 길』(DL-0088) 원서 대조용 영어 원서 글 (운영자 요청, 2026-12-26)

원서 둘(한국어판이 두 책의 합본):
  1권 = The Way to the Happiness of Peace (Inward Path Publisher, Penang, Revised Edition 2005 — 스캔 PDF 117쪽, PDF 쪽 = 인쇄 쪽 + 8)
        이 가운데 한국어판이 옮긴 곳은 PDF 3~64쪽. 65~117쪽의 Appamāda (Heedfulness)·Guidance for Yogis at Interview 는 한국어판에 없어 넣지 않음.
  2권 = Effort, Heedfulness & the Yogi (Inward Path, Penang, 2004 — 스캔 PDF 54쪽, PDF 쪽 = 인쇄 쪽 + 5)
둘 다 글자층이 없는 스캔본이라 쪽 그림을 보며 옮겨 적음 — tools/parallel/dl0088_en/p1|p2/<PDF 쪽>.md
  '@ 쪽' 인쇄 쪽(비면 번호 없는 앞쪽) · 빈 줄 = 문단 · '+' = 앞 쪽 문단에 이어짐 · '# '·'## ' 제목 · '~ ' 게송(줄마다)
  '□ ' 여백 풀이 상자 · '* ' 속표지·서명·인용 쪽처럼 손으로만 짝짓는 글 · '= ' 차례 줄 · '[^N]: ' 여백 각주
  인쇄본 오자는 그대로(PERCEPTS · COMMOM · impermance · lauching · abject · experienc · Similary · avijja …).
  소제목 앞 ● 꾸밈은 뺌. 쪽 번호가 인쇄되지 않은 본문 쪽은 앞뒤 번호로 채움.
  python3 tools/parallel/en_dl0088.py → tools/out/parallel/DL-0088.en.paras.json
"""
import json, os, re, collections
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
paras = []
for vol in (1, 2):
    D = os.path.join(HERE, 'dl0088_en', f'p{vol}')
    for f in sorted(os.listdir(D)):
        pdf = int(f[:3]); head, body = open(os.path.join(D, f), encoding='utf-8').read().split('\n', 1)
        assert head.startswith('@'); pg = head[1:].strip(); pg = f'{vol}권 {pg}' if pg else ''
        for t in re.split(r'\n\s*\n', body.strip()):
            t = t.strip()
            if not t: continue
            if t[0] == '+':
                prev = [q for q in paras if q['k'] == 'p' and not q.get('v')][-1]; t = t[1:]
                prev['t'] = prev['t'][:-1] + t if re.search(r'[A-Za-z]-$', prev['t']) else prev['t'] + ' ' + t
                continue
            q = {'pg': pg, 'k': 'p', 't': t, 'pdf': pdf}
            if t.startswith('#'): q['k'] = 'h'; q['t'] = t.lstrip('# ')
            elif t.startswith('~ '): q['t'] = t[2:]; q['v'] = 1
            elif t.startswith('□ ') or t.startswith('* '): q['k'] = 'pq'; q['t'] = t[2:]
            elif t.startswith('= '): q['k'] = 'toc'; q['t'] = t[2:].replace(' | ', ' ')
            elif re.match(r'\[\^\d+\]:', t): q['k'] = 'fn'
            paras.append(q)
out = os.path.join(REPO, 'tools/out/parallel'); os.makedirs(out, exist_ok=True)
json.dump(paras, open(os.path.join(out, 'DL-0088.en.paras.json'), 'w'), ensure_ascii=False, indent=0)
print(len(paras), '문단', dict(collections.Counter(p['k'] for p in paras)))
