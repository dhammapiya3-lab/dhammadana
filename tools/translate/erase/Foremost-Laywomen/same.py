import json,glob,subprocess,re
n=0
for f in sorted(glob.glob('/home/claude/sb/ko/Foremost-Laywomen/*.json')):
    a=json.load(open(f)); b=json.loads(subprocess.check_output(['git','-C','/home/claude/sb','show','ee25914:'+f.split('/sb/')[1]])); g=lambda d:[(p['img'],[re.sub(r'\s','',x['ko']) for x in p['boxes'] if x['ko'].strip()]) for p in d]
    n+=g(a)!=g(b); 
    for i,(x,y) in enumerate(zip(g(a),g(b)),1):
        if x!=y: print('다름',f[-20:],i)
    # 띄어쓰기까지
    h=lambda d:[re.sub(r'\s+',' ',x['ko']) for p in d for x in p['boxes'] if x['ko'].strip()]
    for x,y in zip(h(a),h(b)):
        if x!=y: print(x,'|',y)
print('낱말 다른 편',n)
