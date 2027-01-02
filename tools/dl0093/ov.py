# 인쇄 줄 바로 아래에 우리 글: ov.py 첫쪽 끝쪽 한장쪽수 배율 [lat]
import json,sys,numpy as np
from PIL import Image,ImageDraw,ImageFont
from lib import *
import os
P=pages();S={int(k):v for k,v in json.load(open('seg.json')).items()}
S[26]=sum([[x] if x!=[1086,1165] else [[1086,1116],[1137,1165]] for x in S[26]],[])
S[133]=sum([[x] if x!=[1070,1149] else [[1070,1100],[1120,1149]] for x in S[133]],[])
K='/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc'
F=ImageFont.truetype(K,27,index=1)
LT=[f for f in ('/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf') if os.path.exists(f)][0]
G=ImageFont.truetype(LT,25)
fo=lambda c: G if ord(c)<0x1f00 and not 0x1100<=ord(c)<0x1200 else F
def lines(n):
    L=[l for l in P[n] if l.strip()];R=S[n]
    if len(L)==len(R): return [(L[i],R[i]) for i in range(len(L))]
    t=next((i for i,l in enumerate(L) if l.startswith('#') and not l.startswith('##')),None)
    if n in(3,5): return [(L[i],R[i]) for i in range(len(L))] 
    if n==175: 
        return [(l,r) for l,r in zip([x for x in L if x!='# 판권지'],R)]
    tt=[i for i,l in enumerate(L) if l.startswith('#') and not l.startswith('##')]
    b=len(L)-tt[-1]-1;o=[(L[-b+i],R[-b+i]) for i in range(b)]
    top=[(L[i],R[i]) for i in range(tt[0])]
    y=R[-b][0]-250; box=[(L[i],[y+(0 if len(tt)==1 and j==0 else 0)+j*48+(60 if len(tt)==1 else 35),y+j*48+(130 if len(tt)==1 else 88)]) for j,i in enumerate(tt)]
    return top+box+o
def draw(l,w):
    t=clean(l); ws=[fo(c).getlength(c) for c in t]; tot=sum(ws) or 1; im=Image.new('RGB',(w,38),'white');d=ImageDraw.Draw(im);x=0;k=(w-12)/tot
    for c,a in zip(t,ws): d.text((x+4,0 if fo(c) is F else 5),c,font=fo(c),fill=(0,100,0));x+=a*min(k,1.6)
    if l.rstrip().endswith('+-'): d.text((w-12,4),'-',font=G,fill='red')
    elif l.rstrip().endswith('+'): d.text((w-14,4),'+',font=G,fill='red')
    return im
def page(n,flt=None):
    im=Image.open(f'p/{n+1:03d}.png').convert('L');A=np.array(im)<120;B=[]
    for l,(a,b) in lines(n):
        if flt and not flt(l): continue
        r=A[a:b];c=np.where(r[:,15:im.width-15].sum(0)>0)[0]
        if len(c)==0: continue
        x0,x1=c[0]+15,c[-1]+16
        cr=im.crop((max(0,x0-4),a-3,min(im.width,x1+12),b+4)).convert('RGB');B.append(cr);B.append(draw(l,cr.width))
    return B
if __name__=='__main__':
    a,b,k,s=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4])
    for g,i in enumerate(range(a,b+1,k)):
        C=[]
        for n in range(i,min(b,i+k-1)+1):
            if n not in P: continue
            B=page(n);W=Image.new('RGB',(905,sum(x.height+(0 if x.height!=38 else 4) for x in B)+40),'white');ImageDraw.Draw(W).text((2,0),str(n),font=G,fill='blue');y=30
            for x in B: W.paste(x,(4,y));y+=x.height+(0 if x.height!=38 else 4)
            C.append(W)
        W=Image.new('RGB',(sum(c.width for c in C),max(c.height for c in C)),'white');x=0
        for c in C: W.paste(c,(x,0));x+=c.width
        W.resize((int(W.width*s),int(W.height*s)),3).save(f'v{g}.png');print(i,W.size)
