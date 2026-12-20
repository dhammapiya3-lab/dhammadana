"""『다르마빨라』(DL-0084) 영어 원서 PDF → 원서 문단 목록
  python3 tools/parallel/en_dl0084.py wh070_sangharakshita_anagarika-dharmapala.pdf  →  tools/out/parallel/DL-0084.en.paras.json

원서 판본 (판권 면 그대로): Anāgārika Dharmapāla — A Biographical Sketch, by Bhikkhu Sangharakshita,
  Buddhist Publication Society, Kandy • Ceylon, The Wheel Publication No. 70 / 71 / 72,
  First Edition: 1952, in Mahā Bodhi Society, Diamond Jubilee Souvenir. Second Edition: 1956, Mahā Bodhi Society, Calcutta.
  Third Edition: 1964, Buddhist Publication Society, Kandy. Fourth Printing: 1983, Buddhist Publication Society, Kandy.
  BPS Online Edition © (2008), Digital Transcription Source: BPS Transcription Project
  (calibre 로 만든 PDF 123쪽 — PDF 쪽 = 쪽 이름, 쪽 아래 LiberationSerif 숫자).
- en_dl0063.py(같은 BPS calibre 조판)를 바탕으로: 들여쓰기 없는 조판 — 줄 사이가 22pt 넘게 벌어지면 새 문단,
  왼쪽 자리가 바뀌면(18pt 본문 ↔ 46.8pt 들여 쓴 인용) 새 문단.
  쪽이 넘어갈 때는 앞 문단이 문장 끝으로 끝나지 않았거나 앞 쪽 마지막 줄이 370pt 넘게 찼으면 이어 붙임.
- 제목(Tahoma, 여러 줄이면 합침) → 'h'.
- 2쪽 속표지: 제목·지은이·출판사·총서 줄은 줄마다 'p'(한국어판 '원서 속표지'(>> 줄)와 손 짝), 판 줄·이용 조건(2~3쪽) → 'pq'.
  3쪽 '———' → 'sep', 기념 글('In Commemoration …')·'May his life …' → 'pq'(한국어판에 없음).
- 들여 쓴 게송(4~5쪽 Heber 찬송가, 39쪽 법구경 게송)은 줄마다 줄 바꿈, 연 사이(22pt 넘게)는 새 문단.
  39쪽 출처 줄 '—Dhammapada, v. 29'(75.6pt)는 따로 문단. 그 밖의 들여 쓴 묶음(일기·편지·신문 인용)은 산문 — 한 문단.
- 원서에 각주 없음. 1쪽(앞표지)·120~121쪽(BPS 안내)·122~123쪽(calibre 차례)은 넣지 않음 — 원서에 인쇄된 차례 쪽이 없어 toc 없음.
- 글자는 PDF 그대로 — 줄 끝 '-' 는 빈칸 없이 붙임(전자판이 원래 하이픈 낱말에서만 줄을 바꿈),
  숫자 뒤 줄 끝 '–'('(1864–' / '1964)')도 빈칸 없이, 겹친 빈칸은 하나로.
"""
import sys, re, json, os, collections
import pymupdf

pdf = sys.argv[1]
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
d = pymupdf.open(pdf)
SKIP = {1, 120, 121, 122, 123}
VERSE_PAGES = {4, 5, 39}


def join(a, b, nl=False):
    if not a: return b
    if nl: return a + '\n' + b
    if re.search(r'[A-Za-zĀāĪīŪūṃṁṅñṭḍṇḷ]-$', a): return a + b
    if re.search(r'\d[–—]$', a): return a + b
    return a + ' ' + b


def ends_sentence(t): return re.search(r'[.?!:”"’)\]]\s*$', t.strip()) is not None


paras = []; cur = None
for i in range(d.page_count):
    pn = i + 1
    if pn in SKIP: continue
    pg = ''; L = []
    for b in d[i].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            sp = [s for s in l['spans'] if s['text'] != '']
            raw = ''.join(s['text'] for s in sp)
            if not raw.strip(): continue
            ne = [s for s in sp if s['text'].strip()]
            f0, s0 = ne[0]['font'], round(ne[0]['size'], 1)
            if f0.startswith('LiberationSerif') and l['bbox'][1] > 560 and re.fullmatch(r'\s*\d+\s*', raw):
                pg = raw.strip(); continue
            L.append({'bb': list(l['bbox']), 't': raw, 'font': f0, 'size': s0})
    if not pg: pg = str(pn)
    assert pg == str(pn), (pn, pg)
    L.sort(key=lambda x: x['bb'][1])
    G = []
    for x in L:   # 같은 높이 조각은 왼쪽부터 한 줄로
        if G and abs(G[-1][0]['bb'][1] - x['bb'][1]) < 2.5: G[-1].append(x)
        else: G.append([x])
    M = []
    for g in G:
        g.sort(key=lambda x: x['bb'][0]); y = dict(g[0]); y['bb'] = list(y['bb'])
        for x in g[1:]:
            y['t'] = y['t'] + ('' if y['t'][-1:].isspace() or x['t'][:1].isspace() else ' ') + x['t']
            y['bb'] = [min(y['bb'][0], x['bb'][0]), y['bb'][1], max(y['bb'][2], x['bb'][2]), max(y['bb'][3], x['bb'][3])]
        M.append(y)
    prev = None; first = True
    for x in M:
        t = re.sub(r'[ \t ]+', ' ', x['t']).strip()
        bb = x['bb']
        if pn == 2:   # 속표지
            if bb[1] < 340 or x['size'] == 18.0:
                cur = {'pg': pg, 'k': 'p', 't': t}; paras.append(cur)
            elif cur['k'] == 'pq' and not re.match(r'(Second|Third|Fourth|BPS|Digital|For free)', t):
                cur['t'] = join(cur['t'], t)
            else:
                cur = {'pg': pg, 'k': 'pq', 't': t}; paras.append(cur)
            prev = x; first = False; continue
        if pn == 3:
            if t == '———': cur = {'pg': pg, 'k': 'sep', 't': t}; paras.append(cur)
            elif first or (cur['k'] == 'pq' and bb[1] - prev['bb'][1] <= 22): cur['t'] = join(cur['t'], t)
            else: cur = {'pg': pg, 'k': 'pq', 't': t}; paras.append(cur)
            prev = x; first = False; continue
        if x['font'].startswith('Tahoma'):
            if cur and cur['k'] == 'h' and cur['pg'] == pg and prev is not None and prev['font'] == x['font'] and bb[1] - prev['bb'][1] < 40:
                cur['t'] = join(cur['t'], t)
            else:
                cur = {'pg': pg, 'k': 'h', 't': t}; paras.append(cur)
            prev = x; first = False; continue
        ind = 40 <= bb[0] <= 60
        src = pn == 39 and bb[0] > 70   # 법구경 출처 줄
        verse = pn in VERSE_PAGES and ind
        if first:
            cont = (cur is not None and cur['k'] == 'p' and cur.get('ind') == ind and
                    (cur.get('verse') or not ends_sentence(cur['t']) or cur.get('lastx', 0) >= 370))
            newp = not cont
        else:
            gap = bb[1] - prev['bb'][1]
            pind = 40 <= prev['bb'][0] <= 60
            newp = cur is None or cur['k'] != 'p' or gap > 22 or ind != pind or src
        if newp:
            cur = {'pg': pg, 'k': 'p', 't': t, 'ind': ind}; paras.append(cur)
            if verse: cur['verse'] = 1
        else:
            cur['t'] = join(cur['t'], t, nl=bool(cur.get('verse')))
        cur['lastx'] = bb[2]
        prev = x; first = False
for p in paras: p.pop('ind', None); p.pop('lastx', None); p.pop('verse', None)
for p in paras: p['pdf'] = int(p['pg'])   # PDF 쪽 = 쪽 이름
out = os.path.join(REPO, 'tools/out/parallel'); os.makedirs(out, exist_ok=True)
json.dump(paras, open(os.path.join(out, 'DL-0084.en.paras.json'), 'w'), ensure_ascii=False, indent=0)
print(len(paras), '문단', dict(collections.Counter(p['k'] for p in paras)))
