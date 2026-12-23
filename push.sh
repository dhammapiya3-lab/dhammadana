#!/bin/bash
# 올리기: bash push.sh story_NNN.json  — publish.py 를 돌리고 두 저장소에 push. 다른 작업이 먼저 올려 거절되면 최신으로 맞춰 다시 넣는다(최대 4번).
T=/home/claude/jataka_new; J=$(readlink -f "$1"); NAME=$(python3 -c "import json,sys;m=json.load(open(sys.argv[1]));print(m['name'])" "$J")
TT=$(python3 -c "import json,sys;m=json.load(open(sys.argv[1]));print(m['title'])" "$J")
# 별 표식이 남아 있으면 올리지 않음 (운영자 요청, 2026-12-24). 눈으로 보고 별이 아닌 것이 확실할 때만 STAROK=1 bash push.sh …
D=$(ls -d $T/${NAME%%-*}-*/ | head -1)
[ -d "$D/out" ] && [ -d "$D/out_en" ] || { echo "완성본 폴더(out·out_en)를 찾지 못함: $D"; exit 1; }
python3 $T/starcheck.py "$D/out" "$D/out_en" || [ "$STAROK" = 1 ] || { echo '별 표식 의심 — 올리지 않음. 그 장을 확대해 보고 지운 뒤 다시'; exit 1; }
M="새로 그린 자따까: $TT

Co-Authored-By: Claude <noreply@anthropic.com>"
one(){ # 저장소 브랜치 넣을곳
 for k in 1 2 3 4; do
  cd $1; [ "$2" = storybooks-src ] && git sparse-checkout set --no-cone "/new/New-Jataka/$NAME*"
  git fetch -q --depth 1 origin $2 && git reset -q --hard FETCH_HEAD || return 1
  python3 $T/publish.py "$J" >/dev/null || return 1
  git add --sparse $3; git diff --cached --quiet && { echo "$2: 이미 올라가 있음"; return 0; }
  git commit -qm "$M"; git push -q origin HEAD:$2 && [ "$(git ls-remote origin refs/heads/$2|cut -f1)" = "$(git rev-parse HEAD)" ] && { echo "$2 올림 $(git rev-parse --short HEAD)"; return 0; }
  sleep 5; done; echo "$2 실패"; return 1; }
one /home/claude/dhammadana storybooks-src new && one /home/claude/site storybooks storybooks/data
