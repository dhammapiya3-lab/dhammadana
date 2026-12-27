import json,glob,os,shutil,cv2
D=json.load(open('/home/claude/work/drive.json'));S={}
for k,(i,s) in D.items(): S.setdefault(int(s),[]).append(k)
n=0
for f in glob.glob('/tmp/claude-tool-results/*/mcp-Google_Drive-blob-*.jpg'):
  ks=S.get(os.path.getsize(f))
  if not ks: print('모름',f);continue
  if len(ks)>1: print('겹침',ks)
  shutil.copy(f,f'raw/{ks[0]}.jpg');n+=1
for f in sorted(glob.glob('raw/*.jpg')): print(f[4:10],cv2.imread(f).shape[1::-1],end=' ')
