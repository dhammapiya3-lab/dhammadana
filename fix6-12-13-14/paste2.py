# 자리(네모)를 정해 그 안을 통째로 옮겨 붙임. 네모 좌표는 원본(2752x1536)
import cv2,numpy as np
def put(k,boxes,base=None,W=None,feather=9):
    I=cv2.imread(base or f'raw/{k}.jpg').astype(np.float32); W=(cv2.imread(f'gem/w_{k}.png') if W is None else W).astype(np.float32)
    for x0,y0,x1,y1 in boxes:
        z=np.zeros(I.shape[:2],np.float32); z[y0+feather:y1-feather,x0+feather:x1-feather]=1; w=cv2.GaussianBlur(z,(0,0),feather/2.5)[...,None]
        e=np.zeros(z.shape,bool); e[y0:y1,x0:x1]=1; e[y0+20:y1-20,x0+20:x1-20]=0
        off=np.median((I-W)[e],0); I=I*(1-w)+(W+off)*w
    return I
def save(k,I): cv2.imwrite(f'new/{k}.png',np.clip(I,0,255).round().astype(np.uint8))
if __name__=='__main__':
    save('014_26',put('014_26',[(1690,585,1870,712),(1840,600,1935,745)]))
    save('012_09',put('012_09',[(925,590,1110,960),(1240,600,1400,960),(1400,600,1545,900),(1540,600,1980,860)]))
    save('012_05',put('012_05',[(1455,610,1610,820),(1640,610,2060,830),(2350,680,2520,860)]))
    save('012_14',put('012_14',[(1660,640,2160,860),(2130,640,2480,880)]))
    save('012_02',put('012_02',[(2225,490,2620,960)]))
    save('013_05',put('013_05',[(500,560,1255,1375)]))
    from paste import mask
    for k in ('012_18','012_21','012_22','012_24'):
        I=cv2.imread(f'raw/{k}.jpg'); W=cv2.imread(f'gem/w_{k}.png'); z,_=mask(I,W,k); w=cv2.GaussianBlur(z.astype(np.float32),(0,0),2.5)[...,None]
        I=I.astype(np.float32); W=W.astype(np.float32); red=np.clip((W[...,2]-W[...,1]-55)/50,0,1)*np.clip((I[...,2]-I[...,0]-30)/40,0,1)
        red=cv2.GaussianBlur(red,(0,0),1.2)[...,None]; T=(W*.62+I*.38)*np.float32([1.0,.86,.86]); save(k,I*(1-w)+(W*(1-red)+T*red)*w)
