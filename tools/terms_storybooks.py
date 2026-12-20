#!/usr/bin/env python3
"""그림책 사이트(storybooks.dhammadana.kr)에도 나오는 용어 찾기 — content/terms-sb.json 을 만든다.

운영자 결정 (2026-12-21): 그림책 사이트를 책 한 권처럼 보되, 도서관 책 횟수와 섞지 않고
용어 카드에 '그림책 사이트에도 나옴'만 보인다. 숫자는 보통 낱말을 가려낸 뒤에 보인다.

보통 낱말이 섞이지 않게 (덜 잡히는 쪽은 괜찮지만 잘못 잡히면 안 됨):
  - 표기가 그 용어의 빠알리 소리(say, 빈칸 빼고 두 글자 넘게)를 담은 것만 센다
    — 아난다·바라나시·빠두뭇따라 ○ / 두려움(옷땁빠)·나에게(me)·갑니다(갓차미) ✕
  - 두 글자 표기는 세지 않는다(마라 ← '하지 마라', 나가 ← '나가서', 구하 ← '구하다')
  - 그 자리에서 더 긴 다른 용어 표기가 맞으면 그쪽 것으로 보고 세지 않는다(데와 ← 데와닷따)
  - 한 표기가 두 항목 넘게 걸리면(꼬살라·산자야·나라다 등) 그 표기는 세지 않는다
  - 앞 글자가 한글이면 낱말 가운데라 건너뛰고, content/terms-notnext.json 의 뒤 글자도 지킨다

글은 이 저장소의 storybooks-src 가지(ko/<묶음>/*.json 의 boxes[].ko, new/<묶음>/<편>/captions.json)에서 읽는다.
  python3 tools/terms_storybooks.py            # 결과 쓰기
  python3 tools/terms_storybooks.py --list     # 잡힌 용어 목록만 보기
"""
import io, json, re, subprocess, sys, tarfile, collections, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = lambda *p: os.path.join(ROOT, 'content', *p)
REF = 'origin/storybooks-src'

def corpus():
    subprocess.run(['git', '-C', ROOT, 'fetch', '-q', 'origin', 'storybooks-src'], check=False)
    raw = subprocess.run(['git', '-C', ROOT, 'archive', REF, 'ko', 'new'], capture_output=True, check=True).stdout
    out = collections.defaultdict(list)
    with tarfile.open(fileobj=io.BytesIO(raw)) as tf:
        for m in tf.getmembers():
            n = m.name
            if not m.isfile() or not n.endswith('.json'): continue
            parts = n.split('/')
            if len(parts) < 3 or '-en' in n: continue
            try: d = json.load(tf.extractfile(m))
            except Exception: continue
            if parts[0] == 'ko' and isinstance(d, list):
                txt = [b.get('ko') or '' for pg in d if isinstance(pg, dict) for b in pg.get('boxes') or []]
            elif parts[0] == 'new' and n.endswith('captions.json') and isinstance(d, dict):
                txt = [v for v in d.values() if isinstance(v, str)]
            else: continue
            out[parts[1]].append('\n'.join(t for t in txt if t))
    return {k: '\n'.join(v) for k, v in out.items()}

def main():
    T = json.load(open(C('terms.json')))
    NN = json.load(open(C('terms-notnext.json')))
    H = lambda c: '가' <= c <= '힣'
    nosp = lambda s: re.sub(r'\s+', '', s or '')
    owners = collections.defaultdict(set)
    for e in T:
        for f in set((e.get('forms') or []) + (e.get('tlf') or [])): owners[f].add(e['id'])
    allf = sorted(owners, key=len)
    longer = {f: [g for g in allf if len(g) > len(f) and g.startswith(f)] for f in owners}
    books = corpus()
    res = {}
    for e in T:
        say = nosp(e.get('say'))
        if len(say) < 2 or not all(H(c) for c in say): continue
        fs = [f for f in set((e.get('forms') or []) + (e.get('tlf') or [])) if say in nosp(f) and len(owners[f]) == 1 and len(nosp(f)) >= 3]
        n, bs = 0, set()
        for f in fs:
            nn = NN.get(f, [])
            for bk, t in books.items():
                for m in re.finditer(re.escape(f), t):
                    if m.start() and H(t[m.start() - 1]): continue
                    if any(t.startswith(x, m.end()) for x in nn): continue
                    if any(t.startswith(g, m.start()) for g in longer.get(f, ())): continue
                    n += 1; bs.add(bk)
        if n: res[e['id']] = {'n': n, 'b': sorted(bs)}
    if '--list' in sys.argv:
        ko = {e['id']: e.get('hd') or e['ko'] for e in T}
        for k, v in sorted(res.items(), key=lambda x: -x[1]['n']): print(f"{ko[k]}\t{k}\t{v['n']}\t{len(v['b'])}")
        print(len(res), '개', file=sys.stderr); return
    out = {'_설명': "그림책 사이트(storybooks.dhammadana.kr)에도 나오는 용어 {id: {n 횟수, b 묶음}} — tools/terms_storybooks.py 가 만듦(손으로 고치지 않음). 화면에는 '그림책 사이트에도 나옴'만 보이고 횟수는 아직 보이지 않음 (운영자 결정 2026-12-21).", **dict(sorted(res.items()))}
    json.dump(out, open(C('terms-sb.json'), 'w'), ensure_ascii=False, indent=0)
    print(f'{len(res)}개 용어 → content/terms-sb.json (묶음 {len(books)}개)')

if __name__ == '__main__': main()
