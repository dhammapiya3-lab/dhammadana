# 작은 배경 인물만 크게 잘라 고치기: 이름:(장,x0,y0,너비) 1920 기준, 16:9
C={'c01':('006_08',230,420,420),'c02':('007_17',740,400,480),'c03':('007_17',1260,470,440),'c04':('007_18',1480,200,400),'c05':('007_19',640,480,480),'c06':('007_21',680,680,480),'c07':('007_26',1340,460,480),
'c08':('008_13',960,440,560),'c09':('008_18',1420,500,464),'c10':('008_22',960,430,480),'c11':('008_22',420,380,480),'c12':('008_24',1500,450,384),'c13':('008_28',1060,390,400),'c14':('008_30',460,140,400),
'c15':('009_13',1280,410,600),'c16':('010_18',780,140,640),'c20':('030_20',1120,470,448),'c21':('030_20',1121,471,446),'c22':('030_20',230,560,352)}
A="Edit this picture. Keep the composition, every person's position and pose, the faces, the background, the colours and the hand-drawn ink and watercolour style EXACTLY the same; same framing, 16:9. Change ONLY this: "
G="the soldiers wear metal helmets, metal breastplates, mail or padded tunics by mistake. Replace all of it on every soldier, also the small faint ones behind: a simple WHITE cloth turban without any metal, a bare brown chest with a plain off-white cotton cloth over one shoulder, a red waist-sash and a white dhoti. They keep their spears and round leather shields. Do not change the people who are not soldiers."
K="wears a modern sewn T-shirt and shorts by mistake. Remove them: the boy is BARE-CHESTED with natural brown skin and wears only a short white cotton dhoti. Change nobody else."
P={k:A+G for k in C}
P['c09']=A+"the man at the right who bends over the bowls of grain wears a modern collared shirt by mistake. Remove the shirt: he is BARE-CHESTED with natural brown skin, with a plain off-white cotton cloth over one shoulder and a white dhoti. Change nobody else."
P['c12']=A+"the turbaned man standing at the right beside the open chest wears a red sewn short-sleeved tunic by mistake. Remove it: he is BARE-CHESTED with natural brown skin, with a plain off-white cotton cloth over one shoulder, a red waist-sash and a white dhoti. Change nobody else."
P['c20']=A+"the child standing in the background between the white-bearded man and the woman in the yellow sari wears a modern blue shirt and trousers by mistake. She becomes a village girl in a simple plain BLUE cotton sari wrap, draped over one shoulder and reaching to her ankles, no shirt collar, no trousers. Same face, same folded hands. Change nobody else."

P['c21']=A+"the young man at the right behind the woman in the yellow sari, next to the gate, wears a pink short-sleeved shirt by mistake. Remove the shirt completely: he is BARE-CHESTED with natural brown skin (chest, belly, shoulders and arms all the same brown), same face, same folded hands, same white dhoti. Change nobody else."

P['c22']=A+"the woman in the pink sari carries a modern gift box tied with a red ribbon by mistake. Replace the box by a round woven basket filled with yellow flowers and fruit, held in the same hands on the same plate. Change nothing else."
