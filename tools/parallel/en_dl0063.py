"""『업-재생-윤회의 가르침』(DL-0063) 영어 원서 PDF → 원서 문단 목록
  python3 tools/parallel/en_dl0063.py ottama-ashin_1998_message-in-samsara.pdf  →  tools/out/parallel/DL-0063.en.paras.json

원서 판본 (판권 면 그대로): The Message in the Teachings of Kamma, Rebirth, & Saṃsāra — A Gateway to Deeper Understanding,
  By Ashin Ottama, Buddhist Publication Society, Kandy • Sri Lanka, The Wheel Publication No. 425/427,
  Published in 1998, Copyright © 1998 Ashin Ottama, ISBN-955–24–0162–3, BPS Online Edition © (2011)
  (calibre 로 만든 PDF 105쪽, PDF 쪽 = 쪽 이름 — 쪽 아래 LiberationSerif 숫자. 앞표지 그림에는 'Wheel Publication No. 417/418' 로 찍혀 있음)
- en_dl0019.py(같은 BPS calibre 조판)를 바탕으로: 들여쓰기 없는 조판 — 줄 사이가 22pt 넘게 벌어지면 새 문단,
  왼쪽 자리가 바뀌면(18pt 본문 ↔ 47pt 들여 쓴 목록·서명) 새 문단, 번호 항목('1. ')의 둘째 줄부터는 이어 붙임.
  쪽이 넘어갈 때는 앞 문단이 문장 끝으로 끝나지 않았거나 앞 쪽 마지막 줄이 370pt 넘게 찼으면 이어 붙임.
- 제목(Tahoma, 두 줄이면 합침) → 'h'. 2쪽 속표지는 줄마다 'p'(제목 두 덩이는 한 줄씩 합침) — 한국어판 '원서 속표지'(>> 줄)와 손 짝,
  'h' 로 두면 fix_heads.py 가 'By'·'Ashin Ottama' 를 갈라 놓음.
- 3쪽 판권 면(ISBN·온라인판·이용 조건) → 'pq'(한국어판에 없음). 4쪽 차례 → 'toc'.
- 용어 풀이(8~12쪽 'Abhidhamma—…' 처럼 낱말—풀이) → 'gl' (term = '—' 앞 낱말, t = 문단 글 그대로).
- 101쪽 끝 가운데 맞춘 인용 게송 4줄은 한 문단, 줄은 줄 바꿈으로.
- 본문 속 주 번호 '[1]' → '[^1]'. 이 온라인판은 주 2~4 의 풀이가 빠지고 본문에 번호만 보통 크기 숫자로 남음
  ('superficially.2'·'overcome.3'·'universe.4' — 한국어판 [원주] 13·19·25) → 풀이 없는 위첨자 ²³⁴ 로. 'E = mc2' 는 PDF 그대로. 102쪽 Notes('1. …') → 'fn' 문단 '[^1]: 글'.
- 1쪽(앞표지)·103쪽(BPS 안내)·104~105쪽(calibre 차례)은 넣지 않음.
- 글자는 PDF 그대로 — 줄 끝 '-' 는 빈칸 없이 붙임(전자판이 원래 하이픈 낱말에서만 줄을 바꿈), 겹친 빈칸은 하나로.
"""
import sys, re, json, os, collections
import pymupdf

pdf = sys.argv[1]
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
d = pymupdf.open(pdf)
SKIP = {1, 103, 104, 105}
PQ = {3}
TOC_PAGE = 4
GL_PAGES = range(8, 13)
NOTES = 102
VERSE = (101, 405)   # 101쪽 이 높이 아래 = 가운데 맞춘 인용 게송


def join(a, b, nl=False):
    if not a: return b
    if nl: return a + '\n' + b
    if re.search(r'[A-Za-zĀāĪīŪūṃṁṅñṭḍṇḷ]-$', a): return a + b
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
    L.sort(key=lambda x: x['bb'][1])
    G = []
    for x in L:   # 같은 높이 조각(번호 '1. ' + 글)은 왼쪽부터 한 줄로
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
        t = re.sub(r'\s*\[(\d+)\]', lambda m: '[^' + m.group(1) + ']', t)
        t = re.sub(r'(?<=superficially\.)2$|(?<=overcome\.)3$|(?<=universe\.)4$', lambda m: '²³⁴'['234'.index(m.group())], t)
        bb = x['bb']
        if pn == TOC_PAGE:
            k = 'h' if x['font'].startswith('Tahoma') else 'toc'
            cur = {'pg': pg, 'k': k, 't': t}; paras.append(cur); prev = x; first = False; continue
        if pn == 2:   # 속표지: 제목 두 덩이(28.8·25.2)는 한 줄씩 합침, 나머지는 줄마다
            if x['font'].startswith('Tahoma') and cur and cur['pg'] == pg and prev is not None and prev['font'] == x['font'] and prev['size'] == x['size'] and x['size'] >= 25:
                cur['t'] = join(cur['t'], t)
            else:
                cur = {'pg': pg, 'k': 'p', 't': t}; paras.append(cur)
            prev = x; first = False; continue
        if x['font'].startswith('Tahoma') or x['font'].startswith('LiberationSerif-Bold'):
            if cur and cur['k'] == 'h' and cur['pg'] == pg and prev is not None and prev['font'] == x['font'] and bb[1] - prev['bb'][1] < 40:
                cur['t'] = join(cur['t'], t)
            else:
                cur = {'pg': pg, 'k': 'h', 't': t}; paras.append(cur)
            prev = x; first = False; continue
        if pn == NOTES:
            m = re.match(r'(\d+)\.\s*(.*)', t)
            if x['font'].startswith('LiberationSans') and m:
                cur = {'pg': pg, 'k': 'fn', 't': f'[^{m.group(1)}]: {m.group(2)}'}; paras.append(cur)
            else: cur['t'] = join(cur['t'], t)
            prev = x; first = False; continue
        if pn == VERSE[0] and bb[1] > VERSE[1]:
            if cur.get('verse'): cur['t'] = join(cur['t'], t, nl=True)
            else: cur = {'pg': pg, 'k': 'p', 't': t, 'verse': 1}; paras.append(cur)
            prev = x; first = False; continue
        kind = 'pq' if pn in PQ else 'p'
        ind = 40 <= bb[0] <= 60
        if first:
            cont = (cur is not None and cur['k'] in (kind, 'gl') and (not ends_sentence(cur['t']) or cur.get('lastx', 0) >= 370) and (cur.get('ind') == ind or (ind and re.match(r'\d+\.\s', cur['t']) is not None)))
            newp = not cont
        else:
            gap = bb[1] - prev['bb'][1]
            pind = 40 <= prev['bb'][0] <= 60
            numcont = ind and not pind and cur is not None and re.match(r'\d+\.\s', cur['t'] or '') is not None
            newp = cur is None or cur['k'] not in (kind, 'gl') or gap > 22 or (ind != pind and not numcont)
        if newp:
            cur = {'pg': pg, 'k': kind, 't': t, 'ind': ind}; paras.append(cur)
            if pn in GL_PAGES and re.match(r'[A-Z][^—]{0,30}—', t):
                cur['k'] = 'gl'; cur['term'] = re.sub(r'\s*\(.*$', '', t.split('—')[0]).strip()
        else:
            cur['t'] = join(cur['t'], t)
            if cur.get('ind') is None: cur['ind'] = ind
        cur['lastx'] = bb[2]
        prev = x; first = False
for p in paras: p.pop('ind', None); p.pop('lastx', None); p.pop('verse', None)
out = os.path.join(REPO, 'tools/out/parallel'); os.makedirs(out, exist_ok=True)
json.dump(paras, open(os.path.join(out, 'DL-0063.en.paras.json'), 'w'), ensure_ascii=False, indent=0)
print(len(paras), '문단', dict(collections.Counter(p['k'] for p in paras)))
