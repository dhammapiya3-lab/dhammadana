"""상자(rect)를 원본 카드의 맨바탕 안으로 맞추기 — 테두리·무늬·겹선을 덮지 않게.
python3 cardfit.py 책 [이야기...] [--dry]
각 변에서 안쪽으로 들어가며, 그 줄(가운데 70%)이 카드 바탕색으로 거의 다 찬 첫 자리를 찾아 그 안 2px 로.
줄이는 양이 커서(가로 82%·세로 75% 아래) 글씨가 작아질 곳은 고치지 않고 '손으로' 로 알림."""
import sys, os, json, glob, shutil
import numpy as np, cv2
sys.path.insert(0, '/home/claude/sb/pipeline')
from render import render
SB = '/home/claude/sb'; RV = '/home/claude/rv'
TH, FULL, MAXIN = 70, 0.90, 40


def cardcolor(o, r, b):
    if isinstance(b.get('cover'), list):
        return np.array(b['cover'][::-1], float)
    x0, y0, x1, y1 = r
    px = o[y0:y1, x0:x1].reshape(-1, 3).astype(int) // 16
    k = px[:, 0] * 256 + px[:, 1] * 16 + px[:, 2]; u, c = np.unique(k, return_counts=True)
    return np.median(o[y0:y1, x0:x1].reshape(-1, 3)[k == u[c.argmax()]], 0)


def fit(o, b):
    H, W = o.shape[:2]
    x0, y0, x1, y1 = [int(round(v)) for v in b['rect']]
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    w, h = x1 - x0, y1 - y0
    if w < 20 or h < 14: return None
    cc = cardcolor(o, (x0, y0, x1, y1), b)
    m = (np.abs(o.astype(float) - cc).sum(2) < TH).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))  # 글자 구멍 메우기
    g = cv2.cvtColor(o, cv2.COLOR_BGR2GRAY)
    thin = (np.abs(o.astype(np.int16) - cv2.medianBlur(o, 9).astype(np.int16)).max(2) > 40).astype(np.uint8)
    lines = cv2.morphologyEx(thin, cv2.MORPH_OPEN, np.ones((1, 30), np.uint8)) | cv2.morphologyEx(thin, cv2.MORPH_OPEN, np.ones((30, 1), np.uint8))
    resid = (np.abs(o.astype(float) - cc).sum(2) > 150) & (cv2.dilate(lines, np.ones((5, 5), np.uint8)) == 0) & (g < 110)
    cut = {}
    for s in 'tblr':
        horiz = s in 'tb'; span = w if horiz else h; mg = int(span * 0.15)
        lim = min(MAXIN, (h if horiz else w) // 3)
        k = None
        for d in range(0, lim + 1):
            if s == 't': row = m[y0 + d, x0 + mg:x1 - mg]
            if s == 'b': row = m[y1 - 1 - d, x0 + mg:x1 - mg]
            if s == 'l': row = m[y0 + mg:y1 - mg, x0 + d]
            if s == 'r': row = m[y0 + mg:y1 - mg, x1 - 1 - d]
            if row.size and row.mean() >= FULL:
                k = d; break
        if k is None: cut[s] = None
        elif k > 0:
            # 잘라 낼 띠가 변 전체에 고르게 있는 테두리·무늬여야 함 (한쪽에만 있으면 영어 글자 → 줄이면 드러남)
            if s == 't': strip = 1 - m[y0:y0 + k, x0:x1]; prof = strip.mean(0)
            if s == 'b': strip = 1 - m[y1 - k:y1, x0:x1]; prof = strip.mean(0)
            if s == 'l': strip = 1 - m[y0:y1, x0:x0 + k]; prof = strip.mean(1)
            if s == 'r': strip = 1 - m[y0:y1, x1 - k:x1]; prof = strip.mean(1)
            seg = [x.mean() for x in np.array_split(prof, 6)]
            # 줄이면 드러나는 띠에 글자 같은 어두운 조각(긴 선이 아닌 것)이 있으면 줄이지 않음 — 남은 영어가 드러남
            kk2 = k + 2
            if s == 't': sl2 = (slice(y0, y0 + kk2), slice(x0, x1))
            if s == 'b': sl2 = (slice(y1 - kk2, y1), slice(x0, x1))
            if s == 'l': sl2 = (slice(y0, y1), slice(x0, x0 + kk2))
            if s == 'r': sl2 = (slice(y0, y1), slice(x1 - kk2, x1))
            txt = int(resid[sl2].sum())
            if max(seg) > 0 and sum(v >= 0.3 * max(seg) for v in seg) >= 5 and txt < 12:
                cut[s] = k + 2
    return cut, (x0, y0, x1, y1)


def run(book, story, dry=False):
    shutil.rmtree(f'/tmp/ef/{story}', ignore_errors=True)
    pages = json.load(open(f'{SB}/ko/{book}/{story}.json', encoding='utf-8')); out = []
    for i, p in enumerate(pages, 1):
        src = f'{RV}/{book}/{story}/{i:02d}.jpg'; o = cv2.imread(src); ch = False
        for n, b in enumerate(p['boxes']):
            if not b.get('rect') or b.get('ellipse') or b.get('parts'):
                continue
            res = fit(o, b)
            if not res: continue
            cut, (x0, y0, x1, y1) = res
            if not cut: continue
            if any(v is None for v in cut.values()):
                out.append((i, n, list(b['rect']), None, '바탕못찾음')); continue
            nr = [x0 + cut.get('l', 0), y0 + cut.get('t', 0), x1 - cut.get('r', 0), y1 - cut.get('b', 0)]
            if (nr[2] - nr[0]) < 0.5 * (x1 - x0) or (nr[3] - nr[1]) < 0.5 * (y1 - y0):
                out.append((i, n, list(b['rect']), nr, '손으로')); continue
            out.append((i, n, list(b['rect']), nr, cut)); b['rect'] = nr; ch = True
        if ch:
            os.makedirs(f'/tmp/ef/{story}', exist_ok=True)
            render(src, p['boxes']).convert('RGB').resize((o.shape[1], o.shape[0])).save(f'/tmp/ef/{story}/{i:02d}.jpg', quality=90)
    if not dry and any(isinstance(x[4], dict) for x in out):
        json.dump(pages, open(f'{SB}/ko/{book}/{story}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return out


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    book = a[0]; sts = a[1:] or sorted(os.path.basename(f)[:-5] for f in glob.glob(f'{SB}/ko/{book}/*.json'))
    fl = open('/tmp/fit_ok.txt', 'w'); fm = open('/tmp/fit_man.txt', 'w')
    for st in sts:
        for i, n, old, new, c in run(book, st, '--dry' in sys.argv):
            line = f'{st} {i} {n} {" ".join(str(int(v)) for v in old)}\n'
            (fl if isinstance(c, dict) else fm).write(line)
            print(st, i, n, old, new, c)
