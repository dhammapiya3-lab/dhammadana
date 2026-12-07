import json
header="🎨 Draw a new illustration now (image output only). This is a NEW story with NEW characters. Same art style as the earlier pictures in this chat: hand-drawn ink outlines, light cross-hatching, soft watercolor washes, warm colors, textured paper, 16:9 landscape. DYNAMIC CINEMATIC composition: dramatic camera angle, strong diagonals, movement, dramatic light; dignified and serious, no comic effects, no speed lines. Absolutely no text, letters, numbers or speech bubbles. Keep all faces away from the picture edges and out of the bottom fifth of the picture. Ancient India only. REALISM: everything must make practical, real-world sense (people carry the tools of their trade, rich homes look rich, poor homes poor, objects stay consistent between scenes). CONSISTENCY: every character must look EXACTLY like the description below in every picture — same face, same facial hair (or none), same hair, same clothes and colours."



cast={
"BUDDHA":"the Buddha (a low ROUNDED usnisa covered with the same tight black curls and NOTHING on top of it — NO pointed tip, NO flame, NO jewel, NO knob or finial on the crown; black tightly curled hair, calm face, orange Theravada robe with right shoulder bare, no forehead mark, soft halo)",
"MONK":"the young monk who gives up effort (about 28, lean, long narrow face, thick dark eyebrows, CLEAN-SHAVEN with NO beard and NO moustache, shaved bare head, orange Theravada robe with right shoulder bare, carries an alms bowl in a cloth bag and a small water strainer, no forehead mark)",
"ELDERS":"his teachers and fellow monks (shaved heads, clean-shaven, orange Theravada robes, right shoulder bare; one is an older stern teacher of about 60, thin and grey-stubbled head)",
"VILLAGERS":"poor villagers of a border village in Kosala (simple homespun cotton, bare feet)",
"OLDKING":"King Brahmadatta of Baranasi (about 65, long WHITE beard and white moustache, heavy golden crown, white and gold royal robes)",
"GAMANI":"Prince Gamani, the youngest of the hundred princes (about 18, slim, gentle bright face, CLEAN-SHAVEN with NO beard and NO moustache, short wavy black hair, SKY-BLUE silk tunic, cream dhoti, a thin gold necklace)",
"TEACHER":"the wise minister who is Gamani's teacher, the Bodhisatta (about 50, calm wise face, short neat GREY beard and grey moustache, WHITE turban with a single pearl, DARK-GREEN long robe, holds a palm-leaf folder; an ordinary man, no halo)",
"BROTHERS":"the other princes, Gamani's ninety-nine elder brothers (ages 20-40, many different faces, colourful silk tunics and turbans)",
"ELDEST":"the eldest prince (about 40, broad face, thick BLACK beard and moustache, MAROON tunic and turban)",
"MINISTERS":"ministers of Baranasi (older men in white turbans and long robes)",
"COURT":"courtiers, servants, guards and townspeople of Baranasi",
}
S=[
(["BUDDHA","MONK","ELDERS"],"Jetavana monastery at Savatthi under great trees: the young MONK, newly ordained, bows before the BUDDHA; later he serves his teachers (sweeping, carrying water) and recites the rules with ELDERS. Wide, serene morning."),
(["MONK","ELDERS"],"Five years later: the MONK, bowl bag on his shoulder, respectfully takes leave of his old teacher among the ELDERS at the monastery gate, a forest road leading away behind him."),
(["MONK","VILLAGERS"],"A poor border village in Kosala at the forest edge: VILLAGERS, pleased by the MONK's calm bearing, build him a small leaf hut of branches and leaves; one woman offers rice into his bowl."),
(["MONK"],"Inside the dim leaf hut during the rainy season, rain pouring outside: the MONK sits in meditation, straining hard, brow furrowed, sweat on his face — exhausting himself. Moody, close."),
(["MONK"],"End of the rains: the MONK sits outside the leaf hut, slumped, chin on his hand, discouraged; he looks toward the distant road. Grey sky clearing, sense of giving up."),
(["MONK","ELDERS"],"At Jetavana: the MONK has returned with his bowl bag; his teacher and ELDERS surround him, the old teacher frowning and pointing as he rebukes him; the MONK looks down."),
(["BUDDHA","MONK","ELDERS"],"The ELDERS lead the reluctant MONK before the BUDDHA, who sits in the Dhamma hall; the MONK hangs back, the ELDERS gesture toward him. Camera from behind the Buddha's seat."),
(["BUDDHA","MONK","ELDERS"],"The BUDDHA speaks gently but earnestly to the MONK, one hand raised; the MONK kneels with joined palms, listening; warm light; transition to a story of the past."),
(["OLDKING","MINISTERS","BROTHERS","GAMANI"],"The past, Baranasi palace: the OLDKING on his throne entrusts his hundred sons, one by one, to MINISTERS to be educated; a long line of princes of different ages, the youngest GAMANI last in line. Grand, wide."),
(["TEACHER","GAMANI"],"A study pavilion: the TEACHER instructs young GAMANI — palm-leaf manuscripts, a bow and arrows on the wall, a sword; GAMANI listens eagerly. Warm fatherly bond."),
(["OLDKING","MINISTERS","BROTHERS"],"The throne hall: ministers present trained princes to the OLDKING, who hands each a sealed grant of a province; princes ride off through the palace gate on horses with small retinues."),
(["TEACHER","GAMANI"],"A quiet garden bench at evening: GAMANI asks the TEACHER a question; the TEACHER, finger raised, gives careful advice. Intimate, low angle."),
(["OLDKING","GAMANI","COURT"],"The throne hall: GAMANI, after bowing, sits to one side and politely declines the province the OLDKING offers, hand on heart, saying he will stay at his father's feet; the OLDKING smiles, pleased."),
(["GAMANI","COURT"],"An old overgrown royal park now cared for by GAMANI: gardeners gather flowers and fruit; GAMANI hands baskets of mangoes and garlands to rich, important townsmen, who are delighted."),
(["GAMANI","COURT"],"Inside the city: GAMANI personally oversees the paying of rations and wages — a scribe at a low table with a ledger and bags of coins, workers receiving rice and coins fairly. Busy, orderly."),
(["GAMANI","COURT"],"The palace stables and courtyard: GAMANI makes sure servants, mahouts with elephants, grooms with horses, and soldiers all receive their full due — fodder, rice, pay. Dynamic wide view."),
(["GAMANI","COURT"],"A guest house by the palace: GAMANI welcomes foreign ENVOYS in unfamiliar dress and arranges lodging; at a toll post nearby merchants with laden ox-carts pay their dues to officials."),
(["GAMANI","COURT"],"A street of Baranasi: GAMANI walks among the people — townspeople, villagers, travellers bow and smile at him, children run up to him. He is loved by all. Bright, festive."),
(["OLDKING","MINISTERS"],"Years later, a dim royal bedchamber: the OLDKING lies dying on his bed; MINISTERS kneel and ask him; he answers weakly, raising a frail hand. Oil lamps, solemn."),
(["MINISTERS","GAMANI","COURT"],"Seven days after the king's death, the palace hall: MINISTERS and relatives raise a white parasol hung with golden garlands over GAMANI, who sits on the throne, now wearing a golden crown (same face, CLEAN-SHAVEN). Solemn coronation."),
(["GAMANI","TEACHER","COURT"],"King GAMANI, crowned, sits on his throne listening to the TEACHER standing beside him, and judges a case fairly; people before him look satisfied."),
(["BROTHERS","ELDEST"],"Outside the walls of Baranasi: the ninety-nine BROTHERS with their armies have camped and surrounded the city — tents, banners, soldiers; a messenger rides toward the gate with a letter. The ELDEST stands in front. Dramatic wide view."),
(["GAMANI","TEACHER"],"A palace chamber: worried King GAMANI holds the brothers' letter and asks the TEACHER; the TEACHER calmly raises his palm — no fighting. Tense but calm light."),
(["GAMANI","COURT"],"The treasury: servants divide the late king's wealth — gold coins, jewels, silks — into a hundred equal heaps; porters carry chests out of the gate toward the brothers' camp. King GAMANI watches."),
(["ELDEST","BROTHERS"],"Inside a large tent in the camp: the ELDEST, standing among opened chests of treasure, speaks to the gathered BROTHERS, persuading them; they nod. Lamp light."),
(["BROTHERS","ELDEST","MINISTERS"],"The great city gate swings open; the BROTHERS enter peacefully on foot with small retinues; MINISTERS come out to meet them bearing gifts on trays. Wide, hopeful morning."),
(["GAMANI","BROTHERS","ELDEST"],"The throne hall: King GAMANI sits on the lion throne under the white parasol with golden garlands; the BROTHERS bow and sit on low seats before him. Splendour all around."),
(["GAMANI","BROTHERS"],"Close view from beside the throne: King GAMANI, under the white parasol, looks out over his ninety-nine brothers and the splendid hall; he thinks of his teacher, his face shining with joy and gratitude. Golden light."),
(["GAMANI","TEACHER","BROTHERS"],"King GAMANI rises from the throne and joyfully speaks a verse aloud, one hand on his heart; the TEACHER stands modestly at the side; the BROTHERS listen. Uplifting."),
(["BROTHERS","GAMANI"],"A week later: at the city gate the BROTHERS ride away to their own provinces in good spirits; King GAMANI waves farewell from the gate tower. Wide, peaceful."),
(["BUDDHA","MONK","ELDERS"],"Back at Jetavana: the BUDDHA concludes the teaching; the MONK, sitting with joined palms, his face now serene and radiant (arahant); the ELDERS around. Luminous conclusion."),
]

n=len(S); P=[]
for i,(cs,sc) in enumerate(S,1):
    P.append(header+"\n\nCharacters in this picture: "+"; ".join(f"{c} = {cast[c]}" for c in cs)+f"\n\nSCENE {i}/{n} — "+sc)
json.dump({"header":header,"cast":cast,"scenes":[f"{i} — {s[1]}" for i,s in enumerate(S,1)],"prompts":P},open('scenes.json','w'),ensure_ascii=False,indent=1)
js="window.__H="+json.dumps(header,ensure_ascii=False)+";window.__C="+json.dumps(cast,ensure_ascii=False)+";window.__S="+json.dumps([[c,s] for c,s in S],ensure_ascii=False)+";const P=window.__S.map(([cs,sc],i)=>window.__H+'\\n\\nCharacters in this picture: '+cs.map(c=>c+' = '+window.__C[c]).join('; ')+'\\n\\nSCENE '+(i+1)+'/'+window.__S.length+' — '+sc);localStorage.setItem('__s8',JSON.stringify(P));"
open('/tmp/p8.js','w').write(js+open('/home/claude/jataka_new/helpers.js').read().replace('__KEYNAME__','__s8')+"[P.length, document.querySelector('button[aria-label^=\"모드 선택\"]')?.getAttribute('aria-label'), window.__run(1,%d)]"%n)
print(n)
