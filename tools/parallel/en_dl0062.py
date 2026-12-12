"""『염수경』(DL-0062) 영어 원서 PDF → 원서 문단 목록
  python3 tools/parallel/en_dl0062.py wh303.pdf  →  tools/out/parallel/DL-0062.en.paras.json

원서 판본 (판권 면 그대로): Contemplation of Feeling — The Discourse-Grouping on the Feelings (Vedanā-Saṃyutta),
  Translated from the Pali and with an Introduction by Nyanaponika Thera, Buddhist Publication Society, Kandy • Sri Lanka,
  The Wheel Publication No. 303–304, Copyright © Kandy; Buddhist Publication Society (1983), BPS Online Edition © (2008),
  First Edition: 1983, Digital Transcription Source: Access to Insight and Buddhist Publication Society
  (Writer PDF 26쪽, A4 — PDF 쪽 = 쪽 이름, 쪽 아래 가운데 숫자). 원본 출처: https://urbandharma.org/pdf5/wh303.pdf (운영자가 알려 준 주소).
- 조판: 본문 URWPalladioITU 11pt, 왼쪽 90pt. 문단 첫 줄은 102pt 로 들여 씀 → 새 문단. 제목 뒤 첫 문단은 들여 쓰지 않음.
  들여 쓴 묶음(112·114pt)은 게송(7~21쪽 경 본문 — 줄마다 줄 바꿈, 줄 사이가 17pt 넘게 벌어지면 새 연 = 새 문단)
  또는 22~25쪽 성구(산문 인용 — 첫 줄 132pt, 출처 줄 138pt 는 따로 문단).
- 제목: URWPalladioITU-Bold 13.5pt 넘음 → 'h' (이어진 같은 크기 줄은 한 제목). 1쪽 속표지 → 'h'/'p', 이용 조건 → 'pq'. 2쪽 차례 → 'toc'.
- 각주: 쪽 아래 10pt 글(번호는 5.8pt) → 'fn' '[^N]: 글', 번호 없이 이어지는 줄·다음 쪽 첫 각주 줄은 앞 각주에 이어 붙임.
  본문 속 위첨자 숫자(6.4pt) → '[^N]'.
- 줄 끝 '-' : 같은 꼴의 줄표 낱말이 원서 안에 있으면 줄표를 두고, 없고 붙인 낱말이 원서 안이나 영어 사전(wordfreq)에 있으면 붙임.
- '* * *' → 'sep'. 26쪽(BPS 안내)은 넣지 않음.
- 글자는 PDF 그대로 — 겹친 빈칸은 하나로.
"""
import sys, re, json, os, collections
import pymupdf
from wordfreq import zipf_frequency

pdf = sys.argv[1]
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
d = pymupdf.open(pdf)
SKIP = {26}

ALL = ' '.join(d[i].get_text() for i in range(d.page_count))
WORDS = set(re.findall(r"[A-Za-zĀāĪīŪūṃṁṅñṭḍṇḷ\-]+", ALL))


def hy_join(a, b):
    """a 는 '-' 로 끝나는 줄, b 는 다음 줄 — 붙일지 줄표를 둘지"""
    m1 = re.search(r"([A-Za-zĀāĪīŪūṃṁṅñṭḍṇḷ\-]+)-$", a)
    m2 = re.match(r"([A-Za-zĀāĪīŪūṃṁṅñṭḍṇḷ]+)", b)
    if not m1 or not m2: return a + b
    left = m1.group(1).split('-')[-1]; right = m2.group(1)
    if (left + '-' + right) in WORDS or any(w.startswith(left + '-' + right) for w in WORDS): return a + b
    j = left + right
    if j in WORDS or zipf_frequency(j.lower(), 'en') > 1.5: return a[:-1] + b
    return a + b


def join(a, b, nl=False):
    if not a: return b
    if a.endswith('-') and not a.endswith(' -'): return hy_join(a, b)
    return a + ('\n' if nl else ' ') + b


def ends_sentence(t): return re.search(r'[.?!:”"’)\]]\s*$', t.strip()) is not None


def line_text(l, body):
    out = ''
    for s in l['spans']:
        tx = s['text']
        if body and s['size'] < 9 and re.fullmatch(r'\s*\d+\s*', tx):
            out = out.rstrip() + '[^' + tx.strip() + ']' + (' ' if tx.endswith(' ') else '')
        else:
            out += tx
    return re.sub(r'[ \t ]+', ' ', out).strip()


BASE = {0: 0, 12: 0, 24: 24, 42: 24, 48: 48}
paras = []; cur = None; prev = None; lastfn = None
for i in range(d.page_count):
    pn = i + 1
    if pn in SKIP: continue
    L = []; pg = str(pn)
    for b in d[i].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            ne = [s for s in l['spans'] if s['text'].strip()]
            if not ne: continue
            raw = ''.join(s['text'] for s in l['spans'])
            if l['bbox'][1] > 780 and re.fullmatch(r'\s*\d+\s*', raw):
                pg = raw.strip(); continue
            L.append({'bb': l['bbox'], 'l': l, 'font': ne[0]['font'], 'size': round(ne[0]['size'], 1)})
    L.sort(key=lambda x: (round(x['bb'][1]), x['bb'][0]))
    first = True; fnzone = False
    for x in L:
        bb = x['bb']; size = x['size']; x0 = round(bb[0])
        # 각주
        if size < 10.5 and pn > 2:
            t = line_text(x['l'], False)
            m = re.match(r'(\d+)\s+(.*)', t)
            if size < 7 or (m and x['l']['spans'][0]['size'] < 7):
                # 번호(5.8pt) 로 시작하는 줄
                sp = [s for s in x['l']['spans'] if s['text'].strip()]
                num = sp[0]['text'].strip()
                rest = re.sub(r'[ \t ]+', ' ', ''.join(s['text'] for s in x['l']['spans'][x['l']['spans'].index(sp[0]) + 1:])).strip()
                lastfn = {'pg': pg, 'k': 'fn', 't': f'[^{num}]: {rest}'}; paras.append(lastfn)
            else:
                lastfn['t'] = join(lastfn['t'], t)
            fnzone = True; continue
        t = line_text(x['l'], True)
        if pn == 2:
            if t == 'Contents': cur = {'pg': pg, 'k': 'h', 't': t}
            else: cur = {'pg': pg, 'k': 'toc', 't': re.sub(r'\s*\.{3,}\s*', ' ', t).strip()}
            paras.append(cur); prev = x; continue
        if pn == 1:
            if size > 11 and not t.startswith('The Wheel'):
                if cur and cur['k'] == 'h' and prev and prev['size'] == size:
                    cur['t'] = join(cur['t'], t)
                else:
                    cur = {'pg': pg, 'k': 'h', 't': t}; paras.append(cur)
            elif bb[1] > 550:
                if cur and cur['k'] == 'pq': cur['t'] = join(cur['t'], t)
                else: cur = {'pg': pg, 'k': 'pq', 't': t}; paras.append(cur)
            else:
                cur = {'pg': pg, 'k': 'p', 't': t}; paras.append(cur)
            prev = x; continue
        if 'Bold' in x['font'] and size > 12:
            if cur and cur['k'] == 'h' and prev is not None and prev['size'] == size and 0 < bb[1] - prev['bb'][1] < 30:
                cur['t'] = join(cur['t'], t)
            else:
                cur = {'pg': pg, 'k': 'h', 't': t}; paras.append(cur)
            prev = x; first = False; continue
        if t == '* * *':
            cur = {'pg': pg, 'k': 'sep', 't': t}; paras.append(cur); prev = x; first = False; continue
        ind = 0 if x0 < 96 else 12 if x0 < 108 else 24 if x0 < 125 else 42 if x0 < 135 else 48
        verse = 7 <= pn <= 21 and ind == 24
        cite = pn >= 22 and ind == 48
        if cur is None or cur['k'] in ('h', 'sep', 'toc'):
            newp = True
        elif cite or cur.get('cite'):
            newp = True
        elif ind in (12, 42):
            newp = True
        elif first:
            # 쪽 첫 줄: 들여쓰기가 같으면 앞 문단에서 이어짐
            newp = cur.get('base') != BASE[ind]
        else:
            gap = bb[1] - prev['bb'][1]
            newp = cur.get('base') != BASE[ind] or gap > 17
        if newp:
            base = BASE[ind]
            cur = {'pg': pg, 'k': 'p', 't': t, 'base': base}
            if verse: cur['verse'] = 1
            if cite: cur['cite'] = 1
            paras.append(cur)
        else:
            cur['t'] = join(cur['t'], t, nl=bool(cur.get('verse')))
        prev = x; first = False
for p in paras:
    for k in ('base', 'verse', 'cite'): p.pop(k, None)
out = os.path.join(REPO, 'tools/out/parallel'); os.makedirs(out, exist_ok=True)
json.dump(paras, open(os.path.join(out, 'DL-0062.en.paras.json'), 'w'), ensure_ascii=False, indent=0)
print(len(paras), '문단', dict(collections.Counter(p['k'] for p in paras)))
