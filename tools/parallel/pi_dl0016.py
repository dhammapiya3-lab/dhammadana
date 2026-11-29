#!/usr/bin/env python3
"""『사성제로 정리한 숫따니빠따』(DL-0016) 게송 ↔ VRI 6차 결집본 숫따니빠따(Suttanipātapāḷi) 짝짓기.
  python3 tools/parallel/pi_dl0016.py s0505m.mul.xml <SuttaCentral snp 폴더>
원서: github.com/VipassanaTech/tipitaka-xml romn/s0505m.mul.xml — 글자는 XML 그대로(태그만 빼고 <note> 는 [ ], <pb> 는 뺌), 쪽 pg 는 PTS 판 쪽.
한국어판의 게송 번호 '(574)' 는 PTS 판 번호라 VRI 번호와 몇 개씩 어긋남 → SuttaCentral bilara-data 의
빠알리 분절(root/pli/ms/sutta/kn/snp/vaggaN/snpN.M_root-pli-ms.json)과 쪽·번호 표(reference/…_reference.json 의 vnpN = PTS 번호)를
<SC 폴더>/root-N.M.json · reference-N.M.json 으로 받아 두고, PTS 게송의 낱말을 VRI 게송 낱말과 맞대어 PTS 번호 → VRI 게송(들)을 정함
(VRI 가 둘로 나눈 PTS 게송은 VRI 둘, 판본에 따라 낱말이 다른 곳은 가장 많이 맞는 VRI 게송).
한국어 짝: '(N) …' 게송 문단 ↔ 그 VRI 게송, 번호 없이 바로 이어지는 게송 줄 문단(쪽이 넘어가거나 [ ] 줄로 나뉜 것)은 앞 게송에,
'• 제N품 M경 〈…〉' 줄 ↔ VRI 그 품 M번째 경 제목(5품은 Vatthugāthā 가 1경). 문장 짝은 게송 하나 ↔ 게송 하나."""
import json, re, os, sys, datetime, difflib, unicodedata, collections
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ID = 'DL-0016'
raw = open(sys.argv[1], 'rb').read()
x = raw.decode('utf-16') if raw[:2] in (b'\xff\xfe', b'\xfe\xff') else raw.decode('utf-8')
x = x.replace('\r\n', '\n'); SC = sys.argv[2]
def clean(s):
    s = re.sub(r'<note>(.*?)</note>', r'[\1]', s); s = re.sub(r'<pb [^>]*/>', '', s); s = re.sub(r'<[^>]+>', '', s)
    return re.sub(r' {2,}', ' ', s).strip()
def nw(s):
    s = re.sub(r'\[.*?\]|\(.*?\)', '', s)
    s = unicodedata.normalize('NFD', s.lower().replace('ṁ', 'ṃ')); s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.findall(r'[a-z]+', s)
# ---- VRI
O = []; pts = 1; cur = None; vmap = {}; vg = 0; subs = {}; last = 0
for m in re.finditer(r'<(p|head) rend="([a-z0-9]+)"(?: n="(\d+)")?>(.*?)</\1>', x, flags=re.S):
    tag, rend, n, body = m.groups()
    ps = re.findall(r'<pb ed="P" n="\d+\.(\d+)"', body)
    c = clean(body)
    if rend == 'bodytext' and re.fullmatch(r'\d+\s*\.', c): rend = 'hangnum'   # VRI 474 는 bodytext 로 적혀 있음
    if rend == 'hangnum':
        nn = int(n or re.search(r'paranum">(\d+)', body).group(1))
        if n is None and nn <= last: cur = None; continue    # 책 끝 품 목록(uddāna)의 번호
        last = nn; cur = {'pg': pts, 'k': 'p', 't': str(nn) + '.', 'lines': []}; O.append(cur); vmap[nn] = len(O) - 1
        continue
    if rend.startswith('gatha') and cur is not None:
        if not cur['lines'] and ps: cur['pg'] = int(ps[0])
        cur['lines'].append(c)
    else:
        cur = None
        if rend == 'chapter': vg += 1; O.append({'pg': pts, 'k': 'h', 't': c}); subs[vg] = []
        elif rend == 'subhead': O.append({'pg': pts, 'k': 'h', 't': c}); subs[vg].append(len(O) - 1)
    for p in ps: pts = int(p)
for o in O:
    if 'lines' in o: o['t'] = o['t'] + ' ' + '\n'.join(o.pop('lines'))
# ---- PTS 번호 → VRI 게송
VW, VI = [], []
for nn, oi in vmap.items():
    for w in nw(O[oi]['t'].split(' ', 1)[1]): VW.append(w); VI.append(nn)
SW, SI = [], []
for v in range(1, 6):
    for s in range(0, 21):
        f = os.path.join(SC, f'root-{v}.{s}.json')
        if not os.path.exists(f): continue
        r = json.load(open(f)); ref = json.load(open(f.replace('root-', 'reference-')))
        cv = None; cnt = 0
        for k, t in r.items():
            mm = re.search(r'vnp(\d+)', ref.get(k, '') or '')
            if mm: cv = int(mm.group(1)); cnt = 0
            if cv and ':0.' not in k and cnt < 4:
                cnt += 1
                for w in nw(t): SW.append(w); SI.append(cv)
sm = difflib.SequenceMatcher(None, SW, VW, autojunk=False)
hit = collections.defaultdict(collections.Counter); tot = collections.Counter(SI)
for a, b, size in sm.get_matching_blocks():
    for k in range(size): hit[SI[a + k]][VI[b + k]] += 1
PV = {}
for v in tot:
    c = hit[v]; vs = sorted(k for k, n in c.items() if n >= max(2, 0.25 * tot[v]))
    PV[v] = vs or [c.most_common(1)[0][0]]
assert len(PV) == 1149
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
    for s, para in enumerate(paras(txt)): KO.append({'key': f'{n}:{s}', 'pg': lab, 't': para})
groups = []; probs = []; conts = []; g = None; nhead = 0
def isverse_cont(t):
    # 번호 없는 게송 줄 — 짧은 줄(들), 문장으로 길게 이어진 산문이 아님
    if re.match(r'(•|☞|## |%%|\^\^|::|\[\^|!\[|\||>>|=)', t): return False
    ls = t.split('\n')
    return all(len(l) <= 75 for l in ls) and len(t) <= 400
for j, k in enumerate(KO):
    t = k['t']
    m = re.match(r'(?:\*\*)?\s*[•⊙]\s*(?:\*\*)?\s*(?:⊙\s*)?제?(\d+)[품장]\s*(\d+)경', t)
    if m:
        a, b = int(m.group(1)), int(m.group(2))
        if a in subs and 1 <= b <= len(subs[a]):
            oi = subs[a][b - 1]; nhead += 1
            groups.append({'ko': [k['key']], 'or': [oi], 's': [{'ko': [[k['key'], 0, len(t)]], 'or': [[oi, 0, len(O[oi]['t'])]], 'sc': 1}]})
        else: probs.append((k['key'], t[:40]))
        g = None; continue
    m = re.match(r'\((\d+)\)', t)
    if m:
        v = int(m.group(1))
        if v not in PV: probs.append((k['key'], 'no verse', v)); g = None; continue
        ois = [vmap[n] for n in PV[v]]
        g = {'ko': [k['key']], 'or': ois, 's': [{'ko': [[k['key'], 0, len(t)]], 'or': [[oi, 0, len(O[oi]['t'])] for oi in ois], 'sc': 1}]}
        groups.append(g); continue
    if g is not None and isverse_cont(t) and not t.startswith('**') and (k['key'].endswith(':0') or (t.startswith('[') and not t.startswith('[^'))):
        g['ko'].append(k['key']); g['s'][0]['ko'].append([k['key'], 0, len(t)]); conts.append((k['key'], t[:50]))
        continue
    g = None
toc = T.get('toc', [])
for gg in groups:
    n = int(gg['ko'][0].split(':')[0]); nm = ''
    for tt in toc:
        if tt['page'] <= n: nm = tt['title'].strip()
    gg['ka'] = nm
out = {'book': ID, 'lang': 'pi', 'title': 'Suttanipātapāḷi', 'by': 'Chaṭṭha Saṅgāyana (VRI)',
       'source': 'Suttanipātapāḷi, Khuddakanikāya — Chaṭṭha Saṅgāyana Tipiṭaka (Vipassana Research Institute), github.com/VipassanaTech/tipitaka-xml romn/s0505m.mul.xml',
       'made': datetime.date.today().isoformat(),
       'method': '게송 번호로 짝지음 — 한국어판 게송 번호(PTS 판 번호) → SuttaCentral 분절로 VRI 게송을 찾음, 경 이름 줄 ↔ VRI 경 제목',
       'note': '원서 쪽(pg)은 PTS 판 쪽(VRI 파일의 쪽 표시). 원서 앞 숫자는 VRI 게송 번호(PTS 번호와 몇 개씩 다름). 원서 글자는 XML 그대로, 판본 주석은 [ ].',
       'orig': [{k: v for k, v in o.items() if k in ('pg', 'k', 't')} for o in O], 'groups': groups}
json.dump(out, open(os.path.join(REPO, 'content/parallel', ID + '.pi.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
rep = open(os.path.join(REPO, 'tools/out/parallel', ID + '.pi.report.txt'), 'w')
rep.write('이어 붙인 문단\n' + '\n'.join(f'{a}\t{b}' for a, b in conts) + '\n문제\n' + '\n'.join(map(str, probs)) + '\n')
multi = {v: n for v, n in PV.items() if len(n) > 1}
print('groups', len(groups), 'sutta heads', nhead, 'verses', len(groups) - nhead, 'conts', len(conts), 'problems', probs, 'multi', multi)
