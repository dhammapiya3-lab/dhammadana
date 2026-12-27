import cv2,json,numpy as np
K="Edit this picture. Keep EVERYTHING else exactly as it is — same composition, same framing, same positions, same faces, same ink-and-watercolour style, same colours and light. Change ONLY this: "
E=" Ancient India. No text, no letters. Output one edited image in the same 16:9 framing."
DEER="the deer. Its horns must be two SHORT, STRAIGHT, thin, dark, UNBRANCHED spikes only about as long as its ears, with no side points at all (not antlers), and its coat must be PLAIN warm reddish-fawn with NO white spots anywhere, pale cream belly. Keep the deer in the same place, same size, same pose."
BRO="the light grey-white horse with the red quilted coat that is harnessed to the chariot (NOT the brown horse). Make it a DAPPLE-GREY horse: clearly grey dappled coat, grey face, and a DARK CHARCOAL-GREY mane, forelock and tail, darker grey legs. Same pose, same harness, same red coat."
C={
'2114':('021_14',1350,850,1000,DEER),'2117':('021_17',1450,700,1100,DEER),'2118':('021_18',600,560,1500,DEER),'2119':('021_19',1300,700,1100,DEER),
'2202a':('022_02',30,520,900,"the mounted soldiers in the background. They must NOT wear metal helmets or metal armour. Give them simple WHITE cloth turbans and plain white cotton clothes with a leather belt; keep their spears, shields and horses."),
'2202b':('022_02',2020,560,680,"the mounted soldier(s) in the background. They must NOT wear metal helmets or metal armour. Give them simple WHITE cloth turbans and plain white cotton clothes with a leather belt; keep their spears, shields and horses."),
'2203':('022_03',1150,640,1100,"the soldiers on horseback and on foot. None may wear a metal helmet or metal armour. Give the riders simple WHITE cloth turbans and plain white cotton clothes with a leather belt, like the foot soldiers; keep spears, shields, flag and horses."),
'2206':('022_06',950,250,1200,"the young king has THREE arms by mistake. He must have exactly TWO arms. Remove the two joined praying hands and the forearms in front of his chest completely; show his bare chest and blue shawl there. His arm on the right side of the picture keeps pointing to the right as now. His other arm (left side of the picture) hangs down relaxed at his side."),
'2234':('022_34',250,560,1000,"the tan dog standing at the left near the pillar. Make it a lean Indian village dog: UPRIGHT POINTED ears, smooth golden-tan coat, a WHITE blaze on the chest, a tail curled up over its back, and NO collar at all. Same place, same size. Do not change the black dogs."),
'2238':('022_38',50,740,1000,"the old white-bearded man with the walking stick, and the small child: they wear modern shirts by mistake. The old man must wear only an unstitched plain off-white cotton shawl draped over one shoulder on his bare thin chest, and a dhoti. The small child wears only a simple short cotton wrap, bare chest. No collars, no sleeves, no buttons."),
'2304':('023_04',500,560,1750,"the two grooms with yellow turbans: they wear modern T-shirts by mistake. Remove the T-shirts: both men are BARE-CHESTED, with only a narrow yellow cotton cloth over one shoulder, the yellow waist-sash and the white dhoti. Do not change the horse."),
'2321':('023_21',1450,320,1250,"the two guards in the background (one at the left edge area, one at the right edge). They wear Roman-looking crested helmets and metal armour by mistake. Give both of them simple WHITE cloth turbans, bare chests with a white cotton cloth, white dhotis and a spear. No helmets, no armour, no crests."),
'2323':('023_23',1250,560,1400,"the two grooms in white modern T-shirts (one left of the warrior, one right of him). Remove the T-shirts: both are BARE-CHESTED with only a narrow yellow cotton cloth over one shoulder, yellow waist-sash and white dhoti, like the groom at the far right. Do not change the warrior."),
'2327':('023_27',430,470,1100,"add a wide WHITE cotton bandage wound several times tightly around the brown horse's belly and flank, clearly visible below and behind the red quilted coat (the horse was wounded). No blood. Change nothing else."),
'2329':('023_29',60,640,1450,"add a wide WHITE cotton bandage wound several times tightly around the brown horse's belly, clearly visible just below the lower edge of the red quilted coat, passing under the horse (the horse was wounded). No blood. Change nothing else."),
'2403':('024_03',1380,250,1150,"(1) completely REMOVE the fortified camp at the upper left (with its fence, watchtowers, tents and black flag) and paint open dry fields with a few trees there instead; (2) the other camp at the upper right keeps its place but its flag becomes bright YELLOW instead of orange."),
'2405':('024_05',1450,230,900,"the glass kerosene lantern hanging on the wooden post. Replace it with an ancient Indian lamp: a small open brass bowl oil-lamp hanging from the bracket by three thin chains, with a small open flame. No glass, no metal cage. Keep the same warm light."),
'2410':('024_10',1480,250,950,"the captured king with the green turban: his purple shawl/vest and yellow sash become a dark RED shawl over a BROWN robe. No purple anywhere on him. Keep his green turban, face and jewellery, and do not change the warrior."),
'2414':('024_14',750,330,1950,BRO),'2415':('024_15',1450,480,1150,BRO),'2416':('024_16',1400,430,1300,BRO),
'2421':('024_21',0,0,2720,"(1) completely REMOVE the small second man in purple clothes and purple turban who stands in the background on the left between the tents, and paint dusty ground and tents there; (2) the big captured king being pulled onto the chariot wears a SILVER-GREY turban and SILVER-GREY robe and shawl with gold trim instead of purple. No purple anywhere in the picture."),
'2508':('025_08',0,0,2720,"exchange the places of the Buddha and the young monk. The BUDDHA (curly black hair, halo) now stands at the very FRONT of the line, at the right, where the young monk stood, facing the kneeling villagers, holding his dark alms bowl. The YOUNG MONK (shaved head) now stands directly BEHIND the Buddha, where the Buddha stood, second in line, holding his bowl, and the kneeling woman in green next to him puts rice into the young monk's bowl. The kneeling woman in the red sari offers bread to the Buddha's bowl. Also remove the padlock from the wooden door, and the boy wears only a cotton wrap instead of a T-shirt."),
'2515':('025_15',150,440,1930,"the dried black lotus seed pod and its dark stem. Make it a FRESH GREEN lotus seed pod (pale yellow-green flat top with small round holes) on a fresh green stem, softly lit by night light. Same place, same size. Do not change the monk."),
'2516':('025_16',1250,480,900,"remove the metal padlock and metal bolt from the wooden door on the left. The door has only plain wooden planks there. Change nothing else."),
'2518':('025_18',250,480,800,"remove the metal padlock and bolt from the left wooden door. The door has only plain wooden planks there. Do not change the Buddha."),
'1211':('012_11',1850,620,900,"the THREE shaven-headed monastics nearest the front at the right (sitting behind and beside the woman in white) are BUDDHIST NUNS: gentle female faces, shaved heads, orange robes with an ORANGE long-sleeved blouse that completely COVERS the right shoulder and right arm, no bare shoulder. The other monks behind stay as they are. Also remove the red dot from the forehead of the woman in white."),
'2207':('022_07',1150,640,620,"the soldiers on horseback."),'2213':('022_13',380,500,620,"the two mounted guards."),
'2328':('023_28',2050,380,620,"the two guards."),'2225':('022_25',70,560,1000,"scribes."),'2227':('022_27',70,560,1000,"scribes."),
}
B={};P={}
for k,(f,x,y,w,t) in C.items():
  if not __import__('os').path.exists(f'raw/{f}.jpg'): continue
  I=cv2.imread(f'raw/{f}.jpg');H,W=I.shape[:2];h=round(w*9/16)
  if w>=2720:w=W;h=H
  x=min(x,W-w);y=min(y,H-h);B[k]=(f,x,y,w,h);P[k]=K+t+E
  cv2.imwrite(f'up/{k}.jpg',cv2.resize(I[y:y+h,x:x+w],(1920,1080),interpolation=cv2.INTER_CUBIC),[1,93])
json.dump(B,open('box.json','w'));json.dump(P,open('prompts.json','w'));print(len(C))
t=[]
for k in C:
  o=cv2.resize(cv2.imread(f'up/{k}.jpg'),(480,270),interpolation=3);cv2.putText(o,k,(8,30),0,1,(0,0,255),3);t.append(o)
while len(t)%4:t.append(t[0]*0)
cv2.imwrite('ups.jpg',np.vstack([np.hstack(t[i:i+4]) for i in range(0,len(t),4)]))
