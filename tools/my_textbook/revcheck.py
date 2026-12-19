# 역방향 대조: 원서 뽑은 글의 한국어 조각이 번역 원고에 빠짐없이 있는지 (python3 revcheck.py bk1_my.md bk1_pages.txt [첫쪽])
import re,sys,unicodedata
md,src=sys.argv[1],sys.argv[2]; first=int(sys.argv[3]) if len(sys.argv)>3 else 1
def norm(s): return re.sub(r'[\s_"“”‘’\'·]+','',unicodedata.normalize('NFC',s))
M=norm(open(md).read())
pages=re.split(r'\n===== P(\d+) =====\n',open(src).read())
miss=[]
for i in range(1,len(pages),2):
    p=int(pages[i])
    if p<first: continue
    for ln in pages[i+1].split('\n'):
        if re.match(r'^\s*(\d+\s*과|Lesson \d)',ln): continue
        for m in re.finditer(r'[가-힣][가-힣0-9\s\.,!?~\-:;/…%+=()\[\]]*[가-힣]|[가-힣]',ln):
            c=norm(m.group(0)).strip('()[]')
            if c and c not in M:
                parts=[x for x in re.split(r'[\s(),\[\]/:;.?!~]+',m.group(0)) if re.search('[가-힣]',x)]
                bad=[x for x in parts if norm(x) not in M]
                if bad: miss.append((p,m.group(0).strip(),bad))
print('missing pieces:',len(miss))
for x in miss: print(x)
