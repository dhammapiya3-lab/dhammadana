set -e
D=/tmp/jt; cd $D; git fetch -q origin jataka-tools; git reset -q --hard FETCH_HEAD
mkdir -p fix9-1-30/scene; cp /home/claude/fix9/*.py /home/claude/fix9/*.js /home/claude/fix9/bk.sh fix9-1-30/; cp /home/claude/fix9/nocorner.txt /home/claude/fix9/{drive,all2,box,prompts}.json /home/claude/fix9/up/prompts2.json fix9-1-30/ ; cp /home/claude/fix9/marks2.json /home/claude/fix9/n2.json fix9-1-30/; cp /home/claude/cap/z2.json fix9-1-30/; cp /home/claude/fix9/hz.json /home/claude/fix9/G.json fix9-1-30/; mkdir -p fix9-1-30/scene/old; cp /home/claude/scene/old/*.json fix9-1-30/scene/old/; cp /home/claude/scene/*.json /home/claude/scene/write.py fix9-1-30/scene/; cp /home/claude/jataka_new/captions_028.json .
mkdir -p picfix; cp /home/claude/jataka_new/picfix/{README.md,picfix.py,faces.py,gemini_fix.js} picfix/; cp /home/claude/jataka_new/finish.py /home/claude/jataka_new/backup.sh /home/claude/jataka_new/README.md .; cp /home/claude/jataka_new/README.md README.md; git add -A; git commit -qm "1~20번·26~30번 그림 고치기 도구와 26~30번 그림 해설 초안

Co-Authored-By: Claude <noreply@anthropic.com>" || true
git push -q origin HEAD:jataka-tools; git log --oneline -1
