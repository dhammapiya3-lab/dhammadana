#!/bin/sh
# DL-0045『큰 스승의 가르침』 원서 대조 (운영자 요청, 2026-11-29) — 원서: Dhamma Discourses by Venerable Sayadaw U Jatila
#   (Buddha Sasana Nuggaha Organization, Mahasi Meditation Centre Yangon — 1998 초판, Buddhist Hermitage Lunas 2000, Revised Edition Nov 2006)
#   sh tools/parallel/run_dl0045.sh [글자 인식 폴더 o3]   — 폴더를 주면 원서 글부터 다시 뽑음 (en_dl0045.py)
#   한국어판 속표지·원서 정보·아신 자띨라 사야도의 일대기·차례·'위빠사나를 처음 접하는 독자들에게'와 미주는 원서에 없어 짝짓기에서 뺌,
#   카페에 나눠 올린 표시({{…}} 연한 글씨)도 짝 없음. 원서 감사의 말·편찬자 서문은 한국어판에 없음(pq).
set -e
P=tools/out/parallel/DL-0045.en.paras.json
if [ -n "$1" ]; then python3 tools/parallel/en_dl0045.py "$1"; fi
set --
if [ -f tools/parallel/dl0045_spins.txt ]; then
while IFS= read -r l; do case "$l" in \#*|'') ;; *) set -- "$@" --spin "$l";; esac; done < tools/parallel/dl0045_spins.txt
fi
while IFS= read -r l; do case "$l" in \#*|'') ;; *) set -- "$@" --pin "$l" --seg "$l";; esac; done < tools/parallel/dl0045_heads.txt
python3 tools/parallel/align.py DL-0045 en "$P" "$@" \
  --title "Dhamma Discourses" --by "Venerable Sayadaw U Jatila" \
  --source "Dhamma Discourses by Venerable Sayadaw U Jatila (Buddha Sasana Nuggaha Organization, Mahasi Meditation Centre Yangon; Revised Edition November 2006)" \
  --ko-skip '^\^\^ 큰 스승의 가르침|^## 마하시 위빠사나 수행법' --ko-skip '^## 미주|' \
  --ko-none '^\{\{' --en-drop '^Sadhu' --toc $ALIGN_EXTRA
