#!/bin/bash
# 미얀마어 듣기 소리 구조 검사 — bash tools/my_tts_test/sound.sh <ID>   (my_tts_publish.py 도 함께 돌림, 소리는 /tmp/mau/<ID>/ 로 받음)
b=$1; cd "$(dirname "$0")/../.."; python3 tools/my_tts_publish.py $b || exit 1
mkdir -p /tmp/mau/$b
for f in $(git ls-tree --name-only origin/my-tts $b/); do git show origin/my-tts:$f > /tmp/mau/$f; done
for j in /tmp/mau/$b/*.json; do m=${j%.json}.mp3; echo "--- $(basename $m) $(ffprobe -v error -show_entries format=duration -of csv=p=0 $m)초 긴 빈소리 $(ffmpeg -i $m -af silencedetect=n=-45dB:d=2.5 -f null - 2>&1 | grep -c silence_d)"; python3 tools/my_tts_test/sound_one.py $b $j | cut -c1-150; done
