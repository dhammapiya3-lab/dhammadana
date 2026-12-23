import sys,json,glob,os,time,urllib.request,copy
sys.path.insert(0,'/home/claude/sb/pipeline'); from render import render; from PIL import Image
T=[]
for a in sys.argv[2:]:
    s,n=a.split('-'); f=glob.glob(f'/home/claude/sb/ko/Foremost-Laymen/{s}-*.json')[0]; p=json.load(open(f))[int(n)-1]; o='/home/claude/fl/big/'+os.path.basename(p['img'])
    if not os.path.exists(o):
        b=urllib.request.urlopen(urllib.request.Request('https://dharma-storybooks.net/Foremost-Laymen/'+p['img'],headers={'User-Agent':'dhammadana-korean-translation (CC BY-SA)'}),timeout=90).read()
        if b[:3]!=b'\xff\xd8\xff': print('그림 아님',a); break
        open(o,'wb').write(b); time.sleep(4)
    im=render(o,copy.deepcopy(p['boxes'])).convert('RGB'); T.append(im.resize((990,557),Image.LANCZOS)); print(a,[round(x['size']*800/2645,1) for x in render.drawn])
S=Image.new('RGB',(1984,(len(T)+1)//2*560),'white')
for i,t in enumerate(T): S.paste(t,((i%2)*993,i//2*560))
S.save(sys.argv[1],quality=88)
