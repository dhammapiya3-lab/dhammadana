import json,re
src=open('/home/claude/jataka_new/012-nigrodhamiga/make.py').read()
exec(src.split('cast={')[0])   # STY, header 그대로
cast={
"BUDDHA":"the Buddha (a low ROUNDED usnisa covered with the same tight black curls and NOTHING on top of it — NO pointed tip, NO flame, NO jewel, NO knob or finial on the crown; black tightly curled hair, calm face, orange Theravada robe with right shoulder bare, no forehead mark, soft halo)",
"MONK":"the monk who has given up his effort (a YOUNG monk about 25, smooth unlined long thin face, NO wrinkles, NOT middle-aged, shaved bare head, CLEAN-SHAVEN, Indian features, brown South Asian skin, NOT East Asian, heavy-lidded tired eyes, slightly drooping shoulders, the SAME ORANGE Theravada robe as all monks, right shoulder bare, no forehead mark)",
"MONKS":"monks (shaved bare heads, clean-shaven, Indian faces with brown South Asian skin, NOT East Asian, the SAME ORANGE Theravada robes, right shoulder bare, no forehead marks; no alms bowls)",
"KING":"King Brahmadatta of Benares (about 40, Indian, brown skin, NOT East Asian, a short neatly trimmed BLACK BEARD and moustache, a tall gold crown, white and gold royal clothes, a MAROON shawl, gold necklaces)",
"DRIVER":"the chariot-warrior who drives the chariot (about 35, Indian, brown skin, NOT East Asian, strong build, a thick black MOUSTACHE but NO beard, a dark-ORANGE turban, a quilted padded cotton war-jacket in DARK GREEN, a sword at his belt, a bow and quiver fixed to the chariot; ancient Indian, NO metal plate armour, NO helmet)",
"HORSE":"the elder brother horse, the Bodhisatta (a magnificent, tall Sindh thoroughbred stallion with a pure SNOW-WHITE coat, a long flowing white mane and tail, large dark intelligent eyes, a DARK muzzle; wearing a light quilted CRIMSON cloth war-coat with gold trim over his back and chest; a real animal, ABSOLUTELY NO halo, NO glowing light)",
"BROTHER":"the younger brother horse (a Sindh thoroughbred of the same tall build, a light DAPPLE-GREY coat with a darker grey mane and tail, the same quilted CRIMSON cloth war-coat with gold trim; a real animal)",
"OTHER":"another, ordinary horse (a smaller, plain BAY-BROWN horse with a black mane, an ordinary leather harness, NO war-coat; a real animal)",
"ENEMY":"the armies of the seven kings (foot soldiers with spears and round wooden shields, archers, horsemen and a few war elephants, in turbans of many colours; each king's camp marked by its own coloured banner, tents and a wooden palisade; ancient Indian, NO metal plate armour, NO helmets)",
"EKINGS":"the captured enemy kings (proud middle-aged Indian kings, each with a different coloured turban and gold ornaments, hands bound in front with a rope, unhurt)",
"MEN":"the soldiers and ministers of Benares (men in white turbans and white dhotis, soldiers with spears and shields, ministers in long white robes and coloured shawls)",
}
CHARIOT="a light ancient Indian two-wheeled WAR CHARIOT of polished wood, with big spoked wheels, a low railing, a small blue pennant, pulled by TWO horses side by side"
GATE=" The great arched royal gate of the palace of Benares, with stone steps and the city wall behind."
FIELD=" A wide open battlefield of dusty plains outside the walls of Benares."
NOBLOOD=" NO blood, NO wounds shown, NO dead bodies."
CROWN=" The crown of the BUDDHA's head is a smooth ROUNDED dome of tight black curls with NOTHING on top of it."
NOBOWL=" This is INSIDE THE MONASTERY, NOT an alms round: the monks have NO alms bowls — NO bowl in their hands, in front of them, beside them or on the ground."
JETA=" Jetavana monastery: trees, brick huts and paths, daylight."
S=[
# ── 현재 이야기
(["MONK"],"At Jetavana the MONK sits alone on the step of his small brick hut, his meditation abandoned; he has given up his effort: shoulders slumped, chin resting on his hand, staring at the ground listlessly, while other monks walk in the distance. Side view, soft daylight."+JETA+NOBOWL),
(["BUDDHA","MONK"],"COMPLETELY DIFFERENT COMPOSITION: the BUDDHA has called the MONK to him; the BUDDHA sits on a seat under a tree and speaks to him kindly, one hand raised: 'Monk, in the past the wise made effort even in an unfit place, even when they had been wounded.' The MONK kneels with joined palms, looking up. View over the monk's shoulder toward the Buddha."+JETA+NOBOWL+CROWN),
# ── 옛이야기
(["ENEMY"],"Long ago, seven kings with their armies surround the city of Benares: a grand high view from far above — the walled city in the middle and SEVEN separate army camps in a ring around it, each with its own coloured banner, tents and palisade."+FIELD),
(["KING","MEN"],"COMPLETELY DIFFERENT COMPOSITION: in the palace hall the KING, seated, holds an unrolled palm-leaf letter from the seven kings — 'Give us the kingdom, or give us battle' — and looks troubled; the MEN, his ministers, stand around him with grave faces. Low view from beside the throne, side light."),
(["DRIVER","HORSE","BROTHER"],"In the royal stables at dawn the DRIVER yokes the two brother horses, the white HORSE and the grey BROTHER, side by side to "+CHARIOT+", tightening the straps of their crimson war-coats. Close three-quarter view, warm lamplight and early light."),
(["DRIVER","HORSE","BROTHER"],"COMPLETELY DIFFERENT COMPOSITION: the chariot bursts out through the open city gate of Benares at full gallop, the DRIVER standing in "+CHARIOT+" with the reins, the white HORSE and the grey BROTHER stretching forward, dust flying. Dramatic low view from the ground in front of the galloping horses."),
(["DRIVER","HORSE","BROTHER","ENEMY"],"The chariot smashes through the palisade of the FIRST enemy camp; enemy soldiers scatter and fall back as the white HORSE and the grey BROTHER charge in; the DRIVER, sword drawn, reaches toward the first enemy king."+FIELD+NOBLOOD+" Wide diagonal view."),
(["DRIVER","EKINGS","MEN"],"COMPLETELY DIFFERENT COMPOSITION: back at the city gate the DRIVER hands over the first captured king, alive and unhurt with bound hands, to the MEN, the soldiers of Benares, then turns the chariot to ride out again. View from on top of the city wall looking down."),
(["DRIVER","HORSE","BROTHER","ENEMY"],"Again and again the chariot breaks through the enemy camps, one after another — second, third, fourth, fifth; seen from very high above, the chariot cuts a straight path of dust through another camp while soldiers scatter, and behind it several camps already lie broken and their banners fallen."+FIELD+NOBLOOD),
(["DRIVER","HORSE","BROTHER","ENEMY"],"COMPLETELY DIFFERENT COMPOSITION: at the SIXTH camp, just as the sixth king is seized, an enemy spear strikes the white HORSE in the side; the HORSE throws up his head in pain but keeps running, the grey BROTHER beside him. Close low dramatic view; the spear is shown only glancing off his crimson war-coat."+NOBLOOD),
(["DRIVER","HORSE","BROTHER","EKINGS"],"The chariot races back toward the palace with the sixth captured king sitting bound in it; the white HORSE runs unevenly, his head low and his breath heavy, the DRIVER glancing at him anxiously. Side view at full speed, dust behind."),
(["DRIVER","HORSE","BROTHER"],"COMPLETELY DIFFERENT COMPOSITION: at the royal gate the DRIVER unyokes the wounded white HORSE from "+CHARIOT+" and loosens his crimson war-coat; the grey BROTHER still stands in the harness."+GATE+NOBLOOD+" View from beside the chariot wheel."),
(["DRIVER","HORSE"],"The DRIVER gently lays the white HORSE down on the ground on ONE SIDE at the royal gate; the horse lies on his side, breathing heavily, his loosened war-coat slipping off. Close low view at ground level."+GATE+NOBLOOD),
(["DRIVER","OTHER","BROTHER"],"COMPLETELY DIFFERENT COMPOSITION: nearby, the DRIVER begins to harness the ordinary bay OTHER horse to "+CHARIOT+" beside the grey BROTHER, buckling the straps. In the corner of the picture the white horse's head can just be seen, lying on the ground. View from the front of the chariot."+GATE),
(["HORSE","DRIVER","OTHER"],"Close view of the white HORSE lying on his side, his eyes OPEN, watching the DRIVER harness the bay OTHER horse in the background; his face shows deep thought: this horse cannot break the seventh camp; my work will be lost; the king will fall into enemy hands. Low view at the horse's eye level, the driver blurred behind."+GATE),
(["HORSE","DRIVER"],"COMPLETELY DIFFERENT COMPOSITION: still lying on his side, the white HORSE lifts his head and calls the DRIVER, who turns and hurries over to him in surprise. Wide view from the side."+GATE),
(["HORSE","DRIVER"],"The DRIVER kneels close beside the white HORSE, who lies on his side with his head raised and speaks a verse to him: 'Whenever, wherever the thoroughbred makes his effort, there the other horses fall behind — yoke me alone!' The driver listens, moved. Close warm view of the two faces."+GATE),
(["HORSE","DRIVER"],"COMPLETELY DIFFERENT COMPOSITION: the DRIVER helps the white HORSE get up; the horse rises from the ground onto his four legs with great effort, the driver supporting his neck. Low heroic view from below."+GATE+NOBLOOD),
(["DRIVER","HORSE","BROTHER","OTHER"],"The DRIVER yokes the white HORSE to "+CHARIOT+" again beside the grey BROTHER and fastens his crimson war-coat; a groom leads the bay OTHER horse away. View from the side of the chariot."+GATE),
(["DRIVER","HORSE","BROTHER","ENEMY"],"COMPLETELY DIFFERENT COMPOSITION: the chariot smashes through the SEVENTH and last enemy camp, the white HORSE galloping with all his strength, mane flying; enemy soldiers and banners give way. Dramatic view from inside the camp as the chariot bursts toward the viewer."+FIELD+NOBLOOD),
(["DRIVER","EKINGS","ENEMY"],"The DRIVER seizes the seventh enemy king alive and pulls him up into the chariot, unhurt with bound hands; around them the enemy soldiers lower their spears and give up. View from behind the driver's shoulder."+FIELD+NOBLOOD),
(["DRIVER","HORSE","BROTHER","MEN"],"COMPLETELY DIFFERENT COMPOSITION: the chariot comes back to the royal gate; the MEN cheer from the wall; the DRIVER jumps down and unyokes the exhausted white HORSE. Wide view from the gate steps, golden light."+GATE),
(["HORSE","KING"],"The white HORSE lies on ONE SIDE at the royal gate; the KING has come out and kneels beside him, listening as the horse gives him advice: 'Do not kill the seven kings; make them swear an oath and let them go. Give the honour due to me to the charioteer. Give gifts, keep the precepts, rule with justice.' Close tender view."+GATE+NOBLOOD),
(["HORSE","KING","DRIVER","MEN"],"COMPLETELY DIFFERENT COMPOSITION: the white HORSE has died peacefully, lying still on his side with his eyes closed, the crimson war-coat taken off; the KING stands with bowed head, the DRIVER kneels weeping, the MEN lower their heads in sorrow. Quiet view from a little above, soft evening light."+GATE+NOBLOOD),
(["KING","MEN"],"The KING performs the funeral rites for the noble horse: a funeral pyre decked with flowers and garlands outside the city, smoke rising into the evening sky, the KING and the MEN standing in respect. The horse's body is NOT shown; only the flower-covered pyre. Wide view."),
(["KING","DRIVER","MEN"],"COMPLETELY DIFFERENT COMPOSITION: in the palace hall the KING gives great honour to the DRIVER, placing a gold chain around his neck as he bows; the MEN watch. Low view from the side."),
(["KING","MEN"],"The KING rules with justice: at the palace gate he gives food and clothes to poor people, keeping the horse's advice. Warm morning light, diagonal view."),
# ── 맺음
(["BUDDHA","MONK","MONKS"],"COMPLETELY DIFFERENT COMPOSITION: back at Jetavana, the BUDDHA, having finished the story, explains the Four Noble Truths; the young MONK sits in front with joined palms, his face now bright, peaceful and fully awake — he has become an arahant; the MONKS sit around listening. View from behind the monks toward the Buddha."+JETA+NOBOWL+CROWN),
]
R={}
for k,v in R.items(): S[k-1]=v
n=len(S); P=[]
for i,(cs,sc) in enumerate(S,1):
    P.append(STY+header+"\n\nCharacters in this picture: "+"; ".join(f"{c} = {cast[c]}" for c in cs)+f"\n\nSCENE {i}/{n} — "+sc)
json.dump({"header":header,"cast":cast,"scenes":[f"{i} — {s[1]}" for i,s in enumerate(S,1)],"prompts":P},open('scenes.json','w'),ensure_ascii=False,indent=1)
json.dump({"C":cast,"S":S},open('/tmp/cs24.json','w'),ensure_ascii=False)
print(n)
