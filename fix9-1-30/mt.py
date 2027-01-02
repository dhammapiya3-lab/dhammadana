import sys,types
sys.modules['imghdr']=types.SimpleNamespace(what=lambda *a,**k:'jpeg')
import cv2;cv2.cv2=cv2;sys.modules['cv2.cv2']=cv2
import mtcnn_ort,os
D=os.path.dirname(mtcnn_ort.__file__)
from mtcnn_ort import MTCNN
