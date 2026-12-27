"""반떼 지: 남은 영어 글자 인식 + 대비 키운 글 자리 모음 /tmp/con<편>.jpg (bg_ren.py 다음에). python3 bg_chk.py 16 17"""
import sys,cv2,numpy as np,json,glob,os,re,pytesseract
for s in sys.argv[1:]:
    B=json.load(open(glob.glob(f'/home/claude/tr/bg/b/{s}-*.json')[0])); T=[]
    for i in range(1,len(B)+1):
        a=cv2.imread(f'/tmp/k/{s}/{i:02d}.jpg')
        for inv in(0,1):
            g=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY); d=pytesseract.image_to_data(255-g if inv else g,config='--psm 11',output_type=pytesseract.Output.DICT)
            w=[t for t,c in zip(d['text'],d['conf']) if float(c)>70 and re.fullmatch('[A-Za-z]{4,}',t)]
            if w: print(s,i,inv,w)
        b=[x['r'] for x in B[str(i)] if len(x['t'])>40] or [[140,130,670,320]]
        r=[max(0,min(x[0] for x in b)-22),max(0,min(x[1] for x in b)-16),min(800,max(x[2] for x in b)+22),min(450,max(x[3] for x in b)+16)]
        c=a[r[1]*2:r[3]*2,r[0]*2:r[2]*2]; l=cv2.cvtColor(c,cv2.COLOR_BGR2LAB); l[...,0]=cv2.createCLAHE(5,(4,4)).apply(l[...,0]); c=cv2.cvtColor(l,cv2.COLOR_LAB2BGR)
        k=min(640/c.shape[1],360/c.shape[0]); c=cv2.resize(c,None,fx=k,fy=k,interpolation=cv2.INTER_AREA); t=np.zeros((366,646,3),np.uint8); t[:c.shape[0],:c.shape[1]]=c; cv2.putText(t,f'{s}-{i}',(560,355),0,.8,(0,255,255),2); T.append(t)
    while len(T)%3: T.append(T[0]*0)
    cv2.imwrite(f'/tmp/con{s}.jpg',np.vstack([np.hstack(T[j:j+3]) for j in range(0,len(T),3)]),[1,88])
