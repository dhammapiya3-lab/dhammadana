"""『평화로운 행복으로 가는 길』(DL-0088, 우 빤디따 사야도 법문집, 식카와디 마나삐까 님 외 번역, 빤디따라마 서울 위빳싸나 명상센터 2008 초판) 글로 읽기 본문.
재스캔본 PDF 127쪽(쪽마다 그림 + ABBYY FineReader 글자층 — 오독이 많아 쓰지 않음)을 쪽 그림(300dpi)과 대조해 옮겨 적은 원고
tools/dl0088/body.md ('<<< 인쇄 쪽 >>>' 으로 쪽을 나눔)를 모음. PDF 쪽 = 인쇄 쪽 + 1.
글자는 인쇄본 그대로(오식도 그대로 — 머무르든·정식적·일을 없다는 등). 데이지용 한글 파일과 다른 곳 목록은 docs/books/DL-0088.md.
쓰는 법: python3 tools/build_dl0088.py → python3 tools/split_chapters.py --write → python3 tools/join_pagewords.py DL-0088 --write
넣지 않은 것: 앞뒤 표지, 1쪽 반표제, 빈 쪽(4·6·74·123), 쪽 위 머리글·쪽 번호, 꽃·새·나비·잎 꾸밈.
본문 왼쪽 여백의 풀이 상자는 '++ **제목**' 묶음으로 관련 문단 바로 뒤에(다음 쪽으로 이어지는 문단이면 앞에). '*' 각주는 [^1]~[^8].
"""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'dl0088', 'body.md'), encoding='utf-8').read()
parts = re.split(r'^<<< (\d+) >>>\s*$', src, flags=re.M)[1:]
pages = [(int(parts[i]), parts[i + 1].strip()) for i in range(0, len(parts), 2)]
body = '\n\n'.join(f'=== {n}쪽 ===\n\n{t}' for n, t in pages)
order = [n for n, _ in pages]
TOC = [('일러두기', 2), ('속표지', 3), ('예경문', 7), ('차례', 8), ('제1부 평화로운 행복으로 가는 길', 9),
       ('공덕의 회향', 10), ('엮은이의 서문', 11), ('우 빤디따 사야도의 말씀 (1)', 12), ('1 _ 부처님 법의 계발', 13),
       ('우 빤디따 사야도의 말씀 (2)', 16), ('2 _ 고요한 행복으로 가는 길', 17), ('우 빤디따 사야도의 말씀 (3)', 22),
       ('3 _ 통찰 수행(위빳싸나 수행)의 기초 원리', 23), ('우 빤디따 사야도의 말씀 (4)', 58),
       ('4 _ 숙달된 마음(선업의 마음)의 상태를 일깨움', 59), ('5 _ 마라의 열 개의 군대', 63),
       ('우 빤디따 사야도의 말씀 (5)', 71), ('6 _ 닙바나(열반)', 72), ('제2부 알아차림, 노력과 수행자', 75),
       ('들어가며', 76), ('감사의 말', 77), ('1 _ 어떤 사람을 수행자라 하는가?', 78), ('2 _ 불방일의 중요성', 104),
       ('판권지', 124), ('제작 보시', 125)]
start = {p for _, p in TOC}
toc = []
for k, (t, p) in enumerate(TOC):
    toc.append({'title': t, 'page': order.index(p) + 1, 'sub': False})
    end = TOC[k + 1][1] if k + 1 < len(TOC) else 999
    if not re.match(r'\d _', t): continue
    for q, (n, txt) in enumerate(pages):
        if not p <= n < end: continue
        for j, para in enumerate(txt.split('\n\n')):
            m = re.match(r'## (.+)$', para)
            if m and m.group(1) != t:
                s = m.group(1)
                e = {'title': re.sub(r'\[\^\d+\]', '', s), 'page': q + 1, 'sub': True}
                if j: e['at'] = s
                toc.append(e)
imgs = [{'image': m, 'caption': ''} for m in dict.fromkeys(re.findall(r'!\[[^\]]*\]\((/uploads/[^)]+)\)', body))]
out = {'book': 'DL-0088', 'edition': '초판', 'toc': toc, 'images': imgs, 'body': body}
json.dump(out, open(os.path.join(HERE, '..', 'content', 'texts', 'DL-0088.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('쪽', len(pages), '목차', len(toc), '글자', len(body))
