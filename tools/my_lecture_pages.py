#!/usr/bin/env python3
"""한국어 강의(/my/lecture/) 교재 PDF → 쪽 그림 public/my-lecture/<과>/NN.webp
쓰는 법: python3 tools/my_lecture_pages.py <과 번호> <교재.pdf>   (운영자 요청 2026-12-17)
한국해운조합 「외국인 선원들을 위한 초급 한국어」 미얀마어판 교재(960×540pt 발표 자료) — 100dpi(1334px), WebP 품질 72.
그림은 바꾸지 않고 크기만 줄임. 과를 다시 만들면 그 과 폴더를 비우고 새로 씀."""
import sys, os, glob, subprocess, tempfile
from PIL import Image
no, pdf = int(sys.argv[1]), sys.argv[2]
out = os.path.join(os.path.dirname(__file__), '..', 'public', 'my-lecture', str(no))
os.makedirs(out, exist_ok=True)
for f in glob.glob(os.path.join(out, '*.webp')): os.remove(f)
with tempfile.TemporaryDirectory() as td:
    subprocess.run(['pdftoppm', '-r', '100', '-png', pdf, os.path.join(td, 'p')], check=True)
    fs = sorted(glob.glob(os.path.join(td, 'p-*.png')))
    tot = 0
    for i, f in enumerate(fs, 1):
        o = os.path.join(out, f'{i:02d}.webp')
        Image.open(f).convert('RGB').save(o, 'WEBP', quality=72, method=6)
        tot += os.path.getsize(o)
print(f'{no}과: {len(fs)}쪽, {tot // 1024} KB → public/my-lecture/{no}/')
