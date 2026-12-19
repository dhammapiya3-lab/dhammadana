import json,re
src=open('/home/claude/jataka_new/012-nigrodhamiga/make.py').read()
exec(src.split('cast={')[0])   # STY, header 그대로
cast={
"BUDDHA":"the Buddha (a low ROUNDED usnisa covered with the same tight black curls and NOTHING on top of it — NO pointed tip, NO flame, NO jewel, NO knob or finial on the crown; black tightly curled hair, calm face, orange Theravada robe with right shoulder bare, no forehead mark, soft halo)",
"ELDER":"the elderly monk (about 65, Indian, brown South Asian skin, NOT East Asian, a kind ROUND face with deep smile-lines, thick grey eyebrows, shaved bare head, CLEAN-SHAVEN, NO beard, NO moustache, slightly stooped, the SAME ORANGE Theravada robe as all monks, right shoulder bare, no forehead mark)",
"FRIEND":"his lay friend, a devoted lay follower (about 65, Indian, brown skin, NOT East Asian, a lean face, short WHITE hair, a short neat WHITE beard and moustache, a WHITE dhoti and a plain WHITE shawl over both shoulders, barefoot)",
"WIFE":"the lay friend's wife (about 60, Indian, grey hair in a bun, a simple GREEN sari)",
"MONKS":"monks (shaved bare heads, clean-shaven, Indian faces with brown South Asian skin, NOT East Asian, the SAME ORANGE Theravada robes, right shoulder bare, no forehead marks)",
"KING":"Brahmadatta, King of Benares (about 45, Indian, brown skin, NOT East Asian, a short neatly trimmed BLACK BEARD and moustache, a tall gold crown, white and gold royal clothes, a MAROON shawl, gold necklaces)",
"MINISTER":"the wise minister, the Bodhisatta (about 38, Indian, brown skin, NOT East Asian, CLEAN-SHAVEN, NO beard, NO moustache, a calm intelligent oval face with bright attentive eyes, a WHITE turban with a small gold clasp, a long white robe, a SKY-BLUE shawl over one shoulder; an ordinary man, ABSOLUTELY NO halo, NO glowing light)",
"ELEPHANT":"the king's auspicious state elephant (a tall majestic grey tusker with long curved ivory tusks, a gentle face, a gold plate on the forehead, a RED-and-gold cloth over the back, a string of brass bells round the neck; a real animal, NO halo)",
"DOG":"the dog (a small lean Indian village dog, short TAN-BROWN coat with a WHITE chest and white front paws, ONE BLACK EAR and one tan ear, pointed ears, a curled tail, bright friendly eyes; no collar)",
"KEEPERS":"the royal elephant keepers (men in short white dhotis and SAFFRON-YELLOW headcloths, bare-chested, CLEAN-SHAVEN; the head keeper is about 50 with a grey moustache)",
"VILLAGER":"a villager (about 35, Indian, thin, a short scruffy black beard, a coarse BROWN dhoti and a faded brown headcloth, a cloth bundle on a stick over his shoulder)",
"DRUMMER":"the royal crier (a sturdy man in a WHITE dhoti and a RED turban, a large barrel drum hanging at his side, beating it with two sticks)",
"LAY":"townspeople (men in white dhotis and shawls, women in simple coloured saris)",
"COURT":"courtiers and attendants of Benares (men in white turbans and white robes with coloured shawls)",
}
NOBOWL=" This is INSIDE THE MONASTERY, NOT an alms round: the monks have NO alms bowls — NO bowl in their hands, in front of them, beside them or on the ground."
CROWN=" The crown of the BUDDHA's head is a smooth ROUNDED dome of tight black curls with NOTHING on top of it."
JETA=" The Jetavana monastery at Savatthi: large shade trees, brick huts, sandy paths and a lotus pond."
HALL=" The Dhamma hall of Jetavana: an open hall with brick pillars and a tiled roof, trees outside."
HOUSE=" A modest house in Savatthi: whitewashed mud walls, a tiled roof, a small courtyard with a neem tree, clay water pots."
GATE=" The great city gate of Savatthi: a tall brick gateway with heavy wooden doors and a watchtower, the road leading in."
PALACE=" The palace hall of Benares: carved wooden pillars, a raised throne, hanging cloth."
STALL=" The royal elephant stable of Benares: a tall open shed with thick wooden posts and a thatched roof, straw on the floor, a stone feeding trough, a high brick outer wall nearby."
STREET=" A street of Benares: mud-brick houses with tiled roofs, wooden doors and balconies, the Ganges ghats in the distance."
VILLAGE=" A small village: thatched mud huts, a dusty lane, a well, palm trees."
S=[
# ── 현재 이야기
(["ELDER","FRIEND"],"At the doorway of his house in Savatthi, the lay FRIEND, smiling warmly, welcomes the old ELDER monk, who has come as he does every day; the friend bows with joined palms. The elder carries ONE alms bowl. Three-quarter view from the courtyard, soft morning light."+HOUSE),
(["ELDER","FRIEND","WIFE"],"COMPLETELY DIFFERENT COMPOSITION: inside the house the ELDER sits on a low wooden seat and eats from his ONE alms bowl; the FRIEND sits on a mat nearby and eats too from a leaf plate, both smiling as they talk; the WIFE brings a clay pot of curry. Close view at seated eye level, warm light from a window."+HOUSE),
(["ELDER","FRIEND"],"In the Jetavana monastery the ELDER and the FRIEND sit together on a stone bench under a great tree, talking happily, the friend gesturing as he tells a story; the sun is low and golden, long shadows. Wide view from the side."+JETA+NOBOWL),
(["ELDER","FRIEND"],"COMPLETELY DIFFERENT COMPOSITION: at dusk the ELDER walks beside the FRIEND along the road up to the great city gate; at the gate the friend turns and bows goodbye with joined palms, and the elder raises a hand in blessing, about to turn back. View from inside the gateway looking out, orange sunset sky."+GATE+" NO alms bowls."),
(["MONKS"],"In the Dhamma hall a group of MONKS sit together on mats, talking cheerfully and smiling about the two old friends; one monk gestures toward the monastery gate. View from a high corner of the hall."+HALL+NOBOWL),
(["BUDDHA","MONKS"],"COMPLETELY DIFFERENT COMPOSITION: the BUDDHA has come into the Dhamma hall and sits on the Dhamma seat, asking the MONKS what they are talking about; the monks turn toward him with joined palms, answering respectfully. View from behind the seated monks toward the Buddha."+HALL+NOBOWL+CROWN),
(["BUDDHA","MONKS"],"The BUDDHA, one hand gently raised, speaks to the MONKS: 'Monks, these two are close not only now; they were close in the past too.' The monks listen attentively. Close three-quarter view of the Buddha, the monks in the soft foreground."+HALL+NOBOWL+CROWN),
# ── 옛이야기
(["KING","MINISTER"],"COMPLETELY DIFFERENT COMPOSITION: long ago in Benares, in the palace hall, the wise MINISTER stands beside the throne and gives counsel to the KING, explaining with one hand; the KING listens thoughtfully. Three-quarter view, daylight through the pillars."+PALACE),
(["DOG","ELEPHANT"],"In the royal elephant stable, the small DOG, thin and hungry, has crept in and eats the grains of cooked rice scattered on the floor where the great ELEPHANT eats beside his feeding trough; the elephant looks down at him calmly. Low view from the floor level, warm daylight."+STALL),
(["DOG","ELEPHANT"],"COMPLETELY DIFFERENT COMPOSITION: some time later the DOG, now well fed and glossy, eats from the same heap of rice right beside the ELEPHANT's front feet, and the elephant eats at the same time, the two side by side like old friends. Close view from in front, golden light."+STALL),
(["DOG","ELEPHANT"],"Playful scene: the ELEPHANT gently lifts the DOG in the curl of his trunk and swings him to and fro in play; the dog wags his tail happily. Low view looking up, bright daylight."+STALL),
(["DOG","ELEPHANT","KEEPERS"],"COMPLETELY DIFFERENT COMPOSITION: the ELEPHANT has lifted the DOG and set him on top of his head between the two domes of his forehead; the dog sits there proudly, ears up; a KEEPER below laughs and points. View from the side, wide, blue sky."+STALL),
(["VILLAGER","KEEPERS","DOG"],"At the gate of the stable yard, the VILLAGER puts a few coins into the hand of the head KEEPER and takes the DOG away on a rope; the dog looks back toward the stable. Three-quarter view, morning light."+STALL),
(["ELEPHANT","KEEPERS"],"COMPLETELY DIFFERENT COMPOSITION: the ELEPHANT stands sadly in the stable with his head and trunk hanging low and his ears drooping; fresh grass and rice lie untouched before him and a full water trough beside him; two KEEPERS look on with worry. Close view, dim grey light."+STALL),
(["KING","KEEPERS","COURT"],"In the palace hall the head KEEPER kneels before the KING and reports that the state elephant will not eat, drink or bathe; the KING frowns with concern; the COURT watch. View from behind the kneeling keeper."+PALACE),
(["KING","MINISTER"],"COMPLETELY DIFFERENT COMPOSITION: the KING has risen from his throne and stands at the top of the throne steps sending the MINISTER: 'Go, wise one, find out why the elephant does this.' The MINISTER, on the steps below, bows with joined hands. View from LOW at the bottom of the steps looking up, a tall window with daylight behind the king."+PALACE),
(["MINISTER","ELEPHANT"],"In the stable the MINISTER stands close beside the drooping ELEPHANT and carefully examines him — looking at his eye, his skin and his legs — with a thoughtful face, one hand raised to his chin. View from behind the minister's shoulder, side light."+STALL),
(["MINISTER","KEEPERS"],"COMPLETELY DIFFERENT COMPOSITION: outside the stable the MINISTER questions the KEEPERS; the head keeper answers with an open hand, then shakes his head as if to say he does not know where the dog went. Three-quarter view at eye level, late morning."+STALL),
(["KING","MINISTER"],"In a quiet private chamber of the palace with a carved window, the KING sits on a low cushioned seat leaning forward, listening; the MINISTER kneels on a carpet before him and explains: 'Lord, the elephant has no illness; he misses his friend, a dog.' View from the side at seated eye level, warm window light."),
(["KING","MINISTER","COURT"],"COMPLETELY DIFFERENT COMPOSITION: in the palace hall the MINISTER stands with one hand raised, reciting a verse; the KING on his throne listens, moved and nodding slowly; the COURT listen too. View from above and behind the throne, over the king's shoulder."+PALACE),
(["KING","MINISTER"],"The KING asks, 'Now what should be done?' and the MINISTER answers with an open hand, advising him to have a drum beaten through the city. Close view of the two standing by a pillar, side light."+PALACE),
(["DRUMMER","LAY"],"COMPLETELY DIFFERENT COMPOSITION: the DRUMMER walks through a busy street beating his large drum and calling out the king's proclamation; TOWNSPEOPLE stop and gather to listen, some leaning out of balconies. Wide view down the street, bright daylight."+STREET),
(["VILLAGER","DOG"],"In front of his thatched hut in the village, the VILLAGER, looking uneasy and glancing over his shoulder, unties the rope and lets the DOG go. Three-quarter view, afternoon light."+VILLAGE),
(["DOG"],"COMPLETELY DIFFERENT COMPOSITION: the DOG runs at full speed along the road toward Benares, ears flat, legs stretched out, dust flying behind; the city walls ahead in the distance. Low dramatic view from the side of the road."),
(["DOG","ELEPHANT"],"In the stable the ELEPHANT has lifted the DOG in his trunk and holds him up against his forehead, tears running from his eyes, overwhelmed with feeling; the dog licks the elephant's trunk. Close emotional view, warm light."+STALL),
(["DOG","ELEPHANT"],"COMPLETELY DIFFERENT COMPOSITION: the ELEPHANT has set the DOG down by the feeding trough; the dog eats eagerly from the rice, and the elephant waits patiently above him, trunk curled, not yet eating. View from low beside the trough, golden afternoon light."+STALL),
(["KING","MINISTER","COURT"],"The KING, delighted, praises the wise MINISTER — 'He knows the mind even of an animal!' — and gives him great honour: an attendant presents a tray of gold and fine cloth while the MINISTER bows. Warm golden light, wide view."+PALACE),
# ── 맺음
(["BUDDHA","ELDER","FRIEND","MONKS"],"COMPLETELY DIFFERENT COMPOSITION: back in the Dhamma hall of Jetavana, the BUDDHA, having finished the story, teaches; in front of him sit the old ELDER among the MONKS and, a little to one side among lay listeners, the lay FRIEND in white, both with joined palms and joyful faces. View from beside the Buddha's seat toward the listeners, afternoon light."+HALL+NOBOWL+CROWN),
]
n=len(S); P=[]
for i,(cs,sc) in enumerate(S,1):
    P.append(STY+header+"\n\nCharacters in this picture: "+"; ".join(f"{c} = {cast[c]}" for c in cs)+f"\n\nSCENE {i}/{n} — "+sc)
json.dump({"header":header,"cast":cast,"scenes":[f"{i} — {s[1]}" for i,s in enumerate(S,1)],"prompts":P},open('scenes.json','w'),ensure_ascii=False,indent=1)
json.dump({"C":cast,"S":S},open('/tmp/cs27.json','w'),ensure_ascii=False)
print(n)
