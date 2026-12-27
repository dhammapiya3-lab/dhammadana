#!/bin/sh
# DL-0091『아름다운 마음의 행복』 원서 대조 (운영자 요청, 2026-12-28) — 원서: Dīpaṅkara Therī, The Happiness of a Beautiful Mind (The Very Quiet Studio, E-Book Second Edition 2017, PDF 278쪽, PDF 쪽 = 인쇄 쪽 + 14)
#   PYTHONPATH=tools/parallel/onnx_st sh tools/parallel/run_dl0091.sh [원서.pdf]
#   한국어판이 순서를 바꾼 곳: 원서 7장(질문과 답)을 맨 끝 장으로, 원서 1·2·3장 끝의 Question & Answer 를 그 장 앞머리로 → pins_dl0091.py 의 --move
#   한국어판에만: 판권지, 옮긴이의 글, 장 첫 쪽의 뽑은 글, 각주 전부(역주), 용어 해설 7낱말. 원서에만: 장 첫머리 편집자 소개 글, References, Mahārāhulovāda sutta
set -e
P=tools/out/parallel/DL-0091.en.paras.json
if [ -n "$1" ]; then python3 tools/parallel/en_dl0091.py "$1"; fi
set --
python3 tools/parallel/pins_dl0091.py > tools/out/parallel/DL-0091.args
while IFS= read -r l; do set -- "$@" "$l"; done < tools/out/parallel/DL-0091.args
if [ -f tools/parallel/dl0091_spins.txt ]; then while IFS= read -r l; do case "$l" in \#*|'') ;; *) set -- "$@" --spin "$l";; esac; done < tools/parallel/dl0091_spins.txt; fi
python3 tools/parallel/align.py DL-0091 en "$P" --toc --ko-join --h-strict --base 0.55 --ko-short 9 "$@" \
  --en-low 'saddhā|mettā|nimitta|jhāna|kamma|rūpa|vipassanā|sādhu|devā|pāramī|kusala|akusala|dāna|sīla|khanti|cetanā|kammaja|samādhi|sati' \
  --title "The Happiness of a Beautiful Mind" --by "Dīpaṅkara Therī" \
  --source "The Happiness of a Beautiful Mind (The Very Quiet Studio, Singapore, E-Book Second Edition 2017) — PDF" \
  --ko-skip '^## 옮긴이의 글|^\^\^ 신심은' $ALIGN_EXTRA
# 짝짓기 뒤 늘 이 순서로 (원서 대조 짝 검사 — 지침). repair 는 이어진 합침 때문에 두 번
for t in fix_heads ofn_fix repair repair fill_or mark_verse; do python3 tools/parallel/$t.py DL-0091 en --write; done
python3 tools/parallel/toc.py DL-0091 en
python3 tools/parallel/check_pairs.py DL-0091
python3 tools/parallel/pdf_pages.py DL-0091 en   # 원서 글 도구가 pdf 를 적으므로 확인만
