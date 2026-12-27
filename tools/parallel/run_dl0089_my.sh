#!/bin/sh
# DL-0089『한여름에 내린 비』 미얀마어 원서 대조 (운영자 요청, 2026-12-27)
#   PYTHONPATH=tools/parallel/onnx_st sh tools/parallel/run_dl0089_my.sh
#   원서에 없는 한국어 글: 저자 소개·감사의 말·서문·차례·부록(불교 문화 코스)·역자 후기·보시자 명단·판권지. 원서 앞쪽(표지·판권·အမှာစာ·차례)은 짝 없음 — 미얀마어 화면 앞쪽 장(content/my-extra/DL-0089.json)
set -e
python3 tools/parallel/my_dl0089.py
python3 tools/parallel/pins_dl0089_my.py > tools/out/parallel/dl0089_my.args
set --
while IFS= read -r l; do set -- "$@" "$l"; done < tools/out/parallel/dl0089_my.args
python3 tools/parallel/align.py DL-0089 my tools/out/parallel/DL-0089.my.paras.json "$@" \
  --title "ပဏ္ဍိတာရာမ ရွှေတောင်ကုန်း သာသနာ့ရိပ်သာ ကျေးဇူးရှင်ဆရာတော်၏ အဆိုအမိန့်များ" --by "ပဏ္ဍိတာရာမ ရွှေတောင်ကုန်း ဆရာတော် ဦးပဏ္ဍိတ" --source "ပဏ္ဍိတာရာမ ရွှေတောင်ကုန်း သာသနာ့ရိပ်သာ ကျေးဇူးရှင်ဆရာတော်၏ အဆိုအမိန့်များ (미얀마어·영어 합본 1쇄, 2014년 12월, 스캔본 PDF 178쪽 — 쪽 그림을 보며 옮겨 적음)" \
  --base 0.2 --my-comma --ko-nl --ko-skip '^## 빤디따라마 쉐따웅꼰|^## 명성' --ko-skip '^## 부록|' --ko-none '^!\[' $ALIGN_EXTRA
python3 tools/parallel/fix_heads.py DL-0089 my --write
if [ -f tools/parallel/repair_DL-0089.my.tsv ]; then python3 tools/parallel/repair.py DL-0089 my --write; python3 tools/parallel/repair.py DL-0089 my --write; fi
python3 tools/parallel/mark_verse.py DL-0089 my --write
