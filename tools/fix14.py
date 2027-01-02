# 14편(만드는 중): p14.sh 로 자른 부분 그림을 k/ 에 붙임
import cv2;from comp2 import detail
def w(p,g,r,b,s):
    i=detail(cv2.imread(f'k/14-{p}.jpg'),f'g/{g}.jpg',r,b,s);cv2.imwrite(f'out/14-{p}.jpg',i,[1,95])
w('01','d1401',(441,193,2058,1157),[[.645,.0,.935,.99]],6)
w('02','d1402',(413,234,2105,1184),[[.19,.0,1,1]],6)
