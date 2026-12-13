#!/bin/sh
# DL-0066『초보자를 위한 아나빠나사띠 수행 안내서』 원서 대조 (운영자 요청, 2026-12-13)
#   원서: Instructions on Ānāpānasati Meditation for Beginners, Bhikkhu Revata
#         (Taiwan Bhāvanā Society of Theravāda Buddhasāsana, Published time 2019 04 — 글자층 없는 PDF 26쪽)
#   원서 글은 쪽 그림을 보며 옮겨 적은 tools/parallel/dl0066_en.md → en_dl0066.py → paras.json
#   sh tools/parallel/run_dl0066.sh
#   각주: 원서 ①(Bearers of the Burden 안내)은 한국어판에 없고, 한국어 각주 1(오온 풀이)은 원서에 없음 → --fnpin 으로 짝 없음.
#   원서에만 있는 것(저자 약력·Dedication and Sharing of Merits·판권·뒤표지)은 옮겨 적을 때 '% '(pq)로 뺌.
#   한국어판에만 있는 것(예경문·법보시 찬탄 게송·동참자 명단·발원/공덕 회향·판권지)은 짝 없음.
set -e
P=tools/out/parallel/DL-0066.en.paras.json
python3 tools/parallel/en_dl0066.py
set --
if [ -f tools/parallel/dl0066_spins.txt ]; then
while IFS= read -r l; do case "$l" in \#*|'') ;; *) set -- "$@" --spin "$l";; esac; done < tools/parallel/dl0066_spins.txt
fi
HF_HUB_DISABLE_XET=1 python3 tools/parallel/align.py DL-0066 en "$P" "$@" \
  --title "Instructions on Ānāpānasati Meditation for Beginners" --by "Bhikkhu Revata" \
  --source "Instructions on Ānāpānasati Meditation for Beginners by Bhikkhu Revata (Taiwan Bhāvanā Society of Theravāda Buddhasāsana, 2019)" \
  --pin "1:0=0" --pin "1:1=1" --pin "2:0=" --pin "3:0=@CONTENTS" \
  --ko-skip '^## 【법보시 찬탄 게송】|' \
  --fnpin "1=" --fnpin "=1" \
  --toc $ALIGN_EXTRA
