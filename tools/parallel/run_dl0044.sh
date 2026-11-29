#!/bin/sh
# DL-0044『위빠사나 수행자의 근기를 돕는 아홉 요인』원서 대조 (운영자 요청, 2026-11-29)
#   원서: The Nine Essential Factors which Strengthen the Indriya of a Vipassanā Yogi
#         by Sayādaw Ashin Kuṇḍalābhivaṁsa, translated by Khin Mya Mya (for free distribution, April 2004)
#   sh tools/parallel/run_dl0044.sh [원서.pdf]   — PDF 를 주면 원서 글부터 다시 뽑음 (en_dl0044.py)
#   한국어판 옮긴이 소개·판권지, 11쪽 '아홉 요인' 시, '옮기고 나서'는 원서에 없어 짝짓지 않음.
#   원서 BIOGRAPHY 제목(한국어판 저자 소개는 제목 없음)·CONCLUSION·낱말 표·감사의 말은 한국어판에 없음.
set -e
P=tools/out/parallel/DL-0044.en.paras.json
if [ -n "$1" ]; then python3 tools/parallel/en_dl0044.py "$1"; fi
set --
if [ -f tools/parallel/dl0044_spins.txt ]; then
while IFS= read -r l; do case "$l" in \#*|'') ;; *) set -- "$@" --spin "$l";; esac; done < tools/parallel/dl0044_spins.txt
fi
while IFS= read -r l; do case "$l" in \#*|'') ;; *) set -- "$@" --pin "$l" --seg "$l";; esac; done < tools/parallel/dl0044_heads.txt
while IFS= read -r l; do case "$l" in \#*|'') ;; *) set -- "$@" --pin "$l" --seg "$l";; esac; done < tools/parallel/dl0044_motto.txt   # 요약(Motto) 문단 짝
python3 tools/parallel/align.py DL-0044 en "$P" "$@" \
  --move "180-183>219" --pin "=125" --pin "8:0+8:1=" --pin "=1924-1928" --pin "3:3=" --pin "=4" --pin "7:0=6" \
  --title "The Nine Essential Factors which Strengthen the Indriya of a Vipassanā Yogi" --by "Sayādaw Ashin Kuṇḍalābhivaṁsa" \
  --source "The Nine Essential Factors which Strengthen the Indriya of a Vipassanā Yogi by Sayādaw Ashin Kuṇḍalābhivaṁsa, translated by Khin Mya Mya (for free distribution, April 2004)" \
  --ko-skip '^옮긴이 \*\*김봉이|^\^\^ \*\*위빠사나 수행자의 근기를 돕는\*\*' --ko-skip '^## 옮기고 나서|' \
  --en-semi --toc $ALIGN_EXTRA
