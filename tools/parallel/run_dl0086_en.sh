#!/bin/sh
# DL-0086 둘째 글 '수행 보고 방법 길라잡이' ↔ 영어 Paving the Way (운영자 요청, 2026-12-26). 미얀마어 짝(run_dl0086.sh)과 따로.
#   PYTHONPATH=tools/parallel/onnx_st sh tools/parallel/run_dl0086_en.sh      — 한국어 쪽은 종이책 쪽(지금 본문) 그대로
#   첫째 글(위빳싸나 수행 방법 안내)은 이 영어책에 없음 — 짝 없음.
#   영어판이 자리를 옮긴 곳(--move): LOOKING AND SEEING(원서 앞쪽) · THREE KINDS 제목 · THINKING/FEELINGS/DHAMMAS(원서 16~21쪽) · 뒤표지 경구.
set -e
python3 tools/parallel/en_dl0086.py
set --
while IFS= read -r l; do case "$l" in B\ *) set -- "$@" --pin "${l#B }" --seg "${l#B }";; S\ *) set -- "$@" --seg "${l#S }";; P\ *) set -- "$@" --pin "${l#P }";; esac; done < tools/parallel/dl0086_en_pins.txt
python3 tools/parallel/align.py DL-0086 en tools/out/parallel/DL-0086.en.paras.json "$@" \
  --title "Paving the Way — Guidance for Yogis at Interview" --by "Sayādaw U Paṇḍitābhivaṁsa" \
  --source "Paving the Way — Guidance for Yogis at Interview (Inward Path Publisher, Penang, May 2013)" \
  --ko-skip '^\^\^ 위빳싸나 수행 방법 안내|^\^\^ 수행 보고 방법' --ko-join \
  --move '108-110>4' --move '10-11>20' --move '22-22>20' --move '31-44>100'
python3 tools/parallel/fix_heads.py DL-0086 en --write
if [ -f tools/parallel/repair_DL-0086.en.tsv ]; then python3 tools/parallel/repair.py DL-0086 en --write; python3 tools/parallel/repair.py DL-0086 en --write; fi
python3 tools/parallel/mark_verse.py DL-0086 en --write
python3 tools/parallel/check_pairs.py DL-0086
