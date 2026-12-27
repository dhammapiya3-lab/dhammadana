import shutil
T='/tmp/claude-tool-results/67ec052f-2864-5fef-b3c0-0da8efa8517b/mcp-Google_Drive-blob-1798359'
M={'016_06':'387381-3z4xn3-2eeefacf','016_08':'387652-jhstlk-7c20a384','016_16':'388016-vhye1g-ac42fef0','016_37':'388229-5pfj4f-87d273d6','017_03':'387492-yk7i6v-2631e49c','017_04':'388101-850n01-d159e313','017_06':'387915-zay4aw-5bc4a6d6','017_17':'387859-ug822w-ca4d7b4e','018_03':'387271-cpmnc0-6c45fc07','018_05':'387729-o8f7xn-68b9cf5a','018_14':'387780-wpep1z-68a24ada','018_23':'387950-m9e5v2-b7b923e7','018_24':'387573-wmsdmo-7d0acfda','019_05':'388177-twxqha-571a0028'}
import cv2,os
for k,v in M.items():
  shutil.copy(T+v+'.jpg',f'raw/{k}.jpg'); os.makedirs(f's_raw/{k[:3]}',exist_ok=True)
  im=cv2.imread(f'raw/{k}.jpg'); print(k,im.shape,os.path.getsize(f'raw/{k}.jpg')); cv2.imwrite(f's_raw/{k[:3]}/scene_{k[4:]}.png',im)
