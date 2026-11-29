#!/usr/bin/env python3
"""『위빠사나 수행자의 근기를 돕는 아홉 요인』(DL-0044) 원서 대조용 영어 원서 글 뽑기 (운영자 요청, 2026-11-29)

원서: THE NINE ESSENTIAL FACTORS WHICH STRENGTHEN THE INDRIYA OF A VIPASSANĀ YOGI
      by Sayādaw Ashin Kuṇḍalābhivaṁsa (Saddhammaramsi Meditation Center, Myanmar),
      translated by Khin Mya Mya — for free distribution, April 2004
      (Word → Acrobat Distiller PDF 196쪽, 글자층 있음 — 쪽 위 숫자 = PDF 쪽 = 쪽 이름)

  python3 tools/parallel/en_dl0044.py 원서.pdf → tools/out/parallel/DL-0044.en.paras.json

문단: 줄 사이가 17pt 넘게 벌어지면 새 문단(보통 13.7pt), '(1)'·'1.'·'(a)' 번호 항목으로 시작하는 줄도 새 문단,
  쪽이 넘어갈 때는 앞 쪽 끝 문단이 문장 부호로 끝나지 않았거나 끝 줄이 오른쪽 끝(470pt 넘게)까지 찼으면 이어 붙임.
  같은 높이에 따로 찍힌 조각(글꼴이 바뀐 곳)은 왼쪽부터 한 줄로. 줄 끝 '-' 는 빈칸 없이 이음.
  14pt 넘는 글자 줄 → h (이어진 제목 줄은 하나로), 3~6쪽 차례 → toc, 2쪽 사진 설명 → pq,
  181~195쪽 Pāli–English 낱말 표(한국어판에 없음)·196쪽 감사의 말 → pq.
글자는 PDF 글자 그대로(빈칸만 정리).
"""
import fitz, json, os, re, sys

PDF = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'out', 'parallel', 'DL-0044.en.paras.json')

ITEM = re.compile(r'^(\(\d+\)|\d+\.\s|\([a-z]\)|[a-z]\)\s|\([ivx]+\)\s|•)')
END = re.compile(r'[.?!:;”"’)]\s*$')


def lines_of(page):
    sp = []
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                if not s['text']:
                    continue
                sp.append((l['bbox'][3], s['bbox'][0], s['bbox'][2], s['size'], s['text']))
    sp.sort(key=lambda x: (round(x[0]), x[1]))
    rows = []
    for y, x0, x1, sz, t in sp:
        if rows and abs(rows[-1]['y'] - y) < 3:
            r = rows[-1]
            r['sp'].append((x0, x1, sz, t))
        else:
            rows.append({'y': y, 'sp': [(x0, x1, sz, t)]})
    out = []
    for r in rows:
        r['sp'].sort()
        t = ''.join(s[3] for s in r['sp'])
        if not t.strip():
            continue
        out.append({'y': r['y'], 'x0': r['sp'][0][0] if r['sp'][0][3].strip() else
                    next(s[0] for s in r['sp'] if s[3].strip()),
                    'x1': max(s[1] for s in r['sp'] if s[3].strip()),
                    'sz': max(s[2] for s in r['sp'] if s[3].strip()), 't': t})
    return out


def join(a, b):
    if not a:
        return b.lstrip()
    if a.endswith(' '):
        return a + b.lstrip()
    if a.endswith('-'):
        return a + b.lstrip()
    return a + ' ' + b.lstrip()


def clean(t):
    return re.sub(r'[  ]+', ' ', t).strip()


d = fitz.open(PDF)
paras = []
cur = None  # 지금 문단


def flush():
    global cur
    if cur and clean(cur['t']):
        cur['t'] = clean(cur['t'])
        paras.append(cur)
    cur = None


for pi in range(d.page_count):
    pdf = pi + 1
    L = lines_of(d[pi])
    # 쪽 번호(맨 아래 숫자 줄)
    pg = str(pdf)
    L = [l for l in L if not (l['y'] > 730 and l['t'].strip().isdigit())]
    if pdf in (3, 4, 5, 6):  # 차례
        flush()
        buf = ''
        for l in L:
            t = l['t'].strip()
            if t == 'Table of Content':
                paras.append({'pg': pg, 'pdf': pdf, 'k': 'h', 't': t})
                continue
            buf = join(buf, l['t']) if buf else t
            m = re.search(r'(?:[.…]{2,}|\s)\s*(\d+)\s*$', buf)
            if m:
                t2 = clean(re.sub(r'[.…\s]+$', '', buf[:m.start()])) + ' ' + m.group(1)
                paras.append({'pg': pg, 'pdf': pdf, 'k': 'toc', 't': t2})
                buf = ''
        if buf.strip():
            paras.append({'pg': pg, 'pdf': pdf, 'k': 'toc', 't': clean(buf)})
        continue
    kind = 'pq' if pdf == 2 or pdf >= 181 else 'p'
    if pdf in (2, 7, 181, 196):
        flush()
    prev = None
    for i, l in enumerate(L):
        t = l['t']
        if l['sz'] >= 13.5 and not (len(t.strip()) > 60 and t.strip().endswith('.')):
            k = 'h' if kind == 'p' else 'pq'
            if cur and cur['k'] == k and k == 'h' and prev is not None and (l['y'] - prev['y'] < 26 \
                    and prev['sz'] >= 13.5 and abs(prev['sz'] - l['sz']) < .5 or re.match(r'CHAPTER \d+\.\s*$', cur['t'].strip())):
                cur['t'] = join(cur['t'], t)
            else:
                flush()
                cur = {'pg': pg, 'pdf': pdf, 'k': k, 't': t}
            prev = l
            continue
        new = False
        if cur is None or cur['k'] == 'h':
            new = True
        elif prev is None:  # 쪽 첫 줄
            lastfull = cur.get('_x1', 0) > 470
            new = (END.search(cur['t']) and not lastfull) or bool(ITEM.match(t.strip()))
        else:
            gap = l['y'] - prev['y']
            if gap > 17 or ITEM.match(t.strip()):
                new = True
        if new:
            flush()
            cur = {'pg': pg, 'pdf': pdf, 'k': kind, 't': t}
        else:
            cur['t'] = join(cur['t'], t)
        cur['_x1'] = l['x1']
        prev = l
flush()
# 차례에 있는 제목과 같은 짧은 문단(12pt 로 찍힌 소제목)도 제목으로
TOCT = {re.sub(r'\W', '', re.sub(r'\s*\d+$', '', p['t'])).lower() for p in paras if p['k'] == 'toc'}
for p in paras:
    p.pop('_x1', None)
    if p['k'] == 'p' and re.match(r'Motto\b', p['t']):   # 'Motto' 머리말은 굵게 (운영자 요청, 2026-11-29 — 글자는 그대로)
        p['t'] = '**Motto**' + p['t'][5:]
    if p['k'] == 'p' and len(p['t']) < 90 and not p['t'].endswith(('.', ',')) and re.sub(r'\W', '', p['t']).lower() in TOCT:
        p['k'] = 'h'
os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(paras, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
from collections import Counter
print(len(paras), Counter(p['k'] for p in paras))
