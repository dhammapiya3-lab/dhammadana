"""python3 /tmp/settext.py 책 < 줄: 이야기번호|쪽|글머리|새글(\\n 으로 줄)  — 낱말 같은지 확인, 그려서 크기·줄 보고"""
import sys,json,glob
sys.path.insert(0,'/home/claude/sb/pipeline'); from render import render
book=sys.argv[1]; FORCE="-f" in sys.argv
for line in sys.stdin:
    if not line.strip(): continue
    st,pg,key,t=line.rstrip('\n').split('|'); pg=int(pg); t=t.replace('\\n','\n')
    f=glob.glob(f'/home/claude/sb/ko/{book}/{st}-*.json')[0]; d=json.load(open(f))
    bs=d[pg-1]['boxes']; hit=[b for b in bs if b.get('ko','').replace('\n',' ').startswith(key)]
    assert len(hit)==1,(st,pg,key,len(hit)); b=hit[0]
    assert b['ko'].split()==t.split(),('낱말 다름',st,pg)
    src=f'/home/claude/rv/{book}/{glob.os.path.basename(f)[:-5]}/{pg:02d}.jpg'
    def info(): 
        render(src,bs); return [(round(x['size'],1),x['texts']) for x in render.drawn if x.get('texts') and ' '.join(x['texts']).split()==b['ko'].split()][0]
    a=info(); old=b['ko']; b['ko']=t; c=info()
    keep = c[0]>=a[0]-(1.1 if FORCE else 0.6) and len(c[1])==t.count('\n')+1
    if not keep: b['ko']=old
    else: json.dump(d,open(f,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    print('씀' if keep else '안씀',st,pg,a[0],'->',c[0],' / '.join(c[1]))
