"""python3 refit.py 편-쪽… | list : 옛 덮개 네모(base rect) 가운데로 글을 다시 놓음 → refit.json (panel.py 가 man.py 뒤에 읽음, man.py 에 p/R 이 있으면 그쪽이 이김)
글쪽목록(고칠쪽_1회차*.txt)의 쪽과, 글이 base 네모 밖으로 4 넘게 나간 상자. '남은' 이 적힌 쪽은 base 네모 전체에서 획을 지움(wide)"""
import json,glob,os,re,sys
import panel as P
from panel import lay,width,join
N={}
for f in ('고칠쪽_1회차.txt','고칠쪽_1회차b.txt'):
    for l in open(f):
        m=re.match(r'(\d\d-\d+)[ :]+(.*)',l)
        if m: N.setdefault(m[1],''); N[m[1]]+=' '+m[2]
PP=json.load(open('/tmp/w/pp.json')) if os.path.exists('/tmp/w/pp.json') else {}
IX=json.load(open('/tmp/ko0/ix.json')); J=json.load(open('refit.json')) if os.path.exists('refit.json') else {}
AR=sys.argv[1:]; cnt=0
NARROW={k:.87 for k in '28-2 28-4 28-7 28-3 29-1 30-2 30-13 31-10 31-4 33-11 29-15 29-5 30-4 30-6 30-14 31-5 33-7 36-4 36-5 37-3 37-26 38-4 38-9 39-13 40-8 40-16 40-22 41-10 43-1 43-3 43-7 46-9 47-2 47-7 48-3 48-4 48-5 48-6 48-8 48-12 47-9 36-13 40-7'.split()}
for f in sorted(glob.glob('base/*.json')):
    s=os.path.basename(f)[:2]; B=json.load(open(f)); K=json.load(open('/tmp/ko0/Pannasa/'+os.path.basename(f)))
    for n,(b,k) in enumerate(zip(B,K),1):
        key=f'{s}-{n}'
        if AR and key not in AR: continue
        if not (s in('01','03','04') and key not in('04-7','04-12','03-6') or int(s)>27 or s=='27' and n>17): continue
        cur={i:x for i,x in zip(IX[key],k['boxes']) if i is not None}; R={}
        for i,bx in enumerate(b['boxes']):
            r=bx['rect']; x=cur.get(i)
            if not x or not bx['ko'].strip(): continue
            fs=x['fs']; L=x['ko'].split('\n'); w=max(width(fs,t) for t in L); h=len(L)*fs*1.25; q=x['rect']; cx=(q[0]+q[2])/2; cy=(q[1]+q[3])/2; al=x['align']
            out=max(r[0]-(cx-w/2),cx+w/2-r[2],r[1]-(cy-h/2),cy+h/2-r[3]) if al!='left' else max(r[1]-(cy-h/2),cy+h/2-r[3])
            if key not in N and out<=4 and not AR: continue
            kk=f'{key}:{i}'; e=P.MEAS.get(kk,{}).get('E'); z=PP.get(kk); W,H=r[2]-r[0],r[3]-r[1]; X,Y=(r[0]+r[2])/2,(r[1]+r[3])/2
            if z and (z[3]-z[1]<.45*H or z[2]-z[0]<.35*W): z=None
            if z:
                ey=e and e[1]>=z[1]-5 and e[3]<=z[3]+6; ex=e and e[0]>=z[0]-8 and e[2]<=z[2]+8 and e[2]-e[0]>.5*(z[2]-z[0]); Y=(z[1]+z[3])/2; H=z[3]-z[1]
                if ey and abs((e[1]+e[3])/2-Y)>8: Y=(e[1]+e[3])/2; H=max(2*min(Y-z[1],z[3]-Y)+4,e[3]-e[1]+6)
                X=(e[0]+e[2])/2 if ex else X; W=min(W,max((z[2]-z[0])*1.06,e[2]-e[0] if ex else 0))
            elif e and e[1]>=r[1]-6 and e[3]<=r[3]+6 and e[3]-e[1]>.3*H: Y=(e[1]+e[3])/2; H=max(2*min(Y-r[1],r[3]-Y)+4,e[3]-e[1]+6)
            NR=key in NARROW and len(bx['ko'])>34
            if NR: W*=NARROW[key]
            cap=max(16.6,min(bx.get('em',18),30)); src=join(key+(f':{i}' if i else ''),bx['ko']); t=None
            for a,c,lo in ((10,5,15.2),(5,2,13.6),(-.06*W,-1,12.6),(-.1*W,-4,10)) if not NR else ((4,4,14.5),(0,1,12.6),(-2,-3,11.4),(-4,-7,10)):
                z=lay(src,W-a,H-c,cap,lo=lo,eh=H-c)
                if z and (t is None or z[0]>t[0]): t=z
                if t and t[0]>=lo: break
            if not t: print('안 들어감',key,i,r,src[:30]); continue
            R[i]=dict(c=[X,Y],fs=float(t[0]),ko=t[1],al=al,x0=q[0]+3 if al=='left' else None,wide=bool(re.search('남은|그대로|획|첫 글자|따옴표|영어',N.get(key,''))),r=r)
        # 위아래로 붙은 상자(제목+본문): 겹치면 벌리고, 안 들어가면 본문을 다시 짬
        def bb(v): LL=v['ko'].split('\n'); w=max(width(v['fs'],t) for t in LL); h=len(LL)*v['fs']*1.25; return [v['c'][0]-w/2,v['c'][1]-h/2,v['c'][0]+w/2,v['c'][1]+h/2]
        O=sorted(R,key=lambda i:b['boxes'][i]['rect'][1]+b['boxes'][i]['rect'][3])
        for i in O:
            for j in O:
                if O.index(j)<=O.index(i): continue
                v,u=R[i],R[j]; A,C=bb(v),bb(u); ri,rj=b['boxes'][i]['rect'],b['boxes'][j]['rect']
                if min(A[2],C[2])-max(A[0],C[0])<.3*min(A[2]-A[0],C[2]-C[0]) or u['c'][1]<v['c'][1]-4 and rj[1]<ri[3]-8: continue
                want=max(5,.35*u['fs']); zi,zj=PP.get(f'{key}:{i}'),PP.get(f'{key}:{j}'); same=zi and zj and min(zi[3],zj[3])-max(zi[1],zj[1])>.5*min(zi[3]-zi[1],zj[3]-zj[1]) and min(zi[2],zj[2])-max(zi[0],zj[0])>.5*min(zi[2]-zi[0],zj[2]-zj[0])
                if C[1]-A[3]>=want: continue
                T_,B_=(min(zi[1],zj[1],ri[1]+4),max(zi[3],zj[3]) ) if same else (ri[1]+1,rj[3]-1); B_=min(B_,rj[3]+10); T_=max(T_,ri[1]-10); hi,hj=A[3]-A[1],C[3]-C[1]
                if hi+hj+want>B_-T_-2:
                    if v['fs']>18: v['fs']=max(18,v['fs']*.85); hi=bb(v)[3]-bb(v)[1]
                    W=rj[2]-rj[0] if not zj else min(rj[2]-rj[0],zj[2]-zj[0]); H=B_-T_-2-want-hi; t=None
                    for a_ in (8,3,-.06*W): 
                        t2=lay(join(f'{key}:{j}',b['boxes'][j]['ko']),W-a_,H,max(16.6,min(b['boxes'][j].get('em',18),30)),lo=10.6,eh=H)
                        if t2 and (not t or t2[0]>t[0]+.8): t=t2
                    if t: u['fs'],u['ko']=float(t[0]),t[1]
                    else: print('겹침 못 품',key,i,j)
                    C=bb(u); hj=C[3]-C[1]
                free=B_-T_-hi-hj; g=min(max(want,free*.22),14); top=T_+max(0,(free-g)/2); v['c'][1]=top+hi/2; u['c'][1]=top+hi+g+hj/2
                if same and v['al']!='left' and u['al']!='left' and abs(v['c'][0]-u['c'][0])<90: v['c'][0]=u['c'][0]
        # 이름표 여럿은 크기를 맞춤
        g=[i for i,v in R.items() if b['boxes'][i]['rect'][3]-b['boxes'][i]['rect'][1]<46 and len(v['ko'])<22 and v['fs']<=17]
        if len(g)>2:
            m=max(13.2,min(R[i]['fs'] for i in g))
            for i in g: R[i]['fs']=min(R[i]['fs'],m)
        for i,v in R.items(): J[f'{key}:{i}']=v; cnt+=1
json.dump(J,open('refit.json','w'),ensure_ascii=False); print(cnt,len({k.split(':')[0] for k in J}))
