# 여자 재가 2·3편 원본을 지금 그림에 맞춰 놓음
import cv2,glob,os,numpy as np
from multiprocessing import Pool
def go(f):
    s=f.split('/')[-2][:2]; n=os.path.basename(f)[:2]; o=cv2.imread(f); l=cv2.imread(f'Foremost-Laywomen/{s}-{n}.jpg'); h,w=o.shape[:2]
    l8=cv2.cvtColor(cv2.resize(l,(800,450),interpolation=cv2.INTER_AREA),6).astype(np.float32); o8=cv2.cvtColor(cv2.resize(o,(800,450),interpolation=cv2.INTER_AREA),6).astype(np.float32)
    try: _,M=cv2.findTransformECC(l8,o8,np.eye(2,3,dtype=np.float32),cv2.MOTION_AFFINE,(3,60,1e-5),None,5)
    except cv2.error: return f
    M[:,2]*=2; cv2.imwrite(f,cv2.warpAffine(o,M,(w,h),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE),[1,95]); return ''
with Pool(2) as P: print([x for x in P.map(go,sorted(glob.glob('/home/claude/rev/Foremost-Laywomen/0[23]-*/*.jpg'))) if x])
