#!/bin/sh
# DL-0092『초전법륜경 • 무아경』 — 밍군 사야도 초전법륜경 법문(한국어 147~228쪽) 미얀마어 원서 대조 (운영자 요청, 2027-01-03)
#   PYTHONPATH=tools/parallel/onnx_st sh tools/parallel/run_dl0092_my.sh
#   원서가 아닌 부분(짝 없음): 앞쪽 경전(1~146쪽 — 다른 책의 풀이·역자 글), 무아경 법문(229쪽부터 — 마하시 사야도, 원서 따로)
set -e
python3 tools/parallel/my_dl0092.py
K="146:3=0 146:0=6 149:0+149:1=15 150:0=20 150:4=31 151:0=34 152:3=38 153:2=42 156:3=59 158:2=74 160:2=77 163:1=91 163:4=95 163:6=97 164:2=100 170:3=126 171:3=132 173:9=152 174:0=155 174:4=158 176:3=170 177:4=173 179:3=189 181:2=205 182:3=217 183:0=221 184:0=228 184:5=235 186:2=248 189:2=273 193:0=299 198:3=333 200:0=344 202:7=374 204:4=385 211:3=454 212:0=460 213:0=467 216:0=489 217:1=498 218:0=504 220:3=521 221:0=525 221:4=530 221:7=534 222:0=537 222:6=545 223:0=547 224:1=559 224:4=562 225:4=579 227:0=589"
set --
for k in $K; do set -- "$@" --pin "$k"; case "$k" in 146:*|149:*) ;; *) set -- "$@" --seg "$k";; esac; done
for k in 129 178 261 326 352 367 415; do set -- "$@" --pin "=$k"; done
for k in 145:5 167:1 183:2 212:1 146:1 146:2 146:4 146:5; do set -- "$@" --pin "$k="; done
python3 tools/parallel/align.py DL-0092 my tools/out/parallel/DL-0092.my.paras.json "$@" \
  --title "ဓမ္မစကြာတရားတော်" --by "တိပိဋကဓရ မင်းကွန်းဆရာတော် ဘဒ္ဒန္တဝိစိတ္တသာရာဘိဝံသ" --source "『အရှင်ဝိစိတ္တသာရာဘိဝံသ၏ ဟောစဉ်တရားတော်များ (ဒသမတွဲ)』 인쇄 1~94쪽 (스캔본 PDF 15~108쪽, 글자층 없음 — 쪽 그림을 보며 옮겨 적음)" \
  --base 0.2 --my-comma --ko-nl --ko-join --ko-skip '^\^\^|^76년 11월 17일' --ko-skip '^:: \*\*무 아 경|' --ko-none '^!\[' $ALIGN_EXTRA
# 손 짝: 모든 문장을 읽고 정한 짝으로 묶음을 다시 만듦 (자동 짝은 원서 글(orig)과 머리 정보만 씀)
python3 tools/parallel/hand_dl0092_my.py
python3 tools/parallel/fix_heads.py DL-0092 my --write
if [ -f tools/parallel/repair_DL-0092.my.tsv ]; then python3 tools/parallel/repair.py DL-0092 my --write; python3 tools/parallel/repair.py DL-0092 my --write; fi
python3 tools/parallel/mark_verse.py DL-0092 my --write
