# 작업 중 자료를 저장소 가지에 저장 (사이트 그림 ko/Pannasa 는 커밋하지 않음)
set -e
T=/home/claude/sb/tools/translate/erase/Pannasa; F=/home/claude/pn
cp $F/*.py $F/*.sh $T/; cp $F/*.json $F/*.txt $T/ 2>/dev/null || true; tar czf $T/data/ko_wip.tgz -C /home/claude/sb/ko Pannasa; tar czf $T/data/base.tgz -C $F base; gzip -nc /tmp/w/fl3.json > $T/data/fl3.json.gz; cp /tmp/w/meas.json /tmp/w/ix.json $T/data/
cd /home/claude/sb; git add tools/translate/erase; [ -d fix/Pannasa ] && git add fix/Pannasa; git status --short | grep -v '^ M ko/' | head; git commit -qm "$1"; git pull -q --rebase --autostash origin storybooks-src; git push -q origin HEAD:storybooks-src; git log -1 --format='%h %s'
