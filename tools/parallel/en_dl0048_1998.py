"""DL-0048『초전법륜경』 영어 원서 글 뽑기 — BuddhaNet 판 (운영자 요청, 2026-12-20)
  원서: Dhammacakkappavattana Sutta — The Great Discourse on the Wheel of Dhamma, The Venerable Mahasi Sayadaw,
        Translated by U Ko Lay, Sukhi Hotu Dhamma Publication 1998 (this revised edition, 1st printing),
        https://www.buddhanet.net/pdf_file/damachak.pdf — PDF 380쪽, 쪽 아래 숫자 = PDF 쪽.
  python3 tools/parallel/en_dl0048_1998.py damachak.pdf  →  tools/out/parallel/DL-0048.en.paras.json

이 PDF 는 글꼴(Palatino Linotype·Pali Palatino·Pali Bookman·Pali Helvetica, CID)의 글자 표(ToUnicode)가 잘못되어 있어
(글자가 키릴 문자처럼 나오고 대문자는 빠짐) 글자 표를 쓰지 않고 글꼴 안 글리프 번호(CID)를 글자로 바꿈 — 아래 표 GLY 는
글꼴의 글리프 모양을 그려 하나씩 확인해 정한 것(2026-12-20). 작은 대문자(small caps) 글리프는 소문자로(장·절 제목),
작은 대문자 글꼴의 Ṭ Ṇ Ṃ Ṅ Ḍ 는 앞이 글자면 소문자. WinAnsi 글꼴의 'à' 는 이 책 빠알리 글꼴에서 ā 로 그려짐.

나누기: 앞 1~4쪽(속표지·판권·지은이 책 목록) pq, 5~14쪽 차례 toc('제목 쪽'), 본문 14쪽(Namo tassa)~:
  제목 — 작은 대문자 17pt 'h', 장 머리 'Chapter One' 30pt + 'The Great Discourse on the Wheel of Dhamma' 22pt 는 한 'h',
         'Delivered on …' 줄은 'p'.
  문단 — 줄 사이가 31pt 넘게 벌어짐 · 들여 쓴 번호 항목('1.' 'i.' 'a.' '(1)')에서 새 문단, 번호 항목의 매달린 둘째 줄은 이어 붙임,
         기울인 짧은 줄 다음 기울인 줄(빠알리 게송·인용)은 줄 바꿈('\\n'), 쪽이 넘어갈 때 앞 쪽 마지막 줄이 꽉 찼으면 이어 붙임.
  기억용 글(Mnemonic note, 13·14pt)은 따로 문단 'p', '◊◊◊◊◊' 는 'sep'.
  줄 끝 하이픈: 하이픈 꼴('dukkha-dukkha')이 책 안에 있으면 남기고, 붙인 꼴이 책 안에 있거나 wordfreq 로 낱말이면 붙임.
쪽: pg = 인쇄된 쪽 번호(= PDF 쪽), 1~4쪽은 번호가 인쇄되지 않아 ''. 모든 문단에 pdf.
"""
import sys, os, re, json, collections
import pdfminer.pdffont as pf
pf.PDFCIDFont.to_unichr = lambda self, cid: '\x00%d\x00' % cid
from pdfminer.high_level import extract_pages
from pdfminer.layout import LTChar
REPO = os.path.normpath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT = os.path.join(REPO, 'tools/out/parallel/DL-0048.en.paras.json')

GLY = {}
for i in range(26):
    GLY[('P', 3 + i)] = chr(65 + i); GLY[('P', 138 + i)] = chr(97 + i); GLY[('P', 1102 + i)] = chr(97 + i)
    GLY[('Boo', 205 + i)] = chr(97 + i); GLY[('Hel', 89 + i)] = chr(97 + i); GLY[('Hel', 56 + i)] = chr(65 + i)
for i in range(23): GLY[('Boo', 39 + i)] = chr(65 + i)
for i in range(10):
    GLY[('P', 342 + i)] = str(i); GLY[('P', 362 + i)] = str(i); GLY[('Hel', 125 + i)] = str(i); GLY[('Boo', 79 + i)] = str((i + 1) % 10)
for f, d in (('P', {495: '.', 496: ',', 497: ':', 498: ';', 499: '…', 501: '?', 503: '!', 507: '(', 508: ')', 509: '[', 510: ']',
                    513: '‘', 514: '’', 515: '“', 516: '”', 531: '@', 550: '/', 556: '-', 558: '–', 445: '=', 464: '◊', 493: '&',
                    1237: '&', 561: ' ', 37: 'Ā', 84: 'Ñ', 172: 'ā', 219: 'ñ', 276: 'Qu', 281: 'fi', 282: 'fl', 283: 'ff',
                    284: 'ffi', 285: 'ffl', 286: 'ft', 308: 'tt', 295: 'ij', 1136: 'ā', 1171: 'ī', 1183: 'ñ', 1220: 'ū'}),
             ('Pal', {34: 'Ṭ', 42: 'ṭ', 149: ',', 164: '-', 219: ' ', 222: 'Ṅ', 225: 'Ḍ', 227: 'Ṇ', 229: 'Ṃ', 233: 'Ñ', 234: 'ā',
                      235: 'Ā', 236: 'ī', 238: 'ū', 240: 'ḷ', 242: 'ṅ', 244: 'Ṭ', 245: 'ḍ', 247: 'ṇ', 249: 'ṃ'}),
             ('Boo', {34: 'Ṭ', 97: '.', 98: ':', 102: ',', 103: ';', 110: '?', 117: '-', 119: '–', 121: '(', 122: ')', 144: '’',
                      172: ' ', 185: 'Ñ', 186: 'ñ', 187: 'ā', 188: 'Ā', 189: 'ī', 191: 'ū', 195: 'ṅ', 198: 'ḍ', 200: 'ṇ', 202: 'ṃ'}),
             ('Hel', {144: '.', 145: ':', 149: ',', 164: '-', 168: '(', 169: ')', 219: ' ', 232: 'ñ', 234: 'ā', 238: 'ū',
                      242: 'ṅ', 244: 'ṭ', 248: 'ṇ'})):
    for k, v in d.items(): GLY[(f, k)] = v
SMLOW = {'Ṭ': 'ṭ', 'Ṇ': 'ṇ', 'Ṃ': 'ṃ', 'Ṅ': 'ṅ', 'Ḍ': 'ḍ', 'Ñ': 'ñ', 'Ā': 'ā'}

def fam(fn):
    f = fn.split('+')[-1]
    for a, b in (('PalatinoLinotype', 'P'), ('PaliPalatino', 'Pal'), ('PaliBookman', 'Boo'), ('PaliHelvetica', 'Hel')):
        if f.startswith(a): return b, f
    return None, f
def walk(o):
    if isinstance(o, LTChar): yield o
    elif hasattr(o, '__iter__'):
        for x in o: yield from walk(x)

def chars(path):
    pages = []; unk = collections.Counter()
    for p in extract_pages(path):
        cs = []
        for c in walk(p):
            t = c.get_text(); m = re.fullmatch(r'\x00(\d+)\x00', t)
            fa, fn = fam(c.fontname)
            if m:
                ch = GLY.get((fa, int(m.group(1))))
                if ch is None: ch = '⟦%s%s⟧' % (fa, m.group(1)); unk[ch] += 1
            else: ch = t.replace('à', 'ā')
            st = ('I' if 'Italic' in fn else '') + ('S' if 'SmCps' in fn or (fa == 'P' and m and int(m.group(1)) >= 1102) or fa == 'Boo' else '')
            cs.append([c.x0, c.x1, c.y0, c.y1, round(c.size, 1), st, ch, fn])
        pages.append(cs)
    if unk: sys.exit('모르는 글리프: %s' % dict(unk))
    return pages

def page_lines(cs):
    cs = sorted(cs, key=lambda c: (-c[3], c[0])); L = []
    for c in cs:
        mid = (c[2] + c[3]) / 2
        for l in L:
            if abs(l['mid'] - mid) < c[4] * 0.35 and abs(l['size'] - c[4]) < 3: l['cs'].append(c); break
        else: L.append({'mid': mid, 'size': c[4], 'cs': [c]})
    for l in L:
        l['cs'].sort(key=lambda c: c[0]); s = ''; px = None; prev = None
        for c in l['cs']:
            ch = c[6]
            if 'SmCps' in c[7] and ch in SMLOW and prev and prev[6][-1:].isalpha(): ch = SMLOW[ch]
            if px is not None and c[0] - px > c[4] * 0.25 and not s.endswith(' ') and ch != ' ': s += ' '
            s += ch; px = c[1]; prev = c
        l['t'] = re.sub(r' +', ' ', s).strip(); l['x0'] = l['cs'][0][0]; l['x1'] = l['cs'][-1][1]
        n = collections.Counter(c[5] for c in l['cs'] if c[6].strip()); l['st'] = n.most_common(1)[0][0] if n else ''
    L = [l for l in L if l['t']]
    L.sort(key=lambda l: -l['mid'])
    return L

# 줄 끝 하이픈을 남길 낱말 (2026-12-20 …hyph.tsv 'join?' 를 읽고 정함)
KEEP = {'selfreflection', 'selfopinionated', 'selfconfidence', 'nonmaterial', 'nonkilling', 'nonbeing', 'nonapparent',
        'mentalobjects', 'horsedrawn', 'fiftytwo', 'outbreathings'}
MARK = re.compile(r'^(\(?\d{1,2}[.)]|[ivx]{1,4}\.|[a-h]\.|\(\w{1,3}\)|•)\s')
def main(path):
    P = chars(path)
    paras = []
    # 앞쪽 1~4: 쪽마다 pq
    for pi in range(4):
        L = [l for l in page_lines(P[pi]) if l['size'] >= 12 and not (pi == 0 and not 14 <= l['size'] < 30)]   # 1쪽: 겹쳐 찍은 큰 제목·로고 글자는 뺌
        paras.append({'pg': '', 'pdf': pi + 1, 'k': 'pq', 't': ' '.join(l['t'] for l in L)})
    # 차례 5~14 — 제목 줄(15pt, 두 줄이면 이음)과 같은 높이의 쪽 번호(20pt)를 짝지음
    for pi in range(4, 14):
        L = page_lines(P[pi]); pg = str(pi + 1)
        L = [l for l in L if not (l['size'] == 18 and re.fullmatch(r'\d+', l['t']) and l['mid'] < 60)]
        if pi == 13: L = [l for l in L if l['mid'] > 480]
        nums = [l for l in L if l['size'] == 20 and re.fullmatch(r'\d+', l['t'])]
        buf = []
        for l in L:
            if l['size'] >= 30 and l['t'] == 'Contents': continue
            if l['size'] in (24.0, 30.0): paras.append({'pg': pg, 'pdf': pi + 1, 'k': 'toc', 't': l['t']}); continue
            if l['size'] != 15: continue
            buf.append(l['t'])
            n = next((x for x in nums if abs(x['mid'] - l['mid']) < 6), None)
            if n: paras.append({'pg': pg, 'pdf': pi + 1, 'k': 'toc', 't': ' '.join(buf) + ' ' + n['t']}); buf = []
        if buf: paras.append({'pg': pg, 'pdf': pi + 1, 'k': 'toc', 't': ' '.join(buf)})
    # 본문 14~ (14쪽: 차례 끝 뒤 Namo tassa)
    words = collections.Counter(); hyph = []
    allt = ' '.join(l['t'] for pi in range(14, len(P)) for l in page_lines(P[pi]))
    for w in re.findall(r"[A-Za-zāīūṃṅñṭḍṇḷĀĪŪṬḌṆÑ'’-]+", allt): words[w.lower()] += 1
    HW = {w for w in words if '-' in w.strip('-')}
    def join_h(a, b):   # a 가 '-' 로 끝남
        w1 = re.search(r"([A-Za-zāīūṃṅñṭḍṇḷĀĪŪṬḌṆÑ]+)-$", a); w2 = re.match(r"([A-Za-zāīūṃṅñṭḍṇḷĀĪŪṬḌṆÑ]+)", b)
        if not w1 or not w2: return a + b
        x, y = w1.group(1), w2.group(1); hj = (x + '-' + y).lower(); jj = (x + y).lower()
        if jj in KEEP or words[hj] > 1: hyph.append(('keep', x + '-' + y)); return a + b   # 이 줄 끝 꼴도 세었으므로 1 넘게
        import wordfreq
        if words[jj] or wordfreq.zipf_frequency(jj, 'en') > 2.5: hyph.append(('join', x + y)); return a[:-1] + b
        if len(x) > 3 and len(y) > 3 and any(w.endswith('-' + y.lower()) for w in HW if w != hj) or any(w.startswith(x.lower() + '-') for w in HW if w != hj):
            hyph.append(('keep', x + '-' + y)); return a + b   # 빠알리 겹낱말 'vedana-upādānakkhandha' — 같은 앞·뒤 조각을 줄표로 이은 낱말이 책 안에 있음
        if re.search(r'[āīūṃṅñṭḍṇḷ]', jj): hyph.append(('join', x + y)); return a[:-1] + b
        import wordfreq
        if wordfreq.zipf_frequency(jj, 'en') > 1.5: hyph.append(('join', x + y)); return a[:-1] + b
        hyph.append(('join?', x + y)); return a[:-1] + b   # 확인할 곳 — …hyph.tsv
    cur = None; prev = None
    def close():
        nonlocal cur
        if cur: cur['t'] = cur['t'].strip(); paras.append(cur)
        cur = None
    for pi in range(13, len(P)):
        pg = str(pi + 1)
        L = [l for l in page_lines(P[pi]) if not (re.fullmatch(r'\d+', l['t']) and l['mid'] < 60)]
        if pi == 13:   # 차례 끝 뒤
            L = [l for l in L if l['mid'] < 420]
        first = True
        for l in L:
            t = l['t']; sz = l['size']
            if re.fullmatch(r'◊+', t): close(); paras.append({'pg': pg, 'pdf': pi + 1, 'k': 'sep', 't': t}); prev = l; first = False; continue
            if sz >= 22 and 'S' in l['st']:
                if cur and cur['k'] == 'h' and cur.get('_ch'): cur['t'] += ' ' + t
                else: close(); cur = {'pg': pg, 'pdf': pi + 1, 'k': 'h', 't': t, '_ch': 1}
                prev = l; first = False; continue
            if sz == 17 and 'S' in l['st']:
                if cur and cur['k'] == 'h' and not cur.get('_ch') and prev and prev['mid'] - l['mid'] < 30: cur['t'] += ' ' + t
                else: close(); cur = {'pg': pg, 'pdf': pi + 1, 'k': 'h', 't': t}
                prev = l; first = False; continue
            small = sz < 17
            new = False; sep = ' '
            if cur is None or cur['k'] == 'h' or cur.get('_small') != small: new = True
            elif first:
                new = not (prev and prev['x1'] > 520 and not small) and not (cur and not re.search(r'[.!?:;”’"\)]\s*$', cur['t']))
                if MARK.match(t) and l['x0'] > 70: new = True   # 쪽 첫 줄이 번호 항목
            else:
                gap = prev['mid'] - l['mid']
                if gap > (sz * 1.75 if not small else sz * 1.9): new = True
                elif small:
                    if MARK.match(t) or t.startswith('Mnemonic note'): new = True
                elif MARK.match(t) and l['x0'] > 70: new = True
                elif sz == 16 or (l['x0'] > 200 and t.startswith('(')): new = True   # 인용 출처 줄
                elif 'I' in l['st'] and 'I' in prev['st'] and prev['x1'] < 480: sep = '\n'
            if new:
                close(); cur = {'pg': pg, 'pdf': pi + 1, 'k': 'p', 't': t, '_small': small}
            else:
                if cur['t'].endswith('-') and sep == ' ': cur['t'] = join_h(cur['t'], t)
                else: cur['t'] += sep + t
            prev = l; first = False
        # 쪽 끝
    close()
    # 차례에 있는 제목인데 본문에서 보통 글꼴로 찍힌 줄('The Renunciation Of The Bodhisatta', 24쪽)도 제목으로
    nz = lambda t: re.sub(r'[\W_]+', '', t).lower()
    tocs = {nz(re.sub(r'\s+\d+$', '', p['t'])) for p in paras if p['k'] == 'toc'}
    for p in paras:
        if p['k'] == 'p' and int(p['pdf']) >= 15 and nz(p['t']) in tocs and len(p['t']) < 120: p['k'] = 'h'; print('  보통 글꼴 제목:', p['pdf'], p['t'])
    for p in paras: p.pop('_ch', None); p.pop('_small', None)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(paras, open(OUT, 'w'), ensure_ascii=False, indent=0)
    with open(OUT.replace('.paras.json', '.hyph.tsv'), 'w') as f:
        for a, b in hyph: f.write(a + '\t' + b + '\n')
    print(len(paras), collections.Counter(p['k'] for p in paras), '하이픈', collections.Counter(h[0] for h in hyph), '→', OUT)

if __name__ == '__main__': main(sys.argv[1])
