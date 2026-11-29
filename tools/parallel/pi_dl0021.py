#!/usr/bin/env python3
"""『법구경 : 하루를 살더라도』(DL-0021) 게송 ↔ VRI 6차 결집본 법구경(Dhammapadapāḷi) 짝짓기.
원서: github.com/VipassanaTech/tipitaka-xml romn/s0502m.mul.xml (UTF-16, 받은 파일을 그대로 줌)
  python3 tools/parallel/pi_dl0021.py s0502m.mul.xml
원서 글자는 XML 그대로 — 태그만 빼고, 판본 주석 <note> 는 [ ] 로 감쌈, 쪽 표시 <pb> 는 뺌(쪽은 PTS 판 쪽 pg 로).
게송 번호로 짝지음: 한국어 '## N(-M) 제목' 아래 '++ ' 게송 문단(첫머리 번호가 있으면 그 번호, 없으면 차례대로) ↔ VRI 게송 N.
장 표지(':: 제N장'·'^^ 이름'·':: (…vagga)') ↔ VRI 품 제목. 문장 짝은 게송 하나 ↔ 게송 하나."""
import json, re, os, sys, datetime
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ID = 'DL-0021'
raw = open(sys.argv[1], 'rb').read()
x = raw.decode('utf-16') if raw[:2] in (b'\xff\xfe', b'\xfe\xff') else raw.decode('utf-8')
x = x.replace('\r\n', '\n')
def clean(s):
    s = re.sub(r'<note>(.*?)</note>', r'[\1]', s)
    s = re.sub(r'<pb [^>]*/>', '', s)
    s = re.sub(r'<[^>]+>', '', s)
    return re.sub(r' {2,}', ' ', s).strip()
O = []; pts = 1; cur = None; vmap = {}
for m in re.finditer(r'<(p|head|trailer) rend="([a-z0-9]+)"(?: n="(\d+)")?>(.*?)</\1>', x, flags=re.S):
    tag, rend, n, body = m.groups()
    for pb in re.finditer(r'<pb ed="P" n="(\d+)\.(\d+)"', body): pts = int(pb.group(2))
    if rend == 'chapter':
        O.append({'pg': pts, 'k': 'h', 't': clean(body)}); cur = None
    elif rend == 'hangnum':
        cur = {'pg': pts, 'k': 'p', 't': n + '.', 'n': int(n)}; O.append(cur); vmap[int(n)] = len(O) - 1
        # 쪽 표시가 첫 줄 가운데 있으면 그 쪽 — 다음 줄에서 고침
        cur['_first'] = True
    elif rend.startswith('gatha') and cur is not None:
        if cur.pop('_first', False):
            ps = re.findall(r'<pb ed="P" n="\d+\.(\d+)"', body)
            if ps: cur['pg'] = int(ps[0])
        cur['t'] += ('\n' if '\n' in cur['t'] or cur['t'][-1] != '.' else ' ') + clean(body) if False else ''
        cur.setdefault('lines', []).append(clean(body))
    else:
        cur = None
        if rend in ('centre', 'bodytext', 'book', 'nikaya'):
            O.append({'pg': pts, 'k': 'pq', 't': clean(body)})
for o in O:
    if 'lines' in o: o['t'] = o['t'] + ' ' + '\n'.join(o.pop('lines'))
assert len(vmap) == 423, len(vmap)
json.dump(O, open(os.path.join(REPO, 'tools/out/parallel', ID + '.pi.paras.json'), 'w'), ensure_ascii=False, indent=0)
# ---- 한국어
T = json.load(open(os.path.join(REPO, 'content/texts', ID + '.json')))
body = T['body'].replace('\r\n', '\n')
pages = []
for m in re.finditer(r'^===\s*(.*?)\s*===\s*$', body, flags=re.M): pages.append([m.group(1), m.end()])
for i, p in enumerate(pages):
    end = pages[i + 1][1] - len(re.search(r'===[^\n]*===\s*$', body[:pages[i + 1][1]]).group(0)) if i + 1 < len(pages) else len(body)
    p.append(body[p[1]:end].strip())
def paras(t): return ['\n'.join(l.strip() for l in s.strip().split('\n')) for s in re.split(r'\n\s*\n', t or '') if s.strip()]
KO = []
for n, (lab, _, txt) in enumerate(pages, 1):
    for s, para in enumerate(paras(txt)):
        KO.append({'key': f'{n}:{s}', 'pg': lab, 't': para})
groups = []; chaps = [i for i, o in enumerate(O) if o['k'] == 'h']
ci = 0; head = None; seq = None; used = {}; probs = []
lastnf = None; pend = []
def flush():
    global pend
    if pend and head and head[0] == head[1] and head[0] not in used:
        v = head[0]; oi = vmap[v]; used[v] = pend[0]['key']
        groups.append({'ko': [q['key'] for q in pend], 'or': [oi], 's': [{'ko': [[q['key'], 0, len(q['t'])] for q in pend], 'or': [[oi, 0, len(O[oi]['t'])]], 'sc': 1}]})
    pend = []
for j, k in enumerate(KO):
    t = k['t']
    prevnf = lastnf
    if not t.startswith('[^'): lastnf = k
    m = re.match(r':: 제(\d+)장$', t)
    if m and j + 1 < len(KO) and KO[j + 1]['t'].startswith('^^ '):
        c = int(m.group(1))
        ks = [k['key'], KO[j + 1]['key']] + ([KO[j + 2]['key']] if KO[j + 2]['t'].startswith(':: (') else [])
        oi = chaps[c - 1]
        groups.append({'ko': ks, 'or': [oi], 's': [{'ko': [[kk, 0, len(KO[KO.index(next(q for q in KO if q['key'] == kk))]['t'])] for kk in ks], 'or': [[oi, 0, len(O[oi]['t'])]], 'sc': 1}]})
        continue
    m = re.match(r'## (\d+)(?:\s*-\s*(\d+))?\s', t)
    if m and not t.startswith('## 첨부'):
        a = int(m.group(1)); b = int(m.group(2) or a)
        flush()
        if 1 <= a <= 423: head = (a, b); seq = a
        continue
    if t.startswith('## '):
        if not (head and seq <= head[1]): flush(); head = None   # '## 무상' 같은 소제목은 범위 안이면 그대로
        continue
    if head and seq == head[0] and not t.startswith(('++ ', '[^', '%%', '!', '::', '^^', '|')):
        pend.append(k); continue   # 게송이 ++ 없이 줄마다 문단으로 인쇄된 곳(203번)
    if t.startswith('++ ') and head:
        mm = re.match(r'\+\+ (?:\*\*)?(\d+)(?:\s*-\s*(\d+))?\s', t)
        # 쪽이 넘어가며 나뉜 게송: 번호 없이 쪽 첫 문단이고 바로 앞 문단도 게송이면 앞 게송에 이어 붙임
        if not mm and k['key'].endswith(':0') and prevnf and prevnf['t'].startswith('++ ') and groups and prevnf['key'] in groups[-1]['ko']:
            g = groups[-1]; g['ko'].append(k['key']); g['s'][0]['ko'].append([k['key'], 0, len(t)]); continue
        vs = list(range(int(mm.group(1)), int(mm.group(2) or mm.group(1)) + 1)) if mm else [seq]
        for v in vs:
            if not (head[0] <= v <= head[1]): probs.append((k['key'], v, head))
            if v in used: probs.append((k['key'], v, 'dup ' + used[v]))
            used[v] = k['key']
        seq = vs[-1] + 1
        ois = [vmap[v] for v in vs]
        groups.append({'ko': [k['key']], 'or': ois, 's': [{'ko': [[k['key'], 0, len(t)]], 'or': [[oi, 0, len(O[oi]['t'])] for oi in ois], 'sc': 1}]})
flush()
miss = [v for v in range(1, 424) if v not in used]
toc = T.get('toc', [])
for g in groups:
    n = int(g['ko'][0].split(':')[0]); nm = ''
    for tt in toc:
        if tt['page'] <= n: nm = tt['title'].strip()
    g['ka'] = nm
out = {'book': ID, 'lang': 'pi', 'title': 'Dhammapadapāḷi', 'by': 'Chaṭṭha Saṅgāyana (VRI)',
       'source': 'Dhammapadapāḷi, Khuddakanikāya — Chaṭṭha Saṅgāyana Tipiṭaka (Vipassana Research Institute), github.com/VipassanaTech/tipitaka-xml romn/s0502m.mul.xml',
       'made': datetime.date.today().isoformat(),
       'method': '게송 번호로 짝지음 — 한국어 이야기 제목의 게송 번호(첫머리 번호가 있으면 그 번호) ↔ VRI 게송 번호, 장 표지 ↔ 품 제목',
       'note': '원서 쪽(pg)은 PTS 판 쪽(VRI 파일의 쪽 표시). 원서 글자는 XML 그대로, 판본 주석은 [ ]. 짝 자료: groups[].ko = 한국어 문단 열쇠 "쪽 순번:문단 순번", or = 원서 문단 번호, s = 문장 짝',
       'orig': [{k: v for k, v in o.items() if k in ('pg', 'k', 't')} for o in O], 'groups': groups}
json.dump(out, open(os.path.join(REPO, 'content/parallel', ID + '.pi.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
print('groups', len(groups), 'chapters', sum(1 for g in groups if O[g['or'][0]]['k'] == 'h'), 'missing verses', miss, 'problems', probs)
