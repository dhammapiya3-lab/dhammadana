import json,re,ctypes,subprocess,sys
import numpy as np
L=ctypes.CDLL('./dp.so')
book=json.load(open('/home/claude/dhammadana/content/texts/DL-0086.json'))
pages=re.split(r'^=== .*? ===$',book['body'],flags=re.M)[1:]
labels=re.findall(r'^=== (.*?) ===$',book['body'],flags=re.M)
han=lambda s:[c for c in s if '가'<=c<='힣' or c.isdigit()]
def silences(x):
    o=subprocess.run(['ffmpeg','-hide_banner','-i',x+'.wav','-af','silencedetect=n=-38dB:d=0.25','-f','null','-'],capture_output=True,text=True).stderr
    st=[float(v) for v in re.findall(r'silence_start: ([-\d.]+)',o)];en=[float(v) for v in re.findall(r'silence_end: ([-\d.]+)',o)]
    return list(zip(st,en))
def run(x,lo,hi):
    paras=[]
    for p in range(lo,hi+1):
        for s,t in enumerate(q.strip() for q in re.split(r'\n\s*\n',pages[p-1].strip()) if q.strip()):
            paras.append([p,s,t])
    A=[];own=[]
    for k,(p,s,t) in enumerate(paras):
        for c in han(t): A.append(c);own.append(k)
    B=[];T=[]
    W=[w for l in open(x+'.jsonl') for w in json.loads(l)['w']]
    for a,b,w in W:
        h=han(w)
        for i,c in enumerate(h): B.append(c);T.append((a+(b-a)*i/len(h),a+(b-a)*(i+1)/len(h)))
    a=np.array([ord(c) for c in A],np.int32);b=np.array([ord(c) for c in B],np.int32);o=np.full(len(A),-1,np.int32)
    ip=ctypes.POINTER(ctypes.c_int)
    L.align(a.ctypes.data_as(ip),len(a),b.ctypes.data_as(ip),len(b),o.ctypes.data_as(ip))
    return paras,A,own,B,T,o,silences(x),W
