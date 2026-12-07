import json
header="🎨 Draw a new illustration now (image output only). This is a NEW story with NEW characters. Same art style as the earlier pictures in this chat: hand-drawn ink outlines, light cross-hatching, soft watercolor washes, warm colors, textured paper, 16:9 landscape. DYNAMIC CINEMATIC composition: dramatic camera angle, strong diagonals, movement, dramatic light; dignified and serious, no comic effects, no speed lines. Absolutely no text, letters, numbers or speech bubbles. Keep all faces away from the picture edges and out of the bottom fifth of the picture. Ancient India only."
cast={
"BUDDHA":"the Buddha (usnisa and black tightly curled hair, calm face, orange Theravada robe with right shoulder bare, no forehead mark, soft halo)",
"MAHA":"Mahapanthaka, the elder brother monk (about 30, tall and strong, square jaw, stern serious face, shaved bare head, orange Theravada robe with right shoulder bare, no forehead mark)",
"CULLA":"Cullapanthaka, the younger brother monk (about 20, slight build, round gentle face, big soft eyes, shaved bare head, orange Theravada robe with right shoulder bare, no forehead mark)",
"MONKS":"other monks (shaved bare heads, orange Theravada robes, right shoulder bare, no forehead marks)",
"JIVAKA":"Jivaka the royal physician (about 35, elegant, neat short black beard, white garments with a sea-green border, small gold earrings)",
"MOTHER":"a young woman of a rich merchant family (about 20, long black hair, deep red sari with gold border, gold bangles)",
"HUSBAND":"her husband, a former servant (about 22, lean, plain brown cloth around his waist and a brown shawl)",
"BOYS":"two little boys, the brothers (about 8 and 6, short black hair, plain white clothes; the elder taller and serious, the younger round-faced and gentle)",
"GRANDFATHER":"the rich grandfather (old merchant, white beard, white turban, white clothes with gold trim)",
"SERVANT":"Jivaka's servant (young man, plain white dhoti and turban)",
"TREASURER":"Culla-setthi, the Bodhisatta, a treasurer (setthi) (about 50, dignified, short grey beard, white turban with a gold band, cream clothes, MAROON shawl; an ordinary man, no halo)",
"YOUTH":"the poor young man (about 18, thin, alert bright eyes, thick dark eyebrows, a small mole on his left cheek, short curly black hair, patched off-white dhoti, no turban)",
"FRIEND1":"a traveller friend who works on the land routes (about 40, sun-darkened, dusty travelling clothes, small turban, walking staff)",
"FRIEND2":"a friend who works on the river and sea routes (about 35, wiry boatman, loincloth and short vest, rope on his shoulder)",
"CAPTAIN":"the ship's captain (about 50, weathered face, grey beard, simple turban, sash)",
"DOORMEN":"three attendants serving as doormen (young men in plain white with sashes, each holding a staff)",
"MERCHANTS":"merchants from Baranasi (various ages, turbans, shawls, carrying purses)",
"RICHYOUTH":"the same young man now wealthy (same thin face, thick dark eyebrows and small mole on his left cheek; now in a fine white turban, white clothes with a dark blue shawl and a gold signet ring)",
"DAUGHTER":"the treasurer's daughter (about 18, gentle face, long black braid, rose-pink sari with gold border, jewelry)",
}
S=[
(["MOTHER","HUSBAND"],"Night at the gate of Rajagaha. HIGH ANGLE: a young woman of a rich family and her husband, a former servant, slip out of the sleeping city carrying bundles, glancing back fearfully by moonlight."),
(["MOTHER","HUSBAND","BOYS"],"A country road years later, golden evening. The young mother walks with her husband and their two little sons, both of whom were born on the road; the boys look up at her curiously. LOW ANGLE along the road."),
(["BOYS","GRANDFATHER"],"The rich grandfather's mansion in Rajagaha. The old GRANDFATHER, moved, welcomes the two little BOYS at his gateway with open arms; servants stand behind."),
(["MAHA"],"Years later, in a forest monastery. The elder brother MAHA, now a monk, sits in deep meditation under a great tree in morning light, utterly still and radiant with peace."),
(["MAHA","CULLA"],"Inside a monastery cell. OVER-THE-SHOULDER from behind MAHA: the young monk CULLA, sitting before his elder brother, struggles to remember a single verse, eyes shut tight in effort, hands pressed together; MAHA watches sternly. Lamplight."),
(["MAHA","CULLA"],"The monastery gate, dusk. MAHA points firmly away, sending CULLA out of the monastery; CULLA, head bowed, stands outside the gate in tears. Strong diagonal."),
(["JIVAKA","MAHA","MONKS"],"Jivaka's mango grove near Rajagaha, afternoon. JIVAKA, bringing perfumes and flowers, bows and invites the monks for tomorrow's meal; MAHA, standing, accepts with a raised hand. Dappled light through mango trees."),
(["CULLA","BUDDHA"],"Dawn on a path at the edge of the mango grove. CULLA walks away sadly, carrying his bowl, intending to leave the monastic life; ahead on the path the BUDDHA stands waiting for him in soft golden light. CULLA looks up in surprise."),
(["BUDDHA","CULLA"],"At the door of the Buddha's fragrant hut. The BUDDHA hands CULLA a clean, pure white cloth; CULLA, seated facing east with joined palms, receives it reverently. Morning light."),
(["CULLA"],"CLOSE-UP: CULLA sits alone facing the rising sun, rubbing the white cloth between his hands; the cloth has become soiled and grey. His face shows sudden deep understanding and serene peace; a soft light surrounds him."),
(["BUDDHA","JIVAKA","MAHA","MONKS"],"Jivaka's house, a grand hall prepared for the meal. JIVAKA kneels to pour water for the monks' hands, but the BUDDHA calmly covers the water vessel with his hand; MAHA and the MONKS look on. Warm light."),
(["CULLA","SERVANT"],"The mango grove, bright day. WIDE HIGH ANGLE: the whole grove is filled with about a thousand identical young monks who look exactly like CULLA, some sewing robes, some dyeing cloth in pots, some reciting; at the entrance JIVAKA's SERVANT stares in amazement."),
(["CULLA","SERVANT"],"The mango grove. The SERVANT takes the hand of the first monk, CULLA; behind them, the many other monks are fading away like mist into the air. Wonder and calm."),
(["CULLA","JIVAKA","BUDDHA","MONKS"],"Jivaka's hall after the meal. CULLA, seated, gives the words of thanksgiving with confident, luminous face; JIVAKA holds Culla's bowl respectfully; the BUDDHA and MONKS listen."),
(["BUDDHA","MONKS"],"Evening in the Dhamma hall, lamps lit. The MONKS sit talking in admiration; the BUDDHA enters and takes his seat on a raised throne. LOW ANGLE, warm lamplight."),
(["TREASURER"],"Long ago in Baranasi, morning street. The TREASURER walks to the royal palace with attendants; he stops and points at a dead mouse lying in the road, speaking thoughtfully. LOW ANGLE from the road, the small mouse in the foreground."),
(["YOUTH"],"The same street. The poor YOUTH, who overheard, kneels and picks up the dead mouse by its tail, his eyes bright with determination. CLOSE-UP, strong diagonal."),
(["YOUTH"],"Outside a small tavern. The YOUTH hands the dead mouse to the shopkeeper, who wants it to feed his cat (a cat sits on the counter); the shopkeeper gives him one tiny copper coin."),
(["YOUTH"],"A forest path on the edge of the city, late afternoon. The YOUTH offers sweet molasses and water from a clay pot to weary flower-gatherers coming home from the forest with baskets of flowers; they gratefully give him handfuls of flowers."),
(["YOUTH"],"The king's pleasure garden after a great storm: broken branches, boughs and leaves everywhere. The YOUTH speaks with the worried royal GARDENER, gesturing that he will clear it all if he may keep the wood. Wind still blowing, clouds clearing."),
(["YOUTH"],"The garden gate. A crowd of happy children carry sticks and branches and pile them into a big heap at the gate; the YOUTH hands out lumps of molasses to them. Lively diagonal composition."),
(["YOUTH"],"The heap of wood at the garden gate. The king's POTTER, with a donkey cart, pays the YOUTH a handful of coins and gives him a few clay bowls, and loads the wood. HIGH ANGLE."),
(["YOUTH"],"The city gate at noon under a blazing sun. The YOUTH gives cool water from a big jar to a long line of hundreds of tired grass-cutters carrying bundles of grass on their heads; they smile and promise to help him."),
(["YOUTH","FRIEND1"],"A dusty roadside near the city gate. A traveller friend who works on the land routes (FRIEND1) leans close and quietly tells the YOUTH that tomorrow a horse-dealer will arrive with five hundred horses; behind them a row of grass-cutters with bundles on their heads listen as the YOUTH asks each of them to bring him one bundle each and not to sell any grass to the horse-dealer. Strong diagonal, sense of a plan being made."),
(["YOUTH"],"The road outside the city. A horse-dealer arrives with a great herd of horses and, finding no fodder anywhere in the city, buys the YOUTH's huge pile of five hundred grass bundles, handing him a heavy bag of coins. Dust and movement."),
(["YOUTH","FRIEND2"],"A small house by the river, a few days later. A friend who works on the water routes (FRIEND2), still with a coil of rope on his shoulder, points excitedly toward the distant harbour, telling the YOUTH that a great ship has just come into port; the YOUTH listens intently, already thinking. OVER-THE-SHOULDER view toward the harbour masts."),
(["RICHYOUTH","CAPTAIN"],"The harbour. The young man arrives with dignity in a hired ornate ox-drawn carriage with a small retinue of attendants walking beside it; standing before the wooden ancient Indian river-sea ship (single square sail, no cannons, no European features), he buys the whole cargo on credit, handing his gold signet ring to the ship's CAPTAIN as security; the captain accepts it with a bow. LOW ANGLE, the mast towering."),
(["RICHYOUTH","DOORMEN"],"Near the harbour. A simple cloth tent pavilion has been set up; the young man sits inside on a mat, calm and dignified, while he instructs three attendants standing at three successive entrances of the tent (DOORMEN) how to announce visitors one after another. View through the layered tent entrances."),
(["MERCHANTS","DOORMEN","RICHYOUTH"],"The harbour front. About a hundred merchants from Baranasi with purses arrive to buy the cargo; an attendant tells them that a great merchant has already bought the whole cargo. In the background they are led in through three successive tent entrances, each doorman announcing them in turn, toward the young man seated deep inside. Dramatic perspective."),
(["RICHYOUTH"],"A fine pavilion by the harbour. The RICHYOUTH, now richly dressed, sits behind a low table as many merchants are led in to him one after another; heaps of coin bags before him. Dramatic perspective of the line of merchants."),
(["RICHYOUTH","TREASURER"],"The TREASURER's mansion. The RICHYOUTH bows deeply before the seated TREASURER and presents a large chest of coins out of gratitude; the merchant listens with a warm smile."),
(["RICHYOUTH","DAUGHTER","TREASURER"],"A joyful wedding in the TREASURER's mansion: the RICHYOUTH and the DAUGHTER stand together under a flower canopy, garlands around their necks; the TREASURER blesses them. Lamps and flower petals."),
(["RICHYOUTH"],"Years later: the RICHYOUTH, now the Treasurer of Baranasi, stands on the steps of the royal palace in fine robes of office, respected by officials who bow to him. Bright, dignified mood."),
(["BUDDHA","CULLA","MONKS"],"Back in the Dhamma hall. The BUDDHA, seated on the throne, speaks the verse; beside him in the foreground a small fire, gently fanned, rises into a bright steady flame (a real small fire bowl, not a thought bubble). CULLA and the MONKS listen joyfully."),
]
n=len(S); P=[]
for i,(cs,sc) in enumerate(S,1):
    P.append(header+"\n\nCharacters in this picture: "+"; ".join(f"{c} = {cast[c]}" for c in cs)+f"\n\nSCENE {i}/{n} — "+sc)
json.dump({"header":header,"cast":cast,"scenes":[f"{i} — {s[1]}" for i,s in enumerate(S,1)],"prompts":P},open('scenes.json','w'),ensure_ascii=False,indent=1)
js="window.__H="+json.dumps(header,ensure_ascii=False)+";window.__C="+json.dumps(cast,ensure_ascii=False)+";window.__S="+json.dumps([[c,s] for c,s in S],ensure_ascii=False)+";const P=window.__S.map(([cs,sc],i)=>window.__H+'\\n\\nCharacters in this picture: '+cs.map(c=>c+' = '+window.__C[c]).join('; ')+'\\n\\nSCENE '+(i+1)+'/'+window.__S.length+' — '+sc);localStorage.setItem('__s4',JSON.stringify(P));P.length"
open('/tmp/p4.js','w').write(js)
print(n,len(js))
