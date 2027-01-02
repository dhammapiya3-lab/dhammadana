# 5편 4쪽: 머리 둘레 푸른 빛 지움 (먼저 comp2.py 05-04)
import cv2;from comp2 import detail
a=cv2.imread('out/05-04.jpg');cv2.imwrite('out/05-04.jpg',detail(a,'g/d0504.jpg',(330,180,960,540),[[.05,.05,.95,.92]],8),[1,95])
