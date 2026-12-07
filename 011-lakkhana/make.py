import json
STY="STYLE FIX — IMPORTANT: match EXACTLY the style of the earlier pictures in this chat (e.g. the Himalayan ascetics and the king in the royal park): fully painted ink-and-watercolour illustration, fine pen outlines with light cross-hatching, RICH WARM fully-coloured watercolour washes (deep greens, ochres, warm browns, blue-grey distant mountains) — a finished painting, NOT a pale unfinished sketch, NOT thick comic outlines; painted on cream watercolour paper with slightly irregular deckle edges and a narrow cream paper margin. No logos, no watermark, no sparkle symbol.\n\n"
header="🎨 Draw a new illustration now (image output only). This is a NEW story with NEW characters. Same art style as the earlier pictures in this chat: hand-drawn ink outlines, light cross-hatching, soft watercolor washes, warm colors, textured paper, 16:9 landscape. DYNAMIC CINEMATIC composition: dramatic camera angle, strong diagonals, movement, dramatic light; dignified and serious, no comic effects, no speed lines. Absolutely no text, letters, numbers or speech bubbles. Keep all faces away from the picture edges and out of the bottom fifth of the picture. Ancient India only. REALISM: everything must make practical, real-world sense (people carry the tools of their trade, rich homes look rich, poor homes poor, objects stay consistent between scenes). CONSISTENCY: every character must look EXACTLY like the description below in every picture — same face, same facial hair (or none), same hair, same clothes and colours."






cast={
"BUDDHA":"the Buddha (a low ROUNDED usnisa covered with the same tight black curls and NOTHING on top of it — NO pointed tip, NO flame, NO jewel, NO knob or finial on the crown; black tightly curled hair, calm face, orange Theravada robe with right shoulder bare, no forehead mark, soft halo)",
"MONKS":"monks (shaved bare heads, clean-shaven, orange Theravada robes, right shoulder bare, no forehead marks)",
"SARIPUTTA":"the Elder Sariputta (about 45, tall, dignified serene face, CLEAN-SHAVEN, shaved head, orange Theravada robe)",
"MOGGALLANA":"the Elder Moggallana (about 45, darker skin, broad calm face, CLEAN-SHAVEN, shaved head, orange Theravada robe)",
"DEVADATTA":"Devadatta (about 45, a monk with a sharp proud face, narrow eyes, CLEAN-SHAVEN, shaved head, darker red-brown robe)",
"FATHER":"the old leader deer, the Bodhisatta (a large majestic old stag, golden-brown coat with faint white spots, great branching antlers, grey around the muzzle, wise calm eyes; a natural deer, no halo)",
"MOTHER":"the mother doe (graceful, soft fawn-brown coat, gentle eyes, no antlers)",
"LAKKHANA":"Lakkhana, the wise son (a young stag, bright alert eyes, golden-brown coat with white spots and a distinctive WHITE BLAZE on the forehead, slender medium antlers)",
"KALA":"Kala, the dull son (a young stag, DARK, almost black-brown coat without spots, heavy body, dull sleepy eyes, short thick antlers)",
"HERD":"a herd of spotted deer (does, young stags, fawns)",
"HUNTERS":"Magadha villagers and hunters (simple cotton loincloths and turbans, bows and arrows, spears)",
}
S=[
(["DEVADATTA","MONKS"],"Gayasisa hill at dusk: DEVADATTA, standing proudly on a rock, leads away a group of young MONKS from the community; behind, the Bamboo Grove of Rajagaha in the distance. Tense, divided mood."),
(["BUDDHA","SARIPUTTA","MOGGALLANA","MONKS"],"The Bamboo Grove (Veluvana): the BUDDHA sits among tall bamboo, speaking to SARIPUTTA and MOGGALLANA, who kneel with joined palms ready to go. Calm, serious."),
(["SARIPUTTA","MOGGALLANA","MONKS"],"Gayasisa at night: SARIPUTTA and MOGGALLANA, the two chief disciples, sit side by side on a raised seat under a great tree and TOGETHER teach the Dhamma, each with one hand raised in a gentle teaching gesture; in front of them the many young MONKS sit LOWER on the ground with joined palms, listening, faces opening in understanding. The two elders are the teachers here: they do NOT kneel, they do NOT join palms toward anyone. Devadatta does NOT appear. Nobody has any mark on the forehead. Lamp light."),
(["SARIPUTTA","MOGGALLANA","MONKS"],"Dawn: SARIPUTTA and MOGGALLANA lead a long line of about five hundred MONKS along a path back toward the Bamboo Grove; the rising sun behind. Wide, hopeful."),
(["BUDDHA","SARIPUTTA","MONKS"],"The Bamboo Grove: SARIPUTTA stands after bowing to the BUDDHA, surrounded by the returned monks; other MONKS gesture admiringly toward him, speaking to the BUDDHA. Bright morning."),
(["BUDDHA","MONKS"],"The BUDDHA speaks to the MONKS, palm open; the MONKS kneel with joined palms asking him to tell the story; warm light; transition to the past."),
(["FATHER","HERD"],"The past: a vast forest near Rajagaha in Magadha; the FATHER deer stands on a rise leading a great herd of a thousand deer grazing in a sunlit glade. Majestic, wide."),
(["FATHER","MOTHER","LAKKHANA","KALA","HERD"],"The FATHER deer, now old, stands before his two sons LAKKHANA and KALA, dividing the herd: five hundred deer gather behind each son; the MOTHER watches. Gentle, dignified."),
(["HUNTERS"],"Harvest time in Magadha: ripe golden fields reach right up to the forest edge; HUNTERS dig pits, plant sharp stakes, set heavy stone traps and hang rope snares along deer paths. Ominous, detailed."),
(["FATHER","LAKKHANA","KALA","MOTHER"],"The FATHER deer calls his two sons close and speaks earnestly, head lowered toward them; behind them the distant mountains; the MOTHER beside the father. Warm late light."),
(["LAKKHANA","KALA","HERD","HUNTERS"],"The two herds set out toward the mountains; along the way HUNTERS hide behind bushes and rocks with bows drawn, watching the deer paths. Tense, wide."),
(["KALA","HERD","HUNTERS"],"Broad daylight: dull KALA leads his herd right past a village gate; HUNTERS standing openly and hidden shoot arrows; deer fall and scatter in panic. Dramatic, no gore, no blood."),
(["KALA","HERD"],"KALA reaches the mountain forest with only a few frightened deer left behind him; he looks back dully at the empty path. Sad, sparse."),
(["LAKKHANA","HERD"],"MIDNIGHT under a full moon: wise LAKKHANA leads his whole herd silently in a long line far from any village, through dark fields and forest; everyone safe. Blue moonlit night, quiet."),
(["LAKKHANA","HERD"],"In the mountain forest: LAKKHANA and his full herd rest safely by a stream; then (four months later) the fields below are harvested and bare. Peaceful."),
(["KALA","HUNTERS"],"The return journey: KALA again walks in the open by daylight; hunters strike down the rest; KALA arrives ALONE at the forest edge, head hanging. Somber."),
(["LAKKHANA","HERD"],"LAKKHANA returns at the head of all five hundred deer, not one lost, walking proudly through the forest toward his parents. Golden morning light, triumphant but calm."),
(["FATHER","MOTHER","LAKKHANA","KALA","HERD"],"The FATHER deer, standing with the MOTHER, sees both sons arrive — LAKKHANA with a great herd, KALA alone — and speaks a verse to the herd, turning toward the mother doe. Clear contrast in one picture."),
(["FATHER","HERD"],"The old FATHER deer lies peacefully under a great tree at the end of his long life, the herd gathered quietly around him. Soft golden light, calm, not sad."),
(["BUDDHA","SARIPUTTA","MONKS"],"Back in the Bamboo Grove: the BUDDHA concludes the story; SARIPUTTA among the MONKS with joined palms. Peaceful conclusion."),
]

n=len(S); P=[]
for i,(cs,sc) in enumerate(S,1):
    P.append(STY+header+"\n\nCharacters in this picture: "+"; ".join(f"{c} = {cast[c]}" for c in cs)+f"\n\nSCENE {i}/{n} — "+sc)
json.dump({"header":header,"cast":cast,"scenes":[f"{i} — {s[1]}" for i,s in enumerate(S,1)],"prompts":P},open('scenes.json','w'),ensure_ascii=False,indent=1)
js="window.__H="+json.dumps(header,ensure_ascii=False)+";window.__C="+json.dumps(cast,ensure_ascii=False)+";window.__S="+json.dumps([[c,s] for c,s in S],ensure_ascii=False)+";const P=window.__S.map(([cs,sc],i)=>window.__H+'\\n\\nCharacters in this picture: '+cs.map(c=>c+' = '+window.__C[c]).join('; ')+'\\n\\nSCENE '+(i+1)+'/'+window.__S.length+' — '+sc);localStorage.setItem('__s11',JSON.stringify(P));"
open('/tmp/p11.js','w').write(js+open('/home/claude/jataka_new/helpers.js').read().replace('__KEYNAME__','__s11')+"[P.length, document.querySelector('button[aria-label^=\"모드 선택\"]')?.getAttribute('aria-label'), window.__run(1,%d)]"%n)
print(n)
