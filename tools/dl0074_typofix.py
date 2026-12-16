#!/usr/bin/env python3
"""DL-0074 『위나야』 인쇄본 오자 교정 (운영자 요청, 2026-12-17).

본문을 pdf2text_dl0074.py 로 다시 만들면(--verify 는 인쇄본 글자 그대로를 확인하므로
교정 전 글자로 돌아감) split_chapters·join_pagewords 다음에 이 도구를 다시 돌린다.

  python3 tools/dl0074_typofix.py          # 미리 보기
  python3 tools/dl0074_typofix.py --write  # 적용

고칠 곳(운영자가 정한 바른 꼴):
  28쪽 차례·제목 'Paiṭmokkha', 본문 'Paṭmokkha' → 'Paṭimokkha'
  750·794·799쪽 'Sambhddhassa' → 'Sambuddhassa'
  750쪽 'pavāraṅaṃ' 2곳 → 'pavāraṇaṃ'
  890쪽 'sutaṃ- ekaṃ' → 'sutaṃ ekaṃ'
본문(body)과 읽기 목차(toc) 제목에 함께 적용. 이미 고친 곳은 건너뜀.
고친 낱말 말고 다른 글자는 바뀌지 않았는지 대조한다.
"""
import json, sys

PATH = 'content/texts/DL-0074.json'
FIXES = [  # (찾을 글, 바꿀 글, 본문에서 기대하는 개수)
    ('Paiṭmokkha', 'Paṭimokkha', 2),
    ('Paṭmokkha', 'Paṭimokkha', 1),
    ('Sambhddhassa', 'Sambuddhassa', 3),
    ('pavāraṅaṃ', 'pavāraṇaṃ', 2),
    ('sutaṃ- ekaṃ', 'sutaṃ ekaṃ', 1),
]


def main():
    write = '--write' in sys.argv
    d = json.load(open(PATH, encoding='utf-8'))
    body = d['body']
    new = body
    for a, b, n in FIXES:
        c = new.count(a)
        if c == 0:
            print(f'이미 고침: {a}')
            continue
        if c != n:
            sys.exit(f'멈춤: {a!r} 가 본문에 {c}곳 (기대 {n}곳)')
        parts = new.split(a)
        # 대조: 고친 곳 사이의 글은 그대로 이어 붙임 → 다시 a 로 이으면 원래 글과 같음
        fixed = b.join(parts)
        if a.join(fixed.split(b)) != new and a.join(parts) != new:
            sys.exit('멈춤: 대조가 맞지 않음')
        new = fixed
        print(f'{a} → {b}  {c}곳')
    print('본문 글자 수', len(body), '→', len(new))
    tocn = 0
    for t in d.get('toc', []):
        for k in ('title', 'at'):
            v = t.get(k)
            if not v:
                continue
            w = v
            for a, b, _ in FIXES:
                w = w.replace(a, b)
            if w != v:
                t[k] = w
                tocn += 1
    print(f'읽기 목차 고친 칸: {tocn}')
    if write and (new != body or tocn):
        d['body'] = new
        json.dump(d, open(PATH, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
        open(PATH, 'a', encoding='utf-8').write('\n')
        print('적용함')


if __name__ == '__main__':
    main()
