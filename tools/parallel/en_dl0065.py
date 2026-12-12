#!/usr/bin/env python3
"""『사후세계의 갈림길』(DL-0065) 원서 대조용 영어 원서 글 뽑기 (운영자 요청, 2026-12-13)

원서: Five Visions of a Dying Man, by Ven. Rastrapal Mahathera — Bodhi Leaves No. 150
      (Copyright © Kandy, Buddhist Publication Society, (2000) · BPS Online Edition © (2006), PDF 10쪽, 글자층 있음)
      쪽 번호가 인쇄되어 있지 않아 쪽 이름 = PDF 쪽.

  python3 tools/parallel/en_dl0065.py 원서.pdf → tools/out/parallel/DL-0065.en.paras.json

문단: 줄 사이가 20pt 넘게 벌어지면 새 문단(보통 14pt), 앞 줄이 오른쪽 끝(480pt)까지 차지 않았으면 새 문단
  (양쪽 맞춤 조판이라 문단 끝 줄만 짧음 — 6쪽 '...his end appeared to have come.' 다음 줄은 빈 줄 없이 새 문단).
  쪽이 넘어갈 때는 앞 쪽 끝 문단이 문장 부호로 끝나지 않았으면 이어 붙임(7→8쪽 'I', 8→9쪽 'and').
  줄 끝 '-' 는 빈칸 없이 이음(이 원서의 줄 끝 '-' 는 모두 겹낱말 줄표: stream-entry·once-returner·ill-will·fine-material).
  14pt 넘는 글자 줄 → h. 2쪽 기울인 빠알리 게송 3줄 → pv(줄마다 줄 바꿈, 짝짓기에서 뺌 — 한국어판은 게송 번역만 실음).
  2쪽 '____' 아래 'Editor's note' → fn '[^*1]: …' (화면에 위첨자 *), 본문 '…person." *' 의 '*' 를 각주 표시로.
  8쪽 '* * *' → sep. 9쪽 '— §§§ —' 뒤 BPS 다른 책 소개(Tranquillity & Insight)·10쪽 BPS 안내 → pq (한국어판에 없음), '— §§§ —' → sep.
  1쪽 저작권·무료 배포 안내도 그대로 p (한국어판에 없어 짝짓지 않음 — run_dl0065.sh).
  3쪽 'When I reached his house, …' 문단은 원서에 두 번 거듭 인쇄되어 있음 — 둘 다 그대로 둠(뒤의 것은 짝 없음).
글자는 PDF 글자 그대로(빈칸만 정리).
"""
import fitz, json, os, re, sys

PDF = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'out', 'parallel', 'DL-0065.en.paras.json')
END = re.compile(r'[.?!:"”’)]\s*$')


def rows_of(page):
    out = []
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            sp = [s for s in l['spans'] if s['text'].strip()]
            if not sp:
                continue
            t = ''.join(s['text'] for s in l['spans'])
            out.append({'y': l['bbox'][3], 'x0': l['bbox'][0], 'x1': l['bbox'][2], 'sz': max(s['size'] for s in sp),
                        'it': all('It' in s['font'] for s in sp), 't': re.sub(r'\s+', ' ', t).strip()})
    out.sort(key=lambda r: (round(r['y']), r['x0']))
    # 같은 높이의 조각은 한 줄로
    m = []
    for r in out:
        if m and abs(m[-1]['y'] - r['y']) < 3:
            m[-1]['t'] += ' ' + r['t']; m[-1]['x1'] = r['x1']
        else:
            m.append(dict(r))
    return m


def join(a, b):
    if not a:
        return b
    if a.endswith('-'):
        return a + b
    return a + ' ' + b


doc = fitz.open(PDF)
paras = []
tail = False          # 뒤쪽 BPS 안내(pq)
ragged = False
for pi, page in enumerate(doc):
    pg = str(pi + 1)
    prev = None
    first = True
    for r in rows_of(page):
        t = r['t']
        if re.fullmatch(r'_{5,}', t):
            paras.append({'pg': pg, 'k': 'sep', 't': t}); prev = None; continue
        if re.fullmatch(r'—?\s*§§§\s*—|\* \* \*', t):
            paras.append({'pg': pg, 'k': 'sep', 't': t}); prev = None; tail = tail or '§' in t; first = False; continue
        if t.startswith('* Editor') or (paras and paras[-1]['k'] == 'fn' and prev is not None):
            if t.startswith('* Editor'):
                paras.append({'pg': pg, 'k': 'fn', 't': '[^*1]: ' + t})
            else:
                paras[-1]['t'] = join(paras[-1]['t'], t)
            prev = r; continue
        if r['it'] and r['x0'] > 100 and not tail:                    # 빠알리 게송 줄
            if paras and paras[-1]['k'] == 'pv' and prev is not None and r['y'] - prev['y'] < 20:
                paras[-1]['t'] += '\n' + t
            else:
                paras.append({'pg': pg, 'k': 'pv', 't': t})
            prev = r; first = False; continue
        k = 'h' if r['sz'] > 14 else ('pq' if tail else 'p')
        new = (prev is None or k == 'h' or paras[-1]['k'] in ('h', 'pv', 'sep')
               or r['y'] - prev['y'] > 20 or (prev['x1'] < 480 and not ragged) or r['x0'] > 100 or prev['x0'] > 100)
        if first and k == 'p' and paras and paras[-1]['k'] == 'p' and not END.search(paras[-1]['t']):
            new = False                                    # 쪽을 넘어 이어지는 문단
        if new:
            paras.append({'pg': pg, 'k': k, 't': t})
        else:
            paras[-1]['t'] = join(paras[-1]['t'], t)
        prev = r; first = False
        if k == 'h' and t == 'About the Author':
            ragged = True                                  # 9쪽 저자 소개부터는 오른쪽이 들쭉날쭉한 조판

# 본문의 각주 표시
for p in paras:
    if p['k'] == 'p' and p['t'].endswith('dying person." *'):
        p['t'] = p['t'][:-2] + '[^*1]'
assert sum('[^*1]' in p['t'] for p in paras) == 2

os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(paras, open(OUT, 'w'), ensure_ascii=False, indent=1)
print(len(paras), '문단 →', OUT)
