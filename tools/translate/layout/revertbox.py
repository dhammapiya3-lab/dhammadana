import json,subprocess,glob,sys
# python3 /tmp/rv.py 책 이야기번호 쪽 글머리
B,st,pg,key=sys.argv[1],sys.argv[2],int(sys.argv[3]),sys.argv[4]
f=glob.glob(f'ko/{B}/{st}-*.json')[0]
old=json.loads(subprocess.check_output(['git','show','HEAD:'+f])); new=json.load(open(f)); n=0
for i,b in enumerate(new[pg-1]['boxes']):
    if b.get('ko','').replace('\n',' ').startswith(key): new[pg-1]['boxes'][i]=old[pg-1]['boxes'][i]; n+=1
assert n==1,n
json.dump(new,open(f,'w',encoding='utf-8'),ensure_ascii=False,indent=1); print('되돌림',st,pg,key)
