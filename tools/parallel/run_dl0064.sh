#!/bin/sh
# DL-0064『거룩한 마음가짐』 원서 대조 (운영자 요청, 2026-12-13) — 원서: Nyanaponika Thera, The Four Sublime States
#   (An Inward Journey Book IJ030/99, Inward Path, Penang 1999 — 처음 펴냄 BPS Wheel No. 6, 1958; 운영자가 준 BuddhaNet PDF 30쪽 — https://www.buddhanet.net/pdf_file/4sublime_states.pdf)
#   sh tools/parallel/run_dl0064.sh [원서.pdf]   — 원서 PDF 를 주면 원서 글부터 다시 뽑음
#   장 제목·소제목 짝: tools/parallel/dl0064_heads.txt (--pin·--seg), 문장 손 짝 dl0064_spins.txt, 짝 경계 repair_DL-0064.en.tsv
#   한국어판이 자애·연민·더불어 기뻐함을 시처럼 줄마다 끊어 옮겨 --ko-nl(줄 바꿈은 문장 끝 부호 뒤에서만 나눔), '그렇다.' 같은 짧은 문장은 --ko-short 4
#   torch 가 없는 작업 공간: PYTHONPATH=tools/parallel/onnx_st sh tools/parallel/run_dl0064.sh (LaBSE ONNX 판 — 같은 모델 무게)
#   한국어판에만 있는 글: 속표지·일러두기·판권지(첫 줄 BPS 허락 글만 원서 2쪽 허락 글과 짝)·역주 16개.
#   원서에만 있는 글: 2·3쪽 Inward Path 판권·속표지, 5쪽 출판사 머리글·지은이 소개(pq), 30쪽 The Simile of the Saw(출판사가 넣은 글, pq).
set -e
P=tools/out/parallel/DL-0064.en.paras.json
if [ -n "$1" ]; then python3 tools/parallel/en_dl0064.py "$1"; fi
set --
while IFS= read -r l; do case "$l" in \#*|'') ;; *) set -- "$@" --pin "$l" --seg "$l";; esac; done < tools/parallel/dl0064_heads.txt
while IFS= read -r l; do case "$l" in \#*|'') ;; *) set -- "$@" --spin "$l";; esac; done < tools/parallel/dl0064_spins.txt
python3 tools/parallel/align.py DL-0064 en "$P" --toc "$@" \
  --title "The Four Sublime States" --by "Nyanaponika Thera" \
  --source "The Four Sublime States (An Inward Journey Book IJ030/99, Inward Path, Penang 1999; first published by BPS, Wheel No. 6, 1958) — BuddhaNet PDF" \
  --ko-skip '^보리수잎 · 다섯$|' \
  --pin "1:0+1:1+1:2+1:3=" --pin "3:0+3:1+3:2=" \
  --pin "2:0=13" --pin "2:1=" --pin "2:2+2:3=15" --pin "2:4=14" --pin "2:5+2:6+2:7=7" \
  --pin "73:0=0" \
  --pin "=1+2+3+4+5+6+8+9+10+11+12+16+17+18+19+25+139" \
  --fn-cost 9 --ko-nl --ko-short 4 $ALIGN_EXTRA
# 짝짓기 뒤 늘 이 순서로 (원서 대조 짝 검사 — 지침)
for t in fix_heads ofn_fix repair mark_verse; do python3 tools/parallel/$t.py DL-0064 en --write; done
python3 tools/parallel/toc.py DL-0064 en
python3 tools/parallel/check_pairs.py DL-0064
python3 tools/parallel/pdf_pages.py DL-0064 en --write   # 원서 PDF 쪽 — '영어 원서 17쪽 (PDF 18쪽)' (2026-12-14, 규칙 pdf_pages.json)
