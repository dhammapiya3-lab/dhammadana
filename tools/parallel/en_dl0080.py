#!/usr/bin/env python3
"""『구도의 마음, 자유 — 까알라아마 경』(DL-0080) 영어 원서 글 — 이 책의 「부록 Ⅰ 영어 원문」에서 꺼냄 (운영자 요청, 2026-12-20)
  python3 tools/parallel/en_dl0080.py   → tools/out/parallel/DL-0080.en.paras.json
한국어판이 부록 Ⅰ 에 소마 스님 영역본(Kālāma Sutta — The Buddha's Charter of Free Inquiry, BPS Wheel No. 8)을 그대로 실었으므로
원서 PDF 를 따로 받지 않고 이 책 본문(content/texts/DL-0080.json — 이미 PDF 와 글자 대조·검수함)의 부록 Ⅰ 을 씀.
글자는 본문 그대로 — 줄 머리 표시(## :: || >> )와 꾸밈 표시(** °°)만 뺌. 쪽 pg = 이 책의 인쇄 쪽, pdf = 이 책 PDF 쪽(인쇄 쪽 + 1).
종류: '## '·':: ' → h(제목), 나머지 → p(본문 — 출전 줄 '[Saṃyuttanikāya …]' 도 한국어판 출전 줄 '>> 《상응부》…' 과 짝짓게 p)."""
import json, os, re
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ID = 'DL-0080'
body = json.load(open(os.path.join(REPO, 'content/texts', ID + '.json')))['body'].replace('\r\n', '\n')
a = body.index('## 부록 Ⅰ 영어 원문'); b = body.index('## 부록 Ⅱ KĀLĀMA SUTTA')
pg = None
for m in re.finditer(r'^===\s*(.*?)\s*===\s*$', body[:a], flags=re.M): pg = m.group(1)
O = []
part = body[a:b]
chunks = re.split(r'^(===\s*.*?\s*===)\s*$', part, flags=re.M)
for ch in chunks:
    m = re.match(r'===\s*(.*?)\s*===$', ch.strip())
    if m: pg = m.group(1); continue
    for para in re.split(r'\n\s*\n', ch):
        para = para.strip()
        if not para or para == '## 부록 Ⅰ 영어 원문': continue
        n = int(re.match(r'(\d+)쪽$', pg).group(1))
        k = 'h' if re.match(r'(## |:: )', para) else 'p'
        t = re.sub(r'^(## |:: |\|\| |>> )', '', para, flags=re.M)
        t = t.replace('**', '').replace('°°', '')
        O.append({'pg': str(n), 'pdf': n + 1, 'k': k, 't': t})
os.makedirs(os.path.join(REPO, 'tools/out/parallel'), exist_ok=True)
out = os.path.join(REPO, 'tools/out/parallel', ID + '.en.paras.json')
json.dump(O, open(out, 'w'), ensure_ascii=False, indent=0)
# 확인: 꺼낸 글을 이으면 부록 Ⅰ 글(표시 기호 뺀 것)과 같은지
src = re.sub(r'^===.*===\s*$', '', part, flags=re.M).replace('## 부록 Ⅰ 영어 원문', '')
src = re.sub(r'^(## |:: |\|\| |>> )', '', src, flags=re.M).replace('**', '').replace('°°', '')
assert re.sub(r'\s', '', src) == re.sub(r'\s', '', ''.join(o['t'] for o in O)), '글자가 다름'
print(out, len(O), '문단 · 제목', sum(o['k'] == 'h' for o in O), '· 쪽', O[0]['pg'], '~', O[-1]['pg'], '· 글자 대조 같음')
