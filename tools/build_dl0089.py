"""『한여름에 내린 비』(DL-0089, 우 빤디따 사야도 말씀, 빤디따라마 서울 위빳싸나 명상센터 2006 초판) 글로 읽기 본문.
재스캔본 PDF 181쪽(쪽 그림 + ABBYY FineReader 글자층 — 오독이 많아 쓰지 않음)을 쪽 그림과 대조해 옮겨 적은 원고
tools/dl0089/body.md ('<<< 인쇄 쪽 >>>' 으로 쪽을 나눔)를 모음. PDF 쪽 = 본문 인쇄 쪽 + 15 (1~165쪽), 앞부분은 인쇄 쪽 + 1 (4~13쪽).
앞부분(4~13쪽)과 본문(1~165쪽)의 인쇄 번호가 겹쳐 앞부분은 '앞 4쪽' 꼴로 적음(DL-0014 와 같음), 번호가 없는 속표지·사진 쪽은 이름 없이.
글자는 인쇄본 그대로(오식도 그대로). 데이지용 한글 파일과 다른 곳은 docs/books/DL-0089.md.
줄: 잠언은 인쇄된 줄을 살리되, 글상자 끝까지 차서 넘어간 줄(다음 낱말이 들어갈 자리가 없던 곳)만 이어 붙임.
쓰는 법: python3 tools/build_dl0089.py → python3 tools/split_chapters.py --write
넣지 않은 것: 앞뒤 표지, 빈 쪽(PDF 3·15, 156쪽은 쪽 이름만), 쪽 위 '한여름에 내린 비' 머리글·쪽 번호, 바탕의 나무·풀 꾸밈.
"""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'dl0089', 'body.md'), encoding='utf-8').read()
parts = re.split(r'^<<< (앞 \d+|\d+) >>>\s*$', src, flags=re.M)[1:]
pages = [(parts[i], parts[i + 1].strip()) for i in range(0, len(parts), 2)]
lab = lambda n: '=== ===' if n in ('앞 1', '앞 3') else f'=== {n}쪽 ==='
body = '\n\n'.join(f'{lab(n)}\n\n{t}' for n, t in pages)
order = [n for n, _ in pages]
TOC = [('속표지', '앞 1'), ('우 빤디따 사야도', '앞 3'), ('감사의 말', '앞 6'), ('서문', '앞 9'), ('차례', '앞 13'),
       ('우 빤디따 사야도의 말씀', '1'), ('부록 : 불교 문화 코스', '157'), ('역자 후기', '163'), ('보시하신 분들', '164'), ('판권지', '165b')]
pos = lambda p: len(order) - 1 if p == '165b' else order.index(p)
toc = []
for k, (t, p) in enumerate(TOC):
    a = pos(p); e = pos(TOC[k + 1][1]) if k + 1 < len(TOC) else len(order)
    toc.append({'title': t, 'page': a + 1, 'sub': False})
    if not (t.startswith('부록') or t.endswith('말씀')): continue
    for q in range(a, e):
        for j, para in enumerate(pages[q][1].split('\n\n')):
            m = re.match(r'## (.+)$', para)
            if m and m.group(1) != '부록 불교 문화 코스':
                x = {'title': re.sub(r'\[\^\d+\]', '', m.group(1)), 'page': q + 1, 'sub': True}
                if j: x['at'] = m.group(1)
                toc.append(x)
imgs = [{'image': m, 'caption': ''} for m in dict.fromkeys(re.findall(r'!\[[^\]]*\]\((/uploads/[^)]+)\)', body))]
out = {'book': 'DL-0089', 'edition': '초판', 'toc': toc, 'images': imgs, 'body': body}
json.dump(out, open(os.path.join(HERE, '..', 'content', 'texts', 'DL-0089.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('쪽', len(pages), '목차', len(toc), '그림', len(imgs), '글자', len(body))
