import json,re
src=open('/home/claude/jataka_new/011-lakkhana/make.py').read()
STY=re.search(r'^STY="(.*)"$',src,re.M).group(1).encode().decode('unicode_escape').encode('latin1').decode('utf-8')
STY=STY.replace(" No logos, no watermark, no sparkle symbol.","")
header=re.search(r'^header="(.*)"$',src,re.M).group(1).encode().decode('unicode_escape').encode('latin1').decode('utf-8')

cast={
"BUDDHA":"the Buddha (a low ROUNDED usnisa covered with the same tight black curls and NOTHING on top of it — NO pointed tip, NO flame, NO jewel, NO knob or finial on the crown; black tightly curled hair, calm face, orange Theravada robe with right shoulder bare, no forehead mark, soft halo)",
"MONKS":"monks (shaved bare heads, clean-shaven, orange Theravada robes, right shoulder bare, no forehead marks)",
"DAUGHTER":"the rich young woman of Rajagaha (about 20, slender, gentle serious face, long black hair in a simple bun, plain pale-blue cotton sari, almost no jewellery)",
"NUN":"the young nun, the same woman (about 21, gentle serious face, SHAVED head, orange Theravada nun's robe covering both shoulders, no jewellery, no forehead mark)",
"NUNS":"nuns (women with SHAVED heads, orange Theravada robes covering both shoulders, no forehead marks)",
"PARENTS":"her wealthy parents (father about 55, CLEAN-SHAVEN, white dhoti and gold-bordered shawl, gold earrings; mother about 50, rich red silk sari, gold jewellery)",
"HUSBAND":"her husband, son of a rich treasurer (about 25, CLEAN-SHAVEN, neat black hair, white silk dhoti with a gold-bordered maroon shawl, gold armlets)",
"DEVADATTA":"Devadatta (about 45, a monk with a sharp proud face, narrow eyes, CLEAN-SHAVEN, shaved head, darker red-brown robe)",
"UPALI":"the Elder Upali (about 50, thin, wise patient face, CLEAN-SHAVEN, shaved head, orange Theravada robe)",
"VISAKHA":"Visakha, the great woman lay-follower (about 40, dignified kind face, black hair in a bun, white silk sari with a gold border, a few gold ornaments)",
"PASENADI":"King Pasenadi of Kosala (about 50, short neat black beard, gold crown, white-and-gold royal clothes)",
"ANATHAPINDIKA":"Anathapindika, the rich lay-follower (about 60, kind face, short white beard, white dhoti and shawl)",
"COURTIERS":"courtiers and royal attendants (white turbans, white dhotis, no beards)",
"BABY":"the newborn baby boy",
"KASSAPA":"the young monk Kumara Kassapa (about 25, bright eloquent face, CLEAN-SHAVEN, shaved head, orange Theravada robe)",
"BOY":"the boy Kassapa (about 7, bright face, princely white clothes, jewelled headband)",
"NIGRODHA":"Nigrodha the golden deer king, the Bodhisatta (a large stag the size of a young horse, radiant GOLDEN coat, eyes like jewels, SILVER antlers, the face washed with a soft deep-red tint like red wool but the nose itself DARK like a normal deer's (NOT a bright red nose), hooves edged red as if lacquered, a long bushy tail like a yak's; a natural deer, no halo)",
"SAKHA":"Sakha the other deer king (a stag also golden but a duller darker gold, slightly smaller, narrow face, shorter plain brown antlers)",
"DEER":"a herd of spotted deer (does, young stags, fawns)",
"DOE":"the pregnant doe (soft fawn-brown coat, round heavy belly, gentle eyes, no antlers)",
"FAWN":"the little fawn (soft spotted coat, playful)",
"KING":"Brahmadatta, King of Benares (about 40, CLEAN-SHAVEN except a thin black moustache, gold crown, crimson and gold royal clothes)",
"COOK":"the royal cook (about 40, stout, CLEAN-SHAVEN, white turban, white dhoti, a bow and quiver on his back, a long knife at his belt)",
"VILLAGERS":"Benares villagers and townsmen (white turbans and cotton loincloths, some with thin moustaches)",
}
S=[
(["DAUGHTER","PARENTS"],"Rajagaha, a wealthy mansion with carved pillars: the young DAUGHTER kneels with joined palms before her PARENTS, earnestly asking to become a nun; the father raises a refusing hand, the mother clutches her only daughter's arm. Indoor warm light."),
(["DAUGHTER","HUSBAND"],"A rich wedding procession arrives at the husband's grand house: the DAUGHTER, now a bride in plain modest clothes, enters calmly beside her HUSBAND; inside, she later lights an oil lamp as a devoted, virtuous wife. Thoughtful mood."),
(["DAUGHTER","HUSBAND","VILLAGERS"],"Festival day in Rajagaha: through an open balcony the city streets are decorated with garlands and banners and crowds in fine clothes celebrate; inside, the DAUGHTER sits in her ordinary plain clothes without ornaments; her HUSBAND, richly dressed for the festival, turns to her questioningly."),
(["DAUGHTER","HUSBAND"],"Close, quiet scene in a room: the DAUGHTER speaks calmly to her HUSBAND, one hand on her own chest, explaining that the body is not worth adorning; the HUSBAND listens, moved, then gestures as if saying 'then why not become a nun?'. Soft lamp light, serious."),
(["NUN","HUSBAND","NUNS","VILLAGERS"],"A grand procession with servants carrying gifts arrives at a nunnery; the HUSBAND stands back respectfully as the woman, now the young NUN with freshly SHAVED head and orange robe, stands among the senior NUNS, her face full of quiet joy."),
(["NUN","NUNS"],"Inside the nunnery: several NUNS look in surprise at the young NUN, whose belly is clearly round with pregnancy; she stands calm and honest, hand open, saying she does not know why but her virtue is pure. Tense but gentle."),
(["DEVADATTA","NUN","NUNS"],"A monastery: the NUNS bring the young NUN before DEVADATTA, who sits proudly on a raised seat; without even looking at her carefully he flings out his hand, ordering 'Expel her!'. The young NUN stands with downcast eyes. Hard light."),
(["NUN","NUNS"],"Back at the nunnery: the young NUN, with determination, kneels before the NUNS with joined palms and pleads: 'Devadatta is not the Buddha — take me to the Teacher at Jetavana!'. The NUNS look at each other."),
(["NUN","NUNS"],"A long journey: the young pregnant NUN walks with a group of NUNS along a dusty road across wide plains and rivers, far from Rajagaha toward Savatthi, carrying bowls and small bundles. Wide landscape, long road, sunset."),
(["BUDDHA","NUN","NUNS"],"Jetavana monastery: the NUNS bow before the BUDDHA, who sits under a tree, and report the matter; the young pregnant NUN kneels with joined palms. The BUDDHA looks thoughtful and compassionate."),
(["BUDDHA","UPALI","PASENADI","ANATHAPINDIKA","VISAKHA","MONKS","NUNS","COURTIERS"],"Evening at Jetavana: a great fourfold assembly gathers — monks, nuns, men and women lay-followers — with KING PASENADI, ANATHAPINDIKA and VISAKHA in front; the BUDDHA, on a seat, turns to the Elder UPALI and gives him the task of judging the case. Wide, grand, lamp light beginning."),
(["UPALI","VISAKHA","NUN"],"Behind a cloth screen set up in a corner of the assembly hall: VISAKHA kindly and carefully examines the young pregnant NUN, counting months on her fingers; the Elder UPALI waits outside the screen on his seat. Discreet, respectful, nothing shown improperly."),
(["UPALI","NUN","PASENADI","VISAKHA","MONKS","NUNS"],"The Elder UPALI, seated in the middle of the great assembly, raises his hand and declares that the young NUN is pure and innocent; the young NUN, relieved, bows deeply; KING PASENADI and VISAKHA look on with approval. Lamp light."),
(["PASENADI","NUN","BABY","COURTIERS","NUNS"],"Outside the nunnery: KING PASENADI, passing by with courtiers, stops at the sound of a baby crying; the young NUN holds her newborn BABY at the gate; royal nurses step forward to take the baby to the palace to be raised as a prince. Tender morning light."),
(["KASSAPA","MONKS","BUDDHA"],"Years later: the young monk KUMARA KASSAPA, CLEAN-SHAVEN, sits on a teaching seat giving a brilliant, lively Dhamma talk with expressive hands, monks and lay people listening spellbound; the BUDDHA in the background watches with approval."),
(["BUDDHA","MONKS"],"The Dhamma hall at evening: MONKS sit together praising the Buddha's compassion; the BUDDHA enters and sits on the prepared seat; then the MONKS turn to him with joined palms asking him to tell the story of the past. Warm lamp light; transition to the past."),
(["NIGRODHA","SAKHA","DEER"],"The past: a wide sunlit forest near Benares; NIGRODHA the radiant golden deer king stands on a rise with his herd of five hundred deer; not far off, SAKHA, also golden, with his own herd of five hundred. Majestic, wide."),
(["VILLAGERS","DEER"],"Many VILLAGERS with clubs, nets and spears form a great ring around a forest, beating bushes and the ground and shouting, driving a huge crowd of deer, including two golden stags, into a walled royal park through an open gate. Dynamic, dust, movement."),
(["KING","NIGRODHA","SAKHA","DEER","COOK"],"Inside the royal park: the KING, bow in hand, looks at the two golden deer NIGRODHA and SAKHA and raises an open palm granting them safety; behind, other deer flee in terror from the KING's bow and the COOK's arrows. Dramatic, no blood."),
(["NIGRODHA","SAKHA","DEER","COOK"],"In the park: NIGRODHA speaks to SAKHA, proposing a turn system; nearby, at a wooden chopping block, one deer lies quietly with its neck on the block, and the COOK comes to take it. Solemn, quiet, no blood."),
(["DOE","SAKHA","NIGRODHA"],"The pregnant DOE pleads before SAKHA, who turns his head away coldly; in the next part of the picture she approaches NIGRODHA, who listens with kind attention. Two moments side by side, gentle."),
(["NIGRODHA","COOK"],"NIGRODHA the golden deer king lies calmly with his head on the wooden chopping block in place of the pregnant doe; the COOK, arriving, stops in astonishment and then hurries away to tell the king. Solemn, golden light, no blood."),
(["KING","NIGRODHA","COURTIERS"],"The KING arrives in a chariot with a great retinue and stands before NIGRODHA lying at the block; the deer king, raising his head, speaks; the KING, deeply moved, opens both hands promising safety to all deer, all beasts, birds and fish. Grand, emotional."),
(["NIGRODHA","KING","DEER"],"In the royal park: NIGRODHA stands and teaches the Dhamma to the KING, who sits listening with joined palms; a few days later the golden deer king leads his herd out of the park gate into the forest. Serene."),
(["DOE","FAWN","SAKHA"],"Forest glade: the DOE gently stops her little FAWN, who is wandering playfully toward SAKHA's herd in the distance, and turns him back toward NIGRODHA's side, speaking to him earnestly. Tender, dappled light."),
(["NIGRODHA","DEER","VILLAGERS"],"Fields at the forest edge: VILLAGERS tie bundles of leaves to stakes around their crop fields as boundary signs; on the forest side, NIGRODHA stands before his gathered herd, telling them never to eat people's crops; the deer stay behind the leaf markers. Peaceful harmony."),
(["BUDDHA","MONKS","KASSAPA"],"Back in the Dhamma hall at Jetavana: the BUDDHA concludes the story; among the monks sits KUMARA KASSAPA with joined palms. Peaceful conclusion, warm light."),
]
n=len(S); P=[]
for i,(cs,sc) in enumerate(S,1):
    P.append(STY+header+"\n\nCharacters in this picture: "+"; ".join(f"{c} = {cast[c]}" for c in cs)+f"\n\nSCENE {i}/{n} — "+sc)
json.dump({"header":header,"cast":cast,"scenes":[f"{i} — {s[1]}" for i,s in enumerate(S,1)],"prompts":P},open('scenes.json','w'),ensure_ascii=False,indent=1)
open('/tmp/p12.js','w').write("localStorage.setItem('__s12',"+json.dumps(json.dumps(P,ensure_ascii=False),ensure_ascii=False)+");window.__KEY='__s12';JSON.parse(localStorage.getItem('__s12')).length")
print(n)
