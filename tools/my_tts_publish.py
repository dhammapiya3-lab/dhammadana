#!/usr/bin/env python3
"""미얀마어 듣기: my-tts 가지의 소리를 사이트 정보로 — python3 tools/my_tts_publish.py <ID>
   content/my-audio/<ID>.json {book, voice, ch:[{n,title,dur,size,hash}], up} 와 <ID>.ps.json {장: [[묶음, 문단, 초, 길이, [[초, 문장]…]]…]} 를 만든다.
   원고(content/my-tts/<ID>.script.json)와 소리의 hash·문단이 다르면 멈춤. 만든 뒤 main 에 올리고 /admin/upload/ '미얀마어 듣기 올리기'에서 파일 저장소로 옮기면 화면에 나타남."""
import json, os, subprocess, sys
B = sys.argv[1]; REF = 'origin/my-tts'
git = lambda *a: subprocess.run(['git', *a], capture_output=True, check=True).stdout
git('fetch', '-q', 'origin', '+my-tts:refs/remotes/origin/my-tts')
size = {l.split('\t')[1]: int(l.split()[3]) for l in git('ls-tree', '-rl', REF, B + '/').decode().splitlines()}
S = json.load(open(f'content/my-tts/{B}.script.json', encoding='utf8')); ch = []; PS = {}; bad = 0
for c in S['ch']:
    f = f"{B}/{c.get('f', c['n']):02d}"
    if f + '.json' not in size: print(c['n'], '소리 없음 — 건너뜀'); continue
    o = json.loads(git('show', f'{REF}:{f}.json'))
    if o['hash'] != c['hash'] or [(q['b'], q['p']) for q in o['ps']] != [(q['b'], q['p']) for q in c['ps']]: sys.exit(f"{c['n']}장: 원고와 소리가 다름 — 소리를 다시 만들 것")
    L = []
    for q, a in zip(c['ps'], o['ps']):
        at = 0; s = []
        for i, t in enumerate(q['s']):
            w = [x for x in a['w'] if at - 1 <= x[0] < at + len(t)]
            if i == 0: s.append([round(a['t'], 2), t])
            elif w: s.append([round(a['t'] + w[0][1], 2), t])
            else: bad += 1; s[-1][1] += ' ' + t          # 시각이 없는 문장은 앞 문장에 이음
            at += len(t) + 1
        L.append([q['b'], q['p'], round(a['t'], 2), round(a['d'], 2), s])
    PS[c['n']] = L; ch.append({'n': c['n'], **({'f': c['f']} if 'f' in c else {}), 'title': c['title'], 'dur': round(o['dur']), 'size': size[f + '.mp3'], 'hash': c['hash']})
os.makedirs('content/my-audio', exist_ok=True); p = f'content/my-audio/{B}.json'; old = json.load(open(p, encoding='utf8')) if os.path.exists(p) else {}
was = {x['n']: x['hash'] for x in old.get('ch', [])}; up = {k: v for k, v in old.get('up', {}).items() if any(str(x['n']) == k and was.get(x['n']) == x['hash'] for x in ch)}   # 소리가 바뀐 장은 다시 올려야 함
json.dump({'book': B, 'voice': 'Azure my-MM-NilarNeural', 'ch': ch, 'up': up}, open(p, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
json.dump(PS, open(f'content/my-audio/{B}.ps.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
print(B, '장', len(ch), '문장', sum(len(x[4]) for L in PS.values() for x in L), '시각 없는 문장', bad, '길이', sum(x['dur'] for x in ch), '초', '크기', sum(x['size'] for x in ch) // 1024, 'KB')
