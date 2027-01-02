# 『위빠싸나 성자 아짠 문』(DL-0040) 태국어 원서 글 뽑기 — 인쇄된 글자 그대로 (2027-01-02)
#   원서: ประวัติท่านพระอาจารย์มั่น ภูริทัตตเถระ — PDF 287쪽. 글자층(ToUnicode)은 쓸 수 없지만 글꼴 안 글리프 이름이 'G<번호>'로 남아 있고
#   그 번호가 글자마다 일정함(G132=ก 부터 유니코드 순서, 성조·윗모음은 자리에 따라 G100~G130 변형) → 번호를 글자로 바꾸면 인쇄 글자·빈칸이 그대로 나옴.
#   번호표는 글꼴 16가지의 글리프 모양을 그려 눈으로 모두 확인함. (그 전 글자 인식 방식: dl0040_th_ocr/th_dl0040_ocr.py — 이제 쓰지 않음)
#   python3 tools/parallel/th_dl0040.py 원서.pdf   → tools/out/parallel/DL-0040.th.paras.json, '<원서 제목>__AI 필사.txt'
#   쪽 이름: 번호 없는 쪽(표지·사진)을 빼고 차례대로. 문단: 첫 줄 들여쓰기(왼쪽 끝 + 20pt 넘게)에서 새 문단. 줄 이음: 줄 끝에 찍힌 빈칸이 있으면 빈칸, 없으면 붙임.
import sys, json, os, re, io, collections, warnings
warnings.filterwarnings('ignore')
import pymupdf
from fontTools.cffLib import CFFFontSet
TITLE = 'ประวัติท่านพระอาจารย์มั่น ภูริทัตตเถระ'
NOPG = {1, 3, 5, 133, 153, 246, 277, 282}
def pgname(pdf): return None if pdf in NOPG else pdf - sum(1 for x in NOPG if x < pdf) + 1
M = {g: chr(g + 29) for g in range(3, 98)}
M.update({132 + i: chr(0xE01 + i) for i in range(58)}); M.update({193 + i: chr(0xE40 + i) for i in range(26)})
M.update({100: 'ิ', 101: 'ี', 102: 'ึ', 103: 'ื', 104: '…', 105: '่', 106: '้', 107: '๊', 108: '๋', 109: '์', 110: '่', 111: '้', 112: '๊', 113: '๋', 114: '์', 115: 'ญ',
          118: '“', 119: '”', 121: '–', 123: 'ั', 124: 'ํ', 125: '็', 126: '่', 127: '้', 128: '๊', 129: '๋', 130: '์', 223: 'ฺ'})
def glyph(font, g):
    if font.startswith('Times'): return {179: '“', 180: '”'}.get(g) or M[g]
    if font.startswith('Monotype'): return ' ' if g == 3 else '❋'
    if font.startswith('AngsanaUPC..Bold.Italic') and g in (179, 180): return 'ัะ'[g - 179]   # 이 글꼴만 두 번호가 바뀌어 있음
    return M[g]
def norm(s):   # 글자 차례: 모음 → 성조, ํ + 성조 + า → 성조 + ำ
    s = re.sub('([่-์])ํ', r'ํ\1', s); s = re.sub('ํ([่-๋]?)า', r'\1ำ', s)
    return re.sub('([่-์])([ัิ-ฺ็])', r'\2\1', s)
def page_lines(d, i, CH={}):
    F = d[i].get_fonts(full=True); chars = []; seen = {}
    for s in d[i].get_texttrace():
        xs = [f for f in F if f[3].split('+')[1].startswith(s['font'])]
        xs = [f for f in xs if f[3].split('+')[1] == s['font']] or xs
        if len(xs) != 1:
            if i + 1 in NOPG: continue   # 사진 쪽 설명
            raise SystemExit(f'PDF {i+1}쪽 글꼴을 정하지 못함: {s["font"]}')
        x, fn = xs[0][0], xs[0][3].split('+')[1]
        if x not in CH:
            c = CFFFontSet(); c.decompile(io.BytesIO(d.extract_font(x)[3]), None); CH[x] = c[0].charset
        for u, gid, o, bb in s['chars']:
            t = glyph(fn, int(CH[x][gid][1:]))
            if t != ' ':   # 굵게 보이려고 같은 자리에 두 번 찍은 글자는 하나로 (차례 쪽)
                k = seen.setdefault(t, [])
                if any(abs(a - o[0]) < 1 and abs(b - o[1]) < 1 for a, b in k): continue
                k.append(o)
            chars.append((t, o[0], o[1], bb[2], s['size'], fn))
    L = []
    for c in chars:
        for l in reversed(L):
            if abs(l[0] - c[2]) < 1.5: l[1].append(c); break
        else: L.append((c[2], [c]))
    out = []
    for y, cs in sorted(L, key=lambda l: l[0]):
        vis = [c for c in cs if c[0] != ' ']
        if not vis: continue
        runs = []
        for c in cs:
            if runs and abs(c[1] - runs[-1][-1][3]) < 2.5: runs[-1].append(c)
            else: runs.append([c])
        runs.sort(key=lambda r: r[0][1]); s = ''; end = None
        for r in runs:
            if end is not None and r[0][1] - end > 2 and not s.endswith(' '): raise SystemExit(f'PDF {i+1}쪽 y={y}: 빈칸 없이 벌어진 자리')
            s += ''.join(c[0] for c in r); end = r[-1][3]
        out.append({'y': round(y, 1), 'x0': min(c[1] for c in vis), 'x1': max(c[3] for c in vis), 'sz': max(c[4] for c in vis), 'f': collections.Counter(c[5] for c in vis).most_common(1)[0][0], 't': norm(s)})
    return out
def main(pdf):
    d = pymupdf.open(pdf); paras = []; cur = None
    for i in range(len(d)):
        pg = pgname(i + 1)
        if pg is None: continue
        L = [l for l in page_lines(d, i) if not l['f'].startswith('Cordia.New')]   # 쪽 위 번호·쪽 아래 책 제목 줄
        m = min(l['x0'] for l in L); m = 36.1 if m < 50 else 57.5
        for l in L:
            t = re.sub(' +', ' ', l['t']).lstrip(); new = {'pg': pg, 'pdf': i + 1, 'k': 'p', 't': t}
            if i + 1 == 2: new['k'] = 'h' if l['sz'] > 20 else 'toc'; paras.append(new); cur = None; continue
            if l['f'].startswith('Monotype'): new['k'] = 'sep'; new['t'] = '❋'; paras.append(new); cur = None; continue
            if l['sz'] > 16.5 and l['x0'] - m > 38:   # 제목·서명 (가운데·오른쪽)
                if l['sz'] < 17.5 and i + 1 != 278 or l['y'] > 600: new['k'] = 'p'   # 부록 제목 아래 작은 줄·서명
                else: new['k'] = 'h'
                if i + 1 in (278, 283, 285) and l['y'] < 125 and l['sz'] > 16.5: new['k'] = 'h'
                if i + 1 == 278 and l['y'] > 125: new['k'] = 'p'
                paras.append(new); cur = None; continue
            if cur is None or l['x0'] - m > 20: cur = new; paras.append(cur)
            else:
                if (cur.get('pb') or [[0, 0, cur['pdf']]])[-1][2] != i + 1: cur.setdefault('pb', []).append([len(re.sub(' +', ' ', cur['t']).lstrip()), pg, i + 1])   # 문단 안에서 쪽이 바뀌는 글자 자리
                cur['t'] += t
    for p in paras: p['t'] = re.sub(' +', ' ', p['t']).strip()
    o = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', 'parallel')); os.makedirs(o, exist_ok=True)
    json.dump(paras, open(os.path.join(o, 'DL-0040.th.paras.json'), 'w'), ensure_ascii=False, indent=0)
    with open(os.path.join(o, f'{TITLE}__AI 필사.txt'), 'w') as f:
        f.write(f'{TITLE}\nท่านอาจารย์พระมหาบัว ญาณสัมปันโน\n\n(PDF 287쪽 — 인쇄된 글자를 그대로 뽑은 글. 표지·사진 쪽은 뺌. 쪽을 넘어 이어지는 문단은 시작한 쪽에 둠)\n'); last = None
        for p in paras:
            if p['pdf'] != last: f.write(f"\n=== {p['pg']}쪽 (PDF {p['pdf']}쪽) ===\n"); last = p['pdf']
            f.write(('\n' if p['k'] == 'h' else '') + p['t'] + '\n')
    print('원서 문단', len(paras), dict(collections.Counter(p['k'] for p in paras)), '글자', sum(len(p['t']) for p in paras))
if __name__ == '__main__': main(sys.argv[1])
