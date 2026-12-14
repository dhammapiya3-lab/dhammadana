#!/bin/sh
# DL-0062『염수경』 원서 대조 (운영자 요청, 2026-12-13) — 원서: Nyanaponika Thera, Contemplation of Feeling (Vedanā-Saṃyutta)
#   (BPS Wheel No. 303–304, © 1983, BPS Online Edition 2008 — https://urbandharma.org/pdf5/wh303.pdf, 운영자가 알려 준 주소)
#   sh tools/parallel/run_dl0062.sh [원서.pdf]   — 원서 PDF 를 주면 원서 글부터 다시 뽑음
#   한국어판(고요한소리 법륜·열둘)은 원서 Introduction 의 앞 네 문단(느낌의 정의·촉·여섯 감각·심소)을 책 끝 부록
#   「아비담마에서 본 느낌[受]의 위치」로 옮겨 실음 → --move '46-49>end'.
#   원서에 없는 한국어 글: 속표지, 일러두기·머리말(편집실 글), 들어가는 말·부록 끝 서명(불기 2527년·캔디·냐나뽀니까 합장), 판권지.
#   한국어판 29경 첫 절(세 가지 느낌)은 원서 'Text 30', 둘째 절부터는 원서 '31. Cessation'.
#   한국어판은 PTS 본 29경 차례 — 원서(6차 결집본 31경)가 '17–18'·'Texts 23–29'·'Text 30' 처럼 줄이거나 묶은 경도 모두 옮김.
set -e
P=tools/out/parallel/DL-0062.en.paras.json
if [ -n "$1" ]; then python3 tools/parallel/en_dl0062.py "$1"; fi
set --
while IFS= read -r l; do case "$l" in \#*|'') ;; *) set -- "$@" --spin "$l";; esac; done < tools/parallel/dl0062_spins.txt
python3 tools/parallel/align.py DL-0062 en "$P" "$@" \
  --title "Contemplation of Feeling" --by "Nyanaponika Thera" \
  --source "Contemplation of Feeling — The Discourse-Grouping on the Feelings (Vedanā-Saṃyutta) (Buddhist Publication Society, The Wheel Publication No. 303–304, BPS Online Edition 2008)" \
  --ko-skip '^\* 이 책은|^## 들어가는 말' \
  --ko-skip '^This translation was possible|' \
  --pin '1:1+1:2+1:3+1:4=' \
  --pin '2:0=0' --pin '2:1+2:2=1' --pin '2:3+2:4=2' --pin '2:5=3' --pin '2:6=6' --pin '2:7=4' --pin '2:8=5' \
  --pin '=7-10' --pin '=12' --pin '=43' --pin '=62' \
  --pin '9:0=42' --pin '74:0=@17–18. Many' --pin '109:0=@Texts 23' --pin '122:0=@31. Cessation' --pin '=@Text 30' \
  --pin '20:1+20:2+20:3=' --pin '139:0=' --pin '143:2+143:3+143:4=' \
  --move '46-49>end' \
  --seg '9:0=42' --seg '21:0=@1. Concentration' --seg '23:0=@2. Happiness' --seg '25:0=@3. Giving up' --seg '29:0=@4. The Bottomless' --seg '32:0=@5. To Be Known' --seg '34:0=@6. The Dart' --seg '40:0=@7. At the Sick Room—I' --seg '48:0=@8. At the Sick Room—II' --seg '55:0=@9. Impermanent' --seg '56:0=@10. Rooted' --seg '58:0=@11. Secluded' --seg '62:0=@12. In the Sky—I' --seg '64:0=@13. In the Sky—II' --seg '65:0=@14. The Guest' --seg '66:0=@15. Ānanda—I' --seg '70:0=@16. Ānanda—II' --seg '74:0=@17–18. Many' --seg '79:0=@19. Carpenter' --seg '91:0=@20. Bhikkhus' --seg '99:0=@21. Sīvaka' --seg '106:0=@22. Hundred' \
  --seg '109:0=@Texts 23' --seg '122:0=@Text 30' --seg '129:0=@Miscellaneous Texts' --seg '139:0=46' \
  --fnpin 30=13 --fnpin 27=14 --fnpin 53=21 \
  --toc $ALIGN_EXTRA
python3 tools/parallel/pdf_pages.py DL-0062 en --write   # 원서 PDF 쪽 — '영어 원서 17쪽 (PDF 18쪽)' (2026-12-14, 규칙 pdf_pages.json)
