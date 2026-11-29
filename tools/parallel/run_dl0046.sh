#!/bin/sh
# DL-0046『어디서 와서 어디로 가는가』 원서 대조 (운영자 요청, 2026-11-29) — 원서: The Doctrine of Paticcasamuppada by U Than Daing
#   (Society for the Propagation of Vipassana (Mogok Sayadaw's way), Than Htike Yadanar Offset — 서문 1967, dhammadownload.com 스캔 PDF)
#   sh tools/parallel/run_dl0046.sh [작업 폴더(o3·o4 글자 인식)]  — 폴더를 주면 원서 글부터 다시 뽑음 (en_dl0046.py)
#   한국어판에만 있는 것(옮긴이 소개·판권지·분류표·장마다 묘원 주해·옮긴이의 말)은 짝짓기에서 뺌.
#   원서에만 있는 것(Reviewer's Notes·사리 사진 설명)은 pq.
set -e
P=tools/out/parallel/DL-0046.en.paras.json
if [ -n "$1" ]; then python3 tools/parallel/en_dl0046.py "$1"; fi
set --
if [ -f tools/parallel/dl0046_spins.txt ]; then
while IFS= read -r l; do case "$l" in \#*|'') ;; *) set -- "$@" --spin "$l";; esac; done < tools/parallel/dl0046_spins.txt
fi
while IFS= read -r l; do case "$l" in \#*|'') ;; *) set -- "$@" --pin "$l" --seg "$l";; esac; done < tools/parallel/dl0046_heads.txt
# 용어집은 낱말마다 줄 짝 (pins_dl0046.py — 원서 문단 번호를 쓰므로 늘 원서 글을 뽑은 뒤에)
python3 tools/parallel/pins_dl0046.py > tools/out/parallel/DL-0046.gl.pins
while IFS= read -r l; do set -- "$@" --pin "$l" --seg "$l"; done < tools/out/parallel/DL-0046.gl.pins
i=0; while [ $i -lt 24 ]; do set -- "$@" --ko-skip '^## 주해\(註解\)|^## (제[0-9]+장|용어집)'; i=$((i+1)); done
python3 tools/parallel/align.py DL-0046 en "$P" "$@" \
  --title "The Doctrine of Paticcasamuppada (The Law of Dependent Origination)" --by "U Than Daing" \
  --source "The Doctrine of Paticcasamuppada by U Than Daing (Society for the Propagation of Vipassana, Mogok Sayadaw's way; Than Htike Yadanar Offset, Yangon)" \
  --ko-skip '^옮긴이 . 조영미|^\^\^ 어디서' --ko-skip '^\^\^ 《12연기|^## 서문' --ko-skip '^## 옮긴이의 말|' \
  --fn-cost 9 --toc $ALIGN_EXTRA
