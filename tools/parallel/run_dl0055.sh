#!/bin/sh
# DL-0055『마하시 사야도의 12연기』 원서 대조 (운영자 요청, 2026-12-06) — 원서: Venerable Mahāsi Sayādaw, A Discourse on Dependent
#   Origination (translated by U Aye Maung, edited by Bhikkhu Pesala; first published March 1982, Online Edition August 2013 — 운영자가 준 PDF)
#   sh tools/parallel/run_dl0055.sh [원서.pdf]   — 원서 PDF 를 주면 원서 글부터 다시 뽑음
#   소제목 짝: tools/parallel/dl0055_heads.txt → pins_dl0055.py (--pin·--seg·--move), 문장 손 짝 dl0055_spins.txt, 문단 손 짝 dl0055_pins.txt
#   한국어판은 8장에 안식·이식·덤덤한 느낌·신식을 먼저 싣고 9·10장 — 원서 Auditory~Tactile 을 'From Contact, Feeling Arises' 앞으로 옮겨 짝지음.
#   한국어판에만 있는 글: 판권지·속표지·마하시 사야도의 생애와 업적·차례, 후기·부록(연기의 분류표·도표). 원서에만 있는 글: 편집자 머리말·사진(pq).
set -e
P=tools/out/parallel/DL-0055.en.paras.json
if [ -n "$1" ]; then python3 tools/parallel/en_dl0055.py "$1"; fi
set --
while IFS= read -r l; do set -- "$@" "$l"; done <<EOT
$(python3 tools/parallel/pins_dl0055.py)
EOT
if [ -f tools/parallel/dl0055_spins.txt ]; then
  while IFS= read -r l; do case "$l" in \#*|'') ;; *) set -- "$@" --spin "$l";; esac; done < tools/parallel/dl0055_spins.txt
fi
if [ -f tools/parallel/dl0055_pins.txt ]; then
  while IFS= read -r l; do case "$l" in \#*|'') ;; *) set -- "$@" --pin "$l";; esac; done < tools/parallel/dl0055_pins.txt
fi
python3 tools/parallel/align.py DL-0055 en "$P" "$@" \
  --title "A Discourse on Dependent Origination" --by "Venerable Mahāsi Sayādaw (translated by U Aye Maung, edited by Bhikkhu Pesala)" \
  --source "A Discourse on Dependent Origination, Online Edition August 2013 (Association for Insight Meditation)" \
  --ko-skip '^## 판권지|^## 1\. 연기' --ko-skip '^## 후기|' \
  --fn-cost 9 --ko-join --toc $ALIGN_EXTRA
# 각주 짝 — 한국어 각주는 거의 역자 풀이라 저절로 짝짓지 않고(--fn-cost 9) 뜻이 같은 셋만 손으로 (한국어 각주 번호가 장마다 1부터라
#   번호와 쪽 순번 fnpg 로): 91쪽 순번 [^2] 깔라빠 ↔ 원서 31쪽 각주 1, 92쪽 순번 [^4] 소레야 ↔ 원서 31쪽 각주 2, 305쪽 순번 [^21] 삼모하위노다니 ↔ 원서 115쪽 각주 1
python3 - <<'PY'
import json
p = 'content/parallel/DL-0055.en.json'; d = json.load(open(p)); O = d['orig']
ix = lambda n: next(i for i, o in enumerate(O) if o['k'] == 'fn' and o['t'].startswith('[^%s]:' % n))
d['fn'] = {'2': ix('p31-1'), '4': ix('p31-2'), '21': ix('p115-1')}; d['fnpg'] = {'2': 91, '4': 92, '21': 305}
json.dump(d, open(p, 'w'), ensure_ascii=False, separators=(',', ':'))
PY
python3 tools/parallel/dl0055_cross.py --write   # 한국어판이 문장 차례를 바꿔 옮긴 곳 (dl0055_cross.txt)
python3 tools/parallel/pdf_pages.py DL-0055 en --write   # 원서 PDF 쪽 — '영어 원서 17쪽 (PDF 18쪽)' (2026-12-14, 규칙 pdf_pages.json)
# ---- 미얀마어 원서 짝 (2026-12-06) — 영어 짝(위)을 다리로. 원서 글: tools/parallel/dl0055_my/ (옮겨 적은 쪽) ----
python3 tools/parallel/my_dl0055.py
HF_HUB_DISABLE_XET=1 python3 tools/parallel/pivot_my.py --book DL-0055
python3 tools/parallel/toc.py DL-0055 my
python3 tools/parallel/fix_heads.py DL-0055 my --write
python3 tools/parallel/refine_ko_my.py DL-0055 --write   # 묶음 안 미얀마어 문장을 한국어 줄에 다시 나눔
for t in ofn_fix repair fix_heads mark_verse; do python3 tools/parallel/$t.py DL-0055 my --write; done   # 손 짝: repair_DL-0055.my.tsv
python3 tools/parallel/check_pairs.py DL-0055
