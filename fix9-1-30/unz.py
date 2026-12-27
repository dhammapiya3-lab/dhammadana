import zipfile,glob,re,sys
from lists import ALL
n=0
for z in glob.glob('/mnt/user-data/uploads/Downloads/drive-download*.zip'):
  Z=zipfile.ZipFile(z)
  for i in Z.infolist():
    m=re.search(r'(\d{3})[^/]*/scene_(\d\d)\.jpg$',i.filename)
    if m and f'{m[1]}_{m[2]}' in ALL: open(f'raw/{m[1]}_{m[2]}.jpg','wb').write(Z.read(i));n+=1
import json,os
D=json.load(open('drive.json'))
print(n,'빠짐',sorted(k for k in ALL if not os.path.exists(f'raw/{k}.jpg')),'크기 다름',[k for k in ALL if os.path.exists(f'raw/{k}.jpg') and os.path.getsize(f'raw/{k}.jpg')!=int(D[k][1])])
