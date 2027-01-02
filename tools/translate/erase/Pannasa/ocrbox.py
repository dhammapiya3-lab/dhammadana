"""상자마다 진짜 큰 원본에서 잘라 글자 인식(밝은·어두운 둘 다, 줄 묶음 방식) → /tmp/w/fl5.json {편-쪽:[[x0,y0,x1,y1,낱말,줄번호]…]} (800px 좌표)
온쪽 인식(fl2)·획 찾기(inkw)가 통째로 놓친 줄을 찾음. python3 ocrbox.py [편-쪽…] (803쪽 약 15분, 끊겨도 이어서 됨)"""
import difflib,json,glob,os,sys,re,subprocess,csv,io,cv2,numpy as np
os.environ['OMP_THREAD_LIMIT']='1'; from multiprocessing import Pool
OC={}
def voc(sid,n):
    if sid not in OC: OC[sid]=json.load(open(f'/home/claude/sb/data/ocr/Pannasa/{sid}.json'))
    return set(re.findall('[a-zā-ṿṁ]+',json.dumps(OC[sid][n-1],ensure_ascii=False).lower()))
def go(a):
    sid,n,p=a; k=f'{sid[:2]}-{n}'; im=cv2.imread(f'full/{sid}/{n:02d}.jpg',0); z=im.shape[1]/800; v=voc(sid,n); out=[]
    fz=lambda t:len(t)>2 and bool(difflib.get_close_matches(t.lower(),v,1,.72))
    for bi,b in enumerate(p['boxes']):
        x0,y0,x1,y1=b['rect']; x0,y0,x1,y1=max(0,x0-16),max(0,y0-12),min(800,x1+16),min(im.shape[0]/z,y1+12)
        c=im[int(y0*z):int(y1*z),int(x0*z):int(x1*z)]
        if min(c.shape)<20: continue
        for inv,psm in ((0,'6'),(1,'6'),(0,'11'),(1,'11')):
            f=f'/tmp/w/ob{os.getpid()}.png'; cv2.imwrite(f,cv2.copyMakeBorder(255-c if inv else c,20,20,20,20,cv2.BORDER_REPLICATE)); L={}
            for r in csv.DictReader(io.StringIO(subprocess.run(['tesseract',f,'-','--psm',psm,'tsv'],capture_output=True,text=True).stdout),delimiter='\t',quoting=csv.QUOTE_NONE):
                t=re.sub("[^A-Za-zā-ṿĀ-Ṿ]",'',r['text'] or '')
                if r['level']!='5' or not t: continue
                q=[(int(r['left'])-20)/z+x0,(int(r['top'])-20)/z+y0]; q+=[q[0]+int(r['width'])/z,q[1]+int(r['height'])/z]
                L.setdefault((r['block_num'],r['par_num'],r['line_num']),[]).append((q,t,float(r['conf'])))
            for ws in L.values():
                good=[w for w in ws if len(w[1])>1 and (w[1].lower() in v and w[2]>18 or w[2]>12 and fz(w[1]) or w[2]>72 and len(w[1])>2)]
                if not good or sum(len(w[1]) for w in good)<.45*sum(len(w[1]) for w in ws): continue
                h=np.median([w[0][3]-w[0][1] for w in good]); i0=ws.index(good[0]); i1=ws.index(good[-1])
                for w in ws[i0:i1+1]:
                    q=w[0]
                    if w not in good and not (.4*h<q[3]-q[1]<1.7*h and w[2]>15 and min(abs(q[0]-g[0][2]) for g in good+[w] if g is not w)<2.5*h or w in ws[i0:i1+1] and q[3]-q[1]<1.7*h): continue
                    out.append([round(t,1) for t in q]+[w[1],bi])
    return k,out
if __name__=='__main__':
    F='/tmp/w/fl5.json'; R=json.load(open(F)) if os.path.exists(F) else {}; av=sys.argv[1:]
    J=[(os.path.basename(f)[:-5],n,p) for f in sorted(glob.glob('base/*.json')) for n,p in enumerate(json.load(open(f)),1)]; J=[j for j in J if (f'{j[0][:2]}-{j[1]}' in av if av else f'{j[0][:2]}-{j[1]}' not in R)]
    with Pool(2) as P:
        for i,(k,o) in enumerate(P.imap_unordered(go,J,chunksize=2)):
            R[k]=o
            if av: print(k,o)
            if i%40==39: json.dump(R,open(F,'w'),ensure_ascii=False)
    json.dump(R,open(F,'w'),ensure_ascii=False); print('끝',len(R))
