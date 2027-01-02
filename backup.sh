#!/bin/bash
# 도구 백업: bash backup.sh NNN-이름  — 최신 jataka-tools 를 새로 받아 이 이야기 파일과 공용 도구만 넣고 push, zip 도 만든다(그림은 넣지 않음)
set -e; T=/home/claude/jataka_new; d=$1; no=${d:0:3}; B=$(mktemp -d)
git clone -q --depth 1 -b jataka-tools https://github.com/dhammapiya3-lab/dhammadana $B/jt; cd $B/jt; mkdir -p $d en gemini
cp $T/$d/*.py $T/$d/*.json $d/ ; cp $T/captions_$no.json .; cp $T/en/captions_${no}_en.json en/; cp $T/story_$no.json . 2>/dev/null || true
for f in README.md start.sh starcheck.py finish.py publish.py push.sh backup.sh sheet.py make_making.py compose.py restore.sh common.py make_template.py; do cp $T/$f .; done; mkdir -p picfix; cp $T/picfix/{README.md,picfix.py,faces.py,gemini_fix.js} picfix/; cp $T/gemini/{rules.txt,make_gemini_js.py,ui2026.js,zip.js,all.js,page.js} gemini/
git rm -q --ignore-unmatch $(git ls-files $d | while read f; do [ -e $T/$f ] || echo $f; done) x_none
git add -A; git diff --cached --quiet || git commit -qm "자따까 도구 백업: $d

Co-Authored-By: Claude <noreply@anthropic.com>"
git push -q origin jataka-tools; rm -f /tmp/jataka_tools.zip; python3 - "$PWD" <<'P'
import sys,os,zipfile
r=sys.argv[1]; z=zipfile.ZipFile('/tmp/jataka_tools.zip','w',zipfile.ZIP_DEFLATED)
for a,ds,fs in os.walk(r):
    if '.git' in ds: ds.remove('.git')
    for f in fs: z.write(os.path.join(a,f),os.path.relpath(os.path.join(a,f),r))
P
echo "백업 끝 $(git log --oneline | head -1)"; ls -la /tmp/jataka_tools.zip
