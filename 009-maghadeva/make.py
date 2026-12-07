import json
header="🎨 Draw a new illustration now (image output only). This is a NEW story with NEW characters. Same art style as the earlier pictures in this chat: hand-drawn ink outlines, light cross-hatching, soft watercolor washes, warm colors, textured paper, 16:9 landscape. DYNAMIC CINEMATIC composition: dramatic camera angle, strong diagonals, movement, dramatic light; dignified and serious, no comic effects, no speed lines. Absolutely no text, letters, numbers or speech bubbles. Keep all faces away from the picture edges and out of the bottom fifth of the picture. Ancient India only. REALISM: everything must make practical, real-world sense (people carry the tools of their trade, rich homes look rich, poor homes poor, objects stay consistent between scenes). CONSISTENCY: every character must look EXACTLY like the description below in every picture — same face, same facial hair (or none), same hair, same clothes and colours."




cast={
"BUDDHA":"the Buddha (a low ROUNDED usnisa covered with the same tight black curls and NOTHING on top of it — NO pointed tip, NO flame, NO jewel, NO knob or finial on the crown; black tightly curled hair, calm face, orange Theravada robe with right shoulder bare, no forehead mark, soft halo)",
"MONKS":"monks (shaved bare heads, clean-shaven, orange Theravada robes, right shoulder bare, no forehead marks)",
"KING":"King Maghadeva of Mithila, the Bodhisatta (looks about 50, noble calm face, CLEAN-SHAVEN with NO beard and NO moustache, long JET-BLACK hair tied in a topknot under a golden crown, deep-blue and gold royal robes; an ordinary man, no halo)",
"BARBER":"the royal barber (about 45, thin, alert kind face, short black moustache, small white cap, brown sleeveless vest over a white dhoti, carries a cloth roll of barber's tools including a small GOLD tweezers)",
"SON":"the eldest prince (about 22, CLEAN-SHAVEN, resembling his father, short black hair, emerald-green silk tunic)",
"MINISTERS":"ministers of Mithila (older men in white turbans and long robes)",
"HERMIT":"Maghadeva as a hermit (the SAME face as King Maghadeva, CLEAN-SHAVEN, now his long hair coiled in a matted topknot, wearing an ochre-brown bark-fibre robe, a rosary, a water pot)",
}
S=[
(["MONKS"],"Jetavana, the Dhamma hall in the evening: groups of MONKS sit together talking with admiration, gesturing reverently toward an empty raised Buddha seat. Warm lamp light."),
(["BUDDHA","MONKS"],"The BUDDHA enters the Dhamma hall and sits on the Buddha seat; he turns to the MONKS with a gentle questioning gesture; the MONKS bow, answering. Camera low, from among the monks."),
(["BUDDHA","MONKS"],"The BUDDHA speaks to the attentive MONKS, palm open; the MONKS kneel with joined palms, asking him to tell the story; warm light; transition to the past."),
(["KING","MINISTERS"],"The past: the great palace of Mithila in Videha; King KING sits on his throne ruling righteously, MINISTERS and people around; a sense of immense time — banners, seasons of blossoms. Grand, wide."),
(["KING","BARBER"],"A sunny palace dressing room: the BARBER combs the KING's long black hair; the KING, seated, speaks to him seriously, one finger raised, as if giving an order to remember. Intimate."),
(["KING","BARBER"],"Many years later, the same dressing room, NEW CAMERA angle from behind: the BARBER parts the KING's jet-black hair and discovers ONE single grey-white hair; the barber's eyes widen. Close-up focus on the single grey hair."),
(["KING","BARBER"],"The BARBER, with a small GOLD tweezers, carefully places the single grey hair into the KING's open palm; the KING looks down at it. Close, dramatic light on the palm."),
(["KING"],"The KING alone, staring at the single grey hair in his palm; behind him, faint and ghostly in the shadows, the suggestion of a dark looming figure of Death and flickering flames, as if he stands in a burning leaf hut. Deep emotion of urgency, not horror."),
(["KING"],"The KING sits on the edge of his couch, sweat streaming down his face and arms, his robe soaked and clinging, a hand on his chest; a fan lies dropped on the floor. Intense inner heat."),
(["KING","BARBER"],"The KING, resolute, hands the kneeling BARBER a royal grant sealed with a seal; through the window, a prosperous village with fields can be seen. The barber is overwhelmed with gratitude."),
(["KING","SON"],"The KING calls his eldest SON and, holding his shoulders, speaks earnestly; the SON listens, startled and sad. Palace chamber, soft side light."),
(["KING","SON"],"The KING points out of a palace window toward a distant peaceful mango grove, telling the SON he will go there to live as a renunciant; the SON looks on. Wide view of the mango grove in the distance."),
(["KING","MINISTERS"],"Ministers crowd anxiously into the throne hall and kneel before the KING, asking why he wants to go forth; the KING stands calmly."),
(["KING","MINISTERS"],"The KING holds up the single grey hair between his fingers before the MINISTERS and speaks a verse; light falls on the hair; the ministers fall silent. Dramatic, low camera."),
(["KING","SON","MINISTERS"],"That same day: the KING removes his crown and places it on a cushion; the SON and MINISTERS bow; outside the palace gate the road leads toward the mango grove. Solemn."),
(["HERMIT"],"In the Maghadeva mango grove: the HERMIT, having just gone forth, lives in a simple leaf hut among old mango trees; he sweeps the ground, water pot by the hut. Peaceful morning."),
(["HERMIT"],"The HERMIT sits in deep meditation under a great mango tree, radiating calm loving-kindness; around him deer and birds rest unafraid; centuries seem to pass (falling leaves, blossoms). Serene, luminous."),
(["HERMIT"],"The aged HERMIT (same face, now old) lies peacefully at the end of his life in the leaf hut; above, soft golden light rises toward a radiant Brahma world in the clouds. Calm and luminous, not sad."),
([],"Many generations later in Mithila: a young King NIMI (about 25, bright face, CLEAN-SHAVEN, golden crown, white and saffron robes) restores a faded royal hall — workers repair pillars, the old family line revived. Hopeful."),
([],"King NIMI (same as previous picture) also goes forth in the same mango grove, sitting in meditation as a hermit in bark-fibre robe under the old mango trees. Serene."),
(["BUDDHA","MONKS"],"Back at Jetavana: the BUDDHA teaches the Four Noble Truths; many MONKS listen, some with faces shining with deep realization. Luminous."),
(["BUDDHA","MONKS"],"The BUDDHA concludes the story with a calm gesture; MONKS bow with joined palms. Peaceful, golden evening light."),
]

n=len(S); P=[]
for i,(cs,sc) in enumerate(S,1):
    P.append(header+"\n\nCharacters in this picture: "+"; ".join(f"{c} = {cast[c]}" for c in cs)+f"\n\nSCENE {i}/{n} — "+sc)
json.dump({"header":header,"cast":cast,"scenes":[f"{i} — {s[1]}" for i,s in enumerate(S,1)],"prompts":P},open('scenes.json','w'),ensure_ascii=False,indent=1)
js="window.__H="+json.dumps(header,ensure_ascii=False)+";window.__C="+json.dumps(cast,ensure_ascii=False)+";window.__S="+json.dumps([[c,s] for c,s in S],ensure_ascii=False)+";const P=window.__S.map(([cs,sc],i)=>window.__H+'\\n\\nCharacters in this picture: '+cs.map(c=>c+' = '+window.__C[c]).join('; ')+'\\n\\nSCENE '+(i+1)+'/'+window.__S.length+' — '+sc);localStorage.setItem('__s9',JSON.stringify(P));"
open('/tmp/p9.js','w').write(js+open('/home/claude/jataka_new/helpers.js').read().replace('__KEYNAME__','__s9')+"[P.length, document.querySelector('button[aria-label^=\"모드 선택\"]')?.getAttribute('aria-label'), window.__run(1,%d)]"%n)
print(n)
