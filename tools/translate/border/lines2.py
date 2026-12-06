"""원본의 곧은 선(길이 40px 넘는 가는 가로·세로 선)이 한글 그림에서 사라진 곳 — 상자별.
python3 lines2.py 책 [이야기...] [--img]"""
import sys, os, json, glob
import numpy as np, cv2
sys.path.insert(0, '/home/claude/sb/pipeline')
from render import render
SB = '/home/claude/sb'; RV = '/home/claude/rv'; L = 40

def linemask(im):
    f = im.astype(np.int16); bl = cv2.medianBlur(im, 9).astype(np.int16)
    thin = (np.abs(f - bl).max(2) > 40).astype(np.uint8)
    h = cv2.morphologyEx(thin, cv2.MORPH_OPEN, np.ones((1, L), np.uint8))
    v = cv2.morphologyEx(thin, cv2.MORPH_OPEN, np.ones((L, 1), np.uint8))
    return h, v

def check(book, story, img=False):
    pages = json.load(open(f'{SB}/ko/{book}/{story}.json', encoding='utf-8')); rep = []
    for i, p in enumerate(pages, 1):
        src = f'{RV}/{book}/{story}/{i:02d}.jpg'; o = cv2.imread(src)
        im = render(src, p['boxes']).convert('RGB').resize((o.shape[1], o.shape[0]))
        r_ = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)
        oh, ov = linemask(o); rh, rv = linemask(r_)
        k = np.ones((5, 5), np.uint8)
        lost_h = oh & (cv2.dilate(rh | rv, k) == 0); lost_v = ov & (cv2.dilate(rh | rv, k) == 0)
        if img: os.makedirs(f'/tmp/el/{story}', exist_ok=True); im.save(f'/tmp/el/{story}/{i:02d}.jpg', quality=90)
        for n, b in enumerate(p['boxes']):
            if not b.get('rect'): continue
            x0, y0, x1, y1 = [int(round(v)) for v in b['rect']]; mo, mi = 12, 9
            H_, W_ = lost_h.shape
            band = np.zeros_like(lost_h)  # 상자 가장자리 둘레 띠(바깥 12px, 안쪽 9px)만
            band[max(0, y0-mo):y1+mo, max(0, x0-mo):x1+mo] = 1
            band[y0+mi:max(y0+mi, y1-mi), x0+mi:max(x0+mi, x1-mi)] = 0
            a, c = int((lost_h & band).sum()), int((lost_v & band).sum())
            if a + c >= L:
                rep.append((i, n, [x0, y0, x1, y1], a, c))
    return rep

if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    book = a[0]; sts = a[1:] or sorted(os.path.basename(f)[:-5] for f in glob.glob(f'{SB}/ko/{book}/*.json'))
    tot = 0; pg = set()
    for st in sts:
        for i, n, r, h, v in check(book, st, '--img' in sys.argv):
            print(st, f'{i:02d}쪽 상자{n}', r, '가로', h, '세로', v); tot += 1; pg.add((st, i))
    print('합계', tot, '상자', len(pg), '쪽')
