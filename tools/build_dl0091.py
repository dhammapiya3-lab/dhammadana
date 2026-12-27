"""『아름다운 마음의 행복』(DL-0091, 디빵까라 스님 법문, 박찬경 옮김, 도서출판 한길 2017 초판) 글로 읽기 본문.
글자층이 없는 그림 PDF 300쪽을 쪽 그림과 대조해 옮겨 적은 원고 tools/dl0091/body.md ('<<< 인쇄 쪽 >>>' 으로 쪽을 나눔)를 모음.
PDF 쪽 = 인쇄 쪽 + 2. 글자는 인쇄본 그대로(오식도 그대로 — 목록은 docs/books/DL-0091.md).
표시: 금색 작은 풀이 °°…°° (텍스트 JSON pli_small + site.css 의 DL-0091 금색) · 질문 **…** · 용어 해설 표제어 **…**.
각주 번호는 인쇄본이 장마다 1부터 다시 시작.
두 쪽 펼침 사진은 한 장으로 이어 붙여 장 첫 쪽(17·49·73…)에 둠.
쓰는 법: python3 tools/build_dl0091.py → python3 tools/split_chapters.py --write
넣지 않은 것: 앞뒤 표지, 반표제(1쪽), 빈 쪽(4쪽), 바탕색·사진 왼쪽 반뿐인 쪽(16·47·48·72·96·121·122·159·160·178·205·206·229·230쪽), 머리글·쪽 번호.
"""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'dl0091', 'body.md'), encoding='utf-8').read()
parts = re.split(r'^<<< (\d+) >>>\s*$', src, flags=re.M)[1:]
pages = [(int(parts[i]), parts[i + 1].strip()) for i in range(0, len(parts), 2)]
body = '\n\n'.join(f'=== {n}쪽 ===\n\n{t}' for n, t in pages)
order = [n for n, _ in pages]
TOC = [('판권지', 2), ('속표지', 3), ('예경문', 5), ('출간팀의 글', 6), ('감사의 글', 8), ('디빵까라 스님에 대하여', 9), ('옮긴이의 글', 12), ('차례', 14),
       ('신심은 마음의 리더', 17), ('마음의 좋은 친구들', 49), ('자애', 73), ('베풂', 97), ('열 가지 해로운 마음', 123), ('내면의 행복', 161),
       ('4대 수행', 179), ('부처님께서 가르치신 것', 207), ('질문과 답', 231),
       ('용어 해설', 284), ('이 책의 출판비를 보시하신 분들', 293), ('뿐냐누모다나 (빠알리어)', 294), ('공덕의 공유 (우리말)', 295)]
Q = ['절을 하는 까닭', '데와로까의 존재들과 명상', '자애를 전하는 방법', '니밋따가 일어나는 과정', '니밋따와 자나의 중요성',
     '부모를 닮는 까닭', '죽음의 단계', '과거 생을 아는 수행', '공덕 회향', '부모님의 고통']   # 목차에만 쓰는 이름
qn = 0
toc = []
for k, (t, p) in enumerate(TOC):
    a = order.index(p); e = order.index(TOC[k + 1][1]) if k + 1 < len(TOC) else len(order)
    toc.append({'title': t, 'page': a + 1, 'sub': False})
    for q in range(a, e):
        for j, para in enumerate(pages[q][1].split('\n\n')):
            m = re.match(r'## (.+)$', para)
            if m and m[1] != t:
                x = {'title': re.sub(r'\[\^\d+\]|°°.*?°°', '', m[1]), 'page': q + 1, 'sub': True}
                if j: x['at'] = m[1]
                if m[1] == '질문':   # 인쇄본에는 '질문' 이 아홉 번 — 목차에서 가려 볼 수 있게 질문 글을 붙임
                    x['title'] = '질문: ' + Q[qn]; qn += 1; x['at'] = m[1]
                toc.append(x)
imgs = [{'image': m, 'caption': ''} for m in dict.fromkeys(re.findall(r'!\[[^\]]*\]\((/uploads/[^)]+)\)', body))]
out = {'book': 'DL-0091', 'edition': '초판', 'pli_small': True, 'toc': toc, 'images': imgs, 'body': body}
json.dump(out, open(os.path.join(HERE, '..', 'content', 'texts', 'DL-0091.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('쪽', len(pages), '목차', len(toc), '그림', len(imgs), '글자', len(body))
