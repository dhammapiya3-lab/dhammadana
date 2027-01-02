import cv2,sys
# crop.py 쪽 이름 x y w h [원본]
p,n,x,y,w,h=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:7])
i=cv2.imread(f'out/{p}.jpg');cv2.imwrite(f'up/{n}.jpg',cv2.resize(i[y:y+h,x:x+w],(1600,900),interpolation=cv2.INTER_CUBIC if w<1600 else cv2.INTER_AREA),[1,92])
