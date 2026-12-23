"""DL-0086 원서 대조 손 짝 — run_dl0086.sh 가 부름 (한 줄에 인자 하나).
한국어 소제목 31개('## 길라잡이' ~ '## 핵심만을') ↔ 원서 소제목 31개(책 1~48쪽)는 순서까지 같으므로 차례대로 --pin·--seg."""
import os, re, json
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
body = json.load(open(os.path.join(REPO, 'content/texts/DL-0086.json')))['body'].replace('\r\n', '\n')
O = json.load(open(os.path.join(REPO, 'tools/out/parallel/DL-0086.v2.paras.json')))
ms = list(re.finditer(r'^===\s*(.*?)\s*===\s*$', body, flags=re.M)); K = []
for n, m in enumerate(ms, 1):
    end = ms[n].start() if n < len(ms) else len(body)
    for s, p in enumerate([x.strip() for x in re.split(r'\n\s*\n', body[m.end():end]) if x.strip()]): K.append((f'{n}:{s}', p))
a = next(i for i, x in enumerate(K) if x[1] == '## 길라잡이'); b = next(i for i, x in enumerate(K) if x[1] == '## 핵심만을')
kh = [k for k, p in K[a:b + 1] if p.startswith('## ')]
oh = [i for i, p in enumerate(O) if p['k'] == 'h' and p['pg']]
assert len(kh) == len(oh) == 31, (len(kh), len(oh))
for k, o in zip(kh, oh): print(f'--pin\n{k}={o}\n--seg\n{k}={o}')
