import json
header="🎨 Draw a new illustration now (image output only). This is a NEW story with NEW characters. Same art style as the earlier pictures in this chat: hand-drawn ink outlines, light cross-hatching, soft watercolor washes, warm colors, textured paper, 16:9 landscape. DYNAMIC CINEMATIC composition: dramatic camera angle, strong diagonals, movement, dramatic light; dignified and serious, no comic effects, no speed lines. Absolutely no text, letters, numbers or speech bubbles. Keep all faces away from the picture edges and out of the bottom fifth of the picture. Ancient India only. REALISM: everything must make practical, real-world sense (people carry the tools of their trade, rich homes look rich, poor homes poor, objects stay consistent between scenes). CONSISTENCY: every character must look EXACTLY like the description below in every picture — same face, same facial hair (or none), same hair, same clothes and colours."


cast={
"BUDDHA":"the Buddha (a low ROUNDED usnisa covered with the same tight black curls and NOTHING on top of it — NO pointed tip, NO flame, NO jewel, NO knob or finial on the crown; black tightly curled hair, calm face, orange Theravada robe with right shoulder bare, no forehead mark, soft halo)",
"MONKS":"monks (shaved bare heads, clean-shaven, orange Theravada robes, right shoulder bare, no forehead marks)",
"KOSALAKING":"the King of Kosala (about 45, broad face, thick BLACK moustache and short trimmed BLACK beard, golden crown with a red jewel, saffron-yellow and gold royal robes)",
"VASABHA":"Queen Vasabhakhattiya (about 25, delicate oval face, large sad dark eyes, long black hair in a simple plait, now in a plain undecorated pale-lilac sari, almost no jewellery)",
"VIDUDABHA":"her little son Prince Vitatubha (about 5, round face, short black hair, plain white tunic)",
"KING":"King Brahmadatta of Baranasi (about 30, handsome, slim, thin black moustache and NO beard, tall golden crown, white and gold royal robes, a gold signet ring on his finger)",
"WOMAN":"the firewood-gathering woman, the Bodhisatta's mother (about 20, slender, warm brown skin, kind honest face, long black hair tied back, faded ochre-brown cotton sari, glass bangles, bare feet)",
"BOY":"the boy, the Bodhisatta (about 7, bright clever face, big dark eyes, short black hair, simple off-white loincloth and a little shawl; an ordinary boy, no halo)",
"KIDS":"village children (various ages 6-9, simple cotton clothes)",
"COURT":"courtiers, ministers and guards of Baranasi (turbans, white and coloured robes, guards with spears)",
"RETINUE":"the king's retinue (attendants with a parasol and fly-whisks, guards)",
}
S=[
(["BUDDHA","MONKS"],"Opening: Jetavana monastery at Savatthi, calm morning light under great trees; the BUDDHA seated, MONKS around. Wide establishing shot, serene."),
(["KOSALAKING","VASABHA"],"The royal palace of Kosala in its glory: the KOSALAKING beside VASABHA, who at this time is chief queen and dressed richly in a crimson-and-gold sari with gold jewellery (this is the ONLY picture where she is richly dressed), courtiers bowing in the background. Splendid, warm."),
(["KOSALAKING","VASABHA","VIDUDABHA"],"COMPLETELY DIFFERENT COMPOSITION: a cold side-chamber deep inside the palace. VASABHA, now in her plain pale-lilac sari with no jewellery, sits on a simple mat holding her little son VIDUDABHA close; through a doorway in the background the KOSALAKING turns his back and walks away. Lonely shafts of light, quiet sorrow."),
(["BUDDHA","MONKS","KOSALAKING"],"Forenoon. The BUDDHA, followed by a long line of MONKS with alms bowls, enters the hall of the Kosala palace and sits on a prepared high seat; the KOSALAKING bows with joined palms before him. Seen from a high angle across the hall."),
(["BUDDHA","KOSALAKING"],"Close, intimate view in the palace hall: the BUDDHA, seated, gently raises one hand as he asks questions; the KOSALAKING sits lower, answering respectfully, a little uneasy. Soft side light."),
(["BUDDHA","KOSALAKING","MONKS"],"The BUDDHA speaks earnestly, palm open toward the KOSALAKING, who listens with his head lowered, thoughtful; MONKS in the background. Camera low, looking up at the Buddha."),
(["BUDDHA","KOSALAKING","MONKS"],"The KOSALAKING kneels with joined palms, earnestly asking the BUDDHA to tell the old story; the BUDDHA looks at him with compassion. Warm light; transition to a story of the past."),
(["KING","RETINUE"],"The past, Baranasi. King KING, with a large RETINUE carrying a white parasol, walks into a lush royal pleasure-park, reaching toward flowering trees and hanging fruit with delight. Bright sunny day, wide shot."),
(["KING","WOMAN"],"Deep in a wooded grove of the park: the WOMAN, singing as she works, gathers dry sticks into a bundle tied with a rope; the KING, alone, stands half-hidden among the trees, watching her, captivated. Dappled light."),
(["KING","WOMAN"],"A quiet shady glade: the WOMAN sits with her hand on her belly and tells the KING the news; the KING, seated on a fallen log beside her, listens. Her bundle of firewood lies nearby. Gentle, modest, no intimacy shown."),
(["KING","WOMAN","RETINUE"],"The KING slips the gold signet ring from his finger and places it in the WOMAN's palm, speaking seriously; in the background the RETINUE waits to leave. Close focus on the ring and their hands."),
(["WOMAN"],"A small poor village hut with a thatched roof: the WOMAN, tired but happy, holds her NEWBORN BABY (tiny, newly born infant wrapped in cloth) in her arms; an oil lamp, firewood stacked by the wall. Tender night scene."),
(["BOY","KIDS"],"A dusty village playground: the BOY, quick and strong, has just tagged/knocked another child down in a rough running game; the KIDS point at him and shout. The BOY stands still, hurt and surprised. Dynamic diagonal composition."),
(["BOY","WOMAN"],"Inside the poor hut: the BOY runs to his mother and asks, looking up at her; the WOMAN, kneeling by the hearth with firewood, answers gently, a hand on his shoulder."),
(["BOY","WOMAN"],"In the hut doorway: the WOMAN opens a small cloth bundle and shows the BOY the gold signet ring; the BOY looks at it, then up at her with a determined face. Warm evening light."),
(["WOMAN","BOY","COURT"],"The great palace gate of Baranasi: the WOMAN, holding the BOY's hand, speaks to a gate guard, who goes in to announce her. Towering gate, small figures, strong perspective."),
(["KING","WOMAN","BOY","COURT"],"The royal audience hall full of COURT: the WOMAN, after bowing, stands presenting the BOY to the KING on his throne. The KING, embarrassed in front of everyone, turns his face away and raises a hand in denial. Tense, dramatic light."),
(["KING","WOMAN","BOY","COURT"],"NEW CAMERA angle from beside the throne: the WOMAN holds up the gold signet ring toward the KING; the KING shakes his head, refusing; courtiers whisper. The BOY watches his father."),
(["KING","WOMAN","BOY","COURT"],"The WOMAN, standing straight and resolute, makes a solemn act of truth, one hand raised to the sky; she holds the BOY firmly by his ankles beside her. The court gasps. Dramatic upward light."),
(["WOMAN","BOY","COURT","KING"],"The moment of the throw: the WOMAN flings the BOY up into the air with both arms; the BOY rises toward the high ceiling of the hall; courtiers cry out, the KING half-rises from his throne. Strong diagonal, motion, no speed lines."),
(["BOY","KING","COURT"],"The BOY sits calmly CROSS-LEGGED IN MID-AIR high in the hall, hands resting in his lap, teaching his father in a sweet voice; the KING and COURT stare up in awe. Soft radiance around the boy (not a halo). Low camera looking up."),
(["BOY","KING","COURT"],"Wide view of the hall: the BOY still sits cross-legged in the air speaking; below, among the court, are elephant-keepers and grooms, and through the open side the royal elephants and horses can be seen — all those the king supports. The KING listens, deeply moved."),
(["KING","BOY","COURT"],"The KING stands and stretches out his arms toward the BOY in the air, calling 'Come, my son!'; all around, many courtiers also stretch out their hands — a sea of hands reaching up. Dramatic composition from above."),
(["KING","BOY"],"The BOY descends past all the other hands and lands only in the KING's arms, sitting on his lap on the throne; the KING embraces him, eyes wet. Warm golden light."),
(["KING","BOY","WOMAN","COURT"],"A ceremony: the KING proclaims the BOY, now dressed as a prince, as viceroy; the WOMAN, now crowned as chief queen in a rich rose-and-gold sari but with the SAME face, stands beside the throne. Courtiers bow. Festive, splendid."),
(["COURT"],"Years later: the Bodhisatta, now grown into King Katthavahana (about 30, same bright clever face and big dark eyes, CLEAN-SHAVEN with NO beard and NO moustache, golden crown, white and gold robes), sits on the throne judging fairly; people come before him with petitions. Calm, just."),
(["BUDDHA","KOSALAKING","MONKS"],"Back in the Kosala palace hall: the BUDDHA concludes the story; the KOSALAKING sits with joined palms, his face softened and understanding; MONKS around. Peaceful, luminous conclusion."),
]

n=len(S); P=[]
for i,(cs,sc) in enumerate(S,1):
    P.append(header+"\n\nCharacters in this picture: "+"; ".join(f"{c} = {cast[c]}" for c in cs)+f"\n\nSCENE {i}/{n} — "+sc)
json.dump({"header":header,"cast":cast,"scenes":[f"{i} — {s[1]}" for i,s in enumerate(S,1)],"prompts":P},open('scenes.json','w'),ensure_ascii=False,indent=1)
js="window.__H="+json.dumps(header,ensure_ascii=False)+";window.__C="+json.dumps(cast,ensure_ascii=False)+";window.__S="+json.dumps([[c,s] for c,s in S],ensure_ascii=False)+";const P=window.__S.map(([cs,sc],i)=>window.__H+'\\n\\nCharacters in this picture: '+cs.map(c=>c+' = '+window.__C[c]).join('; ')+'\\n\\nSCENE '+(i+1)+'/'+window.__S.length+' — '+sc);localStorage.setItem('__s7',JSON.stringify(P));"
open('/tmp/p7.js','w').write(js+open('/home/claude/jataka_new/helpers.js').read().replace('__KEYNAME__','__s7')+"[P.length, document.querySelector('button[aria-label^=\"모드 선택\"]')?.getAttribute('aria-label'), window.__run(1,%d)]"%n)
print(n)
