# save.sh 편 "메시지" : out/편-*.jpg, g/?편*.jpg 를 저장소 가지에 올림
R=/home/claude/mr; cp out/$1-*.jpg $R/done/; cp g/[a-z]$1*.jpg $R/raw/; cp comp2.py crop.py fix*.py tone.py save.sh unz.sh gemini_queue.js p[0-9h]*.js $R/tools/; cd $R; git add -A; git commit -qm "$2"; git push -q origin mahasi-redraw 2>&1 | tail -2; git status -sb | head -3
