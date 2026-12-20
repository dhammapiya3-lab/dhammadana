#!/usr/bin/env python3
"""『염신경』(DL-0081) 원서 대조용 영어 원서 글 (운영자 요청, 2026-12-20)

원서: A Treasury of the Buddha's Discourses from the Majjhima-nikāya (Middle Collection), VOLUME II,
      translated by Ven. Ñāṇamoli Thera, edited and arranged by Phra Khantipālo,
      Mahamakut Rajavidyalaya Press, Bangkok — 'Kayagatasati Sutta — Mindfulness of the Body' (인쇄 80~91쪽).
      스캔 PDF 324쪽(Internet Archive, archive.org/details/a-treasury-of-the-buddhas-words_202305 — 글자층은 기계 인식),
      이 경은 PDF 90~101쪽 = 인쇄 쪽 + 10.
옮겨 적기: 기계 인식 글을 초안으로 쪽 그림을 보며 줄마다 고쳐 적음 — tools/parallel/dl0081_en/<PDF 쪽>.md
  '@ 쪽' 인쇄 쪽 · '# ' 제목 · '## ' 소제목 · 빈 줄 = 문단 나눔 · '+' 로 시작하는 문단 = 앞 쪽 문단에 이어짐
  (줄 끝 '-' 로 나뉜 낱말은 붙임) · '[^N]' 본문 각주 표시 · '[^N]: …' 쪽 아래 각주 (머리말 각주는 'p80-1').
  인쇄본 오자(It wonderful · happiniess · devlops · Supose · booy · repatedly · opprtunity · reins is his hand · near..)는 그대로.
  줄 끝에서 나뉜 낱말은 붙임(singleness · knowledge · crossroads · water-lilies 처럼 원서 안 꼴대로).
  python3 tools/parallel/en_dl0081.py → tools/out/parallel/DL-0081.en.paras.json
"""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
SRC = os.path.join(HERE, 'dl0081_en')
paras = []
for f in sorted(os.listdir(SRC)):
    if not f.endswith('.md'): continue
    pdf = int(f[:3])
    txt = open(os.path.join(SRC, f), encoding='utf-8').read()
    lines = txt.split('\n')
    pg = lines[0][2:].strip(); assert lines[0].startswith('@ ')
    for block in re.split(r'\n\s*\n', '\n'.join(lines[1:]).strip()):
        t = ' '.join(l.strip() for l in block.split('\n')).strip()
        if not t: continue
        if t.startswith('+'):
            t = t[1:]; prev = [q for q in paras if q['k'] != 'fn'][-1]
            if re.search(r'[A-Za-z]-$', prev['t']): prev['t'] = prev['t'][:-1] + t
            else: prev['t'] = prev['t'] + ' ' + t
            continue
        k = 'p'
        if t.startswith('# ') or t.startswith('## '):
            k = 'h'; t = t.split(' ', 1)[1]
        elif t.startswith('[^') and re.match(r'\[\^[^\]]+\]:', t):
            k = 'fn'
        paras.append({'pg': pg, 'k': k, 't': t, 'pdf': pdf})
out = os.path.join(REPO, 'tools/out/parallel'); os.makedirs(out, exist_ok=True)
json.dump(paras, open(os.path.join(out, 'DL-0081.en.paras.json'), 'w'), ensure_ascii=False, indent=0)
import collections
print(len(paras), '문단', dict(collections.Counter(p['k'] for p in paras)))
