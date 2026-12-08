"""『초보자를 위한 아나빠나사띠 수행 안내서』(DL-0066, 빅쿠 레와따 지음, 빅쿠 삿담마사라 번역, 망갈라 위하라 2023) 글로 읽기 본문.
PDF 46쪽(Acrobat Distiller, 46판형 360×533pt)에 글자층이 없어(글꼴을 모두 윤곽선으로 바꾼 '아웃라인' 파일) 쪽 그림(300dpi)을 보며 옮겨 적은 원고
tools/dl0066/body.md ('<<< PDF쪽 >>>' 으로 쪽을 나눔)를 모음. PDF 쪽 = 인쇄 쪽(쪽 아래 '- 9 -').
쓰는 법: python3 tools/build_dl0066.py → content/texts/DL-0066.json  (원고를 고치고 다시 돌림)
넣지 않은 것: PDF 1 앞표지, 2·4·8 빈 쪽, 46 뒤표지, 쪽 위 머리글('아나빠나사띠 수행 안내서 / 빅쿠 레와따')·쪽 번호.
쪽 이름: 9~44쪽은 인쇄 번호, 앞쪽(3 속표지·5 예경문·6~7 차례)과 45 판권 쪽은 번호가 없어 이름 없이.
"""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'dl0066', 'body.md'), encoding='utf-8').read()
parts = re.split(r'^<<< (\d+) >>>\s*$', src, flags=re.M)[1:]
pages = [(int(parts[i]), parts[i + 1].strip()) for i in range(0, len(parts), 2)]
lab = lambda n: f'{n}쪽' if 9 <= n <= 44 else ''
body = '\n\n'.join(f'=== {lab(n)} ===\n\n{t}' if lab(n) else f'=== ===\n\n{t}' for n, t in pages)
order = [n for n, _ in pages]
TOC = [('속표지', 3), ('예경문', 5), ('내용', 6), ('우리는 왜 명상을 하는가?', 9),
       ('초보자를 위한 아-나-빠-나사띠(Ānāpānasati)명상', 17),
       ('법보시 찬탄 게송 / 법보시 동참자 명단', 43), ('발원 / 공덕 회향', 44), ('판권지', 45)]
toc = []
for t, p in TOC:
    toc.append({'title': t, 'page': order.index(p) + 1, 'sub': False})
    if p == 17:  # 본문 번호 절(## N. …)은 아랫단계
        for q, (n, txt) in enumerate(pages):
            if n < 17 or n > 42: continue
            for k, para in enumerate(txt.split('\n\n')):
                m = re.match(r'## (\d\. .+)$', para)
                if m:
                    e = {'title': m.group(1), 'page': q + 1, 'sub': True}
                    if k: e['at'] = m.group(1)
                    toc.append(e)
imgs = [{'image': m, 'caption': ''} for m in re.findall(r'!\[[^\]]*\]\((/uploads/[^)]+)\)', body)]
out = {'book': 'DL-0066', 'edition': '초판', 'toc': toc, 'images': imgs, 'body': body}
json.dump(out, open(os.path.join(HERE, '..', 'content', 'texts', 'DL-0066.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('쪽', len(pages), '목차', len(toc), '글자', len(body))
