"""사라진 테두리 선 안쪽으로 rect 줄이기. python3 edgefix.py 책 이야기 [쪽,쪽] [--dry]
결과: 바꾼 상자 목록. ko 파일을 고쳐 씀(--dry 면 안 씀). 고치기 전 그림은 /tmp/el/<이야기>/NN.jpg (lines2 --img), 고친 뒤는 /tmp/ef/<이야기>/NN.jpg"""
import sys, os, json
import numpy as np, cv2
sys.path.insert(0, '/home/claude/sb/pipeline'); sys.path.insert(0, '/home/claude/tools')
from render import render
from lines2 import linemask
SB = '/home/claude/sb'; RV = '/home/claude/rv'


def h_(b): return int(b['rect'][3] - b['rect'][1])


def rend(src, boxes, shape):
    im = render(src, boxes).convert('RGB').resize((shape[1], shape[0]))
    return im, cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)


def thinmask(im):
    return (np.abs(im.astype(np.int16) - cv2.medianBlur(im, 9).astype(np.int16)).max(2) > 40)


def longest(v):
    best = cur = 0
    for x in v:
        cur = cur + 1 if x else 0
        if cur > best: best = cur
    return best


def fix_box(b, ot, gone, o):
    """ot: 원본 가는 선 자리, gone: 한글 그림에서 원본과 달라진 자리."""
    x0, y0, x1, y1 = [int(round(v)) for v in b['rect']]
    w, h = x1 - x0, y1 - y0
    cc = np.array(b['cover'][::-1]) if isinstance(b.get('cover'), list) else np.median(o[y0+h//3:y1-h//3, x0+w//3:x1-w//3].reshape(-1, 3), 0)
    found = {}
    for s in 'tblr':
        horiz = s in 'tb'; span = w if horiz else h
        reach = min(16, (h if horiz else w) // 2 - 6)
        best = None
        for d in range(-3, reach + 1):
            if s == 't': sl = (y0 + d, slice(x0, x1))
            if s == 'b': sl = (y1 - 1 - d, slice(x0, x1))
            if s == 'l': sl = (slice(y0, y1), x0 + d)
            if s == 'r': sl = (slice(y0, y1), x1 - 1 - d)
            ix = sl[0] if not isinstance(sl[0], slice) else sl[1]
            if not (0 <= ix < (ot.shape[0] if not isinstance(sl[0], slice) else ot.shape[1])): continue  # 그림 가장자리 밖
            row = ot[sl]; g = gone[sl] & row
            if longest(row) >= (0.85 if span < 60 else 0.6) * span and g.sum() >= 0.3 * row.sum():
                best = d
        if best is not None: found[s] = best
    if not found: return None
    enl, inner = {}, {}
    for s, d in found.items():
        if d > 3:
            if s == 't': st_ = o[y0:y0+d-1, x0+w//4:x1-w//4]
            if s == 'b': st_ = o[y1-d+1:y1, x0+w//4:x1-w//4]
            if s == 'l': st_ = o[y0+h//4:y1-h//4, x0:x0+d-1]
            if s == 'r': st_ = o[y0+h//4:y1-h//4, x1-d+1:x1]
            if st_.size and np.abs(np.median(st_.reshape(-1, 3), 0) - cc).sum() > 90:
                enl[s] = d; continue
        inner[s] = d
    nr = [x0, y0, x1, y1]
    def setk(s, k):
        if s == 't': nr[1] = y0 + k
        if s == 'b': nr[3] = y1 - k
        if s == 'l': nr[0] = x0 + k
        if s == 'r': nr[2] = x1 - k
    for s, d in enl.items(): setk(s, d + 3)       # 넓힌 쪽: 원래 카드 안으로
    tag = ''
    if (nr[2] - nr[0]) < 0.85 * w or (nr[3] - nr[1]) < 0.8 * h:
        nr = [x0, y0, x1, y1]; tag = '넓힌상자-손으로'; enl = {}
    for s, d in inner.items(): setk(s, d + 3)
    def lim(a0, a1, n0, n1, full, keep):
        cut = (n0 - a0) + (a1 - n1); mx = max(0, full * (1 - keep))
        if cut <= mx or cut <= 0: return n0, n1
        f = mx / cut
        return a0 + round((n0 - a0) * f), a1 - round((a1 - n1) * f)
    if inner:  # 겹선 안쪽 선: 줄이는 것은 일부만, 나머지는 keepline 이 선을 되살림
        nr[0], nr[2] = lim(x0, x1, nr[0], nr[2], w, 0.88)
        nr[1], nr[3] = lim(y0, y1, nr[1], nr[3], h, 0.80)
        sh = {'t': nr[1] - y0, 'b': y1 - nr[3], 'l': nr[0] - x0, 'r': x1 - nr[2]}
        b['keepline'] = {s: int(max(4, d - sh[s] + 4)) for s, d in inner.items()}
    if nr != [x0, y0, x1, y1] or inner:
        b['rect'] = [int(v) for v in nr]
    return dict(found=found, enl=enl, inner=inner, tag=tag)


def run(book, story, pages_sel=None, dry=False):
    import shutil; shutil.rmtree(f'/tmp/ef/{story}', ignore_errors=True)
    pages = json.load(open(f'{SB}/ko/{book}/{story}.json', encoding='utf-8')); out = []
    for i, p in enumerate(pages, 1):
        if pages_sel and i not in pages_sel: continue
        src = f'{RV}/{book}/{story}/{i:02d}.jpg'; o = cv2.imread(src)
        _, r_ = rend(src, p['boxes'], o.shape)
        ot = thinmask(o); gone = np.abs(o.astype(int) - r_.astype(int)).sum(2) > 90
        ch = False
        for n, b in enumerate(p['boxes']):
            if not b.get('rect') or b.get('ellipse') or b.get('parts') or b.get('keepline'): continue
            old = list(b['rect']); d = fix_box(b, ot, gone, o)
            if d: out.append((i, n, old, b['rect'], d)); ch = True
        if ch:
            im, _ = rend(src, p['boxes'], o.shape)
            os.makedirs(f'/tmp/ef/{story}', exist_ok=True); im.save(f'/tmp/ef/{story}/{i:02d}.jpg', quality=90)
    if out and not dry:
        for p_ in pages:
            for b_ in p_['boxes']:
                for k_ in [k for k in b_ if k.startswith('_')]: b_.pop(k_)
        json.dump(pages, open(f'{SB}/ko/{book}/{story}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return out


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    sel = set(int(x) for x in a[2].split(',')) if len(a) > 2 else None
    for i, n, old, new, d in run(a[0], a[1], sel, '--dry' in sys.argv):
        print(f'{i:02d}쪽 상자{n}', old, '→', new, d)
