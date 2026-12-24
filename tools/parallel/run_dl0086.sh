#!/bin/sh
# DL-0086 원서 대조 다시 만들기 (운영자 요청, 2026-12-24) — 원서가 글마다 따로라 따로 짝지은 뒤 합침
#   첫째 글 '위빳싸나 수행 방법 안내'(1~20쪽) ↔ 『ဝိပဿနာအလုပ်ပေးတရားတော်』(마하시 사야도, dl0086_my1)
#   둘째 글 '수행 보고 방법 길라잡이'(21~53쪽) ↔ 『လမ်းခင်းစကားစု』(빤디따라마 사야도, dl0086_my)
#   sh tools/parallel/run_dl0086.sh        (torch 없으면 PYTHONPATH=tools/parallel/onnx_st)
#   V=1 또는 V=2 를 주면 그 글만 다시 짝지음(다른 글은 tools/out 에 있는 앞 결과로 합침)
set -e
J=content/parallel/DL-0086.my.json; T=tools/out/parallel
fix() {   # 권마다: 제목 나눔 → 손 바로잡기(두 번) → 게송 표시 → 따로 저장
  python3 tools/parallel/fix_heads.py DL-0086 my --write
  S=tools/parallel/repair_DL-0086.v$1.my.tsv
  if [ -f $S ]; then python3 tools/parallel/repair.py DL-0086 my --write --spec $S; python3 tools/parallel/repair.py DL-0086 my --write --spec $S; fi
  python3 tools/parallel/mark_verse.py DL-0086 my --write
  cp $J $T/DL-0086.v$1.my.json
}
python3 tools/dl0086_pages.py --a4 --write   # 손 짝은 화면용 PDF 쪽(1~53) 기준 — 끝에서 종이책 쪽으로 되돌림 (2026-12-24)
python3 tools/parallel/my_dl0086.py
if [ "${V:-1}" = 1 ]; then
  # 빤디따라마 사야도의 머리말(원서 1~5쪽, 문단 0~10)은 한국어판에 없음
  python3 tools/parallel/align.py DL-0086 my $T/DL-0086.v1.paras.json \
    --title "ဝိပဿနာအလုပ်ပေးတရားတော်" --by "မဟာစည်ဆရာတော်ဘုရားကြီး" \
    --base 0.2 --my-comma --ko-skip '^\^\^ 수행 보고 방법|^$' \
    --pin "=0-10" --pin "1:0=12" --pin "1:1=11" --pin "20:2=100"
  fix 1
fi
if [ "${V:-2}" = 2 ]; then
  set --
  while IFS= read -r l; do set -- "$@" "$l"; done <<EOF
$(python3 tools/parallel/pins_dl0086.py)
EOF
  while IFS= read -r l; do case "$l" in ''|'#'*) ;; *) set -- "$@" --spin "$l";; esac; done < tools/parallel/dl0086_spins.txt
  python3 tools/parallel/align.py DL-0086 my $T/DL-0086.v2.paras.json \
    --title "လမ်းခင်းစကားစု" --by "ပဏ္ဍိတာရာမ ရွှေတောင်ကုန်းသာသနာ့ရိပ်သာဆရာတော်" \
    --base 0.2 --my-comma \
    --ko-skip '^\^\^ 위빳싸나 수행 방법 안내|^\^\^ 수행 보고 방법' \
    --move "163-173>43" \
    --pin "21:0=0+1" --pin "21:1=2" --pin "=4-7" --pin "=174" --pin "22:0=163" --pin "53:0=" "$@"
  fix 2
fi
python3 tools/parallel/merge_dl0086.py
python3 tools/dl0086_pages.py --book --write
python3 tools/parallel/check_pairs.py DL-0086
