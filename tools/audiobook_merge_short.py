#!/usr/bin/env python3
"""짧은 오디오북 장을 이웃 장과 하나의 소리 파일로 합침 (운영자 요청, 2026-11-29 — 'TTS 오디오북 백그라운드 재생이 안 됨').

까닭: 안드로이드 크롬은 5초가 안 되는 소리에는 미디어 알림(잠금 화면 재생기)을 만들지 않아,
화면을 끈 동안 3~9초짜리 장(속표지·판권지 등)으로 넘어가면 재생이 끊김. 기계 음성 오디오북은 앞쪽에 그런 짧은 장이 많음.
→ MIN 초(기본 15초)보다 짧은 장은 앞뒤 가운데 더 짧은 장과 묶고, 묶음은 첫 장 번호의 파일(NN.mp3)로 만듦.
   소리는 다시 압축하지 않고 이어 붙임(ffmpeg concat -c copy), 글 따라가기(sync) 시각은 앞 조각 길이만큼 미룸.
   하나의 소리 파일이 여러 글 장에 걸쳐도 읽기 화면은 듣는 쪽의 장을 열어 따라감(app.js abTick·sAbFollow).

쓰는 법: python3 tools/audiobook_merge_short.py DL-0034 [--min 60] [--src 소리폴더] [--out 내보낼 폴더] [--dry]
  --src: 장 소리 파일(NN_*.mp3 또는 NN.mp3)이 있는 폴더. 없으면 파일 저장소(files.dhammadana.kr)에서 받음.
  결과: content/audiobooks/<ID>.json 을 고치고, 합친 파일을 --out(기본 tools/out/audiobook_merged/<ID>/)에 NN.mp3 로 둠
        → 운영자가 /admin/upload/ '🎧 오디오북 올리기'로 그 파일들만 올림.
사람이 읽은 녹음("human": true)은 건드리지 않음.
"""
import json, os, subprocess, sys, tempfile, glob, argparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = 'https://files.dhammadana.kr/'

ap = argparse.ArgumentParser()
ap.add_argument('id'); ap.add_argument('--min', type=float, default=15)
ap.add_argument('--src'); ap.add_argument('--out'); ap.add_argument('--dry', action='store_true')
A = ap.parse_args()
JP = os.path.join(ROOT, 'content/audiobooks', A.id + '.json')
J = json.load(open(JP, encoding='utf-8'))
if J.get('human'):
    sys.exit('사람이 읽은 녹음은 합치지 않습니다: ' + A.id)
ch = J['chapters']

# 묶음 만들기: MIN 초보다 짧은 묶음은 앞뒤 가운데 더 짧은 이웃과 합침 — 다시 올릴 큰 파일이 적게
groups = [[c] for c in ch]
D = lambda g: sum(x['dur'] for x in g)
while len(groups) > 1:
    i = min(range(len(groups)), key=lambda k: D(groups[k]))
    if D(groups[i]) >= A.min: break
    if i == 0: j = 1
    elif i == len(groups) - 1: j = i - 1
    else: j = i - 1 if D(groups[i - 1]) <= D(groups[i + 1]) else i + 1
    a, b = min(i, j), max(i, j); groups[a:b + 1] = [groups[a] + groups[b]]
merged = [g for g in groups if len(g) > 1]
for g in merged:
    print('묶음:', ' + '.join(f"{x['n']:02d} {x['title']} ({x['dur']}초)" for x in g))
if not merged:
    print('합칠 짧은 장이 없습니다.'); sys.exit(0)
if A.dry: sys.exit(0)

OUT = A.out or os.path.join(ROOT, 'tools/out/audiobook_merged', A.id)
os.makedirs(OUT, exist_ok=True)
tmp = tempfile.mkdtemp(prefix='abm-')

def src_of(c):
    n = f"{c['n']:02d}"
    if A.src:
        hit = sorted(glob.glob(os.path.join(A.src, n + '_*.mp3')) + glob.glob(os.path.join(A.src, n + '.mp3')))
        if hit: return hit[0]
    p = os.path.join(tmp, n + '.mp3')
    subprocess.run(['curl', '-sfL', '-m', '300', '-o', p, FILES + c['file']], check=True)   # urllib 은 파일 저장소가 막음(403)
    return p

def dur_of(p):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'default=nw=1:nk=1', p], capture_output=True, text=True, check=True)
    return float(r.stdout.strip())

new = []
for g in groups:
    if len(g) == 1: new.append(g[0]); continue
    parts = [src_of(c) for c in g]
    lst = os.path.join(tmp, 'list.txt')
    with open(lst, 'w') as f:
        for p in parts: f.write("file '%s'\n" % p.replace("'", "'\\''"))
    n = f"{g[0]['n']:02d}"; out = os.path.join(OUT, n + '.mp3')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', out], check=True)
    sync, off, offs = [], 0.0, []
    for c, p in zip(g, parts):
        offs.append([c['n'], round(off, 2)])
        for t, pg, s in c['sync']: sync.append([round(t + off, 2), pg, s])
        off += dur_of(p)
    total = dur_of(out)
    e = {'n': g[0]['n'], 'title': ' · '.join(c['title'] for c in g), 'page': g[0]['page'], 'to': g[-1]['to'],
         'file': g[0]['file'], 'dur': round(total), 'size': os.path.getsize(out), 'sync': sync, 'parts': offs}   # parts: [합친 장 번호, 시작 초] — 합치기 전에 저장한 이어 듣기 자리를 옮기는 데 씀(app.js abPosGet)
    new.append(e)
    print(f"→ {n}.mp3  {e['title']}  {total:.1f}초 (조각 합 {off:.1f}초)")

J['chapters'] = new
for g in merged:   # 합쳐 없어진 장의 '올린 때'는 지움 — 첫 장은 새 파일을 올려야 하므로 지움(올리기 화면이 다시 적음)
    for c in g: J.get('up', {}).pop(str(c['n']), None)
with open(JP, 'w', encoding='utf-8') as f:
    json.dump(J, f, ensure_ascii=False, separators=(',', ':')); f.write('\n')
print(f"장 {len(ch)} → {len(new)}개. 올릴 파일: {OUT}")
