#!/usr/bin/env python3
"""DL-0055 미얀마어 원서 2권 389·391쪽(PDF 392·394) 연기 바퀴 그림 두 장 — 그림 파일과 옮겨 적은 글 표 (운영자 요청 2026-12-23)
  python3 tools/parallel/my_fig_dl0055.py [2권 PDF]   (PDF 를 주면 그림도 다시 자름 — opencv, pdftoppm)
→ public/uploads/DL-0055-my-wheel-1.png·-2.png, content/my-fig/DL-0055.json (tools/my_site.mjs 가 읽음)
글은 옮겨 적은 원고(tools/out/parallel/DL-0055.my.paras.json 의 '[그림]' 문단)를 그대로 씀.
그림 1 안쪽 고리·한가운데는 인쇄가 뭉개져 읽을 수 없어 '추정'(est)으로 따로 표시 — 근거: ① 그림 아래 설명(공덕행을 욕계·색계로 나눠
욕계 4칸·색계 3칸, 비공덕행 2칸, 부동행 2칸) ② 칸마다 글자 모양이 4·3·2·2 로 나뉘고 끝이 모두 같음 ③ 다섯 과보 칸의 재생처 묶음도 4·3·2·2
④ 머리 칸은 '…ကြောင်း' 모양 ⑤ 한가운데는 같은 네 글자 꼴이 세 번 — အဝိဇ္ဇာ."""
import json, os, subprocess, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
P = json.load(open(os.path.join(R, 'tools/out/parallel/DL-0055.my.paras.json'), encoding='utf-8'))
fig = {q['pdf']: [l.split(' / ') for l in q['t'].split('\n')[1:]] for q in P if q['_vol'] == 2 and q['t'].startswith('[그림]')}
E = lambda t: {'t': t, 'est': 1}
RING = ['ကာမပုညာဘိသင်္ခါရ'] * 4 + ['ရူပပုညာဘိသင်္ခါရ'] * 3 + ['အပုညာဘိသင်္ခါရ'] * 2 + ['အာနေဉ္ဇာဘိသင်္ခါရ'] * 2
a = fig['392']; assert len(a) == 13 and all(r[-1] == '⟦?⟧' for r in a)
f1 = {'at': 3421, 'img': '/uploads/DL-0055-my-wheel-1.png', 'head': a[0][:-1] + [E('အတိတ်အကြောင်း')],
      'rows': [r[:-1] + [E(x)] for r, x in zip(a[1:12], RING)], 'foot': [[{'l': 'fig_center', 't': 'အဝိဇ္ဇာ', 'est': 1}]], 'est': 1}
b = fig['394']; rows = []
for r in b[1:-2]:
    if len(r) == 1: rows.append([{'t': r[0], 'cs': 7}]); continue
    if len(r) == 7 and r[0] in (b[1][0], b[6][0]): r = r[:4] + [{'t': x, 'rs': 2} for x in r[4:]]   # 다음 줄과 한 칸
    assert len(r) in (4, 7), r
    rows.append(r)
f2 = {'at': 3427, 'img': '/uploads/DL-0055-my-wheel-2.png', 'head': b[0], 'rows': rows, 'foot': [[x[0]] for x in b[-2:]]}
if len(sys.argv) > 1:
    import cv2
    for f, p, (y, y2, x, x2) in ((f1, 392, (362, 1494, 205, 1375)), (f2, 394, (385, 1495, 215, 1405))):
        subprocess.run(['pdftoppm', '-r', '300', '-f', str(p), '-l', str(p), '-singlefile', '-gray', '-png', sys.argv[1], '/tmp/_wh'], check=True)
        cv2.imwrite(os.path.join(R, 'public' + f['img']), cv2.imread('/tmp/_wh.png', 0)[y:y2, x:x2])
import struct
for f in (f1, f2):
    d = open(os.path.join(R, 'public' + f['img']), 'rb').read(24); f['w'], f['h'] = struct.unpack('>II', d[16:24])
os.makedirs(os.path.join(R, 'content/my-fig'), exist_ok=True)
json.dump({'book': 'DL-0055', 'note': 'tools/parallel/my_fig_dl0055.py 가 만듦 — est = 추정한 글자', 'figs': [f1, f2]}, open(os.path.join(R, 'content/my-fig/DL-0055.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for f in (f1, f2): print(f['w'], f['h'], len(f['rows']))
