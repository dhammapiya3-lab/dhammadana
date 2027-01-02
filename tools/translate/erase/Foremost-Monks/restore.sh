# 새 대화에서 한 번: 작업 폴더를 되살림 (저장소는 /home/claude/sb 에 storybooks-src 가지로 먼저 받음). 약 10분
set -e
T=/home/claude/sb/tools/translate/erase/Foremost-Monks; F=/home/claude/fm
mkdir -p $F /tmp/w /tmp/x /home/claude/pdf/im /home/claude/pdfi /home/claude/lv
cp $T/*.py $T/*.sh $T/*.json $T/*.txt $F/; cp $T/get_live.py /home/claude/lv/get.py
tar xzf $T/data/base.tgz -C $F; tar xzf $T/data/ko_wip.tgz -C /home/claude/sb/ko
gunzip -c $T/data/fl3.json.gz > /tmp/w/fl3.json; gunzip -c $T/data/fl2.json.gz > /tmp/w/fl2.json; cp $T/data/meas.json $T/data/ix.json /tmp/w/
cd /home/claude/pdf
for i in 1 2 3; do [ -s m$i.pdf ] || curl -sfL --retry 2 -o m$i.pdf https://dharma-storybooks.net/Foremost-Monks/Foremost-Monks-$i.pdf; pdfimages -j m$i.pdf im/$i; done
for f in im/*.jpg; do ln -sf $PWD/$f /home/claude/pdfi/; done
cd $F; python3 - <<'P'
# 쪽 짝: 802장이 차례 그대로임을 2027-01-02 에 그림으로 확인함
import json,glob,os
K=[f'{os.path.basename(f)[:-5]}/{n:02d}.jpg' for f in sorted(glob.glob('/home/claude/fm/base/*.json')) for n in range(1,len(json.load(open(f)))+1)]
P=sorted(glob.glob('/home/claude/pdfi/*.jpg')); assert len(K)==len(P)==802,(len(K),len(P)); json.dump(dict(zip(K,P)),open('/tmp/map.json','w'))
P
python3 pdfsetup.py
