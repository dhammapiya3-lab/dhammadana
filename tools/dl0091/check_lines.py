#!/usr/bin/env python3
"""옮겨 적은 글 검수 그림 — 인쇄 줄 바로 아래에 우리 글을 붙임 (지침 2026-12-28, 본보기).
작업 폴더(저장소 밖)에서 돌린다. 그 폴더에 있어야 하는 것:
  p/i-NNN.jpg   쪽 그림 (0부터 센 PDF 쪽)
  seg.json      쪽마다 {lines:[[위,아래,왼쪽,오른쪽,금색 비율]…], notes:[…]} — 줄 자리 (seg_lines.py)
  items3.json   줄마다 글자 인식 글 [{n 쪽, k 'b'|'n', i 줄, s 차례, t 글}…]
  il/           결과 그림이 들어갈 빈 폴더
빨간 글자 = 글자 인식과 다른 글자(참고만 — 초록 글자도 모두 읽는다), ¶ 문단, <n> 각주 번호.
쪽 그림·인식 결과는 저장소에 올리지 않는다."""
import os
HERE=os.path.dirname(os.path.abspath(__file__))
# 인쇄 줄 바로 아래에 우리 글을 붙인 그림
import os
import json,re,cv2,numpy as np,difflib,sys
from PIL import Image,ImageDraw,ImageFont
B=open(HERE+'/body.md').read()
P={int(m[1]):m[2] for m in re.finditer(r'<<< (\d+)[^>]*>>>\n(.*?)(?=<<< |\Z)',B,re.S)}
seg=json.load(open('seg.json'));items=json.load(open('items3.json'))
by={}
for x in items: by.setdefault((x['n'],x['k'],x['i']),[]).append(x)
F=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',23,index=1)
def clean(t):
    t=re.sub(r'^!\[.*?\]\(.*?\)\s*$','',t,flags=re.M)
    t=re.sub(r'\[\^(\d+)\]:',r'\1)',t);t=re.sub(r'\[\^(\d+)\]',r'<\1>',t)
    t=re.sub(r'\n\s*\n+','¶',t.strip());return t.replace('\n','↵')
def page(n):
    s=seg[n]
    if not s: return None
    im=cv2.imread(f'p/i-{n:03d}.jpg')
    L=[('b',i,l) for i,l in enumerate(s['lines'])]+[('n',i,l) for i,l in enumerate(s['notes'])]
    T=clean(P.get(n-1,''))
    ocr='';own=[]
    for q,(k,i,l) in enumerate(L):
        for x in sorted(by.get((n,k,i),[]),key=lambda x:x['s']):
            for c in x.get('t',''):
                if not c.isspace(): ocr+=c;own.append(q)
    idx=[j for j,c in enumerate(T) if c not in ' ¶↵' and c not in '<>°*#^@:>+|'and not(c.isdigit() and re.match(r'\d*>',T[j:]))]
    a=''.join(T[j] for j in idx)
    sm=difflib.SequenceMatcher(None,a,ocr,autojunk=False)
    lab=[None]*len(T);bad=set()
    for tag,i1,i2,j1,j2 in sm.get_opcodes():
        for z in range(i1,i2):
            if tag=='equal': lab[idx[z]]=own[j1+z-i1]
            else:
                bad.add(idx[z])
                if tag=='replace': lab[idx[z]]=own[min(j2-1,j1+z-i1)]
    # 빈 곳 채우기
    last=None
    for j in range(len(T)):
        if lab[j] is None: lab[j]=last
        last=lab[j]
    nx=0
    for j in range(len(T)-1,-1,-1):
        if lab[j] is None: lab[j]=nx
        nx=lab[j]
    rows={};
    for j in range(len(T)): rows.setdefault(lab[j],[]).append(j)
    out=Image.new('RGB',(840,3200),'white');d=ImageDraw.Draw(out);y=26
    d.text((4,0),f'인쇄 {n-1}쪽',font=F,fill='blue')
    for q,(k,i,l) in enumerate(L):
        if l[1]<185 and l[3]-l[2]<60 and k=='b': continue
        c=im[max(0,l[0]-3):l[1]+3,max(0,l[2]-8):l[3]+8]; 
        c=Image.fromarray(c[:,:,::-1]);
        if c.width>830: c=c.resize((830,int(c.height*830/c.width)))
        h=min(c.height,60); out.paste(c.crop((0,0,c.width,h)),(6,y)); y+=h-2
        js=rows.get(q,[]); w=sum(F.getlength(T[j]) for j in js) or 1
        f=F
        x=14; sc=min(1.25,(c.width-16)/w); f=ImageFont.truetype(F.path,max(12,int(23*min(1,sc))),index=1)
        for j in js: d.text((x,y-3),T[j],font=f,fill='red' if j in bad else (0,90,0)); x+=f.getlength(T[j])
        y+=27
    return out.crop((0,0,840,min(3200,y+4)))
if __name__=='__main__':
    ns=[n for n in range(300) if seg[n] and n-1 in P]
    print(len(P),len(ns),[n for n in P if n+1 not in ns])
    k=0;M=[]
    for a in range(0,len(ns),2):
        g=[page(n) for n in ns[a:a+2]]
        W=Image.new('RGB',(1690,max(x.height for x in g)),'white')
        for z,x in enumerate(g): W.paste(x,(z*850,0))
        W.save(f'il/{a//2:03d}.jpg',quality=80); M.append(ns[a:a+2])
    print(len(M))
