#!/bin/bash
# 새 대화에서 한 번에 준비: bash /tmp/jt/start.sh  (저장소는 add_repo 로 먼저 붙일 것). 도구를 새로 만들지 않는다.
set -e; U=https://github.com/dhammapiya3-lab/dhammadana; H=/home/claude; cd /
mkdir -p $H/jataka_new; cp -r "$(dirname "$(readlink -f "$0")")"/. $H/jataka_new/; rm -rf $H/jataka_new/.git
bash $H/jataka_new/restore.sh
[ -d $H/dhammadana ] || { git clone -q --depth 1 --filter=blob:none --sparse -b storybooks-src $U $H/dhammadana; git -C $H/dhammadana sparse-checkout set --no-cone '/new/New-Jataka/032*'; }
[ -d $H/site ] || { git clone -q --depth 1 --filter=blob:none --sparse -b storybooks $U $H/site; git -C $H/site sparse-checkout set storybooks/data; }
echo "준비 끝. 마지막 이야기: $(ls -d $H/jataka_new/[0-9]*-* | tail -1)"
