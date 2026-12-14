#!/bin/sh
# DL-0065『사후세계의 갈림길』원서 대조 (운영자 요청, 2026-12-13)
#   원서: Five Visions of a Dying Man, by Ven. Rastrapal Mahathera — Bodhi Leaves No. 150
#         (Copyright © Kandy, Buddhist Publication Society, (2000) · BPS Online Edition © (2006))
#   sh tools/parallel/run_dl0065.sh [원서.pdf]   — PDF 를 주면 원서 글부터 다시 뽑음 (en_dl0065.py)
#   한국어판 속표지·일러두기·판권지는 원서에 없어 짝짓지 않음, '원서 속표지' ↔ 원서 1쪽 제목·지은이·Bodhi Leaves·저작권 줄.
#   원서 1쪽 무료 배포 안내(6), 3쪽 두 번 인쇄된 문단의 뒤의 것(24)은 짝 없음, 2쪽 빠알리 게송(pv)은 한국어판에 없음(번역만 실림).
#   33쪽 '＊ ＊ ＊'(31:0)은 짝 없음. 손 문장 짝(--spin): 머리말 감사의 말('Ph. D.' 에서 원서 문장이 갈림), 11쪽 게송 앞 문장·게송 번역, 27쪽 '내가 이렇게 허락한'.
#   한국어 각주 4개는 모두 역주, 원서 각주(Editor's note)는 한국어판에 없음 — 각주 짝 없음(--fn-cost 9).
set -e
P=tools/out/parallel/DL-0065.en.paras.json
if [ -n "$1" ]; then python3 tools/parallel/en_dl0065.py "$1"; fi
python3 tools/parallel/align.py DL-0065 en "$P" \
  --pin "1:0+1:1+1:2+1:3=" --pin "2:0+2:1=0+1+2" --pin "2:2+2:3+2:4=3+4+5" --pin "=6" \
  --pin "3:0+3:1+3:2=" \
  --pin "5:0=7" --seg "5:0=7" --pin "6:1=10" \
  --pin "7:0=11" --seg "7:0=11" --pin "=24" --pin "31:0=" \
  --spin "이 기회에 나는=In this short venture" --spin "그 스님께 궁금한 점을=I put my problem" \
  --spin "지옥에 떨어질 사람은=\"Those who will go" --spin "이것이 죽어가는 사람에게=These are the five visions" \
  --spin "내가 이렇게 허락한=This I did because" \
  --pin "37:0=69" --seg "37:0=69" --pin "37:1+37:2=70" \
  --ko-skip '^This translation was possible|' --fn-cost 9 \
  --title "Five Visions of a Dying Man" --by "Ven. Rastrapal Mahathera" \
  --source "Five Visions of a Dying Man, by Ven. Rastrapal Mahathera — Bodhi Leaves No. 150, Buddhist Publication Society, Kandy (2000), BPS Online Edition (2006)" \
  $ALIGN_EXTRA
python3 tools/parallel/pdf_pages.py DL-0065 en --write   # 원서 PDF 쪽 — '영어 원서 17쪽 (PDF 18쪽)' (2026-12-14, 규칙 pdf_pages.json)
