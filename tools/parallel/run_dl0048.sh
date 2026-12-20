#!/bin/sh
# DL-0048『초전법륜경』 원서 대조 (운영자 요청, 2026-11-30; 2026-12-20 원서를 BuddhaNet 판으로 바꿈)
#   원서: Dhammacakkappavattana Sutta — The Great Discourse on the Wheel of Dhamma, The Venerable Mahasi Sayadaw,
#   translated by U Ko Lay, Sukhi Hotu Dhamma Publication, revised edition 1998 — https://www.buddhanet.net/pdf_file/damachak.pdf
#   (2026-11-30~12-19 에는 Bhikkhu Pesala 편집 개정판 2021 을 썼음 — 그때의 손 짝은 dl0048_spins_pesala2021.txt·repair_DL-0048.en.pesala2021.tsv, 원서 글 도구 en_dl0048.py)
#   sh tools/parallel/run_dl0048.sh [damachak.pdf]   — 원서 PDF 를 주면 원서 글부터 다시 뽑음 (en_dl0048_1998.py)
#   소제목 짝: tools/parallel/dl0048_heads.txt → pins_dl0048.py (--pin·--seg), 문장 손 짝 dl0048_spins.txt, 문단 손 짝 dl0048_pins.txt
#   한국어판에만 있는 글: 판권지·속표지·출판 허가서·마하시 사야도·초전법륜경 원문(경 전문 번역)·장마다 '## 역주'·옮긴이의 말·덧붙이는 글.
#   원서에만 있는 글: 앞쪽(속표지·판권·지은이 책 목록, pq). 원서에는 각주가 없음 — 한국어 각주(역주)는 짝 없음(--fn-cost 9).
set -e
P=tools/out/parallel/DL-0048.en.paras.json
if [ -n "$1" ]; then python3 tools/parallel/en_dl0048_1998.py "$1"; fi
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
  --title "The Great Discourse on the Wheel of Dhamma (Dhammacakkappavattana Sutta)" --by "The Venerable Mahasi Sayadaw (translated by U Ko Lay)" \
  --source "Dhammacakkappavattana Sutta — The Great Discourse on the Wheel of Dhamma, Sukhi Hotu Dhamma Publication, revised edition 1998 (BuddhaNet PDF)" \
  --ko-skip '^## 판권지|^## 제1장' \
  --ko-skip '^## 역주|^## 제2장' --ko-skip '^## 역주|^## 제3장' --ko-skip '^## 역주|^## 제4장' --ko-skip '^## 역주|^## 제5장' \
  --ko-skip '^## 역주|^## 제6장' --ko-skip '^## 역주|^## 제7장' --ko-skip '^## 역주|^## 제8장' --ko-skip '^## 역주|' \
  --fn-cost 9 --toc $ALIGN_EXTRA
# 원서 PDF 쪽: BuddhaNet 판은 원서 글 도구가 문단마다 pdf 를 적음(인쇄 쪽 = PDF 쪽) — pdf_pages.py 규칙 없음 (2026-12-20)
