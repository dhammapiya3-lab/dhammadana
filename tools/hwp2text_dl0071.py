#!/usr/bin/env python3
"""DL-0071 『붓다의 열두 불선한 과보』 온라인으로 읽기 본문 만들기.

쓰는 법:  python3 tools/hwp2text_dl0071.py <데이지 교정 한글 파일> [--write]

저본 (운영자 결정, 2026-12-14): 성북점자도서관이 만든 데이지 입력 파일에
담마다야다 반떼가 교정을 색으로 표시한 한글 파일
'붓다의_열두_불선한_과보데이지파일용_-_담마다야다_반떼_교정_표시.hwp'.
쪽은 그 파일의 쪽 표시(@@p1 … @@p231 — 인쇄본 PDF 쪽 번호와 같음).

조판 규칙
- 데이지 머리 정보(서명·저자·발행처·제작일·제작기관·저작권 고지·입력봉사자),
  표지·앞날개·뒷날개·뒤표지는 넣지 않음(@@p1 앞과 @@[뒷날개 뒤).
- @@pN → '=== N쪽 ===', '빈 면'·'각주 면'은 쪽 표시만.
- 1쪽 속표지: 책 제목 ^^, 나머지 줄 ::.
- '_일러두기_' → '## 일러두기', @@[목차 → '## 목차' + 차례 %% 줄.
- @@[N. … 과보 · @@[우 레와따 반떼에 대하여 → '## 제목'. @@[판권지 는 글로 넣지 않음
  (인쇄본에 '판권지'라는 글이 없음 — 장 이름으로만).
- 데이지 줄 하나 = 문단 하나. [인용]…[인용 끝] 줄은 '++ '(들여 쓴 묶음).
- [각주N] → [^N], '[각주N] 풀이' 줄 → '[^N]: 풀이'(그 번호가 있는 쪽 끝으로),
  풀이 뒤 줄이 [각주 끝]으로 끝나면 같은 각주에 이어 붙임(각주 26).
- 226~228쪽(회향·법보시 공덕)은 인쇄본처럼 가운데 맞춤 ::, 226·227쪽 머리는 ## 제목.
- 인쇄본 PDF 기준 (운영자 결정, 2026-12-14 'PDF가 더 최신판일 거야 PDF 기준으로 맞춰줘'):
  색 표시 없이 인쇄본과 다른 곳은 인쇄본대로 — tools/dl0071_pdf_fixes.json
  ({line: 데이지 줄 번호(1부터), old: 그 줄 글, new: 바꿀 글(\n 이면 줄을 나눔)}).
  담마다야다 반떼가 색으로 표시한 교정은 그대로 둠. 인쇄본 오자로 보이는 곳
  (쩨따와나·보디삿다·'보는가??'·각주 37 '봉사는'·각주 62 'Mantān')은 운영자께 여쭘.
- 그 밖의 글자는 데이지 파일 그대로. 바꾸는 것은 표시뿐이고, 한컴 글꼴 전용 글자
  U+F09E(가운뎃점 그림 글자, '계정혜')는 '·'로.
"""
import json, re, subprocess, sys

ID = 'DL-0071'
ED = '초판'

FIXES = 'tools/dl0071_pdf_fixes.json'

def lines_of(path):
    t = subprocess.run(['hwp5txt', path], capture_output=True, text=True, check=True).stdout
    L = [l.rstrip() for l in t.split('\n')]
    for f in json.load(open(FIXES)):
        i = f['line'] - 1
        if L[i] != f['old'].rstrip():
            sys.exit(f'인쇄본 고침 목록 {f["line"]}째 줄이 데이지 파일과 다름: {L[i][:60]}')
        L[i] = f['new']
    return '\n'.join(L).split('\n')

def convert(path):
    L = lines_of(path)
    pages = []          # [(page_no, [paras], [fn defs])]
    cur = None; inq = False; lastfn = None
    for raw in L:
        l = raw.strip()
        if not l: continue
        m = re.match(r'@@p(\d+)$', l)
        if m:
            cur = [int(m.group(1)), [], []]; pages.append(cur); lastfn = None
            continue
        if l.startswith('@@[뒷날개'): break
        if cur is None: continue
        l = l.replace('', '·')
        # 각주 풀이
        fm = re.match(r'\[각주(\d+)\]\s*(.*)$', l)
        if fm:
            body = fm.group(2).replace('[각주 끝]', '').strip()
            body = re.sub(r'\[각주(\d+)\]', r'[^\1]', body)
            cur[2].append([fm.group(1), body]); lastfn = cur[2][-1]
            continue
        if lastfn is not None and l.endswith('[각주 끝]'):
            lastfn[1] += ' ' + l.replace('[각주 끝]', '').strip()
            continue
        lastfn = None
        if l in ('빈 면', '각주 면'): continue
        if l.startswith('@@['):
            h = l[3:].strip()
            if h == '판권지': continue
            cur[1].append('## ' + ('목차' if h == '목차' else h)); continue
        if l == '_일러두기_':
            cur[1].append('## 일러두기'); continue
        q = False
        if l.startswith('[인용'):
            inq = True; l = re.sub(r'^\[인용 ?\]', '', l)
        if inq:
            q = True
            if l.endswith('[인용 끝]'):
                l = l[:-len('[인용 끝]')]; inq = False
        l = re.sub(r'\[각주(\d+)\]', r'[^\1]', l).strip()
        cur[1].append(('++ ' if q else '') + l)
    # 151→152쪽 인용 묶음 안에서 갈라진 낱말 '열등|한' — join_pagewords 는 '++ ' 로 시작하는 문단을
    # 다루지 못하므로 여기서 앞 쪽에 붙임(글자는 그대로, 쪽 경계 자리만)
    for k in range(1, len(pages)):
        if pages[k][0] == 152 and pages[k][1][0].startswith('++ 한 성향을'):
            pages[k-1][1][-1] += '한'; pages[k][1][0] = '++ ' + pages[k][1][0][len('++ 한 '):]
    return pages

def layout(pages):
    out = []
    for no, paras, fns in pages:
        ps = list(paras)
        if no == 1:
            ps = [(f'^^ {p}' if p == '붓다의 열두 불선한 과보' else f':: {p}') for p in ps]
        if no == 4:   # 차례
            ps = [ps[0]] + ['%% ' + '\n'.join(re.sub(r'\s+(\d+)$', r' | \1', p) for p in ps[1:])]
        if no in (226, 227, 228):
            nps = []
            for p in ps:
                if no == 226 and p == '공덕을 나누겠습니다.': nps.append('## ' + p)
                elif no == 227 and p == '법보시 공덕': nps.append('## ' + p)
                else: nps.append(':: ' + p)
            ps = nps
        out.append(f'=== {no}쪽 ===')
        out += ps
        out += [f'[^{n}]: {b}' for n, b in fns]
    return '\n\n'.join(out) + '\n'

TOC = [('속표지', 1), ('일러두기', 3), ('목차', 4)] + [
    (t, p) for t, p in [('1. 첫 번째 과보', 6), ('2. 두 번째 과보', 25), ('3. 세 번째 과보', 36),
                        ('4. 네 번째 과보', 59), ('5. 다섯 번째 과보', 67), ('6. 여섯 번째 과보', 80),
                        ('7. 일곱 번째 과보', 136), ('8. 여덟 번째 과보', 175), ('9. 아홉 번째 과보', 178),
                        ('10. 열 번째 과보', 181), ('11. 열한 번째 과보', 218), ('12. 열두 번째 과보', 220)]
] + [('공덕을 나누겠습니다', 226), ('법보시 공덕', 227), ('우 레와따 반떼에 대하여', 229), ('판권지', 231)]

def main():
    src = sys.argv[1]
    pages = convert(src)
    nos = [p[0] for p in pages]
    assert nos == list(range(1, 232)), nos[:5]
    body = layout(pages)
    # 쪽 순번 = 쪽 번호 (1~231 모두 쪽 표시)
    toc = [{'title': t, 'page': p, 'sub': False} for t, p in TOC]
    data = {'book': ID, 'edition': ED, 'toc': toc, 'images': [], 'body': body}
    # 글자 대조: 표시를 빼면 데이지 파일 글자와 같은지
    def chars(s): return re.sub(r'\s', '', s)
    src_txt = ''.join(l for p in pages for l in p[1]) + ''.join(b for p in pages for _, b in p[2])
    print('문단', sum(len(p[1]) for p in pages), '각주', sum(len(p[2]) for p in pages))
    if '--write' in sys.argv:
        json.dump(data, open(f'content/texts/{ID}.json', 'w'), ensure_ascii=False, indent=1)
        print('썼음', f'content/texts/{ID}.json')
    else:
        print(body[:1500])

if __name__ == '__main__':
    main()
