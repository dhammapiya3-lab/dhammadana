#!/usr/bin/env python3
"""미얀마어 듣기(Nilar) 원고 — 만들어진 미얀마어 읽기 화면(dist/my/read/<ID>/<장>/)의 미얀마어 본문을 차례대로 뽑는다.
   npm run build → python3 tools/my_tts_script.py <ID>   → content/my-tts/<ID>.script.json
   글자는 그대로(줄 바꿈만 빈칸으로). 읽지 않는 것: 차례(tl)·구분 줄(sep)·각주(fn)·그림·칸 이름·각주 번호, 미얀마 글자가 하나도 없는 문장(영어 원문)."""
import glob, hashlib, json, os, re, sys
from bs4 import BeautifulSoup
MY = re.compile('[\u1000-\u109f]')
LET = re.compile('[\u1000-\u103f\u1050-\u109f]')
def sents(t):
    o = []                                             # 항목 번호만 있는 조각('၁။')은 바로 뒤 문장과 함께 읽음 (2027-01-02 DL-0086)
    for x in re.split(r'(?<=။)(?![”’)\]])\s*|(?<=။[”’)\]])\s*|(?<=[a-zA-Z][.?!])\s+', t):
        if not x.strip(): continue
        if o and re.fullmatch(r'[(\[]?[၀-၉]+[)\]]?။\s*', o[-1]): o[-1] = o[-1].strip() + ' ' + x
        else: o.append(x)
    return o
def main(ID):
    chs = []; skipped = []
    for d in sorted(glob.glob(f'dist/my/read/{ID}/*/'), key=lambda p: int(p.rstrip('/').split('/')[-1])):
        n = int(d.rstrip('/').split('/')[-1]); s = BeautifulSoup(open(d + 'index.html', encoding='utf8'), 'lxml'); ps = []
        h = s.select_one('h1.ch-t'); title = ''
        if h:
            for x in h.select('small,.chn'): x.extract()
            title = ' '.join(h.get_text(' ').split())
        for b, blk in enumerate(s.select('.blk')):
            for p, x in enumerate(blk.select(':scope > .my > p, :scope > .my > h3')):
                c = set(x.get('class') or [])
                if c & {'tr-l', 'tl', 'sep', 'fn'}: continue
                for q in x.select('sup, .opg, script, style'): q.extract()
                for q in x.select('br'): q.replace_with(' ')
                t = ' '.join(x.get_text('').split()); keep = []
                for y in sents(t):
                    (keep if LET.search(y) else skipped).append(y.strip())
                if keep: ps.append({'b': b, 'p': p, **({'h': 1} if x.name == 'h3' else {}), 's': keep})
        if not ps: continue
        if MY.search(title) and re.sub(r'[\s။၊]', '', title) != re.sub(r'[\s။၊]', '', ''.join(ps[0]['s'])): ps.insert(0, {'b': -1, 'p': 0, 'h': 1, 's': [title]})
        chs.append({'n': n, 'title': title, 'chars': sum(len(y) for q in ps for y in q['s']), 'hash': hashlib.sha256(json.dumps([q['s'] for q in ps], ensure_ascii=False).encode()).hexdigest()[:16], 'ps': ps})
    os.makedirs('content/my-tts', exist_ok=True)
    json.dump({'book': ID, 'voice': 'my-MM-NilarNeural', 'ch': chs}, open(f'content/my-tts/{ID}.script.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
    for c in chs: print(c['n'], c['title'], '문단', len(c['ps']), '글자', c['chars'])
    print('모두', sum(c['chars'] for c in chs), '글자 · 읽지 않는 문장', len(skipped)); [print('  -', x) for x in skipped]
if __name__ == '__main__': main(sys.argv[1])
