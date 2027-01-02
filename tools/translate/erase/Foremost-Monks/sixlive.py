import sys,cv2,glob,numpy as np,os
os.makedirs('/tmp/sq',exist_ok=True); F=sorted(glob.glob('/home/claude/qa/Foremost-Monks/*/*.jpg')); W=760; k=0; R=[]
sel=sys.argv[1:]
for f in F:
    s=f.split('/')[-2][:2]+'-'+str(int(f[-6:-4]))
    if sel and s not in sel: continue
    i=cv2.imread(f)
    if i.shape[0]>i.shape[1]: continue
    i=cv2.resize(i,(W,428),interpolation=cv2.INTER_AREA); cv2.rectangle(i,(0,0),(46,13),(0,255,255),-1); cv2.putText(i,s,(1,11),0,.42,(0,0,255),1); R.append(i)
for a in range(0,len(R),8):
    c=R[a:a+8]; c+= [np.full_like(R[0],255)]*(len(c)%2); cv2.imwrite(f'/tmp/sq/{a//8:02d}.jpg',np.vstack([np.hstack(c[j:j+2]) for j in range(0,len(c),2)]),[1,85])
print(len(R),-(-len(R)//8))
