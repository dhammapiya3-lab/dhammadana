set -e
T=/home/claude/sb/tools/translate/erase/Pannasa; F=/home/claude/pn
cp $F/*.py $F/*.sh $T/; cp $F/*.json $F/*.txt $T/ 2>/dev/null || true; tar czf $T/data/ko_wip.tgz -C /home/claude/sb/ko Pannasa; tar czf $T/data/base.tgz -C $F base; cp /tmp/w/meas.json /tmp/w/ix.json $T/data/
cd /home/claude/sb; git add tools/translate/erase; git add ko/Pannasa; [ -d fix/Pannasa ] && git add fix/Pannasa; git commit -qm "$1"; git pull -q --rebase --autostash origin storybooks-src; git push -q origin HEAD:storybooks-src; git log -1 --format='%h %s'; git show --stat HEAD | grep -c "ko/Pannasa"
