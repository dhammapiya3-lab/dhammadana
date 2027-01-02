# get.sh 편 폴더이름
cd /home/claude/w; n=$1; rm -f big/s$n*.jpg
for i in $(seq -w 1 20); do curl -s --max-time 60 -o t.bin -w "%{http_code}" https://files.dhammadana.kr/storybooks/Mahasi/$2/big/$i.jpg >/tmp/c; grep -q ^200 /tmp/c || break; mv t.bin k/$n-$i.jpg; done
python3 - $n <<'P'
import cv2,numpy as np,glob,sys
n=sys.argv[1];f=sorted(glob.glob(f'k/{n}-*.jpg'));print(len(f));t=[]
for p in f:
  i=cv2.imread(p);cv2.imwrite('up/'+p[2:],cv2.resize(i,(1600,900),interpolation=3),[1,92]);j=cv2.resize(i,(960,540),interpolation=3);cv2.putText(j,p[5:7],(10,50),0,1.6,(255,255,255),4);t.append(j)
while len(t)%3:t.append(t[0]*0)
for m in range(0,len(t),6):
  b=t[m:m+6];cv2.imwrite(f'big/s{n}_{m//6}.jpg',np.vstack([np.hstack(b[i:i+3]) for i in range(0,len(b),3)]))
P
ls big/s$n*
