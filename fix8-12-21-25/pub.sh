#!/bin/bash
# 작업 폴더 없이 파일만 바꿔 올리기: pub.sh 가지 "커밋 글" 목록파일(한 줄에 '저장소경로<TAB>파일')
[ -s "$3" ] || { echo "목록 없음"; exit 1; }; L=$(realpath "$3"); cd ${REPO:-/home/claude/dhammadana}; B=$1; export GIT_INDEX_FILE=/tmp/idx_$B
for k in 1 2 3 4; do
 git fetch -q origin $B; P=$(git rev-parse FETCH_HEAD); rm -f $GIT_INDEX_FILE; git read-tree $P
 [ -n "$4" ] && P=$P bash -c "$4"
 while IFS=$'\t' read -r p f; do git update-index --add --cacheinfo 100644,$(git hash-object -w "$f"),"$p"; done < "$L"
 C=$(printf '%s\n\nCo-Authored-By: Claude <noreply@anthropic.com>\n' "$2" | git commit-tree $(git write-tree) -p $P)
 git diff --stat $P $C | tail -45
 git push -q origin $C:refs/heads/$B && [ "$(git ls-remote origin refs/heads/$B | cut -f1)" = $C ] && { echo "$B 올림 ${C:0:8}"; exit 0; }
 sleep 5; done; echo "$B 실패"; exit 1
