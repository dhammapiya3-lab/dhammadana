"""fl3.json 다듬기 (2027-01-02, 란나 자따까): inkw 가 만든 글줄 네모에 섞인 쉼표 같은 작은 조각이 '글자 높이'를 잘못 재게 해
줄 전체가 지우기에서 빠지던 것을 고침. ① 작은 조각은 가까운 줄에 합침 ② 글자 인식(fl2)이 찾은 진짜 영어 낱말인데 fl3 에 없는 것을 더함
python3 fl4.py   (inkw.py 뒤, run.sh 앞에 한 번)"""
import json,glob,os,sys,re
sys.argv=['x']; exec(open('panel.py').read().split("if __name__=='__main__':")[0])
F2=json.load(open('/tmp/w/fl2.json')); F3=json.load(open('/tmp/w/fl3_old.json')); nm=na=0; O={}
for f in sorted(glob.glob('base/*.json')):
    sid=os.path.basename(f)[:-5]
    for n,p in enumerate(json.load(open(f)),1):
        k=f'{sid[:2]}-{n}'; A=[list(q) for q in F3.get(k,[])]; voc=vocab(sid,n); R=[b['rect'] for b in p['boxes']]
        near=lambda q,e=18:any(r[0]-e<(q[0]+q[2])/2<r[2]+e and r[1]-e<(q[1]+q[3])/2<r[3]+e for r in R)
        for q in F2.get(k,[]):
            h=q[3]-q[1]; w=q[2]-q[0]; t=re.sub('[^a-zā-ṿṁ]','',q[4].lower())
            if not inv(q[4],voc) or not near(q) or not 6<h<62 or len(t)<2 or not .22*h*len(t)<w<1.3*h*len(t): continue
            cov=sum(max(0,min(q[2],c[2])-max(q[0],c[0]))*max(0,min(q[3],c[3])-max(q[1],c[1])) for c in A)
            if cov<.6*w*h: A.append(list(q)); na+=1
        big=[q for q in A if q[3]-q[1]>7.5 and q[2]-q[0]>9]; out=list(big)
        for q in A:
            if q in big: continue
            c=min(big,key=lambda b:max(b[1]-q[3],q[1]-b[3],0)+max(b[0]-q[2],q[0]-b[2],0),default=None)
            if c and max(c[1]-q[3],q[1]-c[3],0)<7 and max(c[0]-q[2],q[0]-c[2],0)<16:
                if q[3]-c[3]<.35*(c[3]-c[1]) and c[1]-q[1]<.35*(c[3]-c[1]): c[:4]=[min(c[0],q[0]),min(c[1],q[1]),max(c[2],q[2]),max(c[3],q[3])]
                nm+=1
            else: out.append(q)
        O[k]=out
json.dump(O,open('/tmp/w/fl4.json','w'),ensure_ascii=False,default=float); print('합친 조각',nm,'더한 낱말',na)
