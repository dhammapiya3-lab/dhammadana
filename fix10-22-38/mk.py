import json
B="bare-chested with one plain unstitched white cotton cloth draped over the left shoulder, and a white dhoti"
G="the SAME turban in the SAME colour as now, one plain unstitched white cloth draped over the left shoulder leaving the right shoulder and both arms bare, a red cloth sash and a white dhoti, with the same spear or shield as now"
K0="Keep every person, every face, every turban, the number of people, all poses and the women exactly as they are. Change nothing else."
def V(who="every man and boy"): return f"{who} in this picture who wears a sewn shirt, T-shirt, tunic, vest or sleeves by mistake, including the small figures far behind. Each of them is now {B}; boys are bare-chested with only a short white waist cloth. NO sleeves, NO collars and NO buttons on any man or boy. {K0}"
def S(who="every soldier and guard"): return f"{who} in this picture who wears a sewn shirt, sleeves, vest, tank top or metal or leather body armour by mistake, including the small ones far behind. Each of them now wears {G}. {K0}"
A={
'023_08':f"the kneeling messenger in the blue turban wears a modern blue short-sleeved shirt and trousers by mistake. He is now bare-chested with one plain unstitched BLUE cloth draped over the left shoulder and a white dhoti. The king stays exactly as he is. {K0}",
'023_11':f"the warrior in the yellow turban who bows with joined hands wears a modern short-sleeved white shirt by mistake. He is now bare-chested with one plain unstitched white cloth draped over the left shoulder, the same yellow sash, sword, shield and white dhoti. {K0}",
'023_12':f"the warrior in the yellow turban at the right, hand on his chest, wears a modern short-sleeved white shirt by mistake. He is now bare-chested with one plain unstitched white cloth draped over the left shoulder, the same strap, yellow sash, sword and shield. The king at the left stays exactly as he is. {K0}",
'023_17':"the clothes of the guards in white turbans: "+S("every guard")+" The seated kings in coloured robes and the rider in red stay exactly as they are.",
'031_15':f"the big man in the red turban wears a modern yellow shirt with a collar and sleeves by mistake. His chest and arms are now bare, with one large unstitched MUSTARD-YELLOW cloth draped over the left shoulder and the same white scarf and gold earrings. The pile of paper documents on the table becomes a bundle of long narrow palm-leaf strips tied with string. The metal lock on the wooden box disappears (plain wood). {K0}",
'031_16':f"the man in the red turban who bows at the left front wears a modern yellow long shirt with sleeves by mistake. His arms and right shoulder are now bare, with one large unstitched MUSTARD-YELLOW cloth draped over the left shoulder, a white waist sash and a white dhoti. The guards behind wear white turbans (NO metal helmets) and a white cloth round the chest. {K0}",
'031_17':f"(1) the man in the red turban on the horse wears a modern yellow shirt with sleeves by mistake: his arms and right shoulder are now bare, with one unstitched MUSTARD-YELLOW cloth draped over the left shoulder, the same white scarf, a white dhoti. (2) the clothes of the men who walk behind: every one of them who wears a shirt, vest or sleeves is now {B}. The young man in the light-blue cloth stays exactly as he is. {K0}",
'031_28':"the clothes of the village men at the bottom of the picture: "+V("every man")+" The young man in the light-blue cloth and the carpenter on the roof stay exactly as they are.",
'031_29':"the clothes of the village men who stand behind the young man in light blue: "+V("every man")+" The young man in the light-blue cloth and the woman in green stay exactly as they are.",
'031_34':f"the old man with the white beard who sits on the bed wears a modern sleeveless undershirt by mistake. He is now bare-chested with one plain unstitched white cloth draped over the left shoulder, and a white dhoti. {K0}",
'031_56':"the clothes of the village men and the boys: "+V()+" The old man with the long white beard at the left and the women stay exactly as they are.",
}
L=[]
def c(k,x,y,w,t): L.append([k,x,y,w,t])
vs="the clothes: "+S(); vv="the clothes: "+V()
rd_="the clothes of the riders and soldiers: "+S("every horseman and soldier")
c('022_02',90,390,620,rd_+" The prince in front stays exactly as he is.")
c('022_02',1310,420,520,rd_+" The big man in front with the anxious face stays as he is.")
c('022_03',950,420,880,rd_)
c('022_13',300,370,470,rd_+" The chariot stays as it is.")
c('022_24',1330,430,500,vv)
c('022_30',420,560,420,"the seated man in the modern blue shirt: he is now "+B+". "+K0)
c('022_30',1130,470,660,"the clothes of two men: the seated man in the yellow shirt and the standing man in the white shirt with the dark red shawl. The seated man is now "+B+"; the standing man is bare-chested with the same dark red shawl, gold necklace and white dhoti. "+K0)
c('022_31',450,510,440,"the seated man in the modern blue shirt: he is now "+B+". "+K0)
c('022_31',1240,560,480,"the man who wears a yellow shirt under a blue vest: he is now bare-chested with one unstitched blue cloth over the left shoulder. "+K0)
c('022_32',150,560,520,"the seated man in the modern blue shirt: he is now "+B+". "+K0)
c('022_32',880,440,600,"the clothes of two men: the seated man in the yellow shirt and the standing man in the white shirt with the dark red shawl. The seated man is now "+B+"; the standing man is bare-chested with the same dark red shawl, gold necklace and white dhoti. The king's arm and the dog stay as they are. "+K0)
c('023_19',120,200,460,vs); c('023_19',760,90,440,vs)
c('023_20',270,340,720,vs+" The horse and the grooms stay as they are.")
c('023_21',1400,190,430,f"the clothes of the groom in the yellow turban at the right, who wears a modern yellow long shirt by mistake: he is now bare-chested with a yellow cloth sash and a white dhoti. The warrior in red stays as he is. {K0}")
c('023_27',180,460,420,vs+" The horse and the groom stay as they are."); c('023_27',1040,430,420,vs+" The warrior in red and the king stay as they are.")
c('023_34',330,560,440,"the clothes of the little boy: he wears a modern T-shirt by mistake. He is now bare-chested with only a short white waist cloth. "+K0)
en="the clothes of the soldiers in coloured turbans: every one of them who wears a sewn shirt, sleeves, vest or body armour is now bare-chested with a leather strap across the chest, a red cloth sash and a white dhoti, with the same weapon as now, including the small ones far behind. The king in purple stays exactly as he is. "+K0
c('024_07',90,370,800,en); c('024_10',90,420,700,en+" The horses stay as they are."); c('024_20',90,390,700,en); c('024_20',1240,400,590,en)
c('024_21',90,370,560,en); c('024_21',1270,330,560,en+" The man in the grey turban at the left edge stays as he is.")
c('024_08',380,350,820,vs+" The bearded old ministers in long robes, the king in purple and the man in green stay as they are."); c('024_08',1230,350,600,vs+" The horses stay as they are.")
pr="the clothes: the men in turbans at the left (one in a yellowish sleeveless shirt, one in a white short-sleeved shirt) are both now "+B+", and the guards on the steps and behind who wear shirts or vests wear "+G+". Men who already wear a draped cloth over one bare shoulder stay as they are. The horse, the chariot and the warrior in green stay exactly as they are. "+K0
for n,w in(('12',600),('13',980),('14',560),('15',960),('16',960),('17',700),('18',700),('23',700),('24',980),('27',560)):c('024_'+n,90,360,w,pr)
c('024_27',1060,430,770,vv+" The king's arm stays as it is.")
c('024_19',380,420,480,"the clothes of the groom with the yellow head-cloth who leads the brown horse: he is now bare-chested with a yellow cloth sash and a short white dhoti. "+K0)
c('024_22',90,500,880,"the clothes of the cheering people and guards: "+V("every man")+" The two guards with spears wear "+G+".")
c('024_25',90,400,1060,vs+" The king with the crown and the ministers in long robes stay exactly as they are.")
c('024_26',90,390,720,vs+" The king and the tall minister with the red shawl stay as they are."); c('024_26',1380,380,450,vs+" The two bearded ministers stay as they are.")
c('025_22',1440,420,390,vs); c('025_25',190,340,360,vs+" The king stays as he is."); c('025_25',1290,360,400,vs)
c('025_31',1290,380,420,"the clothes of the guard with the spear behind the curtain: he wears "+G+". The others stay as they are. "+K0)
c('025_32',1090,420,740,"the clothes of the young servant in the white turban who holds the golden tray: he is now bare-chested with one plain unstitched white cloth over the left shoulder, a brown sash and a white dhoti. The two guards behind wear "+G+". The minister in the blue shawl stays exactly as he is. "+K0)
c('031_07',90,400,800,"the gifts and the men's clothes. The pink box and the yellow box tied with ribbons become round woven baskets filled with flowers and fruit, held in the same hands. The men with drums and cymbals and the man in the orange turban are bare-chested with one unstitched cloth over the left shoulder and white dhotis: NO sleeves. The women and the bride stay exactly as they are. "+K0)
c('031_08',90,400,960,vv); c('031_08',1160,570,480,"the clothes of the little boy and the little girl: modern T-shirts by mistake. The boy is now bare-chested with a short white dhoti; the girl wears one plain unstitched white cloth wrapped round the body and over one shoulder like a small sari. The man in the light-blue cloth stays as he is. "+K0)
mg=" The young man in the light-blue cloth stays exactly as he is."
c('031_09',90,380,900,vv+mg); c('031_09',930,370,900,vv+mg)
c('031_10',90,420,400,vv); c('031_10',860,390,960,vv)
c('031_11',90,410,760,vv); c('031_12',850,420,980,vv+mg)
c('031_13',90,390,880,vv+mg); c('031_13',940,390,880,vv+mg); c('031_14',90,390,880,vv+mg); c('031_14',940,390,880,vv+mg)
hd=" The man in the red turban and the yellow long shirt has bare arms and a bare right shoulder now, with one unstitched MUSTARD-YELLOW cloth over the left shoulder, a white scarf and a white dhoti."
c('031_18',90,370,1100,"the clothes: "+V("every man")+hd+mg)
c('031_20',1130,170,700,"the clothes of the elephant rider and of the men at the right: "+V("every man"))
c('031_22',90,420,860,vv+mg); c('031_22',1460,220,370,vs+" The king stays exactly as he is.")
c('031_24',300,350,560,vs+" The king in purple stays as he is."); c('031_24',890,400,940,"the clothes and the boxes. The kneeling man in the yellow shirt has a bare back and arms now, with one unstitched MUSTARD-YELLOW cloth over the left shoulder. "+V("Also every other man")+" The metal-bound boxes become round woven baskets with lids."+mg)
c('031_25',90,420,980,vv+mg); c('031_25',1030,420,720,vv+mg)
c('031_30',90,390,960,vv+mg); c('031_30',1100,420,730,vv+mg)
c('031_31',430,430,1000,vv+mg); c('031_32',920,420,910,vv+" The woman in orange stays as she is."); c('031_55',90,420,980,vv+" The old man with the long white beard stays exactly as he is.")
c('032_04',1240,500,590,vv+" The monks stay exactly as they are."); c('032_06',960,470,870,vv+" The monks and the fat bare-chested man stay exactly as they are.")
rr="the clothes of the men on the elephant and on the horses: every one who wears sleeves or a brown shirt is now bare-chested with a leather strap across the chest, a red cloth sash and a white dhoti. The red turbans stay. "+K0
c('033_05',560,300,760,rr); c('033_08',220,320,420,rr)
c('033_16',300,280,900,vv+" The two big men in front stay exactly as they are.")
c('033_25',380,500,360,"the modern glass-chimney lamp inside the open door: it becomes a small open clay oil-lamp with a bare flame standing on the same wooden stand, the same warm light. Change nothing else.")
c('035_01',1440,420,390,vv+" The monks stay exactly as they are."); c('037_34',230,540,460,"the clothes of the little boy: he wears a modern T-shirt by mistake. He is now bare-chested with only a short white waist cloth. The man, the woman and the monks stay exactly as they are. "+K0)
# 밑이 1000 을 넘으면 위로 올림
C={}
for i,(k,x,y,w,t) in enumerate(L,1):
    y=min(y,int(1000-w*9/16)); assert x+w<=1835,(k,x,w); C['c%02d'%i]=[k,x,y,w,t]
json.dump(A,open('ask.json','w'),indent=1);json.dump(C,open('crops.json','w'),indent=1)
S_={k for k in A}|{v[0] for v in C.values()};W=set(open('cloth.txt').read().split())
print(len(A),len(C),'빠짐',sorted(W-S_),'더함',sorted(S_-W))
