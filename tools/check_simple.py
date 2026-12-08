"""단순 화면(시각장애인용 모드) 전체 훑기 — 모든 책의 단순 화면 책 폴더와 장 글 화면을 차례로 열어 봅니다.

책마다 확인하는 것:
  ① 자바스크립트 오류 (책 폴더·장 목록·장 글 화면)
  ② 빈 장 (글도 그림도 없는 장 글 화면)
  ③ 이름 없는 그림·단추·링크 (화면 낭독기가 '단추'라고만 읽게 되는 것)
  ④ 화면에 보이는 꾸밈 표시 (**, §§, [^, ===, 줄 앞 ^^ ++ >> :: %% || 등 — 글로 보이면 안 되는 것)
  ⑤ 장마다 각주 몇 개(기본 3개)를 열어 — 커서가 각주 내용으로 가는지, 풀이가 있는지, Esc 로 닫으면 누른 번호로 돌아오는지
  ⑥ 책마다 쪽 몇 곳(기본 7곳)을 '📄 쪽으로 가기'로 — 커서가 그 쪽(쪽 표시·그 쪽 문단·장 제목)에 가는지
  ⑦ axe-core 접근성 검사 (책 폴더·장 목록·첫 장 글 화면 — 찾으면 위반 이름과 개수)

쓰는 법:  npm run build  →  (cd dist && python3 -m http.server 4399 &)  →  python3 tools/check_simple.py [DL-0016 …]
  아무 책도 주지 않으면 글로 읽기가 있는 모든 책. 문제가 있으면 끝에 목록이 나오고 종료 코드 1.
  --fn N     장마다 열어 볼 각주 수 (기본 3, 0 이면 각주 검사 안 함)
  --pages N  책마다 '쪽으로 가기' 할 쪽 수 (기본 7)
  --no-axe   axe 검사를 하지 않음 (axe-core 가 없으면 저절로 건너뜀)
  --mobile   휴대폰 크기(390×844)로
  DD_BASE=주소  다른 주소(예: 미리보기)로 검사.  AXE_JS=axe.min.js 경로 (없으면 node_modules·~/axe 에서 찾음)
"""
import sys, re, json, glob, os

from playwright.sync_api import sync_playwright

BASE = os.environ.get('DD_BASE', 'http://localhost:4399')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')

args = sys.argv[1:]
def opt(name, default):
    if name in args:
        i = args.index(name); v = args[i + 1]; del args[i:i + 2]; return int(v)
    return default
NFN = opt('--fn', 3); NPG = opt('--pages', 7)
NOAXE = '--no-axe' in args; MOBILE = '--mobile' in args
args = [a for a in args if a not in ('--no-axe', '--mobile')]
ids = args or sorted(os.path.basename(f)[:-5] for f in glob.glob(os.path.join(ROOT, 'content', 'texts', 'DL-*.json')))

AXE = None
if not NOAXE:
    for c in [os.environ.get('AXE_JS', ''), os.path.join(ROOT, 'node_modules', 'axe-core', 'axe.min.js'),
              os.path.expanduser('~/axe/node_modules/axe-core/axe.min.js'), '/home/claude/axe/node_modules/axe-core/axe.min.js']:
        if c and os.path.exists(c): AXE = open(c, encoding='utf-8').read(); break
    if not AXE: print('※ axe-core 를 찾지 못해 ⑦ 접근성 검사는 건너뜁니다 (npm i axe-core 또는 AXE_JS=경로)')

# 화면 글(innerText)에 남으면 안 되는 꾸밈 표시 (** 는 글자에 붙은 것만 — 인쇄된 별 구분선 ****** 은 뺌)
MARKS = [
    (re.compile(r'\*\*[^\s*]|[^\s*]\*\*'), '**'), (re.compile(r'§§'), '§§'), (re.compile(r'\[\^'), '[^'),
    (re.compile(r'^=== .* ===$', re.M), '=== 쪽 표시'), (re.compile(r'°°|@@|\{\{|\}\}'), '°° @@ {{ }}'),
    (re.compile(r'^(\^\^|\+\+|>>|::|%%|\|\|) ', re.M), '줄 앞 꾸밈'), (re.compile(r'!\[[^\]]*\]\('), '![그림]('),
]
# 인쇄본에 그대로 있는 글(꾸밈 표시가 아님) — 검사 전에 빼고 봄. 새로 찾으면 인쇄본으로 확인한 뒤 여기 더함
PRINTED = {
    'DL-0026': ['(***선원)', '(*** 선원)', '불기 **년'],  # 법회 의식문 '이곳 (***선원)에' — 선원 이름을 넣는 빈칸
    'DL-0027': ['(*** 선원)'],     # 같은 뜻
    'DL-0034': ['§§16~18'],        # 「사문과경」 문단 번호
}

# 이름 없는 것 찾기 — 화면 낭독기가 이름으로 읽을 글이 없는 그림·단추·링크
NONAME_JS = r"""(root) => {
  const R = document.querySelector(root); if (!R) return [];
  const hidden = e => e.closest('[aria-hidden="true"],[hidden]') || !e.getClientRects().length;
  const name = e => ((e.getAttribute('aria-label') || '') + (e.getAttribute('aria-labelledby') ? 'x' : '') + (e.getAttribute('title') || '') + (e.textContent || '') + [...e.querySelectorAll('img[alt]')].map(i => i.alt).join('')).trim();
  const out = [];
  R.querySelectorAll('img').forEach(i => { if (!hidden(i) && !i.hasAttribute('alt')) out.push('그림 alt 없음: ' + (i.getAttribute('src') || '').slice(-60)); });
  R.querySelectorAll('button,a[href],[role=button],[role=option],[role=link]').forEach(e => { if (!hidden(e) && !name(e)) out.push('이름 없는 ' + e.tagName.toLowerCase() + (e.className ? '.' + String(e.className).split(' ')[0] : '')); });
  return out;
}"""

def labels_of(bid):
    p = os.path.join(ROOT, 'dist', 'texts', bid + '.json')
    if not os.path.exists(p): return []
    return [str(x.get('label') or '').strip() for x in json.load(open(p, encoding='utf-8'))['pages']]

bad = []
def B(bid, where, what): bad.append((bid, where, what)); print(f'  ✗ {where}: {what}')

def axe(pg, bid, where):
    if not AXE: return
    try:
        pg.add_script_tag(content=AXE)
        r = pg.evaluate("async () => (await axe.run(document, {resultTypes:['violations']})).violations.map(v => v.id + ' ' + v.nodes.length)")
    except Exception as e:
        r = ['axe 실행 실패 ' + str(e)[:80]]
    for v in r: B(bid, where, 'axe ' + v)

total_ch = total_fn = total_pg = 0
with sync_playwright() as p:
    br = p.chromium.launch()
    vp = {'width': 390, 'height': 844} if MOBILE else {'width': 1280, 'height': 900}
    for bid in ids:
        ctx = br.new_context(viewport=vp, is_mobile=MOBILE, has_touch=MOBILE)
        ctx.add_init_script("try{localStorage.setItem('dd-ui','simple');localStorage.setItem('dd-notrack','true');localStorage.setItem('dd-tts',JSON.stringify({keySay:false}))}catch(e){}")
        pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:150]))
        def flush(where):
            while errs: B(bid, where, 'JS 오류 ' + errs.pop(0))
        # 책 폴더
        r = pg.goto(f'{BASE}/simple/book/{bid}/')
        if not r or r.status != 200: print(f'{bid}: 단순 화면 책 폴더 없음 — 숨긴 책이거나 글로 읽기가 꺼진 책(건너뜀)'); ctx.close(); continue
        pg.wait_for_load_state('load'); pg.wait_for_timeout(300)
        print(f'{bid}: {pg.title()}')
        if not pg.query_selector('.s-list li'): B(bid, '책 폴더', '목록 줄이 없음')
        for m in pg.evaluate(NONAME_JS, 'main'): B(bid, '책 폴더', m)
        flush('책 폴더'); axe(pg, bid, '책 폴더')
        # 장 목록
        pg.goto(f'{BASE}/simple/book/{bid}/read/')
        try: pg.wait_for_selector('#sRead .s-list li', timeout=15000)
        except Exception: B(bid, '장 목록', '장 목록이 그려지지 않음'); flush('장 목록'); ctx.close(); continue
        nch = pg.evaluate("document.querySelectorAll('#sRead .s-list li.k-ch').length")  # 장 줄만 (▲ 위로·이어 읽기 줄은 뺌)
        flush('장 목록'); axe(pg, bid, '장 목록')
        # 장 글 화면 — 첫 장을 열고 '다음 장' 단추로 차례로(페이지를 새로 열지 않음, 실제 이용과 같게)
        pg.goto(f'{BASE}/simple/book/{bid}/read/?c=1')
        try: pg.wait_for_selector('#sRead .s-text', timeout=15000)
        except Exception: B(bid, '1장', '장 글이 그려지지 않음'); flush('1장'); ctx.close(); continue
        pg.wait_for_timeout(300); axe(pg, bid, '첫 장 글')
        for ci in range(1, nch + 1):
            where = f'{ci}장 「' + pg.evaluate("(document.querySelector('.s-h1')||{}).textContent||''").strip()[:24] + '」'
            st = pg.evaluate("""() => { const t = document.querySelector('#sRead .s-text'); if (!t) return null;
                return { txt: t.innerText, img: t.querySelectorAll('img').length, tbl: t.querySelectorAll('table').length } }""")
            if st is None: B(bid, where, '장 글이 없음')
            else:
                for x in PRINTED.get(bid, []): st['txt'] = st['txt'].replace(x, '')
                if not re.sub(r'\s', '', st['txt']) and not st['img'] and not st['tbl']: B(bid, where, '빈 장')
                for rx, nm in MARKS:
                    m = rx.search(st['txt'])
                    if m:
                        s = st['txt']; a = max(0, m.start() - 20)
                        B(bid, where, f'보이는 꾸밈 표시 {nm}: …{s[a:m.end() + 20].replace(chr(10), " ⏎ ")}…')
            for m in pg.evaluate(NONAME_JS, '#sRead'): B(bid, where, m)
            # ⑤ 각주 — 장 안에서 고르게 NFN 개
            refs = pg.evaluate("[...document.querySelectorAll('#sRead sup.fn-ref')].filter(e=>e.getClientRects().length).length")
            picks = sorted({int(i * refs / NFN) for i in range(NFN)}) if refs and NFN else []
            for k in picks:
                total_fn += 1
                res = pg.evaluate("""async (k) => {
                    const s = [...document.querySelectorAll('#sRead sup.fn-ref')].filter(e=>e.getClientRects().length)[k];
                    const n = s.textContent.trim(); s.scrollIntoView({block:'center'}); s.focus(); s.click();
                    await new Promise(r => setTimeout(r, 120));
                    const pop = document.getElementById('fnPop'); if (!pop) return {n, e:'각주 창이 열리지 않음'};
                    const inPop = pop.contains(document.activeElement), body = pop.innerText.replace(/^각주\\s*\\S+\\s*✕?/, '').trim();
                    document.activeElement.dispatchEvent(new KeyboardEvent('keydown', {key:'Escape', bubbles:true}));
                    await new Promise(r => setTimeout(r, 120));
                    const closed = !document.getElementById('fnPop'), back = document.activeElement === s;
                    if (!closed) document.getElementById('fnPop').remove();
                    return {n, inPop, body: body.slice(0, 60), closed, back};
                }""", k)
                if res.get('e'): B(bid, where, f"각주 {res['n']}: {res['e']}"); continue
                if not res['inPop']: B(bid, where, f"각주 {res['n']}: 커서가 각주 내용으로 가지 않음")
                if len(res['body']) < 2: B(bid, where, f"각주 {res['n']}: 풀이 글이 비어 있음")
                elif '다른 쪽에 있습니다' in res['body'] or '찾지 못했습니다' in res['body']: B(bid, where, f"각주 {res['n']}: {res['body']}")
                if not res['closed']: B(bid, where, f"각주 {res['n']}: Esc 로 닫히지 않음")
                elif not res['back']: B(bid, where, f"각주 {res['n']}: 닫은 뒤 커서가 번호로 돌아오지 않음")
            flush(where); total_ch += 1
            if ci < nch:
                nx = pg.query_selector('.s-chnav a[data-c]:has-text("다음 장")')
                if not nx: B(bid, where, "'다음 장' 단추가 없음"); break
                nx.click(); pg.wait_for_timeout(150)
        # ⑥ 쪽으로 가기 — 숫자 쪽 이름에서 고르게 NPG 곳
        labs = labels_of(bid)
        nums = [(i + 1, l) for i, l in enumerate(labs) if re.fullmatch(r'\d+', l) and l not in [x for x in labs[:i]]]
        picks = [nums[int(i * (len(nums) - 1) / max(1, NPG - 1))] for i in range(NPG)] if len(nums) >= NPG else nums
        for n, l in dict.fromkeys(picks):
            total_pg += 1
            pg.click('#sGoPg'); pg.fill('#sPgIn', l); pg.press('#sPgIn', 'Enter'); pg.wait_for_timeout(400)
            a = pg.evaluate("""(n) => { const a = document.activeElement || {};
                return { id: a.id || '', pg: a.dataset ? (a.dataset.pg || '') : '', h1: !!(a.classList && a.classList.contains('s-h1')),
                         form: !document.getElementById('sPgForm').hidden } }""", n)
            ok = a['id'] == f'pm-{n}' or a['pg'] == str(n) or a['h1']
            if a['form']: B(bid, f'쪽으로 가기 {l}쪽', '입력 칸이 닫히지 않음(쪽을 찾지 못함?)')
            elif not ok: B(bid, f'쪽으로 가기 {l}쪽', f"커서가 그 쪽에 없음 (id={a['id']}, 쪽 순번={a['pg']}, 기대 {n})")
        flush('쪽으로 가기')
        ctx.close()
    br.close()

print(f'\n검사: 책 {len(ids)}권 · 장 {total_ch}개 · 각주 {total_fn}개 · 쪽으로 가기 {total_pg}곳' + ('' if AXE else ' (axe 건너뜀)') + (' · 휴대폰 크기' if MOBILE else ''))
if bad:
    print(f'확인할 곳 {len(bad)}개:')
    for b, w, m in bad: print(f'  {b} · {w} · {m}')
    sys.exit(1)
print('모두 통과')
