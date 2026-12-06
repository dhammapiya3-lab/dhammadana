"""원본 | 지금 | 고친 뒤, 영역 잘라 보기. python3 triple.py 책 태그 '이야기 쪽 x0 y0 x1 y1' ..."""
import sys, json, subprocess, numpy as np, cv2
sys.path.insert(0, '/home/claude/sb/pipeline'); from render import render
book, tag = sys.argv[1:3]; rows = []
def cv(im): return cv2.cvtColor(np.array(im.convert('RGB').resize((800, 450))), cv2.COLOR_RGB2BGR)
for spec in sys.argv[3:]:
    st, pg, x0, y0, x1, y1 = spec.split(); pg = int(pg); x0, y0, x1, y1 = map(int, (x0, y0, x1, y1))
    old = json.loads(subprocess.check_output(['git', '-C', '/home/claude/sb', 'show', f'HEAD:ko/{book}/{st}.json']))
    new = json.load(open(f'/home/claude/sb/ko/{book}/{st}.json'))
    src = f'/home/claude/rv/{book}/{st}/{pg:02d}.jpg'; o = cv2.imread(src)
    a = cv(render(src, old[pg-1]['boxes'])); b = cv(render(src, new[pg-1]['boxes']))
    sl = (slice(y0, y1), slice(x0, x1)); sep = np.full((y1-y0, 4, 3), 255, np.uint8)
    r = np.hstack([o[sl], sep, a[sl], sep, b[sl]]); s = 1500 / r.shape[1]
    r = cv2.resize(r, (1500, int(r.shape[0]*s))); cv2.putText(r, f'{st[:2]}-{pg:02d}', (4, 18), 0, 0.6, (0, 255, 255), 2); rows.append(r)
cv2.imwrite(f'/tmp/tr_{tag}.jpg', np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 85]); print('ok')
