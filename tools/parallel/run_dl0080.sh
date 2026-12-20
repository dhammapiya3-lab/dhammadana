#!/bin/sh
# 『구도의 마음, 자유 — 까알라아마 경』(DL-0080) 원서 대조 (운영자 요청, 2026-12-20)
#   영어: 이 책 「부록 Ⅰ 영어 원문」(소마 스님 영역, BPS Wheel No. 8) — en_dl0080.py 가 본문에서 꺼냄(원서 PDF 없음)
#   빠알리: VRI 6차 결집본 — pi_suttas.py (영어 짝을 다리로) — 아래 맨 끝 줄, VRI·SC 폴더를 줄 때만
#   PYTHONPATH=tools/parallel/onnx_st sh tools/parallel/run_dl0080.sh [<VRI romn 폴더> <SC 폴더>]
#   한국어판의 원서 속표지·일러두기·차례, 부록 Ⅰ·Ⅱ·저자 소개·판권지는 짝짓지 않음.
set -e
python3 tools/parallel/en_dl0080.py
python3 tools/parallel/align.py DL-0080 en tools/out/parallel/DL-0080.en.paras.json \
  --title "Kālāma Sutta — The Buddha’s Charter of Free Inquiry" --by "Soma Thera" \
  --source "Kālāma Sutta — The Buddha’s Charter of Free Inquiry, Soma Thera — The Wheel Publication No. 8, Buddhist Publication Society, Kandy (1987) — 이 책 부록 Ⅰ 영어 원문 · 같은 글 Access to Insight: https://accesstoinsight.org/lib/authors/soma/wheel008.html" \
  --gl-start '^NO-GLOSSARY$' --ko-skip '^>> \*\*°°KĀLĀMA|^## 머리말' --ko-skip '^## 부록 Ⅰ' \
  --pin '1:0+1:1+1:2+1:5=' --pin '1:3=0' --pin '1:4=1' --pin '5:0=2' --pin '9:0=8' --pin '9:2=10' --pin '10:3=12' \
  --pin '11:0=13' --pin '11:1+11:2=' --pin '28:3=54' \
  --fn-cost 9 $ALIGN_EXTRA
python3 tools/parallel/fix_heads.py DL-0080 en --write
python3 tools/parallel/ofn_fix.py DL-0080 en --write
python3 tools/parallel/repair.py DL-0080 en --write
python3 tools/parallel/mark_verse.py DL-0080 en --write
python3 tools/parallel/pdf_pages.py DL-0080 en --write
# 빠알리: 손 경계 tools/parallel/dl0080_pi_bounds.txt (VRI s0302m·s0304m·s0402m2, SC sn12.68·sn35.153·an3.65 _pli/_en.json 을 한 폴더에)
if [ -n "$2" ]; then python3 tools/parallel/pi_suttas.py DL-0080 "$1" "$2"; fi
