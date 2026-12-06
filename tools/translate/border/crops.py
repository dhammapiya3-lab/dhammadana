"""고친 상자를 '원본 | 고친 뒤' 로 잘라 여러 개를 한 장에. python3 crops.py 책 목록파일 태그
목록파일 줄: 이야기 쪽 상자 x0 y0 x1 y1"""
import sys, cv2, numpy as np
book, lst, tag = sys.argv[1:4]
items = [l.split() for l in open(lst) if l.strip()]
tiles = []
for st, pg, n, *r in items:
    x0, y0, x1, y1 = map(int, r); m = 22
    o = cv2.imread(f'/home/claude/rv/{book}/{st}/{int(pg):02d}.jpg'); a = cv2.imread(f'/tmp/ef/{st}/{int(pg):02d}.jpg')
    bf = cv2.imread(f'/tmp/bf/{st}/{int(pg):02d}.jpg')
    H, W = o.shape[:2]; sl = (slice(max(0, y0-m), min(H, y1+m)), slice(max(0, x0-m), min(W, x1+m)))
    sep = np.full((o[sl].shape[0], 5, 3), 255, np.uint8)
    c = np.hstack([o[sl], sep, bf[sl], sep, a[sl]]) if bf is not None else np.hstack([o[sl], sep, a[sl]])
    s = 760 / c.shape[1]; c = cv2.resize(c, (760, max(1, int(c.shape[0]*s))))
    if c.shape[0] > 300: c = cv2.resize(c, (int(760*300/c.shape[0]), 300))
    lab = np.zeros((20, c.shape[1], 3), np.uint8); cv2.putText(lab, f'{st[:2]}-{int(pg):02d}-{n}', (4, 15), 0, 0.5, (0, 255, 255), 1)
    tiles.append(np.vstack([lab, c]))
# 세로로 쌓되 한 장 높이 1500 넘지 않게, 두 줄(왼·오른)로
pages = []; col = []; h = 0
for t in tiles:
    if h + t.shape[0] > 1500 and col: pages.append(col); col = []; h = 0
    col.append(t); h += t.shape[0] + 4
if col: pages.append(col)
outs = []
for c in pages:
    w = max(t.shape[1] for t in c); im = np.zeros((sum(t.shape[0]+4 for t in c), w, 3), np.uint8); y = 0
    for t in c: im[y:y+t.shape[0], :t.shape[1]] = t; y += t.shape[0] + 4
    outs.append(im)
k = 0
for i in range(0, len(outs), 2):
    pair = outs[i:i+2]; H_ = max(p.shape[0] for p in pair)
    canvas = np.zeros((H_, 1540, 3), np.uint8)
    for j, p in enumerate(pair): canvas[:p.shape[0], j*780:j*780+p.shape[1]] = p
    cv2.imwrite(f'/tmp/cr_{tag}{k}.jpg', canvas, [cv2.IMWRITE_JPEG_QUALITY, 82]); k += 1
print(len(tiles), '상자', k, '장')
