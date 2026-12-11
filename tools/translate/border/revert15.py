import json, subprocess, sys
sys.path.insert(0, '/home/claude/sb/pipeline'); from render import render
B, lst = sys.argv[1], sys.argv[2]; pages = {}
for l in open(lst):
    if l.strip(): st, pg = l.split()[:2]; pages.setdefault(st, set()).add(int(pg))
n = 0
for st, pgs in pages.items():
    old = json.loads(subprocess.check_output(['git', '-C', '/home/claude/sb', 'show', f'HEAD:ko/{B}/{st}.json']))
    f = f'/home/claude/sb/ko/{B}/{st}.json'; new = json.load(open(f))
    for pg in pgs:
        src = f'/home/claude/rv/{B}/{st}/{pg:02d}.jpg'
        def sz(bx):
            render(src, bx); d = render.drawn
            return {q['ko']: d[q['li']]['size'] for q in render.QA if q['li'] < len(d)}
        a = sz(old[pg-1]['boxes']); b = sz(new[pg-1]['boxes'])
        for bx in new[pg-1]['boxes']:
            k = bx.get('ko')
            if k in a and k in b and k.strip() and ((b[k] < 15 and b[k] < a[k] - 0.3) or b[k] < a[k] - 1.5):
                ob = [o for o in old[pg-1]['boxes'] if o.get('ko') == k][0]
                bx.pop('keepline', None)
                bx['rect'] = ob['rect']; n += 1
    json.dump(new, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('글자 작아져 되돌림', n)
