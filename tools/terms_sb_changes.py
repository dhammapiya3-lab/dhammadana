"""그림책 사이트(storybooks-src 가지)·도서관 책 본문(content/texts)에서 지난 점검 뒤 바뀐 글만 뽑아 용어 사전과 견준다.
운영자 요청 2026-12-23: '번역어를 고칠 때마다 기록을 남겨뒀다가 나중에 그것만 확인'.
  python3 tools/terms_sb_changes.py <storybooks-src 저장소 폴더> [--base 커밋] [--mark]   # 그림책
  python3 tools/terms_sb_changes.py . --lib [--base 커밋] [--mark]                      # 도서관 책
- 마지막으로 본 커밋은 /mnt/project-files/term-dictionary/sb_seen.json {sb: {commit, date}, lib: {commit, date}} (없으면 --base 필수).
- 결과: ① 새로 생긴 그림책 묶음·편 ② 글이 바뀐 칸마다 바뀐 낱말(전 → 후) 가운데
  사전 표기(forms)가 사라지거나 새로 생긴 곳 ③ 그 밖의 바뀐 낱말 쌍(번역어 후보).
  표는 /mnt/project-files/term-dictionary/sb_changes/<날짜>.tsv 에 쌓는다 (책·편·쪽·전·후·커밋 날짜).
- --mark 를 주면 지금 HEAD 를 '본 것'으로 적는다(사전 반영과 상관없이, 보고를 마친 뒤).
"""
import json, re, subprocess, sys, os, io, tarfile, difflib, collections, datetime
ROOT = sys.argv[1]
SEEN = '/mnt/project-files/term-dictionary/sb_seen.json'
OUT = '/mnt/project-files/term-dictionary/sb_changes'  # 그림책·도서관 함께 (첫 칸 sb:/lib:)
TERMS = os.path.join(os.path.dirname(__file__), '..', 'content', 'terms.json')
args = sys.argv[2:]
LIB = '--lib' in args
KEY = 'lib' if LIB else 'sb'
seen = json.load(open(SEEN)) if os.path.exists(SEEN) else {}
if 'commit' in seen: seen = {'sb': seen}
base = args[args.index('--base') + 1] if '--base' in args else seen[KEY]['commit']
git = lambda *a: subprocess.run(['git', '-C', ROOT, *a], capture_output=True, text=True, check=True).stdout
head = git('rev-parse', 'HEAD').strip()

def boxes(ref, path):
    if LIB:
        try: b = json.loads(git('show', f'{ref}:{path}')).get('body') or ''
        except Exception: return []
        return [(n, i, t) for n, pg in re.findall(r'=== ([^=]*?) ===\n(.*?)(?=\n=== |\Z)', b, re.S) for i, t in enumerate(pg.split('\n\n'))]
    try: d = json.loads(git('show', f'{ref}:{path}'))
    except Exception: return []
    if path.startswith('ko/') and isinstance(d, list):
        return [(pi, bi, b.get('ko') or '') for pi, pg in enumerate(d) if isinstance(pg, dict) for bi, b in enumerate(pg.get('boxes') or [])]
    if path.startswith('new/') and path.endswith('captions.json') and isinstance(d, dict):
        return [(k, 0, v) for k, v in d.items() if isinstance(v, str)]
    return []

st = git('diff', '--name-status', base, head, '--', *(['content/texts'] if LIB else ['ko', 'new'])).split('\n')
files = [(l.split('\t')[0][0], l.split('\t')[-1]) for l in st if l.strip()]
files = [(s, p) for s, p in files if p.endswith('.json') and (LIB or ('-en' not in p and (p.startswith('ko/') or p.endswith('captions.json'))))]
L = json.load(open(TERMS))
own = collections.defaultdict(set)
for e in L:
    for f in e.get('forms') or []:
        if len(f) > 1: own[f].add(e['id'])
FORMS = sorted(own, key=len, reverse=True)
def formsin(t): return {f for f in FORMS if f in t}
basedirs = set() if LIB else {p.split('/')[0] + '/' + p.split('/')[1] for p in git('ls-tree', '-r', '--name-only', base, '--', 'ko', 'new').split('\n') if p.count('/') >= 2}
newb = sorted({p.split('/')[0] + '/' + p.split('/')[1] for s, p in files if s == 'A'} - basedirs)
rows = []; termrows = []
tok = lambda s: re.findall(r'[가-힣A-Za-zÀ-ž0-9]+|\S', s)
for s, p in files:
    if s != 'M': continue
    old = {(a, b): t for a, b, t in boxes(base, p)}; new = {(a, b): t for a, b, t in boxes(head, p)}
    for k in new:
        o, n = old.get(k, ''), new[k]
        if o == n or not o: continue
        a, b = tok(o), tok(n)
        for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
            if op != 'replace': continue
            ow, nw = ' '.join(a[i1:i2]), ' '.join(b[j1:j2])
            if not re.search('[가-힣]', ow + nw): continue
            r = ((p.split('/')[-1][:-5], '', str(k[0])) if LIB else (p.split('/')[1], p.split('/')[2], str(k[0]))) + (ow, nw)
            rows.append(r)
            lost = formsin(o) - formsin(n); gain = formsin(n) - formsin(o)
            if lost or gain: termrows.append(r + (' '.join(sorted(lost)), ' '.join(sorted(gain))))
termrows = list(dict.fromkeys(termrows))
day = datetime.date.today().isoformat()
os.makedirs(OUT, exist_ok=True)
with open(f'{OUT}/{day}.tsv', 'a') as f:
    for r in termrows: f.write('\t'.join((KEY + ':용어',) + r + (base[:8], head[:8])) + '\n')
    for r in dict.fromkeys(rows):
        if r not in {t[:5] for t in termrows}: f.write('\t'.join((KEY + ':낱말',) + r + ('', '', base[:8], head[:8])) + '\n')
print(f'기준 {base[:8]} → {head[:8]}  바뀐 파일 {len(files)} (새 파일 {sum(1 for s,_ in files if s=="A")})')
print('새 묶음:', ', '.join(newb) or '없음')
print('새 편(파일):', collections.Counter(p.split('/')[-1 if LIB else 1] for s, p in files if s == 'A').most_common())
print(f'사전 표기가 사라지거나 생긴 곳 {len(termrows)}, 그 밖의 바뀐 낱말 {len(set(rows)) - len(termrows)} → {OUT}/{day}.tsv')
for r in termrows[:80]: print(' ', r)
if '--mark' in args:
    seen[KEY] = {'commit': head, 'date': datetime.datetime.utcnow().isoformat() + 'Z'}
    json.dump(seen, open(SEEN, 'w'), indent=1)
    print('본 것으로 적음:', head[:8])
