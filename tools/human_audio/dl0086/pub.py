import json,os,subprocess
r=json.load(open('sync.json'));t=['위빳싸나 수행 방법 안내','수행 보고 방법 길라잡이'];ch=[]
for n,(x,p,to) in enumerate((('a',1,34),('b',35,92)),1):
    f=f'out/{n:02d}.mp3';d=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
    s=r[x]; assert s[0][2]==0; s=[[0,p,-1]]+s[1:]
    ch.append({'n':n,'title':t[n-1],'page':p,'to':to,'file':f'audio/DL-0086/{n:02d}.mp3','dur':round(d,1),'size':os.path.getsize(f),'sync':s})
json.dump({'book':'DL-0086','human':True,'voice':'사람이 읽은 오디오북','chapters':ch},open('/home/claude/dhammadana/content/audiobooks/DL-0086.json','w'),ensure_ascii=False,separators=(',',':'));open('/home/claude/dhammadana/content/audiobooks/DL-0086.json','a').write('\n')
print([len(c['sync']) for c in ch])
