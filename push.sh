#!/bin/bash
# 올리기: bash push.sh story_NNN.json  — publish.py 를 돌리고 두 저장소에 push. 다른 작업이 먼저 올려 거절되면 최신으로 맞춰 다시 넣는다(최대 4번).
T=/home/claude/jataka_new; J=$(readlink -f "$1"); NAME=$(python3 -c "import json,sys;m=json.load(open(sys.argv[1]));print(m['name'])" "$J")
TT=$(python3 -c "import json,sys;m=json.load(open(sys.argv[1]));print(m['title'])" "$J")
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
