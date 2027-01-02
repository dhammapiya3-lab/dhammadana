# bash take.sh b → fix10_b.zip 을 풀어 붙임 (통째 p*.jpg, 조각 q*.jpg)
cd /home/claude/fix10; rm -f p[0-9].jpg q[0-9].jpg; PF="python3 /home/claude/jataka_new/picfix/picfix.py"; K=$($PF ug /mnt/user-data/uploads/Downloads/fix10_$1.zip); echo $K
W=$(echo $K | tr ' ' '\n' | grep -v ^c | tr '\n' ' '); C=$(echo $K | tr ' ' '\n' | grep ^c | tr '\n' ' ')
[ -n "${W// /}" ] && $PF paste p $W; [ -n "${C// /}" ] && $PF cpaste q $C; ls p[0-9].jpg q[0-9].jpg 2>/dev/null
