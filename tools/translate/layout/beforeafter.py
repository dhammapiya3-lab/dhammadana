import json,subprocess,render,os,sys
from PIL import Image,ImageDraw,ImageFont
book=sys.argv[1]; F=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc',20,index=1)
files=subprocess.run(['git','-C','/home/claude/sb','diff','--name-only','HEAD~1','HEAD','--',f'ko/{book}'],capture_output=True,text=True).stdout.split()
tiles=[]
for fn in files:
  st=os.path.basename(fn)[:-5]
  new=json.load(open('/home/claude/sb/'+fn)); old=json.loads(subprocess.run(['git','-C','/home/claude/sb','show','HEAD~1:'+fn],capture_output=True,text=True).stdout)
  for i,(po,pn) in enumerate(zip(old,new),1):
    for j,(bo,bn) in enumerate(zip(po.get('boxes',[]),pn.get('boxes',[]))):
      if bo==bn: continue
      img=f'/home/claude/rev/{book}/{st}/{i:02d}.jpg'
      ims=[]
      for bs in (po['boxes'],pn['boxes']):
        im=render.render(img,bs)
        if not isinstance(im,Image.Image): im=Image.fromarray(im[:,:,::-1])
        im=im.resize((800,int(im.height*800/im.width)))
        x0,y0,x1,y1=bn['rect']; ims.append(im.crop((max(0,x0-15),max(0,y0-15),min(800,x1+15),min(im.height,y1+15))))
      w,h=ims[0].size; k=min(1.6,560/w); ims=[x.resize((int(w*k),int(h*k))) for x in ims]; W,H=ims[0].size
      t=Image.new('RGB',(W*2+20,H+30),'white'); dr=ImageDraw.Draw(t); dr.text((5,2),f'{st[:2]}편 {i}쪽 — 지금',fill='black',font=F); dr.text((W+25,2),'고친 뒤',fill=(180,30,30),font=F)
      t.paste(ims[0],(0,30)); t.paste(ims[1],(W+20,30)); tiles.append(t)
for n in range(0,len(tiles),3):
  g=tiles[n:n+3]; W=max(x.width for x in g); H=sum(x.height+10 for x in g)
  c=Image.new('RGB',(W,H),'white'); y=0
  for x in g: c.paste(x,(0,y)); y+=x.height+10
  c.save(f'/tmp/ba_{book}_{n//3}.jpg',quality=85)
print(len(tiles))
