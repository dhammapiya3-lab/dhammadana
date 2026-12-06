import sys,re
v,p=sys.argv[1],int(sys.argv[2])
t=open(f'ou{v}.txt',encoding='utf-8').read()
parts=re.split(r'━+\s*페이지\s*(\d+)\s*━+',t)
d={int(parts[i]):parts[i+1] for i in range(1,len(parts),2)}
print(d.get(p,'(없음)').strip())
