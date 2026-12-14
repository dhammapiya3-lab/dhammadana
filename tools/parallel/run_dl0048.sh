#!/bin/sh
# DL-0048『초전법륜경』 원서 대조 (운영자 요청, 2026-11-30) — 원서: The Venerable Mahāsi Sayādaw, A Discourse on the Wheel of Dhamma
#   (translated by U Ko Lay, first printed Rangoon 1981, New Edition edited by Bhikkhu Pesala, September 2021 — 운영자가 준 PDF)
#   sh tools/parallel/run_dl0048.sh [원서.pdf]   — 원서 PDF 를 주면 원서 글부터 다시 뽑음
#   소제목 짝: tools/parallel/dl0048_heads.txt → pins_dl0048.py (--pin·--seg), 문장 손 짝 dl0048_spins.txt, 문단 손 짝 dl0048_pins.txt
#   한국어판에만 있는 글: 판권지·속표지·출판 허가서·마하시 사야도·초전법륜경 원문(경 전문 번역)·장마다 '## 역주'·옮긴이의 말·덧붙이는 글.
#   원서에만 있는 글: 편집자 머리말(pq), 원서 각주(편집자의 경전 출처) — 한국어 각주(역주)와는 짝짓지 않음(--fn-cost 9).
set -e
P=tools/out/parallel/DL-0048.en.paras.json
if [ -n "$1" ]; then python3 tools/parallel/en_dl0048.py "$1"; fi
set --
while IFS= read -r l; do set -- "$@" "$l"; done <<EOT
$(python3 tools/parallel/pins_dl0048.py)
EOT
if [ -f tools/parallel/dl0048_spins.txt ]; then
  while IFS= read -r l; do case "$l" in \#*|'') ;; *) set -- "$@" --spin "$l";; esac; done < tools/parallel/dl0048_spins.txt
fi
if [ -f tools/parallel/dl0048_pins.txt ]; then
  while IFS= read -r l; do case "$l" in \#*|'') ;; *) set -- "$@" --pin "$l";; esac; done < tools/parallel/dl0048_pins.txt
fi
python3 tools/parallel/align.py DL-0048 en "$P" "$@" \
  --title "A Discourse on the Wheel of Dhamma" --by "The Venerable Mahāsi Sayādaw (translated by U Ko Lay)" \
  --source "A Discourse on the Wheel of Dhamma (Dhammacakkappavattana Sutta), New Edition edited by Bhikkhu Pesala, September 2021" \
  --ko-skip '^## 판권지|^## 제1장' \
  --ko-skip '^## 역주|^## 제2장' --ko-skip '^## 역주|^## 제3장' --ko-skip '^## 역주|^## 제4장' --ko-skip '^## 역주|^## 제5장' \
  --ko-skip '^## 역주|^## 제6장' --ko-skip '^## 역주|^## 제7장' --ko-skip '^## 역주|^## 제8장' --ko-skip '^## 역주|' \
  --fn-cost 9 --toc $ALIGN_EXTRA
python3 tools/parallel/pdf_pages.py DL-0048 en --write   # 원서 PDF 쪽 — '영어 원서 17쪽 (PDF 18쪽)' (2026-12-14, 규칙 pdf_pages.json)
