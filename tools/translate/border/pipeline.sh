set -e
B=$1
cd /home/claude/sb && git checkout -q ko/$B && cd /home/claude/tools
python3 cardfit.py $B > /tmp/fitlog.txt
python3 revert_small.py $B /tmp/fit_ok.txt
python3 fixall.py $B /tmp/ef_ok.txt /tmp/ef_man.txt > /tmp/eflog.txt
cat /tmp/ef_ok.txt >> /tmp/fit_ok.txt
python3 revert_small.py $B /tmp/ef_ok.txt
python3 lines2.py $B > /tmp/after.txt; tail -1 /tmp/after.txt
