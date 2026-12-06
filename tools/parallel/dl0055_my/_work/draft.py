import sys,re
v,p=sys.argv[1],int(sys.argv[2])
L=open(f'o6/v{v}_{p:03d}.txt',encoding='utf-8').read().splitlines()
L=[l for l in L if l.strip()]
if L and (re.match(r'^[၀-၉]+\s',L[0]) or re.search(r'\s[၀-၉]+$',L[0]) or 'တရားတော်ကြီး' in L[0]): L=L[1:]
out=[]
for l in L:
    l=re.sub(r'[!;1](?=\s|$)','၊',l); l=re.sub(r'\](?=\s|$)','။',l); l=l.replace('.','').replace('ိ်','ိ')
    out.append(l)
print('\n'.join(out))
