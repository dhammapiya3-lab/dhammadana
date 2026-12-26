set -e
T=/home/claude/jataka_new; cd $T
run(){ d=$1; src=$2; no=${d:0:3}; shift 2; N=$(python3 -c "import json;print(len(json.load(open('$T/captions_$no.json'))))")
 python3 compose.py $src captions_$no.json /home/claude/fix6/$OUT/$d $N "$@" ; CAPFONT=$T/fonts/LiberationSerif-Regular.ttf python3 compose.py $src en/captions_${no}_en.json /home/claude/fix6/$OUT/$d-en $N "$@"; }
for S in raw new; do OUT=out_$S
 for no in 012 013 014; do mkdir -p /home/claude/fix6/s_$S/$no; for f in /home/claude/fix6/$S/${no}_*; do n=$(basename $f | sed 's/^..._\(..\).*/\1/'); python3 -c "import cv2,sys;cv2.imwrite(sys.argv[2],cv2.imread(sys.argv[1]))" $f /home/claude/fix6/s_$S/$no/scene_$n.png; done; done
 mkdir -p /home/claude/fix6/$OUT/{012-nigrodhamiga,013-kandi,014-vatamiga}{,-en}
 run 012-nigrodhamiga /home/claude/fix6/s_$S/012 $(ls /home/claude/fix6/s_$S/012 | sed 's/scene_//;s/.png//')
 run 013-kandi /home/claude/fix6/s_$S/013 05 16
 run 014-vatamiga /home/claude/fix6/s_$S/014 01 03 08 26
done
