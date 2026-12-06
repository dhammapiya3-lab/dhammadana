#!/bin/sh
# usage: ocr.sh psm  -> o<psm>/v<v>_<nnn>.txt, skip done
cd /home/claude/work/dl0055; P=$1; mkdir -p o$P
for v in 1 2; do for f in img$v/*.png; do b=$(basename $f .png); o=o$P/v${v}_$b
 [ -s $o.txt ] && continue; OMP_THREAD_LIMIT=1 tesseract $f $o -l mya --psm $P >/dev/null 2>&1; done; done
echo done $P
