# 6차 결집본 자따까 주석서에서 이야기 한 편을 잘라 txt로 저장한다.
# 사용: python3 get_source.py Kaṇḍinajātakavaṇṇanā  (이름이 안 맞으면 파일에서 'jātakavaṇṇanā'를 grep 해 정확한 철자 확인) [파일=s0513a1.att.xml] → /tmp/src/<이름>.txt
import sys,os,re,urllib.request
name=sys.argv[1]; fn=sys.argv[2] if len(sys.argv)>2 else 's0513a1.att.xml'
os.makedirs('/tmp/src',exist_ok=True); p='/tmp/src/'+fn+'.u8'
if not os.path.exists(p):
    raw=urllib.request.urlopen('https://raw.githubusercontent.com/VipassanaTech/tipitaka-xml/main/romn/'+fn).read()
    open(p,'w',encoding='utf-8').write(raw.decode('utf-16'))
s=open(p,encoding='utf-8').read()
i=s.find(name); assert i>=0, '이름을 못 찾음: '+name
k=s.find(name,i+len(name)); k=s.find('\n',k) if k>0 else -1   # 같은 이름이 끝맺음에 한 번 더 나옴(…vaṇṇanā N-ā)
t=re.sub(r'<[^>]+>','',s[i:k if k>0 else len(s)]); t=re.sub(r'\n\s*\n+','\n',t)
out='/tmp/src/'+re.sub(r'\W','',name)+'.txt'; open(out,'w',encoding='utf-8').write(t); print(out,len(t))
