#!/bin/bash
# 새 대화(새 작업 공간)에서 자따까 도구를 되살린다.
# 사용: bash restore.sh   (GitHub dhammapiya3-lab/dhammadana 의 jataka-tools 브랜치에서 받음)
set -e
T=/home/claude/jataka_new
if [ ! -f $T/compose.py ]; then
  git clone -q --depth 1 -b jataka-tools https://github.com/dhammapiya3-lab/dhammadana.git /tmp/jt
  mkdir -p $T && cp -r /tmp/jt/. $T/ && rm -rf $T/.git /tmp/jt
fi
mkdir -p /home/claude/fonts && cp -n $T/fonts/*.ttf /home/claude/fonts/ 2>/dev/null || true
pip install -q --break-system-packages opencv-python-headless pillow numpy 2>/dev/null || true
python3 $T/gemini/make_gemini_js.py >/dev/null
echo "도구 준비 완료: $T"
