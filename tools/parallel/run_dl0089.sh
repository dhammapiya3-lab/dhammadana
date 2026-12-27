#!/bin/sh
# DL-0089『한여름에 내린 비』 원서 대조 (운영자 요청, 2026-12-27) — Raindrops in Hot Summer (Penang, 1994)
#   PYTHONPATH=tools/parallel/onnx_st sh tools/parallel/run_dl0089.sh
#   손 짝은 pins_dl0089.py(쪽마다 제목 = 경계) · dl0089_spins.txt(문장). 원서에 없는 한국어 글: 감사의 말, 역자 후기, 보시자 명단, 판권지. '우 빤디따 사야도' 소개는 원서 뒤표지 글(--move).
set -e
python3 tools/parallel/en_dl0089.py
python3 tools/parallel/pins_dl0089.py > tools/out/parallel/dl0089.args
set --
while IFS= read -r l; do set -- "$@" "$l"; done < tools/out/parallel/dl0089.args
if [ -f tools/parallel/dl0089_spins.txt ]; then
while IFS= read -r l; do case "$l" in \#*|'') ;; *) set -- "$@" --spin "$l";; esac; done < tools/parallel/dl0089_spins.txt
fi
for p in 1=1 2=2 3=3 4=4 5= 6=5 7=6 8=7 9= 10=8 11=9 12=10 13=11 14= 15= 16=12 17=13 18=14 =15 19=16 20=17 21=18 =19 22=20 23=21 24=22 25= 26= 27=23 28= 29=24 =25 30=26 31= =27 32=28 33= 34= 35=29; do set -- "$@" --fnpin "$p"; done
python3 tools/parallel/align.py DL-0089 en tools/out/parallel/DL-0089.en.paras.json "$@" \
  --title "Raindrops in Hot Summer" --by "Sayadaw U Pandita" --source "Raindrops in Hot Summer: Words of Advice from Sayadaw U Pandita (Malaysian Buddhist Meditation Centre, Penang, 1994)" \
  --ko-skip '^## 역자 후기|' --ko-none '^!\[' --ko-nl --toc $ALIGN_EXTRA
python3 tools/parallel/fix_heads.py DL-0089 en --write
if [ -f tools/parallel/repair_DL-0089.en.tsv ]; then python3 tools/parallel/repair.py DL-0089 en --write; python3 tools/parallel/repair.py DL-0089 en --write; fi
python3 tools/parallel/mark_verse.py DL-0089 en --write
python3 tools/parallel/pdf_pages.py DL-0089 en
# 원서 각주 28 하나를 한국어판이 각주 32·33 둘로 나눠 옮김 — 두 각주 창 모두에 원서 각주를 보임
python3 - <<'P'
import json
f = 'content/parallel/DL-0089.en.json'; s = open(f, encoding='utf-8').read(); d = json.loads(s)
n = d['fn']['32']; a = f'"32": {n}' if f'"32": {n}' in s else f'"32":{n}'
assert s.count(a) == 1
if '33' not in d['fn']: s = s.replace(a, a + (', ' if ': ' in a else ',') + a.replace('"32"', '"33"')); json.loads(s); open(f, 'w', encoding='utf-8').write(s)
print('각주 33 → 원서 각주 28')
P
