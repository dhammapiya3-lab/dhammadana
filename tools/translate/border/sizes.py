"""고친 쪽마다 상자별 글자 크기 전/후 비교. python3 sizes.py 책 목록"""
import sys, json, subprocess
sys.path.insert(0, '/home/claude/sb/pipeline'); from render import render
book, lst = sys.argv[1:3]; pages = {}
for l in open(lst):
    st, pg = l.split()[:2]; pages.setdefault(st, set()).add(int(pg))
def sizes(src, boxes):
    render(src, boxes); d = render.drawn; out = {}
    for q in render.QA:
        if q['li'] < len(d): out[q['ko']] = round(d[q['li']]['size'], 1)
    return out
bad = []
for st, pgs in pages.items():
    old = json.loads(subprocess.check_output(['git', '-C', '/home/claude/sb', 'show', f'HEAD:ko/{book}/{st}.json']))
    new = json.load(open(f'/home/claude/sb/ko/{book}/{st}.json'))
    for pg in sorted(pgs):
        src = f'/home/claude/rv/{book}/{st}/{pg:02d}.jpg'
        a, b = sizes(src, old[pg-1]['boxes']), sizes(src, new[pg-1]['boxes'])
        for k in a:
            if k in b and k.strip() and (b[k] < a[k] - 1.2 or (b[k] < 13 and b[k] < a[k] - 0.3)):
                bad.append((st, pg, a[k], b[k], k[:20].replace('\n', ' ')))
for x in bad: print(*x)
print('글자 작아짐', len(bad))
