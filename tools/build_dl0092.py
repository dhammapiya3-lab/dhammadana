"""『초전법륜경 • 무아경』(DL-0092, 밍곤 삼장법사 사야도·마하시 사야도, 사문 범라 편역, 위빠싸나 2003 2판) 글로 읽기 본문.
글자가 그림인 스캔 PDF 400쪽(자동 인식 글자층은 틀린 곳이 많음)을 쪽 그림과 대조해 옮겨 적은 원고 tools/dl0092/body.md 를 모음.
'<<< 인쇄 쪽 >>>' 로 쪽을 나눔('-' 는 쪽 번호 없는 속표지, 399쪽 PDF 는 지은이 소개·판권지 두 화면).
쪽: PDF 6~126 = 인쇄 + 3, PDF 127~388 = 인쇄 + 1, PDF 389~399 = 인쇄 - 1.
받은 PDF 에 인쇄 124·125쪽, 388·389쪽이 빠져 있음 — 글을 지어 넣지 않고 p_site 안내만.
글자는 인쇄본 그대로(오식도 그대로 — 목록은 docs/books/DL-0092.md).
쓰는 법: python3 tools/build_dl0092.py → python3 tools/split_chapters.py --write
넣지 않은 것: 앞뒤 표지, 반표제, 빈 쪽, 머리글·쪽 번호.
"""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'dl0092', 'body.md'), encoding='utf-8').read()
parts = re.split(r'^<<< (\S+) >>>[ \t]*$', src, flags=re.M)[1:]
pages = [(parts[i], parts[i + 1].strip()) for i in range(0, len(parts), 2)]
body = '\n\n'.join((f'=== {n}쪽 ===' if n != '-' else '=== ===') + '\n\n' + t for n, t in pages)
order = [n for n, _ in pages]
TOC = [('속표지', '-'), ('서문', '3'), ('차례', '8'), ('초전법륜경 (담마쌔까 Dhammacakka)', '17'), ('무아경 (아낟따랙칸나 숟다 anattalakkhana sutta)', '94'),
       ('공덕회향문', '132'), ('초전 법륜경 · 무아경 - 법 문 -', '133'), ('서문', '134'), ('초전법륜경 (Dhamma cakka)', '147'), ('『초전 법륜경』', '213'),
       ('무아경 (Anattalakkhana sutta)', '230'), ('제1장', '231'), ('제2장', '256'), ('제3장', '287'), ('제4장', '309'), ('제5장', '340'),
       ('제6장', '365'), ('제7장', '377'), ('제8장', '382'), ('범라 스님', '400'), ('판권지', '400b')]
nz = lambda s: re.sub(r'[\s『』.]', '', s)
toc = []
at = [len(order) - 1 if p == '400b' else order.index(p) for _, p in TOC]
for k, (t, p) in enumerate(TOC):
    a = at[k]; e = at[k + 1] if k + 1 < len(TOC) else len(order)
    toc.append({'title': t, 'page': a + 1, 'sub': False})
    for q in range(a, e):
        for j, para in enumerate(pages[q][1].split('\n\n')):
            m = re.match(r'## (.+)$', para)
            if m and not (q == a and j == 0 and nz(m[1]) in nz(t)):
                x = {'title': re.sub(r'\[\^\d+\]|__', '', m[1]), 'page': q + 1, 'sub': True}
                if j: x['at'] = m[1]
                toc.append(x)
imgs = [{'image': m, 'caption': ''} for m in dict.fromkeys(re.findall(r'!\[[^\]]*\]\((/uploads/[^)]+)\)', body))]
last = lambda n: pages[order.index(n)][1].split('\n\n[^')[0].split('\n\n')[-1].split('\n')[0][:40]
site = [{'at': last('123'), 'text': '이 책을 옮겨 적은 PDF 에 124·125쪽이 빠져 있어, 이 두 쪽의 글은 아직 싣지 못했습니다.'},
        {'at': last('387'), 'text': '이 책을 옮겨 적은 PDF 에 388·389쪽이 빠져 있어, 이 두 쪽의 글은 아직 싣지 못했습니다. 그래서 387쪽 끝 문장이 중간에서 끝납니다.'}]
out = {'book': 'DL-0092', 'edition': '2판', 'toc': toc, 'images': imgs, 'p_site': site, 'body': body}
json.dump(out, open(os.path.join(HERE, '..', 'content', 'texts', 'DL-0092.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for s in site: print(body.count('\n\n' + s['at']), s['at'])
print('쪽', len(pages), '목차', len(toc), '그림', len(imgs), '글자', len(body))
