# 작업 중 자료를 저장소 가지에 저장 (사이트 그림 ko/Foremost-Monks 는 커밋하지 않음)
set -e
T=/home/claude/sb/tools/translate/erase/Foremost-Monks; F=/home/claude/fm
cp $F/*.py $F/*.sh $F/*.json $F/*.txt $T/; tar czf $T/data/ko_wip.tgz -C /home/claude/sb/ko Foremost-Monks; gzip -nc /tmp/w/fl3.json > $T/data/fl3.json.gz; cp /tmp/w/meas.json /tmp/w/ix.json $T/data/
cd /home/claude/sb; git add tools/translate/erase fix/Foremost-Monks; git status --short | grep -v '^ M ko/' | head; git commit -qm "$1"; git pull -q --rebase --autostash origin storybooks-src; git push -q origin HEAD:storybooks-src; git log -1 --format='%h %s'
