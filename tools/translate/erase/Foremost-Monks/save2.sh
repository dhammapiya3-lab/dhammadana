set -e
T=/home/claude/sb/tools/translate/erase/Foremost-Monks; F=/home/claude/fm
cp $F/*.py $F/*.sh $F/*.json $F/*.txt $T/; tar czf $T/data/ko_wip.tgz -C /home/claude/sb/ko Foremost-Monks; cp /tmp/w/meas.json /tmp/w/ix.json $T/data/
cd /home/claude/sb; git add tools/translate/erase fix/Foremost-Monks ko/Foremost-Monks; git commit -qm "$1"; git pull -q --rebase --autostash origin storybooks-src; git push -q origin HEAD:storybooks-src; git log -1 --format='%h %s'; git show --stat HEAD | grep -c "ko/Foremost-Monks"
