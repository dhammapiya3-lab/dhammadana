"""『초전법륜경』(DL-0048) PDF → 쪽마다 줄(글자마다 크기·글꼴·자리).
이 PDF 는 [ ] , ? . ! ‘ ’ “ ” · 같은 부호 일부가 글자가 아니라 가는 선(그림)으로 그려져 있다.
그림 조각을 덩어리로 묶고 모양 해시(labels.json — 손으로 정한 모양 → 부호)로 부호를 되살려 그 줄 자리에 넣는다.
(다른 대화에서 만든 인수인계 도구 glyphs.py·extract.py 를 합친 것, 2026-11-29)
쓰는 법: python3 tools/dl0048/extract.py 책.pdf 결과.json
"""
import sys, json, hashlib, collections, os
import pymupdf

PDF, OUT = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__))
labels = json.load(open(os.path.join(HERE, 'labels.json')))
d = pymupdf.open(PDF)
PUA = {'\U000f0854': '『', '\U000f0855': '』'}

def clusters(rects, gap=0.35):
    n = len(rects); par = list(range(n))
    def f(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    cell = collections.defaultdict(list)
    for i, r in enumerate(rects):
        for cx in range(int((r[0]-gap)//1), int((r[2]+gap)//1)+1):
            for cy in range(int((r[1]-gap)//1), int((r[3]+gap)//1)+1):
                cell[(cx, cy)].append(i)
    for ids in cell.values():
        for a in ids:
            ra = rects[a]
            for b in ids:
                if b <= a: continue
                rb = rects[b]
                if ra[0]-gap <= rb[2] and rb[0]-gap <= ra[2] and ra[1]-gap <= rb[3] and rb[1]-gap <= ra[3]:
                    x, y = f(a), f(b)
                    if x != y: par[x] = y
    g = collections.defaultdict(list)
    for i in range(n): g[f(i)].append(i)
    return list(g.values())

def glyphs(p):
    segs = []
    for dr in p.get_drawings():
        for it in dr['items']:
            if it[0] == 'l':
                a, b = it[1], it[2]; segs.append((min(a.x, b.x), min(a.y, b.y), max(a.x, b.x), max(a.y, b.y)))
            else:
                r = dr['rect']; segs.append((r.x0, r.y0, r.x1, r.y1))
    out = []
    for cl in clusters(segs):
        x0 = min(segs[i][0] for i in cl); y0 = min(segs[i][1] for i in cl); x1 = max(segs[i][2] for i in cl); y1 = max(segs[i][3] for i in cl)
        sig = sorted((round((segs[i][0]-x0)/0.06), round((segs[i][1]-y0)/0.06), round((segs[i][2]-x0)/0.06)) for i in cl)
        h = hashlib.md5(json.dumps(sig).encode()).hexdigest()[:10]
        out.append({'x0': x0, 'y0': y0, 'x1': x1, 'y1': y1, 'lab': labels.get(h, '??' + h)})
    return out

def merge_marks(gs):
    used = set(); out = []
    tops = [g for g in gs if g['lab'] in ('?top', '!top')]
    dots = [g for g in gs if g['lab'] == 'dot']
    for t in tops:
        best = None
        for dt in dots:
            if id(dt) in used: continue
            cx = (dt['x0'] + dt['x1']) / 2
            if t['x0'] - 0.6 <= cx <= t['x1'] + 0.6 and 0 <= dt['y0'] - t['y1'] <= 1.6:
                best = dt; break
        g = dict(t); g['ch'] = '?' if t['lab'] == '?top' else '!'
        if best: used.add(id(best)); g['y1'] = best['y1']
        out.append(g)
    singles = []
    for g in gs:
        if g['lab'] in ('?top', '!top') or id(g) in used: continue
        if g['lab'] == 'dot': g = dict(g); g['ch'] = 'dot'; out.append(g); continue
        if g['lab'] in ('‘', '’'): singles.append(g); continue
        if g['lab'] in ('[', ']', ','): g = dict(g); g['ch'] = g['lab']; out.append(g); continue
        g = dict(g); g['ch'] = None; out.append(g)
    singles.sort(key=lambda g: (round(g['y0']), g['x0']))
    i = 0
    while i < len(singles):
        a = singles[i]; b = singles[i+1] if i+1 < len(singles) else None
        if b and b['lab'] == a['lab'] and abs(b['y0']-a['y0']) < 0.8 and 0 <= b['x0']-a['x1'] < 0.9:
            g = dict(a); g['x1'] = b['x1']; g['ch'] = '“' if a['lab'] == '‘' else '”'; out.append(g); i += 2
        else:
            g = dict(a); g['ch'] = a['lab']; out.append(g); i += 1
    return out

pages = []; unknown = []
for pno in range(len(d)):
    page = d[pno]
    lines = []
    for b in page.get_text("rawdict")["blocks"]:
        for l in b.get("lines", []):
            chars = []
            for s in l["spans"]:
                for ch in s["chars"]:
                    x0, y0, x1, y1 = ch["bbox"]
                    chars.append({'c': PUA.get(ch["c"], ch["c"]), 'x0': x0, 'x1': x1, 'size': round(s["size"], 1), 'font': s["font"], 'oy': round(s['origin'][1] if 'origin' in s else y1, 1)})
            if not chars: continue
            x0, y0, x1, y1 = l["bbox"]
            lines.append({'y0': y0, 'y1': y1, 'chars': chars})
    lines.sort(key=lambda l: (l['y1'], min(c['x0'] for c in l['chars'])))
    merged = []
    for l in lines:
        m = merged[-1] if merged else None
        if m and min(m['y1'], l['y1']) - max(m['y0'], l['y0']) > 0.45 * min(m['y1']-m['y0'], l['y1']-l['y0']):
            m['chars'] += l['chars']; m['y0'] = min(m['y0'], l['y0']); m['y1'] = max(m['y1'], l['y1'])
        else:
            merged.append(dict(l))
    for m in merged:
        m['chars'].sort(key=lambda c: c['x0'])
        sz = collections.Counter(c['size'] for c in m['chars'] if c['c'].strip())
        m['size'] = sz.most_common(1)[0][0] if sz else 0
    for g in merge_marks(glyphs(page)):
        if g['ch'] is None:
            if g['lab'] not in ('junk', 'img', 'wonmun'): unknown.append((pno+1, g['lab']))
            continue
        cy = (g['y0'] + g['y1']) / 2
        best = None; bd = 1e9
        for m in merged:
            if m['y0'] - 2 <= cy <= m['y1'] + 2:
                dd = abs(cy - (m['y0'] + m['y1']) / 2)
                if dd < bd: bd = dd; best = m
        if not best: unknown.append((pno+1, 'no line ' + g['ch'])); continue
        ch = g['ch']; h = best['y1'] - best['y0']
        rel = (cy - best['y0']) / h if h else 0.5
        if ch == 'dot': ch = '.' if rel > 0.62 else '·'
        c = {'c': ch, 'x0': g['x0'], 'x1': g['x1'], 'size': best['size'], 'font': '되살림'}
        cs = best['chars']; w = g['x1'] - g['x0']
        for sp in [k for k in cs if k['c'] == ' ' and k['font'] != '되살림']:
            ov = min(sp['x1'], g['x1']) - max(sp['x0'], g['x0'])
            if w > 0 and ov >= 0.6 * w: cs.remove(sp); break
        cs.append(c); cs.sort(key=lambda k: k['x0'])
    for m in merged:
        cs = m['chars']; i = 0
        while i < len(cs):
            c = cs[i]
            if c['font'] == '되살림':
                if i+1 < len(cs) and cs[i+1]['c'] != ' ' and cs[i+1]['x0'] - c['x1'] > 2.0:
                    cs.insert(i+1, {'c': ' ', 'x0': c['x1'], 'x1': cs[i+1]['x0'], 'size': c['size'], 'font': '빈칸넣음'})
                if i > 0 and cs[i-1]['c'] != ' ' and c['x0'] - cs[i-1]['x1'] > 2.0:
                    cs.insert(i, {'c': ' ', 'x0': cs[i-1]['x1'], 'x1': c['x0'], 'size': c['size'], 'font': '빈칸넣음'}); i += 1
            i += 1
    pages.append([{'y0': round(m['y0'], 1), 'y1': round(m['y1'], 1), 'size': m['size'],
                   'chars': [[c['c'], round(c['x0'], 1), round(c['x1'], 1), c['size'], c['font']] for c in m['chars']]} for m in merged])
json.dump(pages, open(OUT, 'w'), ensure_ascii=False)
print('쪽', len(pages), '모르는 모양', unknown[:20], len(unknown))
