#!/bin/sh
# DL-0090『의도 — 업의 법칙에 관한 안내서』 원서 대조 (운영자 요청, 2026-12-27) — 원서: Sayadaw U Sīlānanda, Volition: An Introduction to the Law of Kamma
#   (An Inward Journey Book IJ015/98, Inward Path Publisher, Penang, Second Edition 1999 — BuddhaNet PDF 44쪽, PDF 쪽 = 인쇄 쪽 + 2)
#   PYTHONPATH=tools/parallel/onnx_st sh tools/parallel/run_dl0090.sh [원서.pdf]   — 원서 PDF 를 주면 원서 글부터 다시 뽑음
#   한국어판에만 있는 글: 번역·교정·후원(2쪽), 일러두기(3쪽), 역주 31개, 용어 해설을 위해 참고한 도서(59쪽). 속표지·장 제목 아래 영어 이름 줄은 짝 없음.
#   원서에만 있는 글(원서 글에 넣지 않음): 앞표지, 판권 면, PDF 7쪽 사진·시, PDF 40~44쪽 출판사 책 안내.
set -e
P=tools/out/parallel/DL-0090.en.paras.json
if [ -n "$1" ]; then python3 tools/parallel/en_dl0090.py "$1"; fi
set --
while IFS= read -r l; do case "$l" in \#*|'') ;; *) set -- "$@" --spin "$l";; esac; done < tools/parallel/dl0090_spins.txt
for l in '5:0=@Preface' '9:0=@The Law of Kamma' '35:0=@Questions and Answers' '41:0=@Understanding of the Law' '50:0=@Classification of Kamma'; do set -- "$@" --pin "$l" --seg "$l"; done
python3 tools/parallel/align.py DL-0090 en "$P" --toc "$@" \
  --title "Volition — An Introduction to the Law of Kamma" --by "Sayadaw U Sīlānanda" \
  --source "Volition: An Introduction to the Law of Kamma (An Inward Journey Book IJ015/98, Inward Path Publisher, Penang, Second Edition 1999) — BuddhaNet PDF" \
  --ko-skip '^## 용어 해설을 위해|' \
  --pin '1:0=0' --pin '1:1=1' --pin '1:4=2' --pin '1:7=3+4+5+6' --pin '1:2+1:3+1:5=' --pin '=7+8' \
  --pin '2:0+2:2+2:3+2:4=' --pin '3:0=@Contents' --pin '4:0+4:1+4:2=' \
  --pin '5:1+9:1+35:1+41:1+50:1=' \
  --fnpin '20=1' --fnpin '25=2' --fn-cost 9 --ko-join $ALIGN_EXTRA
# 짝짓기 뒤 늘 이 순서로 (원서 대조 짝 검사 — 지침)
for t in fix_heads ofn_fix repair mark_verse; do python3 tools/parallel/$t.py DL-0090 en --write; done
python3 tools/parallel/toc.py DL-0090 en
python3 tools/parallel/check_pairs.py DL-0090
python3 tools/parallel/pdf_pages.py DL-0090 en   # 원서 글 도구가 pdf 를 적으므로 확인만
