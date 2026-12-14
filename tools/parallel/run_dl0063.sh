#!/bin/sh
# DL-0063『업-재생-윤회의 가르침』 원서 대조 (운영자 요청, 2026-12-13) — 원서: Ashin Ottama, The Message in the Teachings of Kamma, Rebirth, & Saṃsāra (BPS Wheel 425/427, 1998, BPS Online Edition 2011)
#   sh tools/parallel/run_dl0063.sh [ottama-ashin_1998_message-in-samsara.pdf]
#   원서 PDF 를 주면 원서 글부터 다시 뽑음
#   한국어판 1쪽 속표지·일러두기·저자 소개·판권지는 짝 없음, 원서 속표지 ↔ 원서 2쪽, 시작하며 끝 서명 ↔ 7쪽 서명,
#   용어 설명(가나다·한국어판 차례로 다시 늘어놓음)은 로마자 낱말로 따로 짝(--gl-dash, 본문 앞이라 --gl-mid)
set -e
P=tools/out/parallel/DL-0063.en.paras.json
if [ -n "$1" ]; then python3 tools/parallel/en_dl0063.py "$1"; fi
set --
while IFS= read -r l; do case "$l" in \#*|'') ;; *) set -- "$@" --pin "$l" --seg "$l";; esac; done < tools/parallel/dl0063_heads.txt
python3 tools/parallel/align.py DL-0063 en "$P" --toc "$@" \
  --title "The Message in the Teachings of Kamma, Rebirth, & Saṃsāra" --by "Ashin Ottama" \
  --source "ottama-ashin_1998_message-in-samsara.pdf (Buddhist Publication Society, Wheel 425/427, 1998, BPS Online Edition 2011)" \
  --gl-start '^\*\*붓다\*\*' --gl-end '^## 업-재생-윤회를' --gl-mid --gl-dash \
  --ko-skip '^\*\*아신 옷따마\*\*$|' \
  --pin "1:0+1:2+1:3=" --pin "3:0+3:1=" \
  --pin "2:0+2:1+2:2+2:3=0" --pin "2:4=1" --pin "2:5=2+3" --pin "2:6+2:7+2:8=4+5+6+7+8" \
  --pin "7:1+7:2+7:3=50" --pin "=13" --pin "=306" \
  --spin "이 글은 ‘붓다의 원음’과=As the background" --spin "이와 같이 업에 대해=This model of kamma" \
  --spin "‘내가 더 낫다.’=It is worth noting" --spin "어제나 몇 해 전의=Just as we accept"
python3 tools/parallel/pdf_pages.py DL-0063 en --write   # 원서 PDF 쪽 — '영어 원서 17쪽 (PDF 18쪽)' (2026-12-14, 규칙 pdf_pages.json)
