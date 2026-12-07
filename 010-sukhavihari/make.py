import json
header="🎨 Draw a new illustration now (image output only). This is a NEW story with NEW characters. Same art style as the earlier pictures in this chat: hand-drawn ink outlines, light cross-hatching, soft watercolor washes, warm colors, textured paper, 16:9 landscape. DYNAMIC CINEMATIC composition: dramatic camera angle, strong diagonals, movement, dramatic light; dignified and serious, no comic effects, no speed lines. Absolutely no text, letters, numbers or speech bubbles. Keep all faces away from the picture edges and out of the bottom fifth of the picture. Ancient India only. REALISM: everything must make practical, real-world sense (people carry the tools of their trade, rich homes look rich, poor homes poor, objects stay consistent between scenes). CONSISTENCY: every character must look EXACTLY like the description below in every picture — same face, same facial hair (or none), same hair, same clothes and colours."





cast={
"BUDDHA":"the Buddha (a low ROUNDED usnisa covered with the same tight black curls and NOTHING on top of it — NO pointed tip, NO flame, NO jewel, NO knob or finial on the crown; black tightly curled hair, calm face, orange Theravada robe with right shoulder bare, no forehead mark, soft halo)",
"MONKS":"monks (shaved bare heads, clean-shaven, orange Theravada robes, right shoulder bare, no forehead marks)",
"BHADDIYA":"the Elder Bhaddiya (about 35, refined aristocratic face, high cheekbones, serene eyes, CLEAN-SHAVEN with NO beard and NO moustache, shaved bare head, orange Theravada robe with right shoulder bare)",
"BHADDIYAKING":"Bhaddiya when he was a Sakyan ruler (the SAME refined face, high cheekbones, CLEAN-SHAVEN, short black hair under a golden crown, purple and gold royal robes)",
"PRINCES":"six young Sakyan princes in rich silk clothes and jewels, with the barber Upali in plain white cotton (all clean-shaven, different faces)",
"TEACHER":"the teacher of the ascetics, the Bodhisatta (about 65, wise gentle face, long WHITE beard, white hair coiled in a matted topknot, ochre bark-fibre robe and an antelope skin over one shoulder, a walking staff; an ordinary man, no halo)",
"PUPIL":"the chief pupil, a former king turned ascetic (about 40, strong noble face, short neat BLACK beard and moustache, black hair coiled in a matted topknot, ochre bark-fibre robe, water pot)",
"ASCETICS":"hermit ascetics (matted hair topknots, bark-fibre robes, water pots and carrying-poles, various ages)",
"KING":"King Brahmadatta of Baranasi (about 40, round face, thick curled BLACK moustache and NO beard, golden crown, crimson and gold royal robes)",
"COURT":"the king's attendants and guards",
}
S=[
(["BUDDHA","MONKS"],"The Anupiya mango grove near the town of Anupiya: the BUDDHA sits beneath great mango trees with MONKS around. Morning light, wide establishing shot."),
(["BUDDHA","PRINCES"],"The famous going-forth: the six Sakyan PRINCES and the barber Upali kneel before the BUDDHA; their jewels and silk lie in a heap beside them as their heads are being shaved. Solemn, dignified."),
(["BHADDIYAKING","COURT"],"Night in a splendid palace: BHADDIYAKING lies on a great royal bed on the top floor, tossing sleeplessly, wide-eyed with fear, while many armed guards stand at the doors, on the stairs and around the walls with spears and torches. Tense, claustrophobic."),
(["BHADDIYA"],"Now a monk, BHADDIYA sits alone at the foot of a tree in a wild forest at dusk, perfectly at ease and fearless, a gentle smile, arms open as he softly exclaims with joy. Peaceful, airy, wide."),
(["MONKS","BUDDHA"],"A group of MONKS come to the BUDDHA and report, gesturing back toward the forest; the BUDDHA listens calmly. Monastery pavilion in the mango grove."),
(["BUDDHA","MONKS"],"The BUDDHA speaks to the MONKS, palm open; the MONKS kneel with joined palms asking him to tell the story; warm light; transition to the past."),
([],"The past: in a rich northern brahmin household, the Bodhisatta as a wealthy brahmin (about 40, wise gentle face, short dark beard, white brahmin dhoti and sacred thread) turns away from piles of wealth, feasts and dancers, looking toward distant snowy mountains. Contemplative."),
(["TEACHER","ASCETICS"],"High in the Himalaya: the TEACHER, now an ascetic, sits in deep meditation on a rock ledge; around him a large community of ASCETICS in leaf huts among pines and snowy peaks. Majestic, luminous."),
(["TEACHER","ASCETICS"],"The rainy season: the TEACHER leads a long line of ASCETICS down from the mountains along village roads and through fields toward the walls of Baranasi in the distance. Wide, dynamic."),
(["TEACHER","ASCETICS","KING"],"The royal park of Baranasi: leaf huts among trees; the TEACHER, about to leave after the rains, stands before KING; the KING bows with joined palms, pleading with him to stay. Rain-washed greenery."),
(["TEACHER","PUPIL","ASCETICS"],"The TEACHER places his hand on the shoulder of the PUPIL, entrusting the many ASCETICS to him; the ASCETICS, with water pots and carrying-poles, prepare to depart for the mountains. Gentle farewell."),
(["PUPIL"],"Flashback-like scene: the PUPIL, once a king, lays down his crown and royal sword at a palace gate and walks away; then (in the same picture, in the background mountains) he meditates before a coloured clay kasina disc. Contemplative."),
(["PUPIL","ASCETICS"],"Himalaya hermitage: the PUPIL, carrying his water pot, takes leave of the ASCETICS, who bow; snowy peaks behind; the mountain path winding down."),
(["PUPIL","TEACHER"],"The royal park: the PUPIL bows at the TEACHER's feet in greeting; then, close by, he spreads a simple mat of woven sticks on the ground near his teacher's hut. Warm afternoon light."),
(["KING","TEACHER","PUPIL","COURT"],"The KING arrives at the park with a few attendants, bows to the TEACHER and sits to one side; nearby the PUPIL is lying relaxed on his stick mat. Wide view."),
(["PUPIL","KING"],"Close view: the PUPIL, still lying on his stick mat and not rising for the KING, smiles blissfully with eyes half-closed and exclaims softly; in the background the KING turns his head, frowning. Contrast of moods."),
(["KING","TEACHER"],"The KING, irritated, leans toward the TEACHER and complains, pointing at the reclining PUPIL; the TEACHER listens calmly. Tense but quiet."),
(["TEACHER","KING","PUPIL"],"The TEACHER explains to the KING, gesturing toward the PUPIL; behind them, faintly like a memory in the air, the PUPIL's former life as a king surrounded by armed guards. The KING listens, surprised."),
(["TEACHER","KING"],"The TEACHER, seated with a radiant calm face, teaches the KING with a raised hand, speaking a verse; the KING listens with deep attention, his irritation gone. Golden light through the trees."),
(["KING","PUPIL","TEACHER"],"The KING, pleased, bows to the TEACHER and leaves for his palace with attendants; on the other side the PUPIL bows to his teacher and sets off toward the far mountains. Split directions, peaceful."),
(["TEACHER"],"The aged TEACHER sits in meditation in his leaf hut in the royal park at the end of his life; soft golden light rises upward toward a radiant Brahma world in the clouds. Calm and luminous."),
(["BUDDHA","BHADDIYA","MONKS"],"Back in the Anupiya mango grove: the BUDDHA concludes the story; BHADDIYA sits serenely among the MONKS with joined palms. Peaceful conclusion."),
]

n=len(S); P=[]
for i,(cs,sc) in enumerate(S,1):
    P.append(header+"\n\nCharacters in this picture: "+"; ".join(f"{c} = {cast[c]}" for c in cs)+f"\n\nSCENE {i}/{n} — "+sc)
json.dump({"header":header,"cast":cast,"scenes":[f"{i} — {s[1]}" for i,s in enumerate(S,1)],"prompts":P},open('scenes.json','w'),ensure_ascii=False,indent=1)
js="window.__H="+json.dumps(header,ensure_ascii=False)+";window.__C="+json.dumps(cast,ensure_ascii=False)+";window.__S="+json.dumps([[c,s] for c,s in S],ensure_ascii=False)+";const P=window.__S.map(([cs,sc],i)=>window.__H+'\\n\\nCharacters in this picture: '+cs.map(c=>c+' = '+window.__C[c]).join('; ')+'\\n\\nSCENE '+(i+1)+'/'+window.__S.length+' — '+sc);localStorage.setItem('__s10',JSON.stringify(P));"
open('/tmp/p10.js','w').write(js+open('/home/claude/jataka_new/helpers.js').read().replace('__KEYNAME__','__s10')+"[P.length, document.querySelector('button[aria-label^=\"모드 선택\"]')?.getAttribute('aria-label'), window.__run(1,%d)]"%n)
print(n)
