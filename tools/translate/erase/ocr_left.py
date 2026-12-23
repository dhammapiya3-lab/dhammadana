"""글을 안 쓰고 지우기만 한 그림을 글자 인식 → 원본의 영어 글이 있던 자리(지운 네모 둘레)에 남은 낱말"""
import sys; sys.path.insert(0,'/home/claude'); from conv2 import *
from multiprocessing import Pool
def go(a):
    sid,n,p=a; k=f'{sid[:2]}-{n:02d}'; im=render(F+os.path.basename(p['img']),[dict(b,ko=' ') for b in copy.deepcopy(p['boxes'])]).convert('L')
    z=im.width/800; f=f'/tmp/w/left_{k}.png'; res=[]
    for b in p['boxes']:
        E=b.get('erase') or b.get('rowfill') or [b['rect']]; x0,y0,x1,y1=max(0,min(e[0] for e in E)-45),max(0,min(e[1] for e in E)-14),min(800,max(e[2] for e in E)+45),min(450,max(e[3] for e in E)+14)
        im.crop([int(v*z) for v in (x0,y0,x1,y1)]).resize((int((x1-x0)*2.5),int((y1-y0)*2.5))).save(f)
        for psm in ('11','6'):
            t=subprocess.run(['tesseract',f,'-','--psm',psm,'tsv'],capture_output=True,text=True).stdout
            for q in csv.DictReader(io.StringIO(t),delimiter='\t',quoting=csv.QUOTE_NONE):
                w=re.sub('[^A-Za-zā-ṿ0-9]','',q['text'] or ''); h=int(q['height'])/2.5
                if w and 5<h<40 and float(q['conf'])>(60 if len(w)>2 else 80): res.append((w,int(float(q['conf'])),round(int(q['left'])/2.5+x0),round(int(q['top'])/2.5+y0),round(int(q['width'])/2.5),round(h)))
    return k,sorted(set(res))
if __name__=='__main__':
    J=[(os.path.basename(f)[:-5],n,p) for f in sorted(glob.glob(f'{SB}/ko/{B}/*.json')) for n,p in enumerate(json.load(open(f)),1)]
    with Pool(2) as P:
        for k,o in P.imap(go,J,chunksize=3):
            if o: print(k,o[:8])
