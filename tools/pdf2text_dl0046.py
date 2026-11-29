"""『어디서 와서 어디로 가는가』(DL-0046, 우 탄 다잉 편역 · 조영미 옮김 · 묘원 주해, 행복한 숲 1판 2쇄 2009)
PDF → content/texts/DL-0046.json
  python3 tools/pdf2text_dl0046.py 책.pdf

한글 2010 에서 Hancom PDF 로 내보낸 304쪽(A4 종이에 책 크기 판면). PDF 쪽 = 인쇄 쪽 = 쪽 이름(쪽 아래 '서문＿11'·'12＿어디서…').
- 1쪽 반표제(제목만)는 3쪽 속표지와 겹쳐 넣지 않음. 2쪽 옮긴이·주해자 소개 + 판권, 3쪽 속표지, 4쪽 영어 판권 글,
  5쪽 '모곡 사야도' 사진 자리(PDF 에 사진이 없음 — 설명 글만), 6~7쪽 《12연기의 부분·연결·요소·시간의 분류표》(글로, 묶음마다 ++),
  8쪽 '12연기법(緣起法)' 도표 자리(PDF 에 도표 그림이 없음 — 인쇄된 글자만), 9~10쪽 차례(%% ), 11~ 서문 …, 287~302 용어집, 303~304 옮긴이의 말.
- 장: 'N장'(분홍 작은 글씨) + 13pt 제목 → 장 이름 '제N장 제목', 본문 첫머리 '## 제N장 제목'(장 제목과 같아 화면에서는 숨음).
  서문·들어가는 말·용어집·옮긴이의 말(13pt 제목)도 장. 분홍 11pt 소제목('＿완벽한 법칙', '1. 유명소경(有明小經)') → ## (읽기 목차 소제목, ＿ 는 뺌).
- 본문 Haansoft Batang 10.9pt. 문단 첫 줄은 들여 씀(x ≥ 왼쪽 + 5), 줄 사이가 넓으면(30pt 넘게) 새 문단.
  오른쪽 끝까지 찬 줄은 다음 줄과 이어 붙임(줄 끝에 빈칸 글자가 있으면 띄움, 없으면 붙임 — 한글 파일의 글자 단위 줄바꿈),
  끝까지 차지 않은 줄 다음 줄(들여 쓰지 않음)은 같은 문단 안 줄 바꿈. 쪽이 넘어가는 문단은 앞 쪽 문단에 이어 붙임.
- 주해: 본문 위첨자 '주해N)' → [^주해N], 장 끝 '주해(註解)' 쪽(## 주해(註解))의 '<주해 N> …' → [^주해N]: …(장마다 1부터).
  쪽 아래 각주(구분선 아래, 위첨자 'N)') → [^N] / [^N]: ….
- 『 』 는 한컴 글꼴의 U+F000 글리프 379·381.
"""
import sys, re, json, os, collections
import fitz

pdf = sys.argv[1]
BK, ED = 'DL-0046', '1판 2쇄'
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = fitz.open(pdf)
MAG = 0xff00ff
log = collections.Counter()

FIXES = []  # 운영자가 정한 교정 (책 글자 그대로가 기본)


def glyphmap(pg):
    m = {}
    for sp in pg.get_texttrace():
        for ch in sp['chars']:
            if ch[0] == 0xF000:
                m[(round(ch[2][0], 1), round(ch[2][1], 1))] = {379: '『', 381: '』'}.get(ch[1], '')
    return m


def lines(n):
    pg = d[n - 1]
    gm = glyphmap(pg)
    out = []
    for b in pg.get_text('rawdict')['blocks']:
        for l in b.get('lines', []):
            sp = []
            for s in l['spans']:
                t = ''
                for c in s['chars']:
                    ch = c['c']
                    if ch == '':
                        ch = gm.get((round(c['origin'][0], 1), round(c['origin'][1], 1)), '')
                        if ch == '': log['F000 못 찾음'] += 1
                    t += ch
                if t: sp.append(dict(t=t, font=s['font'], size=s['size'], color=s['color'], sup=bool(s['flags'] & 1) or (s['size'] < 6.5 and bool(re.fullmatch(r'\s*\d+\)\s*', t))), x0=s['bbox'][0]))
            if not ''.join(x['t'] for x in sp).strip(): continue
            out.append(dict(sp=sp, x0=l['bbox'][0], y0=l['bbox'][1], x1=l['bbox'][2], y1=l['bbox'][3]))
    out.sort(key=lambda r: (round(r['y0']), r['x0']))
    m = []
    for r in out:
        if m and abs(m[-1]['y0'] - r['y0']) < 3:
            if r['x0'] - m[-1]['x1'] > 4: m[-1]['sp'].append(dict(t=' ', font='', size=0, color=0, sup=False, x0=r['x0'] - 0.1))
            m[-1]['sp'] += r['sp']; m[-1]['x1'] = max(m[-1]['x1'], r['x1']); m[-1]['x0'] = min(m[-1]['x0'], r['x0'])
        else: m.append(r)
    for r in m:
        r['sp'].sort(key=lambda s: s['x0'])
        r['t'] = text(r['sp'])
        big = [s['size'] for s in r['sp'] if s['t'].strip() and not s['sup']]
        r['size'] = max(big) if big else 0
        r['mag'] = any(s['color'] == MAG and s['t'].strip() for s in r['sp'])
        r['plain'] = ''.join(s['t'] for s in r['sp'])
    return m


def text(sp):
    """위첨자 '주해'+'N)' → [^주해N], 위첨자 'N)' → [^N]."""
    o, i = '', 0
    while i < len(sp):
        s = sp[i]
        if s['sup']:
            t = s['t'].strip()
            if t == '주해':
                j = i + 1; num = ''
                while j < len(sp) and sp[j]['sup'] and re.fullmatch(r'[\d) ]*', sp[j]['t']):
                    num += sp[j]['t']; j += 1
                k = re.sub(r'\D', '', num)
                o += f'[^주해{k}]'; log['주해 번호'] += 1
                if not k: log['주해 번호 없음'] += 1
                rest = num[num.index(')') + 1:] if ')' in num else ''
                o += rest
                i = j; continue
            if re.fullmatch(r'\d+\)', t):
                o += f'[^{t[:-1]}]' + (' ' if s['t'].endswith(' ') else ''); log['각주 번호'] += 1; i += 1; continue
            if not t: o += s['t']; i += 1; continue
            log['그 밖의 위첨자 ' + t] += 1
        o += s['t']; i += 1
    return o


def fnrule(n):
    for x in d[n - 1].get_drawings():
        r = x['rect']
        if r.height < 2 and 270 < r.width < 300 and r.y0 > 150: return r.y0
    return None


# ---------- 앞쪽 (손으로 짠 쪽) ----------
def sp_fix(t):
    return t


def front():
    P = {}
    # 2쪽: 위쪽 옮긴이·주해자 소개(y<200), 아래 판권(제목부터)
    L = lines(2)
    top = [r for r in L if r['y0'] < 200]; low = [r for r in L if r['y0'] >= 200]
    a = []
    for r in top:
        t = r['t'].strip()
        if re.match(r'(옮긴이|주해자) ', t): a.append(t)
        else: a[-1] += '\n' + t
    low_t = [r['t'].strip() for r in low]
    low_t[1] = '모곡 사야도의 12연기 법문'  # T3 글꼴은 낱말 사이 빈칸이 글자로 없음 — 3쪽 속표지 글로
    P[1] = ('옮긴이·주해자 소개', a, '')
    P[2] = ('판권지', [':: ' + x for x in low_t], '')
    # 3쪽 속표지
    t3 = [r['t'].strip() for r in lines(3)]
    P[3] = ('속표지', ['^^ ' + t3[0]] + [':: ' + x for x in t3[1:]], '')
    # 4쪽 영어 판권 글(줄마다)
    t4 = [r['t'].rstrip() for r in lines(4)]
    P[4] = ('원서 판권', ['\n'.join(x.strip() for x in t4)], '')
    # 5쪽 사진 자리
    t5 = [r['t'].strip() for r in lines(5)]
    assert t5 == ['모곡사야도'], t5
    P[5] = ('모곡 사야도', [':: 모곡 사야도'], '')  # T6 글꼴은 낱말 사이 빈칸이 글자로 없음 — 인쇄본대로 띄움
    return P


TABLE_TITLE = '《12연기(緣起)의 부분․연결․요소․시간의 분류표》'  # T4 글꼴은 낱말 사이 빈칸이 글자로 없음 — 인쇄본대로 띄움
P8 = ['^^ 12연기법(緣起法)', ':: 미래 (苦)', ':: 과거 (集)', ':: 1', ':: 현재 + 미래의 원인 (集)\n(다음 생의 원인이 됨)', ':: 현재 (苦)\n(우리가 사는 지금)']  # 8쪽 도표 자리의 글(T7·T8·T9 글꼴, 빈칸 없음) — 인쇄본대로


def table67():
    """6~7쪽 분류표: '1. 근본원인 : 2가지 (1) …' — 큰 번호 줄은 따로 문단, (N) 항목 줄은 ++ 묶음."""
    out = []
    for n in (6, 7):
        L = [r for r in lines(n)]
        for r in L:
            r['t'] = re.sub(r'^\s+', '', r['t']).rstrip()
        cur = None
        for r in L:
            t = r['t']
            if n == 6 and t.startswith('《'):
                assert t.replace(' ', '') == TABLE_TITLE.replace(' ', ''), t
                out.append('^^ ' + TABLE_TITLE); continue
            m = re.match(r'(\d+\.\s+.+?:\s*\d+가지)\s*(.*)$', t)
            if m and r['x0'] < 100:
                if cur: out.append('++ ' + '\n'.join(cur))
                out.append(m.group(1)); cur = []
                if m.group(2): cur.append(m.group(2))
                continue
            if re.match(r'(번뇌의|업의) 굴레', t):
                if cur: out.append('++ ' + '\n'.join(cur)); cur = None
                out.append(t); continue
            if cur is None: out[-1] = out[-1].rstrip() + ' ' + t.strip(); continue
            if re.match(r'\(\d+\)|부분 \d', t) or not cur: cur.append(t)
            else: cur[-1] = cur[-1].rstrip() + ('' if t.startswith('(') else ' ') + t.strip()
        if cur: out.append('++ ' + '\n'.join(cur)); cur = None
    return out


def toc_pages():
    rows = []
    for n in (9, 10):
        for r in lines(n):
            t = r['t'].strip()
            if r['y0'] < 110 and n == 9: continue  # 머리 띠
            if t == '차례': continue
            m = re.match(r'(.+?)＿\s*(\d+)$', t)
            if not m: log['차례 못 읽음 ' + t] += 1; continue
            title, pgno = m.group(1).strip(), m.group(2)
            sub = r['x0'] > 90
            title = re.sub(r'^제(\d+)장', r'제\1장', title)
            rows.append(('- ' if sub else '') + title + ' | ' + pgno)
    return ['%% ' + '\n'.join(rows)]


# ---------- 본문 ----------
pages = {}      # 쪽 번호 → [문단]
chapters = []   # (이름, 쪽, 문단 자리, at)
subs = []
fndefs = collections.defaultdict(list)


def full(r, R): return r['x1'] > R - 9


KIWI = None
CORPUS = None
# 줄 끝에서 낱말 가운데가 갈린 것을 kiwi 가 띄운 곳 — 줄마다 읽어 붙인 꼴로 정함
JOIN_FIX = {('미얀마', '어로'), ('수행', '법이며'), ('공덕', '행에'), ('선', '업이라고'), ('염', '처의'), ('전륜성', '왕보다도'),
            ('사다함', '도를'), ('일', '주의'), ('몸', '속에'), ('정진', '증상')}
SPACE_FIX = {('부떼아', '나무에')}   # 같은 쪽 '부떼아 나무는' 처럼 띄움
JLOG = []


def corpus():
    """줄 가운데의 글(빈칸이 글자로 있어 믿을 만함) — 줄 끝에서 갈린 두 조각을 붙여 썼는지 띄어 썼는지 책 안 쓰임을 셈"""
    global CORPUS
    if CORPUS is None:
        keep = dict(log)
        CORPUS = '\n'.join(r['t'].strip() for n in range(11, 305) for r in lines(n))
        log.clear(); log.update(keep)
    return CORPUS


def join(a, b):
    """줄 a 끝에 다음 줄 b 를 이음 — 이 PDF 는 낱말 사이에서 줄이 바뀌면 대개 줄 끝에 빈칸이 글자로 남지만,
    끝까지 찬 줄은 빈칸이 빠진 곳이 있음('불교는|자비로'). 빈칸 글자가 없으면 책 안 쓰임 → kiwi 점수로 정함"""
    global KIWI
    b = b.lstrip()
    if not b: return a
    if a.endswith(' '): return a + b
    fa = re.search(r'[가-힣]+$', a); fb = re.match(r'[가-힣]+', b)
    if fa and fb and (fa.group(), fb.group()) in JOIN_FIX: return a + b
    if fa and fb and (fa.group(), fb.group()) in SPACE_FIX: return a + ' ' + b
    if re.search(r'[.?!,:;]$', a) and re.match(r'[가-힣A-Za-z‘“(\[]', b): sep = ' '
    elif re.search(r'[가-힣]$', a) and re.match(r'[가-힣]', b):
        fa = re.search(r'[가-힣]+$', a).group(); fb = re.match(r'[가-힣]+', b).group()
        C = corpus(); jn = C.count(fa + fb); spn = C.count(fa + ' ' + fb)
        if jn != spn and max(jn, spn) >= 1:
            sep = '' if jn > spn else ' '; JLOG.append(('book', jn, spn, a[-15:], b[:15], sep))
        else:
            if KIWI is None:
                from kiwipiepy import Kiwi
                KIWI = Kiwi()
            sc = lambda x: KIWI.analyze(x)[0][1]
            tail = re.sub(r'\[\^[^\]]*\]', '', a)[-20:]; head = b[:20]
            d = sc(tail + head) - sc(tail + ' ' + head)
            if abs(d) <= 1:                                     # 점수로 가리기 어려우면 kiwi 띄어쓰기로
                sp = KIWI.space(tail + head, reset_whitespace=False); k = 0; ia = len(tail.replace(' ', ''))
                for i, ch in enumerate(sp):
                    if ch != ' ': k += 1
                    if k == ia: d = -1 if (i + 1 < len(sp) and sp[i + 1] == ' ') else 1; break
            sep = '' if d > 0 else ' '
            JLOG.append(('kiwi', round(d, 2), 0, a[-15:], b[:15], sep))
    else: sep = ''
    return a + sep + b


def body():
    state = dict(notes=False, last=None)  # last: (쪽, 문단 index) 이어 붙일 문단
    pend = None  # 각주 이어 쓰기
    for n in range(11, 305):
        L = lines(n)
        L = [r for r in L if r['y0'] < 540]
        rule = fnrule(n)
        main = [r for r in L if rule is None or r['y0'] < rule]
        foot = [r for r in L if rule is not None and r['y0'] > rule]
        P = pages.setdefault(n, [])
        bodyl = [r for r in main if 10.5 < r['size'] < 11.5 and not r['mag']] or main
        base = min(r['x0'] for r in bodyl) if bodyl else 80
        R = max(r['x1'] for r in bodyl) if bodyl else 364
        i = 0
        prev = None
        # 장 첫머리
        if main and main[0]['y0'] < 120 and (main[0]['mag'] and re.fullmatch(r'제\s*\d+\s*장', main[0]['plain'].strip()) or main[0]['size'] > 12.8):
            if main[0]['mag'] and re.fullmatch(r'제\s*\d+\s*장', main[0]['plain'].strip()):
                no = main[0]['plain'].strip().replace(' ', ''); i = 1
            else: no = ''
            tl = []
            while i < len(main) and main[i]['size'] > 12.8 and main[i]['y0'] < 160:
                tl.append(main[i]['t'].strip()); i += 1
            title = (no + ' ' if no else '') + ' '.join(tl)
            chapters.append((title, n, 0, None))
            P.append('## ' + title)
            state['notes'] = False; state['last'] = None; pend = None
            state['gloss'] = title == '용어집'
        rest = main[i:]

        def openq():   # 지금 문단이 “ 로 열려 아직 닫히지 않았으면 인용 안의 줄
            if state['last'] is None: return False
            q = pages[state['last'][0]][state['last'][1]]
            return q.count('“') > q.count('”')
        for ri, r in enumerate(rest):
            nx = rest[ri + 1] if ri + 1 < len(rest) else None
            t = r['t']
            ts = t.strip()
            if ts == '주해(註解)':
                P.append('## 주해(註解)'); state['notes'] = True; state['last'] = None; prev = r; continue
            if r['mag'] and r['size'] < 12.8:
                h = re.sub(r'^＿\s*', '', ts)
                P.append('## ' + h); subs.append((h, n, len(P) - 1)); state['last'] = None; prev = r; continue
            if state['notes']:
                m = re.match(r'<주해\s*(\d+)>\s*(.*)$', ts)
                if m:
                    state['nitem'] = False
                    P.append(f'[^주해{m.group(1)}]: ' + re.sub(r'^\s*<주해\s*\d+>\s*', '', t)); state['lastfull'] = full(r, 367); state['last'] = (n, len(P) - 1); prev = r; continue
                tgt = state['last']
                if tgt is None: log['주해 앞 글 ' + ts[:20]] += 1; P.append(ts); state['last'] = (n, len(P) - 1); prev = r; continue
                pn, pi = tgt
                s = pages[pn][pi]
                pf = full(prev, 367) if prev is not None else state.get('lastfull', True)
                item = re.match(r'(\(\d+\)|\d+\.\s|[①-⑳])', ts)
                if item: brk = True; state['nitem'] = True
                elif state.get('nitem') and r['x0'] < 120: brk = True; state['nitem'] = False  # 매달린 들여쓰기(125pt) 가 끝나면 새 줄
                else: brk = not pf
                if re.fullmatch(r'\[\^[^\]]+\]:\s*', s): s = s.rstrip() + ' ' + t.strip()   # 번호 줄 뒤 글이 다음 줄에서 시작
                else: s = s.rstrip() + '\n' + t.strip() if brk else join(s, t)
                pages[pn][pi] = s; prev = r; state['lastfull'] = full(r, 367); continue
            # 오른쪽 맞춤 줄(날짜·서명)
            if not state['notes'] and r['x0'] > base + 120 and full(r, R):
                P.append('>> ' + ts); state['last'] = (n, len(P) - 1); log['오른쪽 맞춤 ' + ts[:15]] += 1; prev = r; state['lastfull'] = False; continue
            # 보통 문단
            if state.get('gloss'):   # 용어집: 낱말마다 첫 줄·이어지는 줄이 같은 자리 — 앞 줄이 끝까지 찼으면 이어짐
                pf = full(prev, R) if prev is not None else state.get('lastfull', False)
                pt = prev['t'].rstrip() if prev is not None else ''
                newp = (not pf or state['last'] is None or re.match(r'(\(\d+\)|\d+\.)', ts) and r['x0'] < 90
                        or pt.endswith(')') and re.match(r'[A-Z0-9―]', ts))   # 한문 풀이 ')' 가 줄 끝에 닿은 것은 낱말 끝
            else:
                # 문단 사이는 한 줄을 비움(줄 간격 40pt) — 빈 줄 없이 들여 쓴 줄(20pt)은 게송·목록 줄이라 같은 문단 안 줄 바꿈
                if prev is None:
                    newp = state['last'] is None or r['x0'] > base + 5
                    if newp and state['last'] is not None:   # 쪽을 넘어 이어지는 인용 게송(“ 로 열고 아직 ” 로 닫지 않음)
                        q = pages[state['last'][0]][state['last'][1]]
                        if q.startswith('“') and q.count('“') > q.count('”'): newp = False
                else:
                    newp = state['last'] is None or r['y0'] - prev['y0'] > 30
                    # 빈 줄 없이 들여 쓴 줄이라도 끝까지 차서 다음 줄로 이어지면 새 문단의 첫 줄(9장 첫머리 등)
                    if not newp and r['x0'] > base + 5 and not full(prev, R) and full(r, R) and nx is not None and nx['x0'] <= base + 5 and nx['y0'] - r['y0'] < 30 and not re.match(r'(\(\d+\)|\d+[.)])\s', ts) and not openq(): newp = True; log['빈 줄 없는 새 문단 ' + str(n) + ' ' + ts[:12]] += 1
            if prev is None and state['last'] is not None and r['x0'] <= base + 5 and not state.get('gloss'):
                newp = False
            if newp:
                P.append(t.lstrip()); state['last'] = (n, len(P) - 1)
            else:
                pn, pi = state['last']
                s = pages[pn][pi]
                pfull = full(prev, R) if prev is not None else state.get('lastfull', True)
                if pfull: s = join(s, t)
                else: s = s.rstrip() + '\n' + t.strip()
                pages[pn][pi] = s
            prev = r
            state['lastfull'] = full(r, R)
        # 쪽 아래 각주
        for r in foot:
            ts = r['t'].strip()
            m = re.match(r'(\d+)\)\s*(.*)$', ts)
            if m and r['size'] > 8:
                P.append(f'[^{m.group(1)}]: ' + re.sub(r'^\s*\d+\)\s*', '', r['t'])); pend = (n, len(P) - 1)
            else:
                pn, pi = pend; s = pages[pn][pi]
                pages[pn][pi] = join(s, r['t'])
        # 각주를 쪽 끝에 — 문단 사이에 끼면 안 되므로 그대로 둠
    return


P0 = front()
body()

# 각 문단 끝 빈칸 정리·교정
def clean(s):
    s = re.sub(r'[ \t]+\n', '\n', s).rstrip()
    s = s.replace('｜', '|')
    s = s.replace('氵昆', '混')   # 124쪽: 글꼴에 없는 '混' 을 '氵'+'昆' 두 조각으로 겹쳐 찍음 — 인쇄된 모양은 '混' 한 글자
    for a, b in FIXES: s = s.replace(a, b)
    return s


order = []
for n, (title, paras, _) in sorted(P0.items()):
    order.append((n, title, paras))
body_parts = []
toc = []
seq = 0
def addpage(name, paras, chapter=None):
    global seq
    seq += 1
    body_parts.append(f'=== {name} ===' if name else '=== ===')
    body_parts.extend(clean(x) for x in paras if clean(x))
    if chapter: toc.append(dict(title=chapter, page=seq, sub=False))
    return seq

addpage('', P0[1][1], '옮긴이·주해자 소개')
addpage('', P0[2][1], '판권지')
addpage('', P0[3][1], '속표지')
addpage('', P0[4][1], '원서 판권')
addpage('', P0[5][1], '모곡 사야도')
# 6~7쪽 분류표는 한 장으로 — 쪽 표시는 6·7
t67 = table67()
k = next(i for i, x in enumerate(t67) if x.startswith('5. '))
addpage('', t67[:k], TABLE_TITLE)   # 6~10쪽은 쪽 번호가 인쇄되지 않았고 첫 번호(11쪽) 앞이라 이름 없이
addpage('', t67[k:])
_c8 = lambda x: re.sub(r'[\s:^+＋]', '', x)
assert _c8(''.join(P8)) == ''.join(sorted(_c8(''.join(r['t'] for r in lines(8))))) or sorted(_c8(''.join(P8))) == sorted(_c8(''.join(r['t'] for r in lines(8)))), '8쪽 글자'
addpage('', P8, '12연기법(緣起法)')
addpage('', toc_pages(), '차례')
chmap = {n: t for t, n, _, _ in chapters}
for n in range(11, 305):
    ps = pages.get(n, [])
    s = addpage(f'{n}쪽', ps, None)
    if n in chmap: toc.append(dict(title=chmap[n], page=s, sub=False))
    for h, hn, j in subs:
        if hn == n:
            e = dict(title=re.sub(r'\[\^[^\]]+\]', '', h), page=s, sub=True)
            if j > 0: e['at'] = h.split('[^')[0][:20]
            toc.append(e)
toc.sort(key=lambda e: (e['page'], e.get('sub'), ))
body = '\n\n'.join(body_parts) + '\n'
out = os.path.join(REPO, 'content/texts', BK + '.json')
json.dump({'book': BK, 'edition': ED, 'toc': toc, 'images': [], 'body': body}, open(out, 'w'), ensure_ascii=False, indent=1)
print('장', len(chapters), '소제목', len(subs), '→', out)
for k, v in sorted(log.items()): print(' ', k, v)
with open('/tmp/d46/joinlog.tsv', 'w') as f:
    for x in JLOG: f.write('\t'.join(map(str, x)) + '\n')
print('  줄 이음(빈칸 글자 없음)', len(JLOG), '띄움', sum(1 for x in JLOG if x[-1] == ' '))
