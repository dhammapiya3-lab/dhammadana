#!/bin/sh
# ocrq.sh psm : v1 186..396, then v1 1..38, then v2 ; parallel 4
cd /home/claude/work/dl0055; P=$1; mkdir -p o$P
{ for i in $(seq 186 396); do printf '1 %03d\n' $i; done; for i in $(seq 1 38); do printf '1 %03d\n' $i; done; for i in $(seq 1 404); do printf '2 %03d\n' $i; done; } |
xargs -P 2 -L 1 sh -c 'o=o'$P'/v$0_$1; [ -s $o.txt ] || OMP_THREAD_LIMIT=1 tesseract img$0/$1.png $o -l mya --psm '$P' >/dev/null 2>&1'
echo done $P
