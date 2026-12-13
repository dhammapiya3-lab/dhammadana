#!/usr/bin/env python3
"""『초보자를 위한 아나빠나사띠 수행 안내서』(DL-0066) 원서 대조용 영어 원서 글 만들기 (운영자 요청, 2026-12-13)

원서: Instructions on Ānāpānasati Meditation for Beginners, Bhikkhu Revata
      (Published by 台灣上座部佛教禪修協會 Taiwan Bhāvanā Society of Theravāda Buddhasāsana, 'Published time:2019 04').
      운영자가 준 PDF 26쪽 — 글자층 없음. PDF 1 앞표지, PDF 2 = 인쇄 1쪽, PDF 3~25 는 두 쪽 펼침
      (PDF k = 인쇄 2(k-2)·2(k-2)+1 쪽, 왼쪽이 짝수 쪽), 다만 PDF 25 는 인쇄 48·49쪽(판권·빈 쪽 —
      차례의 Donors' List 44 · Dedication 46 · Notes 48 와 달리 이 PDF 에는 Donors' List 쪽이 없고 Dedication 이 44~45쪽), PDF 26 뒤표지.

원서 글은 쪽 그림을 보며 옮겨 적은 tools/parallel/dl0066_en.md (표시는 그 파일 머리 설명)를 읽어
  tools/out/parallel/DL-0066.en.paras.json 을 만든다. 글자는 그 파일 그대로(표시만 뺌).

  python3 tools/parallel/en_dl0066.py
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'dl0066_en.md')
OUT = os.path.join(HERE, '..', 'out', 'parallel', 'DL-0066.en.paras.json')


def pdf_of(pg):
    if pg == 'cover': return 1
    if pg == 'back': return 26
    n = int(pg)
    if n == 1: return 2
    if n >= 48: return 25
    return n // 2 + 2


def main():
    txt = open(SRC, encoding='utf-8').read()
    txt = txt[txt.index('<<< '):]   # 머리 설명(# 줄)은 뺌
    parts = re.split(r'^<<< (\S+) >>>\n', txt, flags=re.M)
    out = []
    for i in range(1, len(parts), 2):
        pg = parts[i]
        pdf = pdf_of(pg)
        pgname = '' if pg in ('cover', 'back') else ('contents' if pg in ('3', '4', '5') else pg)
        for para in re.split(r'\n\s*\n', parts[i + 1]):
            para = para.strip('\n')
            if not para.strip(): continue
            k = 'p'
            if para.startswith('% '): k = 'pq'; para = para[2:]
            cont = para.startswith('+ ')
            if cont: para = para[2:]
            if para.startswith('# '): k = 'h' if k == 'p' else k; para = para[2:]
            elif para.startswith('@toc '): k = 'toc'; para = para[5:]
            elif para.startswith('[^'): k = 'fn'
            if cont and out:
                j = len(out) - 1
                while out[j]['k'] == 'fn': j -= 1   # 쪽 아래 각주를 건너 앞 쪽 마지막 본문 문단에
                prev = out[j]
                assert prev['k'] == k, (pg, para[:40])
                prev['t'] += ' ' + para
                continue
            out.append({'pg': pgname, 'k': k, 't': para, 'pdf': pdf})
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    from collections import Counter
    print(OUT, len(out), dict(Counter(x['k'] for x in out)))


if __name__ == '__main__':
    main()
