#!/bin/sh
# DL-0084『다르마빨라』(고요한소리 법륜·셋) 원서 대조 (운영자 요청, 2026-12-20) — 원서: Bhikkhu Sangharakshita, Anāgārika Dharmapāla: A Biographical Sketch
#   (BPS Wheel No. 70/71/72, Third Edition 1964 · Fourth Printing 1983, BPS Online Edition 2008 — calibre PDF 123쪽, PDF 쪽 = 쪽 이름)
#   sh tools/parallel/run_dl0084.sh [원서.pdf]   — 원서 PDF 를 주면 원서 글부터 다시 뽑음
#   한국어판은 '편역' — 원서를 줄이고 다듬어 옮김(원서에만 있는 문장이 많음).
#   원서에 없는 한국어 글: 속표지, 일러두기, 사진 쪽, 차례, 머리말(옮긴이), I 장 제목 아래 두 줄·'어둠 속 한 줄기 서광', II. 부록 전체, 판권지.
#   원서 속표지(한국어판 3쪽) ↔ 원서 2쪽 제목·지은이·출판사·총서 줄(손 짝). 원서 2~3쪽 판·이용 조건·기념 글은 한국어판에 없음(pq).
#   소제목 짝은 dl0084_heads.txt (--pin 과 --seg).
set -e
P=tools/out/parallel/DL-0084.en.paras.json
if [ -n "$1" ]; then python3 tools/parallel/en_dl0084.py "$1"; fi
set --
while IFS= read -r l; do case "$l" in \#*|'') ;; *) set -- "$@" --pin "$l" --seg "$l";; esac; done < tools/parallel/dl0084_heads.txt
if [ -f tools/parallel/dl0084_spins.txt ]; then
while IFS= read -r l; do case "$l" in \#*|'') ;; *) set -- "$@" --spin "$l";; esac; done < tools/parallel/dl0084_spins.txt
fi
python3 tools/parallel/align.py DL-0084 en "$P" "$@" \
  --title "Anāgārika Dharmapāla — A Biographical Sketch" --by "Bhikkhu Sangharakshita" \
  --source "Anāgārika Dharmapāla: A Biographical Sketch (Buddhist Publication Society, The Wheel Publication No. 70/71/72, Third Edition 1964, Fourth Printing 1983, BPS Online Edition 2008)" \
  --ko-skip '^## 머리말|^## I\. 아나가아리까' \
  --ko-skip '^## II\. 부록|' \
  --pin '1:0+1:1+1:2+1:3+1:4=' --pin '2:0=' \
  --pin '3:0=0+1' --pin '3:1=2+3' --pin '3:2=6' --pin '3:3=4' --pin '3:4=5' \
  --pin '4:0+4:1+4:2=' --pin '5:0=' \
  --pin '9:0=17' --pin '9:1+9:2+9:3=' --pin '=14' \
  --move '32-33>65' --move '207-208>216' --move '215-215>217' --move '210-212>227' --move '229-229>238' \
  --en-drop '^In 1919 and 1923 Mrs\. Foster' --en-abbr 'Col|Mme|St|Prof|Rev' --fn-cost 9 $ALIGN_EXTRA
python3 tools/parallel/fix_heads.py DL-0084 en --write
python3 tools/parallel/repair.py DL-0084 en --write
python3 tools/parallel/repair.py DL-0084 en --write   # 두 번 — '일기장에…' 문장이 두 조각이라 두 번째에 마저 합침
python3 tools/parallel/mark_verse.py DL-0084 en --write
python3 tools/parallel/pdf_pages.py DL-0084 en --write   # 원서 글 도구가 pdf 를 적으므로 규칙 없이 확인만
