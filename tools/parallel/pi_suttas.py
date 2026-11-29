#!/usr/bin/env python3
"""한국어 번역 책의 경(經) 몇 개 ↔ VRI 6차 결집본 빠알리 경 짝짓기 — 여러 책에 함께 쓰는 도구 (DL-0035 등).
  python3 tools/parallel/pi_suttas.py <책 ID> <VRI romn 폴더> <SC 폴더>
VRI romn 폴더: github.com/VipassanaTech/tipitaka-xml 의 romn/*.mul.xml (UTF-16 그대로)
SC 폴더: SuttaCentral bilara-data 의 빠알리 분절 <id>_pli.json (root/pli/ms/sutta/…/<id>_root-pli-ms.json) 과
         Bhikkhu Sujato 영역 <id>_en.json (translation/en/sujato/sutta/…/<id>_translation-en-sujato.json)
짝짓는 법: VRI 경 글(XML 그대로, <note> 는 [ ], <pb> 는 뺌) ↔ SC 빠알리 분절을 낱말로 맞대어 분절마다 VRI 글자 자리를 얻고,
한국어 문장 ↔ 분절을 분절의 Sujato 영역과 LaBSE 뜻 비교 + 순서 지키는 짝짓기(띠 안에서). 한국어판에만 있는 글(독송 머리 게송 등)은
짝 없는 한국어 줄로, 한국어판이 옮기지 않은 빠알리 글이 길면(4분절 넘게) 짝짓지 않음. 묶음은 문장 짝으로 이어진 문단끼리.
책마다 짝지을 경은 아래 BOOKS 에: (한국어 장 이름 시작, 끝(그 앞까지), VRI 파일, VRI 경 제목, SC 열쇠)"""
import json, re, os, sys, datetime, difflib, unicodedata
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BOOKS = {
 'DL-0035': {'title': 'Dīghanikāya · Majjhimanikāya · Saṃyuttanikāya · Aṅguttaranikāya · Suttanipāta (경마다)',
   'suttas': [
    ('제1장 대념처경', '제2장 예불문', 's0102m', 'Mahāsatipaṭṭhānasuttaṃ', 'dn22'),
    ('축복경(', '축복경 해제', 's0505m', 'Maṅgalasuttaṃ', 'snp2.4'),
    ('보배경(', '보배경 해제', 's0505m', 'Ratanasuttaṃ', 'snp2.1'),
    ('자애경(', '자애 수행의 공덕', 's0505m', 'Mettasuttaṃ', 'snp1.8'),
    # 보호경(빠릿따)은 미얀마 독송본처럼 앞에 경에 없는 머리 게송이 있어 짝지을 곳만(한국어 문단 첫머리 · 빠알리 글)
    ('몸의 보호경', '공작경', 's0402m3', 'Ahirājasuttaṃ', 'an4.67', {'ko_from': '위루빡카', 'pi_from': 'Virūpakkhehi me mettaṃ'}),
    ('깃발 꼭대기경', '아따나띠야', 's0301m', 'Dhajaggasuttaṃ', 'sn11.3', {'ko_from': '이와 같이', 'pi_from': 'Sāvatthiyaṃ'}),
    ('아따나띠야', '앙굴리말라경(', 's0103m', 'Āṭānāṭiyasuttaṃ', 'dn32', {'ko_from': '다섯 가지 혜안', 'ko_to': '그러한 아라한들께도', 'pi_from': 'Vipassissa', 'pi_to': 'mahantaṃ vītasāradaṃ'}),
    ('앙굴리말라경(', '앙굴리말라경 해제', 's0202m', 'Aṅgulimālasuttaṃ', 'mn86', {'ko_from': '자매여', 'pi_from': 'yatohaṃ, bhagini'}),
    ('초전 법륜경', '깔라마경', 's0305m', 'Dhammacakkappavattanasuttaṃ', 'sn56.11'),
    ('깔라마경', '무아상경', 's0402m2', 'Kesamuttisuttaṃ', 'an3.65'),
    ('무아상경', '파멸의 경', 's0303m', 'Anattalakkhaṇasuttaṃ', 'sn22.59'),
    ('파멸의 경', '천한 사람의 경', 's0505m', 'Parābhavasuttaṃ', 'snp1.6'),
    ('천한 사람의 경', '교계 싱갈라 경', 's0505m', 'Vasalasuttaṃ', 'snp1.7'),
    ('교계 싱갈라 경', '승리를 축복하는 경', 's0103m', 'Siṅgālasuttaṃ', 'dn31'),
    ('현선 일야 경', '왕경(', 's0203m', 'Bhaddekarattasuttaṃ', 'mn131', {'pi_from': 'Atītaṃ nānvāgameyya', 'pi_to': 'santo ācikkhate muni'}),
    ('왕경(', '불타는 경', 's0202m', 'Raṭṭhapālasuttaṃ', 'mn82', {'pi_from': 'Passāmi loke sadhane'}),
    ('불타는 경', '법의 공덕', 's0304m', 'Ādittasuttaṃ', 'sn35.28'),
   ]},
}
ID = sys.argv[1]; VRI = sys.argv[2]; SC = sys.argv[3]

def _rom(x):
    vals = {'I': 1, 'V': 5, 'X': 10, 'L': 50}; t = 0
    for i, c in enumerate(x):
        v = vals[c]; t += -v if i + 1 < len(x) and vals[x[i + 1]] > v else v
    return t
def cite_ids(c):
    """『붓다의 말씀』 원서의 경전 출처('M. 26' · 'S. XXII. 59' · 'A. IV. 13, 14' · 'Dhp. 146-48' · 'Snp. 1048' · 'Ud. VIII. 1') → SC 열쇠 후보"""
    OVR = {'A. I. 15': ['an1.270', 'an1.268', 'an1.269'], 'A. X. 206': ['an10.216', 'an10.217', 'an10.218']}
    if c.strip().rstrip('.') in OVR: return OVR[c.strip().rstrip('.')]
    c = c.strip().rstrip('.').replace('SS.', 'S.').replace('8. XXII', 'S. XXII').replace('LVI. II', 'LVI. 11')
    m = re.match(r'([DM])\.\s*(\d+)$', c)
    if m: return [('dn' if m[1] == 'D' else 'mn') + m[2]]
    m = re.match(r'([SA])\.\s*([IVXL]+)[.,]?\s*(\d+)(?:,\s*(\d+))?$', c)
    if m:
        p = 'sn' if m[1] == 'S' else 'an'; v = _rom(m[2]); ns = [int(m[3])] + ([int(m[4])] if m[4] else [])
        if p == 'an':   # 증지부는 판마다 경 번호가 조금씩 다름 — 둘레 번호도 후보로
            ns = ns + [n + d for n in ns for d in (1, -1, 2, -2, 3, -3) if n + d > 0]
        out = []
        for n in ns:
            if f'{p}{v}.{n}' not in out: out.append(f'{p}{v}.{n}')
        return out
    m = re.match(r'Dhp\.\s*(\d+)(?:-(\d+))?$', c)
    if m:
        a = int(m[1]); b = m[2] or m[1]
        b = int(b) if len(b) >= len(m[1]) else int(m[1][:len(m[1]) - len(b)] + b)
        return [f'dhp:{a}-{b}']
    m = re.match(r'Snp\.\s*(\d+)$', c)
    if m: return [f'snp:{m[1]}']
    m = re.match(r'Ud\.\s*([IVX]+)\.\s*(\d+)$', c)
    if m: return [f'ud{_rom(m[1])}.{m[2]}']
    raise SystemExit('출처를 읽지 못함 ' + c)
def build_dl0015():
    """영어 원서 대조 짝(DL-0015.en.json)의 경전 출처(cite)로 한국어 인용 문단마다 빠알리 경을 정함 —
    같은 소제목 안에서 출처 뒤의 본문 문단은 그 출처, 소제목 첫 출처 앞의 본문 문단도 그 출처. 편자 풀이(note)·＊ 문단은 뺌."""
    d = json.load(open(os.path.join(REPO, 'content/parallel/DL-0015.en.json'))); OE = d['orig']
    out = []; sec = []; cur = None; secno = [0]
    def flush():
        nonlocal sec, cur
        secno[0] += 1
        first = next((c for c, _ in sec if c), None)
        run = None
        for c, keys in sec:
            c = c or cur or first
            if c is None: continue
            if run and run['cite'] == c: run['keys'] += [k for k in keys if k not in run['keys']]
            else: run = {'cite': c, 'keys': list(keys), 'sec': secno[0]}; out.append(run)
        sec = []
    for g in d['groups']:
        ks = [OE[i]['k'] for i in g['or']]
        if 'h' in ks or 'toc' in ks: flush(); cur = None
        cs = [OE[i]['t'] for i in g['or'] if OE[i]['k'] == 'cite']
        if cs: cur = cs[-1]
        if set(ks) <= {'p', 'cite'} and 'p' in ks:
            keys = [k for k in g['ko'] if k in KT and not KT[k].lstrip().startswith('＊')]
            if keys: sec.append((cs[-1] if cs else None, keys))
        elif cs: sec.append((cs[-1], []))
    flush()
    ents = []
    for r in out:
        if not r['keys']: continue
        n = int(r['keys'][0].split(':')[0]); ka = ''
        for t in TOC:
            if t['page'] <= n: ka = t['title'].strip()
        ents.append({'keys': r['keys'], 'sids': cite_ids(r['cite']), 'ka': f"{ka} — {r['cite'].strip()}", 'vt': None, 'sec': r['sec']})
    return ents
BUILD = {'DL-0015': build_dl0015}
META_B = {'DL-0015': {'minsc': .5, 'bridge': 'en', 'title': 'Tipiṭaka — 『붓다의 말씀』이 인용한 경마다 (Dīgha · Majjhima · Saṃyutta · Aṅguttara · Dhammapada · Udāna · Suttanipāta)'}}
VFILE = {'dn': [(13, 's0101m'), (23, 's0102m'), (34, 's0103m')], 'mn': [(50, 's0201m'), (100, 's0202m'), (152, 's0203m')],
         'sn': [(11, 's0301m'), (21, 's0302m'), (34, 's0303m'), (44, 's0304m'), (56, 's0305m')],
         'an': [(1, 's0401m'), (2, 's0402m1'), (3, 's0402m2'), (4, 's0402m3'), (5, 's0403m1'), (6, 's0403m2'), (7, 's0403m3'), (8, 's0404m1'), (9, 's0404m2'), (10, 's0404m3'), (11, 's0404m4')]}
def vfile(sid):
    m = re.match(r'(dn|mn|sn|an)(\d+)', sid)
    if m: return next(f for top, f in VFILE[m[1]] if int(m[2]) <= top)
    return {'dhp': 's0502m', 'snp': 's0505m', 'ud': 's0503m'}[re.match(r'[a-z]+', sid)[0]]
SCIDX = None
def sc_load(sid):
    """SC 빠알리 분절·Sujato 영역. sid: 'mn28' · 'an3.134' · 'dhp:146-148'(게송 번호) · 'snp:1048'(PTS 게송 번호)"""
    global SCIDX
    flat = os.path.join(SC, sid + '_pli.json')
    if os.path.exists(flat): return json.load(open(flat)), json.load(open(os.path.join(SC, sid + '_en.json')))
    if SCIDX is None:
        SCIDX = {}
        for dp, _, fs in os.walk(os.path.join(SC, 'root/pli/ms/sutta')):
            for f in fs:
                if f.endswith('_root-pli-ms.json'): SCIDX[f[:-len('_root-pli-ms.json')]] = os.path.join(dp, f)
    def enpath(rp): return rp.replace('/root/pli/ms/', '/translation/en/sujato/').replace('_root-pli-ms.json', '_translation-en-sujato.json')
    def ld(rp):
        e = enpath(rp)
        return json.load(open(rp)), (json.load(open(e)) if os.path.exists(e) else {})
    m = re.match(r'(dhp):(\d+)-(\d+)$', sid)
    if m:
        a, b = int(m[2]), int(m[3]); R, E = {}, {}
        for k, rp in SCIDX.items():
            mm = re.match(r'dhp(\d+)-(\d+)$', k)
            if mm and int(mm[1]) <= b and int(mm[2]) >= a:
                r, e = ld(rp)
                for kk, t in r.items():
                    v = int(re.match(r'dhp(\d+)', kk)[1])
                    if a <= v <= b and ':0.' not in kk: R[kk] = t; E[kk] = e.get(kk, '')
        return R, E
    m = re.match(r'snp:(\d+)$', sid)
    if m:
        v = int(m[1])
        for k, rp in SCIDX.items():
            if not k.startswith('snp'): continue
            ref = json.load(open(rp.replace('/root/pli/ms/', '/reference/pli/ms/').replace('_root-pli-ms.json', '_reference.json')))
            r, e = ld(rp); on = False; R, E = {}, {}
            for kk, t in r.items():
                mm = re.search(r'vnp(\d+)', ref.get(kk, '') or '')
                if mm: on = int(mm[1]) == v
                if on and ':0.' not in kk: R[kk] = t; E[kk] = e.get(kk, '')
            if R: return R, E
        raise SystemExit('SC 에 없음 ' + sid)
    if sid in SCIDX: return ld(SCIDX[sid])
    m = re.match(r'([a-z]+)(\d+)\.(\d+)$', sid)
    for k, rp in SCIDX.items():
        mm = re.match(r'([a-z]+)(\d+)\.(\d+)-(\d+)$', k)
        if m and mm and mm[1] == m[1] and mm[2] == m[2] and int(mm[3]) <= int(m[3]) <= int(mm[4]):
            r, e = ld(rp); pre = f'{m[1]}{m[2]}.{m[3]}:'
            return {kk: t for kk, t in r.items() if kk.startswith(pre)}, {kk: t for kk, t in e.items() if kk.startswith(pre)}
    raise SystemExit('SC 에 없음 ' + sid)
CFG = BOOKS[ID] if ID in BOOKS else None
PFX = {'s01': 'D', 's02': 'M', 's03': 'S', 's04': 'A', 's05': 'Sn'}
def rd(p):
    b = open(p, 'rb').read()
    return (b.decode('utf-16') if b[:2] in (b'\xff\xfe', b'\xfe\xff') else b.decode('utf-8')).replace('\r\n', '\n')
def clean(s):
    s = re.sub(r'<note>(.*?)</note>', r'[\1]', s); s = re.sub(r'<pb [^>]*/>', '', s)
    s = re.sub(r'<hi rend="dot">\.</hi>', '. ', s); s = re.sub(r'<[^>]+>', '', s)
    return re.sub(r' {2,}', ' ', s).strip()
def norm_w(w):
    w = w.lower().replace('ṅ', 'ṁ').replace('ṃ', 'ṁ').replace('ṁ', 'm')
    w = unicodedata.normalize('NFD', w)
    return re.sub(r'[^a-z]', '', re.sub(r'[̀-ͯ]', '', w))
def words(t):
    for m in re.finditer(r'\[[^\]]*\]|[^\s\[\]]+', t):
        if m.group(0).startswith('['): continue
        w = norm_w(m.group(0))
        if w: yield w, m.start(), m.end()
RANK = {'book': 0, 'chapter': 1, 'title': 2, 'subhead': 3}
EL = re.compile(r'<(p|head|trailer) rend="([a-z0-9]+)"(?: n="\d+")?>(.*?)</\1>', flags=re.S)
CACHE = {}; HEADI = [None]
def ntitle(t): return re.sub(r'(?:ṃ|m|o|a)+$', '', norm_w(re.sub(r'^[\d\-–. ]+', '', t).strip().split(' ')[0]))
def vri_sutta(fname, title, scw, hint=None):
    """VRI 파일에서 제목이 맞는 경(들) 가운데 SC 빠알리와 낱말이 가장 많이 맞는 것의 문단들"""
    if fname not in CACHE:
        x = rd(os.path.join(VRI, fname + '.mul.xml')); els = []; pts = ''
        pf = PFX.get(fname[:3], '')
        for m in EL.finditer(x):
            tag, rend, body = m.groups()
            pbs = re.findall(r'<pb ed="P" n="(\d+)\.(\d+)"', body)
            ROM = ['', 'I', 'II', 'III', 'IV', 'V', 'VI']
            lab = lambda v, p: (f'{pf} {ROM[int(v)]} {int(p)}' if pf != 'Sn' else f'Sn {int(p)}')
            first = lab(*pbs[0]) if pbs and body.lstrip().startswith('<pb') else None
            els.append((rend, clean(body), first or pts))
            if pbs: pts = lab(*pbs[-1])
        CACHE[fname] = els
    els = CACHE[fname]
    if title:
        cands = [i for i, (r, t, _) in enumerate(els) if r in RANK and re.sub(r'^[\d\-–. ]+', '', t).strip() == title]
    elif hint and [i for i, (r, t, _) in enumerate(els) if r in RANK and ntitle(t) == ntitle(hint)]:
        cands = [i for i, (r, t, _) in enumerate(els) if r in RANK and ntitle(t) == ntitle(hint)]   # SC 의 경 이름과 같은 VRI 제목
    else:
        # 제목을 모르면 SC 빠알리 앞 낱말과 가장 많이 겹치는 경(품) 몇 개를 고름
        heads = [i for i, (r, t, _) in enumerate(els) if r in RANK]
        probe = set(scw[:80]); sco = []
        for n, i in enumerate(heads):
            j = heads[n + 1] if n + 1 < len(heads) else len(els)
            ws = [w for _, t, _ in els[i + 1:min(j, i + 400)] for w, _, _ in words(t)]
            if ws: sco.append((len(probe & set(ws)) / len(probe or {1}), i))
        cands = [i for _, i in sorted(sco, reverse=True)[:4]]
    best = None
    for i in cands:
        r0 = RANK[els[i][0]]; j = i + 1; numd = bool(re.match(r'\d', els[i][1]))
        # 경 안의 번호 없는 소제목(MN 2 의 Dassanā pahātabbāsavā 등)에서는 멈추지 않음
        while j < len(els) and not (els[j][0] in RANK and (RANK[els[j][0]] < r0 or (RANK[els[j][0]] == r0 and (not numd or re.match(r'\d', els[j][1]))))): j += 1
        vw = [w for _, t, _ in els[i + 1:j] for w, _, _ in words(t)]
        sm0 = difflib.SequenceMatcher(None, vw, scw, autojunk=False)
        sc = sum(n for _, _, n in sm0.get_matching_blocks()) / max(1, len(scw))
        if best is None or sc > best[0]: best = (sc, i, j)
    assert best, (fname, title)
    O = []; gat = None
    sc, i, j = best
    HEADI[0] = (fname, i)
    O.append({'pg': els[i][2], 'k': 'h', 't': els[i][1]})
    num = None
    for rend, t, pg in els[i + 1:j]:
        if not t: continue
        if rend in ('hangnum', 'bodytext') and re.fullmatch(r'\d+\s*\.', t): num = t; continue   # 게송 번호는 다음 게송 앞에
        if num and rend.startswith('gatha') and gat is None: t = num + ' ' + t
        num = None
        if rend.startswith('gatha'):
            if gat is not None: O[gat]['t'] += '\n' + t
            else: O.append({'pg': pg, 'k': 'p', 't': t}); gat = len(O) - 1
            if rend == 'gathalast': gat = None
        else:
            gat = None
            O.append({'pg': pg, 'k': 'h' if rend in RANK else 'pq' if rend == 'centre' else 'p', 't': t})
    return O, round(sc, 3)
# ---- 한국어 본문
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
    for s, para in enumerate(paras(txt)): KO.append({'key': f'{n}:{s}', 'n': n, 't': para})
KT = {k['key']: k['t'] for k in KO}
TOC = T['toc']
def tocpage(prefix):
    for t in TOC:
        if t['title'].startswith(prefix): return t['page']
    raise SystemExit('목차에 없음: ' + prefix)
SKIPK = re.compile(r'^(\[\^|%%|!\[|\^\^|~$|:: \()')
def ksents(key):
    t = KT[key]; out = []; st = 0
    for m in re.finditer(r'[.?!]["”’]*(?:\[\^[^\]]+\])?\s+|\n', t):
        e = m.end()
        if t[st:e].strip(): out.append([key, st, e if t[e - 1] not in ' \n' else e - 1])
        st = e
    if t[st:].strip(): out.append([key, st, len(t)])
    return [s for s in out if re.sub(r'\[\^[^\]]+\]|\*\*|\s|[#:>+]', '', t[s[1]:s[2]])]
def ktext(s): return re.sub(r'\[\^[^\]]+\]|\*\*|°°|§§|^(?:## |\+\+ |>> |:: )', '', KT[s[0]][s[1]:s[2]]).strip()
from sentence_transformers import SentenceTransformer
import numpy as np
MODEL = SentenceTransformer('sentence-transformers/LaBSE')
def vecs(txts): return np.asarray(MODEL.encode(txts, batch_size=64, normalize_embeddings=True, show_progress_bar=False))
BRIDGE = None   # 한국어 문장 → 같은 책의 영어 원서 대조 문장(있으면 뜻 비교에 함께 씀 — 영어 ↔ Sujato 영어가 더 정확함)
def load_bridge(lang='en'):
    global BRIDGE
    pth = os.path.join(REPO, 'content/parallel', f'{ID}.{lang}.json')
    if not os.path.exists(pth): return
    d = json.load(open(pth)); OE = d['orig']; BRIDGE = {}
    for g in d['groups']:
        for r in g['s']:
            et = ' '.join(OE[i]['t'][a:b] for i, a, b in r['or']).strip()
            if not et: continue
            for k, a, b in r['ko']: BRIDGE.setdefault(k, []).append((a, b, et))
def kvecs(ks):
    KV = vecs([ktext(s) or '.' for s in ks])
    if BRIDGE is None: return KV
    bt = []
    for k, a, b in ks:
        hit = [t for a2, b2, t in BRIDGE.get(k, []) if a2 < b and b2 > a]
        bt.append(' '.join(dict.fromkeys(hit)))
    idx = [i for i, t in enumerate(bt) if t]
    if idx:
        EV = vecs([bt[i] for i in idx])
        for n2, i in enumerate(idx):
            v = KV[i] + EV[n2]; KV[i] = v / (np.linalg.norm(v) + 1e-9)
    return KV
def align(ks, ps, EN):
    n, m = len(ks), len(ps)
    KV = kvecs(ks); PV = vecs([EN.get(p[0], '').strip() or '.' for p in ps])
    KC = np.vstack([np.zeros(KV.shape[1]), np.cumsum(KV, 0)]); PC = np.vstack([np.zeros(PV.shape[1]), np.cumsum(PV, 0)])
    def sim(i, i2, j, j2):
        a = KC[i2] - KC[i]; b = PC[j2] - PC[j]
        return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-9))
    # 대강의 길: 1:1 뜻 비교 표에서 순서 지키는 가장 좋은 길 → 그 둘레 띠
    S = KV @ PV.T
    INF = -1e18
    D = np.full((n + 1, m + 1), INF); D[0, :] = 0
    B = np.zeros((n + 1, m + 1), dtype=np.int8)
    for i in range(1, n + 1):
        row = D[i - 1]
        best = INF; bj = 0
        # D[i][j] = max(D[i-1][j] - .05 (건너뜀), D[i][j-1], D[i-1][j-1] + S - .3)
        diag = np.concatenate([[INF], row[:-1] + S[i - 1] - 0.3])
        up = row - 0.05
        cur = np.maximum(diag, up)
        for j in range(1, m + 1):
            if cur[j - 1] > cur[j] and False: pass
        # 왼쪽(원서 건너뜀)은 누적 최댓값
        D[i] = np.maximum.accumulate(cur)
    # 띠: 각 i 에 대해 D 가 최대가 되는 j 근처
    path = []
    j = m
    for i in range(n, 0, -1):
        j = int(np.argmax(D[i][:j + 1] + 0)) if j > 0 else 0
        path.append(j)
    path = path[::-1]
    W = 25
    lo = [max(0, path[i] - W) for i in range(n)] + [m]; hi = [min(m, path[i] + W) for i in range(n)] + [m]
    for i in range(n - 1, -1, -1): lo[i] = min(lo[i], lo[i + 1]); 
    for i in range(1, n + 1): hi[i] = max(hi[i], hi[i - 1])
    MOV = [(1, 1), (1, 2), (2, 1), (2, 2), (1, 3), (3, 1), (1, 4), (4, 1), (2, 3), (3, 2), (5, 1), (6, 1), (8, 1), (10, 1), (1, 5), (1, 0), (0, 1)]
    D = {(0, 0): 0.0}; P = {}
    for i in range(n + 1):
        jl = 0 if i == 0 else lo[i - 1]; jh = m if i == n else hi[i]
        if i == 0: jl, jh = 0, hi[0]
        for j in range(jl, jh + 1):
            v = D.get((i, j))
            if v is None: continue
            for di, dj in MOV:
                a, b = i + di, j + dj
                if a > n or b > m: continue
                if di and dj: g = (sim(i, a, j, b) - 0.25 - 0.03 * (min(di, 4) + dj - 2)) * (di + dj)
                else: g = -0.02
                if v + g > D.get((a, b), INF): D[(a, b)] = v + g; P[(a, b)] = (i, j)
    if (n, m) not in D: raise SystemExit('짝짓기 길을 찾지 못함')
    res = []; c = (n, m)
    while c != (0, 0):
        p = P[c]; res.append([p[0], c[0], p[1], c[1]]); c = p
    res = res[::-1]
    # 짝 없는 줄 정리: 빠알리만 짧게(3분절 이하) 끼어 있으면 앞 짝에, 한국어만 짧게(2문장 이하) 끼어 있으면 앞 짝에
    out = []
    for r in res:
        konly = r[2] == r[3]; ponly = r[0] == r[1]
        if out and ((ponly and out[-1][1] > out[-1][0] and out[-1][3] > out[-1][2]) or (konly and out[-1][2] == out[-1][3])) and False: pass
        if out and out[-1][0] == out[-1][1] == r[0] == r[1] and ponly: out[-1][3] = r[3]; continue
        if out and out[-1][2] == out[-1][3] == r[2] == r[3] and konly: out[-1][1] = r[1]; continue
        out.append(r)
    fin = []
    for k, r in enumerate(out):
        paired = r[1] > r[0] and r[3] > r[2]
        if not paired:
            prevp = fin and fin[-1][1] > fin[-1][0] and fin[-1][3] > fin[-1][2]
            nextp = k + 1 < len(out) and out[k + 1][1] > out[k + 1][0] and out[k + 1][3] > out[k + 1][2]
            short = (r[3] - r[2] <= 3) if r[0] == r[1] else (r[1] - r[0] <= 2)
            if short and prevp and nextp:
                fin[-1][1] = r[1]; fin[-1][3] = r[3]; continue
            if r[0] == r[1] and not short: continue   # 한국어판이 옮기지 않은 긴 빠알리 글
            if r[0] == r[1] and short and prevp: fin[-1][3] = r[3]; continue
            if r[0] == r[1] and short and nextp: out[k + 1][2] = r[2]; continue
            if r[0] == r[1]: continue
        fin.append(r)
    return fin, sim
def nwl(t): return [w for w, _, _ in words(t)]
def prepare(sid, vf, vt, opt):
    """SC 분절 → VRI 글자 자리. 돌려줌: (SO, 머리 번호, ps, EN, 낱말 맞음)"""
    S, EN = sc_load(sid)
    def find(seq, pat, after=0):
        pw = nwl(pat)
        for q in range(after, len(seq)):
            if any(seq[q][x:x + len(pw)] == pw for x in range(len(seq[q]))): return q
        raise SystemExit(f'{sid}: 빠알리 글을 찾지 못함 {pat}')
    items = [(k, t) for k, t in S.items() if ':0.' not in k]
    allw = [w for _, t in items for w in nwl(t)]
    hint = next((t for k, t in S.items() if ':0.' in k and re.search(r'(sutta|vagga|pucchā)\s*$', t.strip())), None)
    SO, msc = vri_sutta(vf or vfile(sid), vt, allw, hint); hid = HEADI[0]
    q0, q1 = 0, len(items); r0, r1 = 1, len(SO)
    if 'pi_from' in opt or 'pi_to' in opt:
        sws = [nwl(t) for _, t in items]; vws = [nwl(o['t']) for o in SO]
        if 'pi_from' in opt: q0 = find(sws, opt['pi_from']); r0 = find(vws, opt['pi_from'], 1)
        if 'pi_to' in opt: q1 = find(sws, opt['pi_to'], q0) + 1; r1 = find(vws, opt['pi_to'], r0) + 1
    segs = []; sw = []
    for k, t in items[q0:q1]:
        st = len(sw); sw += nwl(t); segs.append([k, st, len(sw)])
    vw = [(w, i, a, b) for i, o in enumerate(SO) if o['k'] in ('p', 'h', 'pq') and r0 <= i < r1 for w, a, b in words(o['t'])]
    sm = difflib.SequenceMatcher(None, [w for w, *_ in vw], sw, autojunk=False)
    s2v = [None] * (len(sw) + 1)
    for a, b, nn in sm.get_matching_blocks():
        for d in range(nn): s2v[b + d] = a + d
    real = list(s2v)
    last = 0
    for j in range(len(sw)):
        if s2v[j] is None: s2v[j] = last
        else: last = s2v[j] + 1
    s2v[len(sw)] = len(vw)
    ps = []
    for si, (k, st, en) in enumerate(segs):
        va = s2v[st] if st < len(sw) else len(vw); vb = s2v[segs[si + 1][1]] if si + 1 < len(segs) else len(vw)
        if vb - va > 3 * (en - st) + 12:
            # 되풀이된 글을 다른 자리와 맞춘 탓에 너무 긴 자리 — 실제로 맞은 낱말이 가장 많이 모인 곳만
            hits = sorted(real[j] for j in range(st, en) if real[j] is not None)
            if hits:
                cl = [[hits[0]]]
                for h in hits[1:]:
                    if h - cl[-1][-1] > 6: cl.append([h])
                    else: cl[-1].append(h)
                c = max(cl, key=len); va, vb = c[0], c[-1] + 1
        sp = []
        for w, i, a, b in vw[va:vb]:
            if sp and sp[-1][0] == i: sp[-1][2] = b
            else: sp.append([i, a, b])
        if sp: ps.append((k, sp))
    return SO, hid, ps, EN, msc
ENTRIES = []
if CFG:
    for start, end, vf, vt, sid, *opt in CFG['suttas']:
        ENTRIES.append({'start': start, 'end': end, 'vf': vf, 'vt': vt, 'sids': [sid], 'opt': opt[0] if opt else {}})
else:
    ENTRIES = BUILD[ID]()
    if META_B[ID].get('bridge'): load_bridge(META_B[ID]['bridge'])
O = []; groups = []; rep = []; SOBASE = {}; VUSED = set()
MINSC = (CFG or META_B[ID]).get('minsc', 0)
def choose(E):
    opt = E.get('opt', {})
    best = None
    for sid in E['sids']:
        try: SO, hid, ps, EN, msc = prepare(sid, E.get('vf'), E.get('vt'), opt)
        except SystemExit as e:
            rep.append(f'  ! {sid}: {e}'); continue
        if len(E['sids']) == 1: best = (0, sid, SO, hid, ps, EN, msc); break
        # 후보가 여럿이면(번호 매기는 법이 다른 증지부 등) 한국어 문장과 뜻이 가장 잘 맞는 경
        ks0 = [s for kk in E['keys'] for s in ksents(kk)]
        if not ps or not ks0: continue
        KV = kvecs(ks0[:40]); PV = vecs([EN.get(p[0], '').strip() or '.' for p in ps])
        q = float(np.mean(np.sort((KV @ PV.T).max(1))[-10:]))
        if best is None or q > best[0]: best = (q, sid, SO, hid, ps, EN, msc)
    if best is None: rep.append(f"  ! 짝지을 경을 찾지 못함: {E.get('ka', E.get('start'))} {E['sids']}")
    return best
for E in ENTRIES: E['best'] = choose(E)
if any('sec' in E for E in ENTRIES):
    # 출처 자리로 정한 경이 그 문단의 경이 아닐 수 있음(여러 경을 잇대어 인용) — 같은 소제목 안의 출처들 가운데
    # 문단 문장과 뜻이 가장 잘 맞는 경으로 문단을 옮기고, 어느 경과도 잘 맞지 않는 문단(0.45 아래)은 짝짓지 않음
    PVC = {}
    for n, E in enumerate(ENTRIES):
        if E['best']: PVC[n] = vecs([E['best'][5].get(p[0], '').strip() or '.' for p in E['best'][4]])
    newk = {n: [] for n in range(len(ENTRIES))}; dropped = []
    for n, E in enumerate(ENTRIES):
        for kk in E['keys']:
            ss = ksents(kk)
            if not ss: continue
            KV = kvecs(ss)
            cand = []
            for m2, F in enumerate(ENTRIES):
                if F.get('sec') != E.get('sec') or m2 not in PVC: continue
                mx = np.sort((KV @ PVC[m2].T).max(1))[::-1]
                cand.append((float(mx[:2].mean()), m2))
            if not cand: continue
            sc0, m2 = max(cand)
            if sc0 < .45: dropped.append((kk, round(sc0, 2))); continue
            newk[m2].append(kk)
    order = {k['key']: i for i, k in enumerate(KO)}
    for n, E in enumerate(ENTRIES): E['keys'] = sorted(set(newk[n]), key=order.get)
    rep.append('어느 경과도 잘 맞지 않아 짝짓지 않은 한국어 문단 ' + str(len(dropped)) + ': ' + ', '.join(f'{k}({v})' for k, v in dropped))
for E in ENTRIES:
    best = E['best']; opt = E.get('opt', {})
    if not best or not E.get('keys', True) and 'start' not in E: continue
    _, sid, SO, hid, ps, EN, msc = best
    VUSED.add(hid[0])
    if hid in SOBASE: base = SOBASE[hid]
    else: base = len(O); SOBASE[hid] = base; O += SO
    ps = [(k, [[i + base, a, b] for i, a, b in sp]) for k, sp in ps]
    if 'keys' in E:
        keys = [k for k in E['keys'] if not SKIPK.match(KT[k])]; tk = None; ka = E.get('ka', '')
    else:
        p0, p1 = tocpage(E['start']), tocpage(E['end'])
        keys = [k['key'] for k in KO if p0 <= k['n'] < p1 and not SKIPK.match(k['t'])]
        tk = keys[0]; keys = keys[1:]; ka = KT[tk].lstrip('#^: ')
    if 'ko_from' in opt: keys = keys[next(n for n, kk in enumerate(keys) if KT[kk].startswith(opt['ko_from'])):]
    if 'ko_to' in opt: keys = keys[:next(n for n, kk in enumerate(keys) if opt['ko_to'] in KT[kk]) + 1]
    if tk: groups.append({'ko': [tk], 'or': [base], 's': [{'ko': [[tk, 0, len(KT[tk])]], 'or': [[base, 0, len(SO[0]['t'])]], 'sc': 1}], 'ka': ka})
    vt = SO[0]['t']
    ks = [s for kk in keys for s in ksents(kk)]
    al, simf = align(ks, ps, EN)
    rows = []
    for i, i2, j, j2 in al:
        kk = []
        for s in ks[i:i2]:
            if kk and kk[-1][0] == s[0]: kk[-1][2] = s[2]
            else: kk.append(list(s))
        oo = []
        for p in ps[j:j2]:
            for x in p[1]:
                if oo and oo[-1][0] == x[0]: oo[-1][2] = x[2]
                else: oo.append(list(x))
        sc = round(simf(i, i2, j, j2), 3) if i2 > i and j2 > j else 0
        if oo and sc < MINSC: oo = []; sc = 0   # 뜻이 너무 먼 짝은 한국어만
        rows.append({'ko': kk, 'or': oo, 'sc': sc})
    # 묶음: 문장 짝으로 이어진 한국어 문단 · 원서 문단
    cur = None
    for r in rows:
        kset = {k for k, _, _ in r['ko']}; oa = {i for i, _, _ in r['or']}
        if cur and (kset & set(cur['ko']) or oa & set(cur['or'])):
            cur['ko'] += [k for k in sorted(kset, key=lambda x: tuple(map(int, x.split(':')))) if k not in cur['ko']]
            cur['or'] += sorted(i for i in oa if i not in cur['or']); cur['s'].append(r)
        else:
            cur = {'ko': sorted(kset, key=lambda x: tuple(map(int, x.split(':')))), 'or': sorted(oa), 's': [r], 'ka': ka}
            groups.append(cur)
    for g in groups:
        g['or'].sort()
    paired = [r for r in rows if r['ko'] and r['or']]
    konly = sum(1 for r in rows if not r['or']); lo = [r for r in paired if r['sc'] < .4]
    used = {i for g in groups for i in g['or']}
    unp = [i for i in range(base + 1, base + len(SO)) if SO[i - base]['k'] == 'p' and i not in used]
    rep.append(f'{sid}\t{vt}\tVRI~SC 낱말 {msc}\t한국어 문장 {len(ks)}\t짝 {len(paired)}\t한국어만 {konly}\t0.4 아래 {len(lo)}\t짝 없는 VRI 문단 {len(unp)}/{len(SO)-1}')
    for r in lo + [r for r in rows if not r['or']]:
        rep.append(f"   {r['sc']}\t{' / '.join(KT[k][a:b] for k, a, b in r['ko'])[:70]}\t{' / '.join(O[i]['t'][a:b] for i, a, b in r['or'])[:70]}")
# 한국어 차례로 · 같은 문단이 두 묶음에 걸치면 합침
order = {k['key']: n for n, k in enumerate(KO)}
groups.sort(key=lambda g: order[g['ko'][0]])
mg = []
for g in groups:
    if mg and set(g['ko']) & set(mg[-1]['ko']):
        h = mg[-1]; h['ko'] += [k for k in g['ko'] if k not in h['ko']]; h['or'] = sorted(set(h['or']) | set(g['or'])); h['s'] += g['s']
    else: mg.append(g)
mg = [g for g in mg if g['or']]   # 짝이 하나도 없는 묶음은 뺌(그 한국어 문단은 그냥 보임)
# 쓰이지 않은 원서 문단은 빼고 번호를 다시 매김(경 제목은 남김)
used = sorted({i for g in mg for i in g['or']})
remap = {o: n for n, o in enumerate(used)}
O2 = [O[i] for i in used]
for g in mg:
    g['or'] = [remap[i] for i in g['or']]
    for r in g['s']: r['or'] = [[remap[i], a, b] for i, a, b in r['or']]
META = CFG or META_B[ID]
out = {'book': ID, 'lang': 'pi', 'title': META['title'], 'by': 'Chaṭṭha Saṅgāyana (VRI)',
       'source': 'Chaṭṭha Saṅgāyana Tipiṭaka (Vipassana Research Institute), github.com/VipassanaTech/tipitaka-xml romn/' + '·'.join(sorted(VUSED)) + '.mul.xml',
       'made': datetime.date.today().isoformat(),
       'method': '경마다 — VRI 경 글 ↔ SuttaCentral 빠알리 분절을 낱말로 맞대어 분절마다 VRI 글자 자리를 얻고, 한국어 문장 ↔ 분절을 분절의 영역(Bhikkhu Sujato)을 다리로 LaBSE 뜻 비교 + 순서 지키는 짝짓기',
       'note': '원서 쪽(pg)은 PTS 판 쪽(VRI 파일의 쪽 표시 ed="P"). 원서 글자는 XML 그대로, 판본 주석은 [ ]. 문장 짝은 대략 맞춘 것. 한국어판에만 있는 글은 짝 없음.',
       'orig': O2, 'groups': mg}
json.dump(out, open(os.path.join(REPO, 'content/parallel', ID + '.pi.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
open(os.path.join(REPO, 'tools/out/parallel', ID + '.pi.report.txt'), 'w').write('\n'.join(rep) + '\n')
print('\n'.join(l for l in rep if not l.startswith('   ')), '\ngroups', len(mg))
