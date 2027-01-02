import json,glob,sys,cv2
from multiprocessing import Pool
import panel as P
def go(k):
    s,n=k.split('-'); n=int(n); f=glob.glob(f'base/{s}-*')[0]; sid=f[5:-5]; im=cv2.imread(f'{P.REV}/{sid}/{n:02d}.jpg'); o={}
    for i,b in enumerate(json.load(open(f))[n-1]['boxes']):
        try: o[f'{k}:{i}']=P.panel(im,b['rect'],b.get('dark',False))
        except Exception as e: pass
    return o
if __name__=='__main__':
    K=sys.argv[1:] or sorted({k.split(':')[0] for k in json.load(open('refit.json'))}); A={}
    with Pool(2) as p:
        for o in p.imap(go,K): A.update({k:[int(t) for t in v] for k,v in o.items()})
    json.dump(A,open('/tmp/w/pp.json','w')); print(len(A))
    if sys.argv[1:]: 
        for k,v in A.items(): print(k,v,'E',[round(t) for t in P.MEAS.get(k,{}).get('E',[])],'base',json.load(open(glob.glob(f'base/{k[:2]}-*')[0]))[int(k[3:].split(':')[0])-1]['boxes'][int(k.split(':')[1])]['rect'])
