#!/bin/sh
# 『염신경 念身經』(DL-0081, 고요한소리 금구의 말씀·하나) 원서 대조 (운영자 요청, 2026-12-20)
#   영어: Ñāṇamoli Thera 옮김·Khantipālo 엮음, A Treasury of the Buddha's Discourses from the Majjhima-nikāya II,
#         'Kayagatasati Sutta — Mindfulness of the Body' (인쇄 80~91쪽 = PDF 90~101쪽, 스캔본 — 쪽 그림을 보며 옮겨 적은 글
#         tools/parallel/dl0081_en/<PDF 쪽>.md → en_dl0081.py)
#   빠알리: VRI 6차 결집본 MN 119 Kāyagatāsatisuttaṃ — pi_suttas.py (영어 짝을 다리로) — 맨 끝 줄, VRI·SC 폴더를 줄 때만
#   PYTHONPATH=tools/parallel/onnx_st sh tools/parallel/run_dl0081.sh [<VRI romn 폴더> <SC 폴더>]
#   원서에 없는 한국어: 속표지, 편집자 서(칸띠빨로 스님 서문 인용 ++ 문단만 원서 Introduction 과 짝), 참조 서적 목록,
#   '가부좌하고 앉는 요령', 판권지. 원서 속표지(2쪽 영어 글)는 경 제목 두 줄만 원서 제목과 짝.
#   원서에만: Introduction 소제목, 'The Sutta (85)' 는 한국어 경 제목과, 끝의 Notes(para. 52 주석서 풀이)는 짝 없음.
#   각주: 한국어 각주 2(kāyagatā sati) ↔ 원서 각주 1('gata'), 다른 각주는 서로 다른 풀이라 짝짓지 않음(--fn-cost 9).
set -e
python3 tools/parallel/en_dl0081.py
python3 tools/parallel/align.py DL-0081 en tools/out/parallel/DL-0081.en.paras.json \
  --title "Kayagatasati Sutta — Mindfulness of the Body" --by "Ñāṇamoli Thera (tr.), Phra Khantipālo (ed.)" \
  --source "A Treasury of the Buddha's Discourses from the Majjhima-nikāya (Middle Collection), Volume II — translated by Ven. Ñāṇamoli Thera, edited and arranged by Phra Khantipālo, Mahamakut Rajavidyalaya Press, Bangkok" \
  --gl-start '^NO-GLOSSARY$' --ko-skip '^## 가부좌하고|' \
  --pin '1:0+1:1+1:2+1:3=' --pin '2:0=0' --pin '2:1=1' --pin '2:2+2:3+2:4+2:5+2:6+2:7+2:8+2:9+2:10=' \
  --pin '3:0+3:1+3:2+3:3=' --pin '4:0+4:1+5:0+5:1=3' --pin '=2' \
  --pin '5:2+5:3+5:4+6:0+6:1+6:2+6:3+6:4+6:5+6:6+6:7=' --pin '7:0=5' --pin '=103' --pin '=104' \
  --fnpin 2=1 --fn-cost 9 $ALIGN_EXTRA
python3 tools/parallel/fix_heads.py DL-0081 en --write
python3 tools/parallel/ofn_fix.py DL-0081 en --write
python3 tools/parallel/repair.py DL-0081 en --write
python3 tools/parallel/mark_verse.py DL-0081 en --write
python3 tools/parallel/pdf_pages.py DL-0081 en --write
if [ -n "$2" ]; then python3 tools/parallel/pi_suttas.py DL-0081 "$1" "$2"; fi
