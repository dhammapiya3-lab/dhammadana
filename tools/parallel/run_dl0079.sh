#!/bin/sh
# 『위나야 II』(DL-0079) ↔ Ṭhānissaro Bhikkhu, The Buddhist Monastic Code II (2026-12-20)
#   sh tools/parallel/run_dl0079.sh [원서.epub 원서.pdf]
# 원서 두 파일을 주면 원서 글부터 다시 뽑음(en_bmc.py — 글은 EPUB, 쪽은 PDF), 안 주면 지금 paras.json 으로.
# torch 가 없는 작업 공간: PYTHONPATH=tools/parallel/onnx_st sh tools/parallel/run_dl0079.sh (LaBSE ONNX 판)
set -e
cd "$(dirname "$0")/../.."
if [ -n "$2" ]; then python3 tools/parallel/en_bmc.py 2 "$1" "$2"; fi
python3 tools/parallel/segs_dl0079.py > tools/out/parallel/DL-0079.en.args.txt
xargs -d '\n' -a tools/out/parallel/DL-0079.en.args.txt python3 tools/parallel/align.py DL-0079 en tools/out/parallel/DL-0079.en.paras.json \
  --title 'The Buddhist Monastic Code II: The Khandhaka Rules' --by 'Ṭhānissaro Bhikkhu (Geoffrey DeGraff)' --source 'https://www.dhammatalks.org/vinaya/bmc/'
python3 tools/parallel/fix_heads.py DL-0079 en --write
python3 tools/parallel/ofn_fix.py DL-0079 en --write
python3 tools/parallel/repair.py DL-0079 en --write
python3 tools/parallel/mark_verse.py DL-0079 en --write
python3 tools/parallel/pdf_pages.py DL-0079 en --write
