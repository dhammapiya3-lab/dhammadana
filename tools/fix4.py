# 4편과 3편 5·9·10쪽 부분 그림 붙이기. 3편은 커밋 58c7aec 의 done/03-05·09·10 을 바탕으로 한 번만 돌린 것(다시 돌리지 말 것)
import cv2;from comp2 import detail
D='/home/claude/mr/done/'
a=cv2.imread(D+'03-05.jpg');cv2.imwrite('out/03-05.jpg',detail(a,'g/d0305.jpg',(200,480,960,540),[[.41,.06,.56,.36]]),[1,95])
a=cv2.imread(D+'03-09.jpg');detail(a,'g/d0309.jpg',(60,500,1280,720),[[.05,.10,.985,.93]]);cv2.imwrite('out/03-09.jpg',detail(a,'g/d0309f.jpg',(1760,330,640,360),[[.38,.12,.58,.52]]),[1,95])
a=cv2.imread(D+'03-10.jpg');cv2.imwrite('out/03-10.jpg',detail(a,'g/d0310.jpg',(600,500,1500,844),[[.01,.28,.77,.722],[.50,.70,.77,.89],[.81,.02,.93,.21]]),[1,95])
# 4편 5·9·10쪽: 드러난 오른쪽 어깨를 덮음 (먼저 comp2.py 04-05 04-09 04-10 을 돌린 뒤)
a=cv2.imread('out/04-05.jpg');cv2.imwrite('out/04-05.jpg',detail(a,'g/d0405.jpg',(20,180,2053,1155),[[.17,.13,.335,.90]]),[1,95])
a=cv2.imread('out/04-09.jpg');cv2.imwrite('out/04-09.jpg',detail(a,'g/d0409.jpg',(760,120,1760,990),[[.40,.02,.63,.985]]),[1,95])
a=cv2.imread('out/04-10.jpg');cv2.imwrite('out/04-10.jpg',detail(a,'g/d0410.jpg',(250,880,960,540),[[.20,.03,.55,.985]]),[1,95])
