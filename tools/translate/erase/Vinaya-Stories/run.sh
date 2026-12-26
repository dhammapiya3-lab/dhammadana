cd /home/claude/vs; rm -f /tmp/w/meas.json; python3 panel.py >/tmp/w/p1.log && python3 meas.py > /tmp/w/m1.log && python3 panel.py > /tmp/w/panel.log; grep -v '→' /tmp/w/panel.log; python3 same.py
