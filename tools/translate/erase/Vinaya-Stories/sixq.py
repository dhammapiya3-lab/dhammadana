import sys,cv2,glob,numpy as np,os
B=sys.argv[1];o='/tmp/q_'+B;os.makedirs(o,exist_ok=True);R=[]
for f in sorted(glob.glob(f'/home/claude/qa/{B}/*/*.jpg')):
    i=cv2.resize(cv2.imread(f),(560,315),interpolation=cv2.INTER_AREA);s=f.split('/')[-2][:2]+'-'+str(int(f[-6:-4]));cv2.rectangle(i,(0,0),(46,13),(0,255,255),-1);cv2.putText(i,s,(1,11),0,.42,(0,0,255),1);R.append(i)
for a in range(0,len(R),18):
    c=R[a:a+18];c+=[np.full_like(R[0],255)]*(-len(c)%3);cv2.imwrite(f'{o}/{a//18:02d}.jpg',np.vstack([np.hstack(c[j:j+3]) for j in range(0,len(c),3)]),[1,86])
print(len(R),-(-len(R)//18))
