#!/bin/sh
# DL-0086 원서 대조 다시 만들기 (운영자 요청, 2026-12-24): 둘째 글 '수행 보고 방법 길라잡이' ↔ 미얀마어 원서 『လမ်းခင်းစကားစု』
#   sh tools/parallel/run_dl0086.sh        (torch 없으면 PYTHONPATH=tools/parallel/onnx_st)
set -e
python3 tools/parallel/my_dl0086.py
set --
while IFS= read -r l; do set -- "$@" "$l"; done <<EOF
$(python3 tools/parallel/pins_dl0086.py)
EOF
while IFS= read -r l; do case "$l" in ''|'#'*) ;; *) set -- "$@" --spin "$l";; esac; done < tools/parallel/dl0086_spins.txt
python3 tools/parallel/align.py DL-0086 my tools/out/parallel/DL-0086.my.paras.json \
  --title "လမ်းခင်းစကားစု" --by "ပဏ္ဍိတာရာမ ရွှေတောင်ကုန်းသာသနာ့ရိပ်သာဆရာတော်" \
  --base 0.2 --my-comma \
  --ko-skip '^\^\^ 위빳싸나 수행 방법 안내|^\^\^ 수행 보고 방법' \
  --move "163-173>43" \
  --pin "21:0=0+1" --pin "21:1=2" --pin "=4-7" --pin "=174" --pin "22:0=163" --pin "53:0=" "$@"
python3 tools/parallel/fix_heads.py DL-0086 my --write
[ -f tools/parallel/repair_DL-0086.my.tsv ] && python3 tools/parallel/repair.py DL-0086 my --write && python3 tools/parallel/repair.py DL-0086 my --write
python3 tools/parallel/mark_verse.py DL-0086 my --write
python3 tools/parallel/check_pairs.py DL-0086
