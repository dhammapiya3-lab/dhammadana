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
 # 『구도의 마음, 자유』 — 「관련 있는 경전 말씀」 인용 둘(SN 12.68 일부·SN 35.153 일부)과 본문 까알라아마 경(AN 3.65, VRI 3.66).
 # 영어 원서(이 책 부록 Ⅰ) 짝을 다리로 씀(bridge). 인용은 장 제목을 경 제목과 짝짓지 않음(nohead). (운영자 요청, 2026-12-20)
 # 『염신경』(고요한소리) — MN 119 Kāyagatāsatisuttaṃ (VRI s0203m). 영어 원서(Ñāṇamoli 역) 짝을 다리로 씀. (운영자 요청, 2026-12-20)
 'DL-0081': {'title': 'Majjhimanikāya · Uparipaṇṇāsapāḷi — Kāyagatāsatisuttaṃ (MN 119)', 'bridge': 'en',
   'suttas': [
    ('염신경', '가부좌하고', 's0203m', 'Kāyagatāsatisuttaṃ', 'mn119'),
   ]},
 'DL-0080': {'title': 'Aṅguttaranikāya · Saṃyuttanikāya (경마다)', 'bridge': 'en',
   'suttas': [
    ('관련 있는 경전 말씀', '구도의 마음, 자유', 's0302m', 'Kosambisuttaṃ', 'sn12.68',
     {'nohead': True, 'ko_to': '태어남에 의해서 늙음과 죽음이', 'pi_from': 'Aññatreva, āvuso paviṭṭha', 'pi_to': 'jātipaccayā'}),
    ('관련 있는 경전 말씀', '구도의 마음, 자유', 's0304m', 'Atthinukhopariyāyasuttaṃ', 'sn35.153',
     {'nohead': True, 'ko_from': '++ **비구들이여, 여기에', 'ko_to': '깨달음을 선포하는', 'pi_from': 'Idha, bhikkhave, bhikkhu cakkhunā', 'pi_to': 'vusitaṃ brahmacariyaṃ'}),
    ('구도의 마음, 자유', '부록 Ⅰ', 's0402m2', 'Kesamuttisuttaṃ', 'an3.65'),
   ]},
}
# 되풀이 정형구 짝 규칙: (한국어 문장 정규식, 빠알리 분절 정규식) — 한국어 문장이 앞 식에 맞으면 뒤 식에 맞는 분절과만 짝
PATS = {'DL-0035': [
    (r'(안으로|밖으로|안팎으로) 알아차리는|일어나는 현상|사라지는 현상|있다는 알아차림을 확립|의지하지 않고 지낸다|아무것도 집착하지 않는다',
     r'^(Iti ajjhatt|Iti bahiddh|Samudayadhamm|‘?Atthi |Anissito)'),
    (r'^비구들이여, 이와 같이 비구는 [^.]{0,40}알아차리는 수행을 하면서 지낸다\.?$', r'^Evampi kho|^Evaṁ kho'),
]}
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
META_B = {'DL-0015': {'minsc': 0, 'bridge': 'en', 'title': 'Tipiṭaka — 『붓다의 말씀』이 인용한 경마다 (Dīgha · Majjhima · Saṃyutta · Aṅguttara · Dhammapada · Udāna · Suttanipāta)'}}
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
VCACHE = {}
def vecs(txts):
    need = [t for t in dict.fromkeys(txts) if t not in VCACHE]
    if need:
        for t, v in zip(need, MODEL.encode(need, batch_size=64, normalize_embeddings=True, show_progress_bar=False)): VCACHE[t] = v
    return np.asarray([VCACHE[t] for t in txts]) if txts else np.zeros((0, 768))
# 영어 낱말 겹침(다리가 있을 때) — 영어 원서 문장 ↔ Sujato 영역: 뜻 비교만으로는 되풀이 정형구 사이에서 헷갈림
STOP = set('the a an and or of to in on at by for with from as is are was were be been being this that these those it its he she they them his her their i me my we our you your not no nor but so if then than there here what which who whom whose when where why how all any some such into upon unto shall will would should can could may might must do does did has have had also thus one ones just even very more most other others own same only o oh ye thee thou thy'.split())
def stem(w):
    for suf in ('ings', 'ing', 'edly', 'ed', 'es', 's', 'ly'):
        if len(w) > len(suf) + 3 and w.endswith(suf): return w[:-len(suf)]
    return w
def bag(t):
    t = unicodedata.normalize('NFKD', t.lower()); t = ''.join(c for c in t if not unicodedata.combining(c))
    return {stem(w) for w in re.findall(r"[a-z]+", t) if w not in STOP and len(w) > 2}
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
            v = 0.3 * KV[i] + EV[n2]; KV[i] = v / (np.linalg.norm(v) + 1e-9)
    return KV
def kbags(ks):
    if BRIDGE is None: return None
    out = []
    for k, a, b in ks:
        hit = [t for a2, b2, t in BRIDGE.get(k, []) if a2 < b and b2 > a]
        out.append(bag(' '.join(dict.fromkeys(hit))))
    return out
def align(ks, ps, EN):
    n, m = len(ks), len(ps)
    KV = kvecs(ks); PV = vecs([EN.get(p[0], '').strip() or '.' for p in ps])
    KC = np.vstack([np.zeros(KV.shape[1]), np.cumsum(KV, 0)]); PC = np.vstack([np.zeros(PV.shape[1]), np.cumsum(PV, 0)])
    KB = kbags(ks); PB = [bag(EN.get(p[0], '')) for p in ps] if KB is not None else None
    def sim(i, i2, j, j2):
        a = KC[i2] - KC[i]; b = PC[j2] - PC[j]
        c = float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-9))
        if KB is None: return c
        x = set().union(*KB[i:i2]); y = set().union(*PB[j:j2])
        if not x: return c
        lex = len(x & y) / (min(len(x), len(y)) ** .5 * max(len(x), len(y)) ** .5 + 1e-9)
        return 0.6 * c + 0.4 * (0.25 + 0.75 * lex) if lex else c - 0.08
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
def btext(s0):
    k, a, b = s0
    return ' '.join(dict.fromkeys(t for a2, b2, t in BRIDGE.get(k, []) if a2 < b and b2 > a)).strip()
def align_bridge(ks, ps, EN):
    """단위(한국어 문장 — 다리가 있으면 같은 영어 문장에 짝지어진 한국어 문장들) ↔ Sujato 영역 분절 1~6개(이어진 것).
    뜻 비교(LaBSE, 다리가 있으면 영어 원서 문장) + 낱말 겹침(F1, 다리가 있을 때)으로 견주어 순서를 지키며 고름.
    단위 둘이 분절 묶음 하나와 짝지을 수도 있음. 되풀이 정형구에서 한 칸씩 밀리지 않게 1:1 짝을 낫게 봄."""
    units = []
    for i, s0 in enumerate(ks):
        bt = btext(s0) if BRIDGE is not None else ''
        if units and bt and units[-1][1] == bt: units[-1][0].append(i)
        else: units.append(([i], bt))
    U = len(units); m = len(ps); L = 6; DU = 12
    KP = [(re.compile(a), re.compile(b)) for a, b in PATS.get(ID, [])]
    KTX = [ktext(x) for x in ks]
    ST = [EN.get(p[0], '').strip() for p in ps]
    spans = [(j, j2) for j in range(m) for j2 in range(j + 1, min(m, j + L) + 1)]
    sidx = {sp: n for n, sp in enumerate(spans)}
    stxt = [' '.join(ST[j:j2]).strip() or '.' for j, j2 in spans]
    # 묶음 뜻 벡터는 낱개 벡터의 합(정규화) — 묶음마다 새로 읽히면 너무 느림
    SV1 = vecs([t or '.' for t in ST]); SC1 = np.vstack([np.zeros(SV1.shape[1]), np.cumsum(SV1, 0)])
    SV = np.asarray([(SC1[j2] - SC1[j]) / (np.linalg.norm(SC1[j2] - SC1[j]) + 1e-9) for j, j2 in spans])
    SB = [bag(t) for t in stxt]
    def utext(u, u2):
        if all(units[x][1] for x in range(u, u2)): return ' '.join(units[x][1] for x in range(u, u2)), True
        return ' '.join(ktext(ks[i]) for x in range(u, u2) for i in units[x][0]) or '.', False
    UT = {}
    for u in range(U):
        for u2 in range(u + 1, min(U, u + DU) + 1): UT[(u, u2)] = utext(u, u2)
    keys = list(UT)
    U1 = vecs([UT[(u, u + 1)][0] for u in range(U)]); UC1 = np.vstack([np.zeros(U1.shape[1]), np.cumsum(U1, 0)])
    vv = np.asarray([(UC1[b] - UC1[a]) / (np.linalg.norm(UC1[b] - UC1[a]) + 1e-9) for a, b in keys]); UV = dict(zip(keys, vv))
    KI = {k: n for n, k in enumerate(keys)}
    CM = np.asarray(vv) @ np.asarray(SV).T   # 단위 묶음 × 분절 묶음 뜻 비교 표
    SCC = {}
    def score(u, u2, j, j2):
        k = (u, u2, j, j2)
        if k in SCC: return SCC[k]
        n = sidx[(j, j2)]; c = float(CM[KI[(u, u2)], n]); t, en = UT[(u, u2)]
        if not en: r = c
        else:
            x = bag(t); y = SB[n]; hit = len(x & y)
            if not x or not y: r = c - 0.05
            elif not hit: r = c - 0.1
            else:
                pr, rc = hit / len(y), hit / len(x); f1 = 2 * pr * rc / (pr + rc)
                r = 0.55 * c + 0.45 * (0.3 + 0.7 * f1)
        if KP:
            bad = ok = 0
            for x in range(u, u2):
                for i in units[x][0]:
                    t0 = KTX[i]
                    for kre, pre in KP:
                        if kre.search(t0):
                            if any(pre.search(PLI.get(ps[y][0], '').strip()) for y in range(j, j2)): ok += 1
                            else: bad += 1
            r += (0.1 if ok and not bad else 0) - 0.25 * bad
        SCC[k] = r; return r
    THR = 0.42 if BRIDGE is not None else 0.30
    SKIPU = 0.0 if BRIDGE is not None else 0.10   # 한국어 문장을 짝 없이 두는 값(되풀이 정형구를 묶게)
    # 띠: 단위 1:1 뜻 비교 표에서 순서 지키는 대강의 길 둘레(둘 다 길 때만)
    lo = [0] * (U + 1); hi = [m] * (U + 1)
    if U * m > 40000:
        S1 = np.asarray([UV[(u, u + 1)] for u in range(U)]) @ np.asarray([SV[sidx[(j, j + 1)]] for j in range(m)]).T
        Dc = np.zeros((U + 1, m + 1))
        for u in range(1, U + 1):
            diag = np.concatenate([[-1e9], Dc[u - 1][:-1] + S1[u - 1] - 0.3])
            Dc[u] = np.maximum.accumulate(np.maximum(diag, Dc[u - 1] - 0.05))
        path = [0] * (U + 1); j = m
        for u in range(U, 0, -1):
            j = int(np.argmax(Dc[u][:j + 1])); path[u] = j
        W = 40
        for u in range(U + 1):
            lo[u] = max(0, path[u] - W - 8); hi[u] = min(m, path[u] + W)
        for u in range(U - 1, -1, -1): lo[u] = min(lo[u], lo[u + 1])
        for u in range(1, U + 1): hi[u] = max(hi[u], hi[u - 1])
    NEG = -1e18
    D = np.full((U + 1, m + 1), NEG); D[0, 0] = 0.0
    BP = {}
    for u in range(U + 1):
        for j in range(lo[u], (hi[u] if u < U else m) + 1):
            v = D[u, j]
            if v <= NEG / 2: continue
            if j < m and v > D[u, j + 1]: D[u, j + 1] = v; BP[(u, j + 1)] = (u, j, None)         # 분절 건너뜀
            if u < U and v - SKIPU > D[u + 1, j]: D[u + 1, j] = v - SKIPU; BP[(u + 1, j)] = (u, j, None)   # 단위 짝 없음
            for du in range(1, DU + 1):
                u2 = u + du
                if u2 > U: continue
                for j2 in range(j + 1, min(m, j + L) + 1):
                    g = score(u, u2, j, j2) - THR - 0.012 * (du - 1) - 0.025 * (j2 - j - 1)
                    if g <= 0: continue
                    g *= du + (j2 - j) ** .5
                    if v + g > D[u2, j2]: D[u2, j2] = v + g; BP[(u2, j2)] = (u, j, (u, u2, j, j2))
    c = (U, int(np.argmax(D[U]))); res = []
    while c != (0, 0):
        pu, pj, mv = BP[c]
        if mv: res.append(mv)
        elif pu != c[0]: res.append((pu, c[0], None, None))
        c = (pu, pj)
    res = res[::-1]
    out = []
    for u, u2, j, j2 in res:
        I = [i for x in range(u, u2) for i in units[x][0]]
        out.append((I, list(range(j, j2)) if j is not None else []))
    # 짝 없이 남은 한국어 문장: 앞뒤 짝 사이에 빈 빠알리 분절(4개까지)이 있으면 그것과, 없으면 이웃 짝에 붙임
    # (다리가 있는 책은 같은 한국어 문단 안에서만)
    def para(i): return ks[i][0]
    k2 = 0
    while k2 < len(out):
        I, J = out[k2]
        if J: k2 += 1; continue
        e = k2
        while e + 1 < len(out) and not out[e + 1][1]: e += 1
        prv = next((q for q in range(k2 - 1, -1, -1) if out[q][1]), None)
        nxt = next((q for q in range(e + 1, len(out)) if out[q][1]), None)
        run = [i for q in range(k2, e + 1) for i in out[q][0]]
        lo_ = max(out[prv][1]) + 1 if prv is not None else 0; hi_ = min(out[nxt][1]) if nxt is not None else m
        gap = list(range(lo_, hi_))
        bridge = BRIDGE is not None
        if gap and len(gap) <= 4 and len(run) <= 12 and not bridge:
            out[k2:e + 1] = [(run, gap)]; k2 += 1; continue
        # 이웃에 붙이기: 문장 하나씩 — 쉼표로 끝나거나 번호뿐인 것은 뒤로, 나머지는 앞으로
        newp = []
        for i in run:
            t0 = KTX[i].strip()
            fwd = bool(re.search(r'[,，]$|^\d+\.$|^[“‘"]?장자의 아들이여,?$', t0))
            tgt = nxt if (fwd and nxt is not None) or prv is None else prv
            if tgt is None or (bridge and para(i) != para(out[tgt][0][0]) and para(i) != para(out[tgt][0][-1])): newp.append(i); continue
            out[tgt] = (sorted(out[tgt][0] + [i]), out[tgt][1])
        out[k2:e + 1] = [([i], []) for i in newp]
        k2 += len(newp)
    out = [r for r in out if r[0]]
    out.sort(key=lambda r: min(r[0]))
    # 분절 자리 → 점수(보고용)
    SCR = {(min(I), J[0], J[-1] + 1): 0 for I, J in out if J}
    def simf(i, i2, j, j2):
        uu = next((n for n, x in enumerate(units) if x[0][0] == i), None)
        ue = next((n + 1 for n, x in enumerate(units) if x[0][-1] == i2 - 1), None)
        if uu is None or ue is None or (uu, ue) not in UV or (j, j2) not in sidx: return 0
        return score(uu, ue, j, j2)
    return out, simf
def nwl(t): return [w for w, _, _ in words(t)]
PLI = {}
def prepare(sid, vf, vt, opt):
    """SC 분절 → VRI 글자 자리. 돌려줌: (SO, 머리 번호, ps, EN, 낱말 맞음)"""
    S, EN = sc_load(sid)
    PLI.update(S)
    def find(seq, pat, after=0):
        pw = nwl(pat)
        for q in range(after, len(seq)):
            if any(seq[q][x:x + len(pw)] == pw for x in range(len(seq[q]))): return q
        raise SystemExit(f'{sid}: 빠알리 글을 찾지 못함 {pat}')
    items = [(k, t) for k, t in S.items() if ':0.' not in k]
    # 줄인 정형구(…pe…, 영역의 …): 앞에 처음 온전히 나온 자리의 영역으로 펴서 뜻 비교에 씀(되풀이 정형구에서 한 칸씩 밀리지 않게)
    EN = dict(EN)
    kl = [k for k, _ in items]; pl = [nwl(t) for _, t in items]
    for q, (k, t) in enumerate(items):
        if '…' not in t and '…' not in EN.get(k, '') and 'pe' not in pl[q]: continue
        head = []
        for w in nwl(t.split('…')[0]):
            if w == 'pe': break
            head.append(w)
        if len(head) < 2: continue
        st = next((r for r in range(q - 1, -1, -1) if pl[r][:len(head)] == head and '…' not in items[r][1] and 'pe' not in pl[r]), None)
        if st is None: continue
        nxt = pl[q + 1][:3] if q + 1 < len(items) else None
        en = st + 1
        while en < q and en - st < 10 and not (nxt and pl[en][:3] == nxt): en += 1
        full = ' '.join(EN.get(kl[r], '').strip() for r in range(st, en)).strip()
        if full: EN[k] = full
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
        if not sp: continue
        if ps and sid not in BOUNDS and not LISTDIR and not NOMERGE and not EN.get(k, '').strip() and EN.get(ps[-1][0], '').strip():
            # Sujato 영역이 이 분절의 뜻을 앞 분절 영역에 함께 옮긴 곳(영역이 빈 분절) — 앞 분절에 붙임
            q = ps[-1][1]
            for x in sp:
                if q[-1][0] == x[0]: q[-1][2] = x[2]
                else: q.append(x)
            continue
        ps.append((k, sp))
    return SO, hid, ps, EN, msc
ENTRIES = []
if CFG:
    for start, end, vf, vt, sid, *opt in CFG['suttas']:
        ENTRIES.append({'start': start, 'end': end, 'vf': vf, 'vt': vt, 'sids': [sid], 'opt': opt[0] if opt else {}})
    if CFG.get('bridge'): load_bridge(CFG['bridge'])   # 영어 원서 짝을 다리로 (DL-0080)
else:
    ENTRIES = BUILD[ID]()
    if META_B[ID].get('bridge'): load_bridge(META_B[ID]['bridge'])
O = []; groups = []; rep = []; SOBASE = {}; VUSED = set()
BOUNDS = {}   # 손으로 정한 경계: 경 열쇠 → [(SC 분절 열쇠 또는 '=' (짝 없는 한국어), 한국어 문장 첫머리)]
_bf = os.path.join(REPO, 'tools/parallel', ID.lower().replace('-', '') + '_pi_bounds.txt')
if os.path.exists(_bf):
    _cur = None
    for ln in open(_bf):
        ln = ln.rstrip('\n')
        if not ln.strip() or ln.startswith('#'): continue
        if ln.startswith('@'): _cur = ln[1:].strip(); BOUNDS[_cur] = []; continue
        a, _, b = ln.partition(' ')
        BOUNDS[_cur].append((a.strip(), b.strip()))
LISTDIR = os.environ.get('PI_LIST')
# 손으로 정한 짝 목록이 있으면(초안 만들기 말고) 영역 없는 분절도 따로 둠 — 목록이 그 열쇠를 쓸 수 있게
NOMERGE = (not CFG) and not os.environ.get('PI_DRAFT') and os.path.exists(os.path.join(REPO, 'tools/parallel', ID.lower().replace('-', '') + '_pi_map.txt'))
PINS = []; PUSED = set(); PPARA = []; DUMP = []   # 손 짝 파일 tools/parallel/<id>_pi_pins.txt
_pf = os.path.join(REPO, 'tools/parallel', ID.lower().replace('-', '') + '_pi_pins.txt')
if os.path.exists(_pf):
    for ln in open(_pf):
        ln = ln.rstrip('\n')
        if not ln.strip() or ln.startswith('#'): continue
        a, _, b = ln.partition('\t')
        if a.startswith('§'):   # 문단 손 짝: § 한국어 문단 첫머리 <TAB> SC 경 열쇠(- 면 짝짓지 않음)
            PPARA.append((a[1:].strip(), b.strip())); continue
        occ = 0
        m = re.match(r'(.*)~(\d+)$', a)
        if m: a, occ = m.group(1), int(m.group(2))
        PINS.append((a.strip(), occ, [x.strip() for x in b.split(',') if x.strip()]))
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
MAPF = os.path.join(REPO, 'tools/parallel', ID.lower().replace('-', '') + '_pi_map.txt')
if os.environ.get('PI_DRAFT') and not CFG:
    # 손으로 고칠 짝 목록 초안: 한국어 문장 단위(같은 영어 문장에 짝지어진 한국어 문장들)마다, 그 소제목에서 인용한 경들의
    # Sujato 영역 분절 1~4개 가운데 영어 원서 문장과 가장 비슷한 곳(뜻 비교 + 낱말 겹침) 두 곳을 적음
    import pickle
    PKL = os.environ.get('PI_PREP_CACHE')
    PREP = pickle.load(open(PKL, 'rb')) if PKL and os.path.exists(PKL) else {}
    def prep(sid):
        if sid not in PREP:
            try: PREP[sid] = prepare(sid, None, None, {})
            except SystemExit as e: PREP[sid] = None; print('  !', sid, e)
        return PREP[sid]
    secs = {}
    for E in ENTRIES: secs.setdefault(E['sec'], []).append(E)
    lines = []
    for sec, Es in secs.items():
        sids = list(dict.fromkeys(s for E in Es for s in E['sids']))
        cand = []
        for sid in sids:
            P = prep(sid)
            if not P: continue
            _, _, ps, EN, _ = P
            ST = [EN.get(q[0], '').strip() for q in ps]
            V1 = vecs([t or '.' for t in ST]); C1 = np.vstack([np.zeros(V1.shape[1]), np.cumsum(V1, 0)])
            for j in range(len(ps)):
                for j2 in range(j + 1, min(len(ps), j + 4) + 1):
                    t = ' '.join(ST[j:j2]).strip()
                    if t:
                        v = C1[j2] - C1[j]; cand.append((sid, j, j2, t, v / (np.linalg.norm(v) + 1e-9)))
        if not cand: continue
        CV = np.asarray([c[4] for c in cand]); CB = [None] * len(cand)
        keys = [k for E in Es for k in E['keys']]
        ks = [x for kk in keys for x in ksents(kk)]
        units = []
        for i, s0 in enumerate(ks):
            bt = btext(s0)
            if units and bt and units[-1][1] == bt: units[-1][0].append(i)
            else: units.append(([i], bt))
        UV = vecs([u[1] or ' '.join(ktext(ks[i]) for i in u[0]) for u in units])
        for (I, bt), v in zip(units, UV):
            sc = CV @ v
            if bt:
                x = bag(bt)
                top = np.argsort(-sc)[:60]; keep = np.full(len(cand), -9.0); keep[top] = sc[top]; sc = keep
                for n in top:
                    if CB[n] is None: CB[n] = bag(cand[n][3])
                    y = CB[n]; hit = len(x & y)
                    f1 = 2 * hit / (len(x) + len(y)) if hit else 0
                    sc[n] = 0.55 * sc[n] + 0.45 * (0.3 + 0.7 * f1) if hit else sc[n] - 0.1
            else: sc = sc - 0.12
            order = np.argsort(-sc)[:3]
            def lab(n):
                sid, j, j2, t = cand[n][:4]; ps = PREP[sid][2]
                return ps[j][0] + ('~' + ps[j2 - 1][0] if j2 - j > 1 else '')
            b0 = order[0]
            k0, a0, _ = ks[I[0]]; k1, _, b1 = ks[I[-1]]
            kt = ' / '.join(ktext(ks[i]) for i in I)
            lines.append(f"{k0}:{a0}\t{lab(b0) if sc[b0] >= .45 else '-'}\t# {sc[b0]:.2f} | 한 {kt[:70]} | 영 {bt[:110]} | S1 {cand[b0][3][:110]}"
                         + ''.join(f" || {lab(n)} {sc[n]:.2f} {cand[n][3][:70]}" for n in order[1:]))
    if PKL: pickle.dump(PREP, open(PKL, 'wb'))
    open(MAPF + '.draft', 'w').write('\n'.join(lines) + '\n')
    print('초안', len(lines)); sys.exit(0)
USEMAP = (not CFG) and os.path.exists(MAPF)
if not USEMAP:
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
                pp = next((b for a, b in PPARA if KT[kk].lstrip('#>+: *').startswith(a)), None)
                if pp == '-': dropped.append((kk, 'pin')); continue
                if pp:
                    m3 = [m2b for _, m2b in cand if ENTRIES[m2b]['best'] and ENTRIES[m2b]['best'][1] == pp]
                    if m3: newk[m3[0]].append(kk); continue
                    rep.append(f'  ! 문단 손 짝의 경이 이 소제목에 없음: {kk} {pp}')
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
        if tk and not opt.get('nohead'): groups.append({'ko': [tk], 'or': [base], 's': [{'ko': [[tk, 0, len(KT[tk])]], 'or': [[base, 0, len(SO[0]['t'])]], 'sc': 1}], 'ka': ka})
        vt = SO[0]['t']
        ks = [s for kk in keys for s in ksents(kk)]
        if LISTDIR:
            with open(os.path.join(LISTDIR, sid + '.txt'), 'w') as f:
                f.write('# 빠알리 분절\n')
                for p in ps: f.write(f"{p[0]}\t{PLI.get(p[0], '').strip()[:50]}\t{EN.get(p[0], '').strip()[:110]}\n")
                f.write('# 한국어 문장\n')
                for n, s0 in enumerate(ks): f.write(f"K{n}\t{ktext(s0)[:70]}\n")
        if sid in BOUNDS:
            pk = {p[0]: n for n, p in enumerate(ps)}
            RIJ = []; q = 0; KTX0 = [ktext(x) for x in ks]
            for key, pre in BOUNDS[sid]:
                if key.startswith('-'): continue   # 짝짓지 않을 분절(앞 짝에 붙지 않게)
                if re.fullmatch(r'K\d+', pre):
                    st = int(pre[1:])
                    if st < q: raise SystemExit(f'경계 차례가 거꾸로 {sid} {key} {pre}')
                else: st = next((n for n in range(q, len(ks)) if KTX0[n].startswith(pre)), None)
                if st is None: raise SystemExit(f'경계 한국어를 찾지 못함 {sid} {key} {pre}')
                if RIJ: RIJ[-1][0].extend(range(q, st))
                elif st > q: RIJ.append((list(range(q, st)), []))
                if key == '=': RIJ.append(([], []))
                else:
                    if key not in pk: raise SystemExit(f'경계 분절이 없음 {sid} {key}')
                    J = [pk[key]]
                    RIJ.append(([], J))
                q = st
            if RIJ: RIJ[-1][0].extend(range(q, len(ks)))
            # 분절 열쇠 범위 'a~b' 는 쓰지 않음 — 경계 사이의 분절은 앞 경계에 붙임
            anch = {pk[k.lstrip('-')] for k, _ in BOUNDS[sid] if k != '='}
            for n, (I, J) in enumerate(RIJ):
                if J:
                    y = J[0] + 1
                    while y < len(ps) and y not in anch: J.append(y); y += 1
            RIJ = [r for r in RIJ if r[0] or r[1]]
            RIJ = [r for r in RIJ if r[0]]   # 한국어가 없는 분절은 짝짓지 않음
            def simf(i, i2, j, j2): return 1.0
        elif True:
            RIJ, simf = align_bridge(ks, ps, EN)
        else:
            al, simf = align(ks, ps, EN)
            RIJ = [(list(range(i, i2)), list(range(j, j2))) for i, i2, j, j2 in al]
        # 손으로 정한 짝(PINS): 한국어 문장 첫머리 → SC 분절 열쇠들(없으면 짝 없음)
        pk = {p[0]: n for n, p in enumerate(ps)}
        seen = {}
        for ii, s0 in enumerate(ks):
            t0 = ktext(s0); seen[t0] = seen.get(t0, 0) + 1
            for pre, occ, segs in PINS:
                if not t0.startswith(pre) or (occ and occ != seen[t0]): continue
                J = []
                for sg in segs:
                    if '~' in sg:
                        a1, b1 = sg.split('~')
                        if a1 in pk and b1 in pk: J += list(range(pk[a1], pk[b1] + 1))
                    elif sg in pk: J.append(pk[sg])
                if segs and not J: continue
                PUSED.add((pre, occ))
                RIJ = [([x for x in I if x != ii], [y for y in Jr if y not in J]) for I, Jr in RIJ]
                RIJ.append(([ii], J)); break
        RIJ = [r for r in RIJ if r[0]]
        RIJ.sort(key=lambda r: min(r[0]))
        # 같은 한국어 문장이 손 짝 둘에 걸치지 않게 이웃 짝과 합침은 하지 않음 — 그대로
        rows = []
        for I, J in RIJ:
            i, i2 = min(I), max(I) + 1
            j, j2 = (min(J), max(J) + 1) if J else (0, 0)
            kk = []
            for s in [ks[x] for x in I]:
                if kk and kk[-1][0] == s[0]: kk[-1][2] = s[2]
                else: kk.append(list(s))
            oo = []
            for p in [ps[y] for y in sorted(J)]:
                for x in p[1]:
                    if oo and oo[-1][0] == x[0]: oo[-1][2] = x[2]
                    else: oo.append(list(x))
            sc = round(simf(i, i2, j, j2), 3) if i2 > i and j2 > j else 0
            pinned = len(I) == 1 and any(ktext(ks[I[0]]).startswith(pr) for pr, _, _ in PINS)
            if oo and sc < MINSC and not pinned: oo = []; sc = 0   # 뜻이 너무 먼 짝은 한국어만
            if pinned and oo: sc = max(sc, .7)
            rows.append({'ko': kk, 'or': oo, 'sc': sc})
            bt = ' '.join(dict.fromkeys(t for k0, a0, b0 in kk for a2, b2, t in (BRIDGE or {}).get(k0, []) if a2 < b0 and b2 > a0))
            DUMP.append('\t'.join([sid, ','.join(ps[y][0] for y in sorted(J)) if oo else '', str(sc),
                ' / '.join(KT[k0][a0:b0] for k0, a0, b0 in kk).replace('\n', ' '), bt.replace('\n', ' '),
                ' '.join(EN.get(ps[y][0], '').strip() for y in sorted(J)) if oo else '']))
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
if USEMAP:
    # 손으로 정한 짝 목록(<id>_pi_map.txt): 한국어 문장 단위 시작(쪽:문단:글자) <TAB> SC 분절(a~b, 쉼표) 또는 - (짝 없음)
    import pickle
    PKL = os.environ.get('PI_PREP_CACHE')
    PREP = pickle.load(open(PKL, 'rb')) if PKL and os.path.exists(PKL) else {}
    KEYSID = {}
    for sid, P in PREP.items():
        if P:
            for q in P[2]: KEYSID.setdefault(q[0], sid)
    for E in ENTRIES:
        for sid in E['sids']:
            if sid in PREP: continue
            try: PREP[sid] = prepare(sid, None, None, {})
            except SystemExit as e: PREP[sid] = None; rep.append(f'  ! {sid}: {e}'); continue
            for q in PREP[sid][2]: KEYSID.setdefault(q[0], sid)
    ML = []; FILL = []
    for ln in open(MAPF):
        if ln.startswith('#fill '): FILL.append(ln.split()[1:3]); continue   # '#fill 124:0 172:2' 이 범위 문단은 모두 짝 목록에
        if not ln.strip() or ln.startswith('#'): continue
        a, _, b = ln.rstrip('\n').partition('\t'); b = b.split('\t')[0].strip()
        k, _, st = a.rpartition(':'); ML.append((k, int(st), b))
        if b != '-':
            for part in b.split(','):
                for a1 in part.strip().split('~'):
                    sid = a1.rsplit(':', 1)[0]
                    if re.match(r'dhp\d+$', sid): sid = f'dhp:{sid[3:]}-{sid[3:]}'
                    if a1 and a1 not in KEYSID and sid not in PREP:
                        try: PREP[sid] = prepare(sid, None, None, {})
                        except SystemExit as e: PREP[sid] = None; rep.append(f'  ! {sid}: {e}'); continue
                        for q in PREP[sid][2]: KEYSID.setdefault(q[0], sid)
    allk = []
    for E in ENTRIES:
        for kk in E['keys']:
            if kk not in allk and not SKIPK.match(KT[kk]): allk.append(kk)
    for k, st, b in ML:   # 출처로 찾지 못한 문단도 목록에 적으면 짝지음
        if k not in allk and k in KT and not SKIPK.match(KT[k]): allk.append(k)
    order = {k['key']: i for i, k in enumerate(KO)}
    for rg in (FILL or []):   # 짝 목록의 이 범위 안 문단은 모두 넣음 (ENTRIES 에 없던 문단도) — 범위 밖은 예전 그대로
        a0, a1 = order[rg[0]], order[rg[1]]
        for i in range(a0, a1 + 1):
            kk = KO[i]['key']
            if kk not in allk and not SKIPK.match(KT[kk]): allk.append(kk)
    allk.sort(key=order.get)
    ks = [x for kk in allk for x in ksents(kk)]
    pos = {(x[0], x[1]): n for n, x in enumerate(ks)}
    starts = []
    miss = [f'{k}:{st}' for k, st, b in ML if (k, st) not in pos]
    if miss: raise SystemExit('짝 목록의 한국어 자리가 없음 ' + ' '.join(miss))
    for k, st, b in ML: starts.append((pos[(k, st)], b))
    starts.sort()
    if [x for x, _ in starts] != sorted(set(x for x, _ in starts)): raise SystemExit('짝 목록에 같은 한국어 자리가 두 번')
    rows = []
    for n, (i0, b) in enumerate(starts):
        i1 = starts[n + 1][0] if n + 1 < len(starts) else len(ks)
        kk = []
        for x in ks[i0:i1]:
            if kk and kk[-1][0] == x[0]: kk[-1][2] = x[2]
            else: kk.append(list(x))
        oo = []; keys = []
        if b != '-':
            for part in b.split(','):
                part = part.strip()
                a1, _, b1 = part.partition('~')
                sid = KEYSID.get(a1)
                if sid is None: raise SystemExit(f'짝 목록의 SC 분절이 없음 {a1}')
                SO, hid, ps, EN, msc = PREP[sid]
                pk = [q[0] for q in ps]
                ja = pk.index(a1); jb = pk.index(b1) if b1 else ja
                if hid not in SOBASE: SOBASE[hid] = len(O); O += SO; VUSED.add(hid[0])
                base = SOBASE[hid]
                for q in ps[ja:jb + 1]:
                    keys.append(q[0])
                    for x in q[1]:
                        x = [x[0] + base, x[1], x[2]]
                        if oo and oo[-1][0] == x[0] and oo[-1][2] >= x[1] - 1: oo[-1][2] = max(oo[-1][2], x[2])
                        else: oo.append(x)
        rows.append({'ko': kk, 'or': oo, 'sc': 1 if oo else 0})
        bt = ' '.join(dict.fromkeys(t for k0, a0, b0 in kk for a2, b2, t in (BRIDGE or {}).get(k0, []) if a2 < b0 and b2 > a0))
        DUMP.append('\t'.join([KEYSID.get(keys[0], '') if keys else '', ','.join(keys), '1' if oo else '0',
            ' / '.join(KT[k0][a0:b0] for k0, a0, b0 in kk).replace('\n', ' '), bt.replace('\n', ' '), '']))
    cur = None
    for r in rows:
        kset = {k for k, _, _ in r['ko']}; oa = {i for i, _, _ in r['or']}
        if cur and (kset & set(cur['ko']) or oa & set(cur['or'])):
            cur['ko'] += [k for k in sorted(kset, key=lambda x: tuple(map(int, x.split(':')))) if k not in cur['ko']]
            cur['or'] += sorted(i for i in oa if i not in cur['or']); cur['s'].append(r)
        else:
            cur = {'ko': sorted(kset, key=lambda x: tuple(map(int, x.split(':')))), 'or': sorted(oa), 's': [r]}
            groups.append(cur)
    for g in groups: g['or'].sort()
    rep.append(f"손으로 정한 짝 {sum(1 for r in rows if r['or'])} · 짝 없는 한국어 {sum(1 for r in rows if not r['or'])}")
for pr, oc, _ in PINS:
    if (pr, oc) not in PUSED: rep.append(f'  ! 쓰이지 않은 손 짝: {pr}~{oc}')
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
       'note': '원서 쪽(pg)은 PTS 판 쪽(VRI 파일의 쪽 표시 ed="P"). 원서 글자는 XML 그대로, 판본 주석은 [ ]. ' + ('문장 짝은 손으로 정함(' + os.path.basename(_bf) + '). ' if BOUNDS and all(E['sids'][0] in BOUNDS for E in ENTRIES) else '문장 짝은 대략 맞춘 것. ') + '한국어판에만 있는 글은 짝 없음.',
       'orig': O2, 'groups': mg}
json.dump(out, open(os.path.join(REPO, 'content/parallel', ID + '.pi.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
open(os.path.join(REPO, 'tools/out/parallel', ID + '.pi.report.txt'), 'w').write('\n'.join(rep) + '\n')
open(os.path.join(REPO, 'tools/out/parallel', ID + '.pi.pairs.tsv'), 'w').write('경\t분절\t점수\t한국어\t영어 원서\tSujato 영역\n' + '\n'.join(DUMP) + '\n')
print('\n'.join(l for l in rep if not l.startswith('   ')), '\ngroups', len(mg))
