#!/bin/sh
# DL-0073『사마타 그리고 위빳사나』 원서 대조 (운영자 요청, 2026-12-15)
#   원서: Knowing and Seeing (Fifth Revised Edition), the Pa-Auk Tawya Sayadaw
#         (Pa-Auk Meditation Centre, Singapore 2019 — 운영자가 준 PDF 332쪽, PDF 쪽 = 인쇄 쪽 + 17)
#   sh tools/parallel/run_dl0073.sh [원서.pdf]   — 원서 PDF 를 주면 en_dl0073.py 부터, 안 주면 지금 paras.json 으로
#
#   한국어판(2009 교정판)은 원서의 옛 판을 옮긴 것이고 원서 Introduction(인쇄 1~28쪽)을 책 끝 '저자 서문'으로 옮겨 실음
#   → --move 로 원서 Introduction 을 Talk 9 다음(The Forty Meditation Subjects 앞)으로 옮겨 짝지음(그 묶음에 순서 메모).
#   한국어판에만 있는 것: 출판 안내 아래 약어·일러두기·역자 서문(머리말~맺는 말), 역자 후기·출간에 부쳐·파욱 명상센터 정보·
#   법보시 공덕 → --ko-skip. 원서에만 있는 것: 판권 면·Foreword(First Edition)·표·The Forty Meditation Subjects·
#   Editorial Notes·약어·용어 풀이·연락처 → en_dl0073.py 가 pq 로 뺌(찾아보기는 뽑지 않음).
#   손 짝: 속표지(제목·법문/옮김 줄) ↔ 원서 제목·'Talks and Questions&Answers … by the Pa-Auk Tawya Sayadaw',
#          예경문 ↔ Namo Tassa 다섯 줄, 출판 안내 ↔ 판권 면 'The material in this book may be reproduced …',
#          일반 목차 ↔ CONTENTS, 상세한 목차 ↔ CONTENTS (IN DETAIL).
set -e
P=tools/out/parallel/DL-0073.en.paras.json
if [ -n "$1" ]; then python3 tools/parallel/en_dl0073.py "$1"; fi
# 원서 문단 번호 찾기(글 첫머리로)
idx() { python3 -c "
import json,sys;P=json.load(open('$P'))
k=sys.argv[1]; n=int(sys.argv[2]) if len(sys.argv)>2 else 1
hit=[i for i,p in enumerate(P) if p['t'].startswith(k)]
print(hit[n-1])" "$@"; }
I0=$(idx 'INTRODUCTION[^9]'); T1=$(idx 'Talk 1 '); F40=$(idx 'THE FORTY MEDITATION SUBJECTS')
I1=$((T1 - 1))
TITLE=$(idx 'Knowing and Seeing (Fifth'); BY=$(idx 'Talks and Questions'); MAT=$(idx 'The material in this book')
C1=$(idx 'CONTENTS'); C2=$(idx 'CONTENTS' 2); C2B=$(idx '(IN DETAIL)')
H1=$(idx 'Namo Tassa'); H5=$(idx 'Sambuddhassa.')
# 법문 N 표지('^^ 법문 N')·첫 쪽('**법문 N**'·제목) ↔ 원서 'Talk N …' 제목
TP=""
for x in "1 31 32" "2 68 69" "3 99 100" "4 136 137" "5 205 206" "6 234 235" "7 263 264" "8 307 308" "9 327 328"; do
  set -- $x
  TN=$(python3 -c "
import json;P=json.load(open('$P'))
i=next(i for i,p in enumerate(P) if p['k']=='h' and (p['t']=='Talk $1' or p['t'].startswith('Talk $1 ')))
print(i if P[i]['t']!='Talk $1' else '%d+%d'%(i,i+1))")
  TP="$TP --pin $2:0+$3:0+$3:1=$TN"
done
set --
if [ -f tools/parallel/dl0073_spins.txt ]; then
while IFS= read -r l; do case "$l" in \#*|'') ;; *) set -- "$@" --spin "$l";; esac; done < tools/parallel/dl0073_spins.txt
fi
HF_HUB_DISABLE_XET=1 python3 tools/parallel/align.py DL-0073 en "$P" "$@" \
  --title "Knowing and Seeing (Fifth Revised Edition)" --by "the Pa-Auk Tawya Sayadaw" \
  --source "Knowing and Seeing (Fifth Revised Edition), Talks and Questions&Answers at a Meditation Retreat in Taiwan, by the Pa-Auk Tawya Sayadaw (Pa-Auk Meditation Centre, Singapore, 2019)" \
  --move "$I0-$I1>$F40" \
  --pin "1:1=$TITLE" --pin "1:2=$BY" --pin "1:0+1:3=" --pin "2:0+2:1=" \
  --pin "3:0+3:1+3:2=$H1-$H5" --pin "4:0=$MAT" \
  --pin "5:0=$C1" --pin "6:0=$C2+$C2B" $TP \
  --ko-skip '^## 약어|^\^\^ 법문 1$' --ko-skip '^## 역자 후기|' \
  --toc $ALIGN_EXTRA
python3 tools/parallel/fix_heads.py DL-0073 en --write
python3 tools/parallel/ofn_fix.py DL-0073 en --write
python3 tools/parallel/repair.py DL-0073 en --write
python3 tools/parallel/fix_heads.py DL-0073 en --write   # repair 가 소제목끼리 짝지은 곳(오문 인식과정)의 제목·본문을 다시 나눔
python3 tools/parallel/mark_verse.py DL-0073 en --write
python3 tools/parallel/pdf_pages.py DL-0073 en --write
python3 tools/parallel/fix_dl0073_p209.py   # 표가 있는 PDF 209쪽 본문 두 줄
python3 tools/parallel/fix_dl0073_contacts.py   # 부록 2 개인 이름·전화번호·이메일을 뺌 (운영자 결정 2026-12-28)
