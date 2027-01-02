# 새 대화에서 한 번: 작업 폴더를 되살림 (저장소는 /home/claude/sb 에 storybooks-src 가지로 먼저 받음). PDF 1.4GB, 약 10분 — 뒤에서 돌릴 것
set -e
T=/home/claude/sb/tools/translate/erase/Pannasa; F=/home/claude/pn
mkdir -p $F /tmp/w /tmp/x /home/claude/pdfL/im /home/claude/pdfi
cp $T/*.py $T/*.sh $F/; for f in $T/*.json $T/*.txt; do [ -f "$f" ] && cp "$f" $F/ || true; done
tar xzf $T/data/base.tgz -C $F; tar xzf $T/data/ko_wip.tgz -C /home/claude/sb/ko
gunzip -c $T/data/fl3.json.gz > /tmp/w/fl3.json; gunzip -c $T/data/fl2.json.gz > /tmp/w/fl2.json; cp $T/data/meas.json $T/data/ix.json /tmp/w/
cd /home/claude/pdfL
for i in 1 2; do [ -s p$i.ok ] || { curl -sfL --retry 3 -C - -o p$i.pdf https://dharma-storybooks.net/Pannasa/Pannasa-$i.pdf; pdfimages -j p$i.pdf im/$i; echo ok > p$i.ok; }; done
for f in im/*.jpg; do ln -sf $PWD/$f /home/claude/pdfi/; done
# 쪽 짝: 2027-01-02 에 그림으로 맞춘 것 (803쪽 + 둘째 PDF 의 겹친 표지 1장)
python3 - <<'P'
import json,os
m=json.load(open('/home/claude/sb/tools/translate/erase/Pannasa/data/map.json')); m={k:'/home/claude/pdfi/'+v for k,v in m.items()}
assert len(m)==803 and all(os.path.exists(v) for v in m.values()); json.dump(m,open('/tmp/map.json','w'))
P
cd $F; python3 pdfsetup.py
