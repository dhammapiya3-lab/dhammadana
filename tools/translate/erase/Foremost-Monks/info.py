"""python3 info.py 편-쪽 … 상자 번호·자리·글"""
import json,glob,sys
IX=json.load(open('/tmp/w/ix.json'))
for k in sys.argv[1:]:
    s,n=k.split('-'); p=json.load(open(glob.glob(f'/home/claude/sb/ko/Foremost-Monks/{s}-*.json')[0]))[int(n)-1]
    for i,b in zip(IX[k],p['boxes']):
        if i is None: print(k,'x',b['wipe']); continue
        print(k,i,b['rect'],b.get('fs'),b['align'],'D' if b.get('dark') else '',b['ko'].replace('\n','/'),'| W',[[round(v) for v in r] for r in b.get('wipe',[])])
