#!/bin/sh
# DL-0088『평화로운 행복으로 가는 길』 원서 대조 (운영자 요청, 2026-12-26) — 원서 둘(합본): 1권 The Way to the Happiness of Peace(2005 개정판) · 2권 Effort, Heedfulness & the Yogi(2004)
#   PYTHONPATH=tools/parallel/onnx_st sh tools/parallel/run_dl0088.sh
#   원서에 없는 한국어 글: 일러두기, 사진 쪽, 예경문, 제1부 표지의 부처님 말씀, 인용 쪽 (1)·(2)·(3)·(5)(한국어판이 다른 책에서 고름), 판권지, 제작 보시.
#   손 짝은 dl0088_pins.txt(B 소제목 = --pin + --seg, P 상자·게송·속표지 = --pin). 원서 2권의 introduction 은 한국어판에서 foreword 앞(제2부 표지)에 있음(--move).
set -e
python3 tools/parallel/en_dl0088.py
set --
while IFS= read -r l; do case "$l" in B\ *) set -- "$@" --pin "${l#B }" --seg "${l#B }";; P\ *) set -- "$@" --pin "${l#P }";; esac; done < tools/parallel/dl0088_pins.txt
if [ -f tools/parallel/dl0088_spins.txt ]; then
while IFS= read -r l; do case "$l" in \#*|'') ;; *) set -- "$@" --spin "$l";; esac; done < tools/parallel/dl0088_spins.txt
fi
python3 tools/parallel/align.py DL-0088 en tools/out/parallel/DL-0088.en.paras.json "$@" \
  --title "The Way to the Happiness of Peace · Effort, Heedfulness & the Yogi" --by "Sayādaw U Paṇḍita" \
  --source "The Way to the Happiness of Peace (Inward Path Publisher, Penang, Revised Edition 2005) · Effort, Heedfulness & the Yogi (Inward Path, Penang, 2004)" \
  --pin '1:0+1:1=' --pin '2:2=' --pin '3:0+3:1=' --pin '4:0+4:1+4:2=' --pin '5:0=' --pin '6:0+6:1=' --pin '7:0=' \
  --pin '9:0+9:1=' --pin '13:0+13:1+13:2=' --pin '19:0+19:1=' --pin '68:0+68:1=' \
  --ko-skip '^\*\*평화로운 행복으로 가는 길|' --ko-none '^!\[' \
  --move '319-321>306' --ko-join --ko-short 2 --toc \
  --fnpin '1=1' --fnpin '2=2' --fnpin '3=3' --fnpin '5=4' --fnpin '4=' --fnpin '6=' --fnpin '7=' --fnpin '8=' --fnpin '=5' $ALIGN_EXTRA
python3 tools/parallel/fix_heads.py DL-0088 en --write
if [ -f tools/parallel/repair_DL-0088.en.tsv ]; then python3 tools/parallel/repair.py DL-0088 en --write; fi
python3 tools/parallel/mark_verse.py DL-0088 en --write
python3 tools/parallel/pdf_pages.py DL-0088 en
