"""쪽 목록을 '지금 | 고친 뒤' 600px 쌍 4개씩 한 장. python3 pairs.py 책 목록 태그"""
import sys, os, json, subprocess, numpy as np, cv2
sys.path.insert(0, '/home/claude/sb/pipeline'); from render import render
book, lst, tag = sys.argv[1:4]; rows = []; cache = {}
def cv(im): return cv2.cvtColor(np.array(im.convert('RGB').resize((600, 338))), cv2.COLOR_RGB2BGR)
for l in open(lst):
    if not l.strip(): continue
    st, pg = l.split()[:2]; pg = int(pg)
    if st not in cache:
        cache[st] = (json.loads(subprocess.check_output(['git', '-C', '/home/claude/sb', 'show', f'HEAD:ko/{book}/{st}.json'])), json.load(open(f'/home/claude/sb/ko/{book}/{st}.json')))
    src = f'/home/claude/rv/{book}/{st}/{pg:02d}.jpg'
    a = cv(render(src, cache[st][0][pg-1]['boxes'])); b = cv(render(src, cache[st][1][pg-1]['boxes']))
    cv2.putText(a, f'{st[:2]}-{pg:02d}', (4, 20), 0, 0.6, (0, 255, 255), 2)
    rows.append(np.hstack([a, np.full((338, 6, 3), 255, np.uint8), b]))
for k in range(0, len(rows), 4):
    cv2.imwrite(f'/tmp/pp_{tag}{k//4:02d}.jpg', np.vstack(rows[k:k+4]), [cv2.IMWRITE_JPEG_QUALITY, 80])
print(len(rows), (len(rows)+3)//4)
