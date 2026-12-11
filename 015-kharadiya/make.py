import json,re
src=open('/home/claude/jataka_new/012-nigrodhamiga/make.py').read()
exec(src.split('cast={')[0])   # STY, header 그대로
cast={
"BUDDHA":"the Buddha (a low ROUNDED usnisa covered with the same tight black curls and NOTHING on top of it — NO pointed tip, NO flame, NO jewel, NO knob or finial on the crown; black tightly curled hair, calm face, orange Theravada robe with right shoulder bare, no forehead mark, soft halo)",
"MONKS":"monks (shaved bare heads, clean-shaven, orange Theravada robes, right shoulder bare, no forehead marks)",
"STUBBORN":"the stubborn monk (about 30, square face with a jutting chin and a proud, sullen frown, thick dark eyebrows, CLEAN-SHAVEN with NO beard and NO moustache, SHAVED head, orange Theravada robe with right shoulder bare, no forehead mark)",
"ELDER":"an elder monk (about 65, thin kind lined face, CLEAN-SHAVEN, SHAVED head, faded orange Theravada robe with right shoulder bare, no forehead mark)",
"TEACHER":"the Bodhisatta as a deer (a large, noble, mature stag with a rich GOLDEN-BROWN coat, cream-white throat and belly, tall wide many-pointed antlers, calm wise dark eyes, nose DARK, NOT a red nose; NO halo, NO glow — an ordinary real deer)",
"SISTER":"Kharadiya, the stag's sister (a graceful doe with a soft GREY-FAWN coat, white belly and white muzzle-ring, NO antlers, gentle anxious eyes, nose DARK)",
"NEPHEW":"the nephew (a young buck with a bright REDDISH-CHESTNUT coat and a few faint white spots on his back, restless careless eyes, two split hooves on each foot, and two horns that curve at the base and curve even more sharply at the tips, nose DARK, NOT a red nose)",
"HERD":"a herd of deer (does, young stags and fawns, brown and fawn coats)",
"HUNTER":"a hunter of Benares (about 40, lean and sun-darkened, short black beard, OLIVE-GREEN head-cloth, brown loincloth, a coil of rope over his shoulder and a long staff-spear)",
}
S=[
(["ELDER","STUBBORN","MONKS"],"Jetavana monastery near Savatthi: in a shaded courtyard under a great tree, the kind ELDER gently gives advice to the STUBBORN monk, one hand raised; the STUBBORN monk turns his face away with a sullen frown, not accepting it; a few MONKS look on, troubled. Seen over the elder's shoulder, dappled light."),
(["BUDDHA","STUBBORN","MONKS"],"The Dhamma hall at Jetavana: the BUDDHA, seated on the Dhamma seat, looks at the STUBBORN monk, who sits before him, and asks him a question; MONKS sit around listening. Low angle from the floor toward the Buddha, warm light through pillars."),
(["STUBBORN","MONKS"],"Close view of the STUBBORN monk, head lowered, joining his palms as he admits, \"It is true, Venerable Sir\"; MONKS blurred in the background. Side light, quiet mood."),
(["BUDDHA","MONKS"],"Close three-quarter view of the BUDDHA on the Dhamma seat, one hand raised, beginning to tell a story of the past; attentive faces of MONKS in the soft foreground. Golden lamplight."),
(["TEACHER","HERD"],"Long ago, in a wide forest near Benares: the golden-brown TEACHER stag stands on a rise at the edge of a clearing, surrounded by his HERD of deer grazing peacefully. Sweeping wide landscape, morning mist over the trees."),
(["SISTER","NEPHEW","TEACHER"],"A forest glade: the grey-fawn doe SISTER leads her young reddish-chestnut son NEPHEW up to the TEACHER stag, nudging the youngster forward with her muzzle, entrusting him to her brother. Gentle, close, dappled light."),
(["TEACHER","NEPHEW"],"Close two-figure scene: the TEACHER stag lowers his head toward the young NEPHEW, telling him to come at a certain time to learn; the NEPHEW glances aside, half listening. Seen from low beside the teacher's shoulder."),
(["TEACHER"],"A quiet hollow among ferns beside a big old tree, the appointed learning place: the TEACHER stag waits alone, looking down the empty forest path; no other deer in sight. Early morning light, long shadows, stillness."),
(["TEACHER"],"COMPLETELY DIFFERENT COMPOSITION from the earlier waiting picture: the same learning place at sunset on another day, seen from high in the branches; the TEACHER stag stands alone again by the old tree, his shadow long across the empty ferns; the sun sinks. Many days have passed in this way."),
(["NEPHEW"],"A trail at the forest edge: the NEPHEW, who never learned the ways of deer, wanders carelessly alone, nibbling leaves and never looking around; half-hidden in the grass just ahead lies a rope noose tied to a bent sapling (a hunter's snare). Low angle from the ground behind the snare, suspenseful."),
(["NEPHEW"],"The snare has sprung: the NEPHEW's foreleg is caught in the rope noose; he pulls and struggles in fright, the bent sapling jerking above him; leaves flying. Dynamic diagonal, no wound, no blood."),
(["SISTER"],"Deep in the forest: the grey-fawn SISTER doe hurries anxiously along a path among tall trees, ears back, searching, on her way to her brother. Over her shoulder, dim green light."),
(["SISTER","TEACHER"],"The glade by the old tree: the SISTER stands before the TEACHER stag, asking him earnestly whether he has taught her son the ways of deer; the TEACHER listens gravely. Seen from beside the sister, soft light."),
(["TEACHER","SISTER"],"COMPLETELY DIFFERENT COMPOSITION from the previous picture: seen from behind the TEACHER stag's shoulder toward the SISTER: the TEACHER, head held high, answers her calmly, telling her not to grieve for that son who would not listen; the SISTER lowers her head in sorrow. Late afternoon light."),
(["TEACHER","SISTER"],"The TEACHER stag stands on a rocky rise against a wide sky, speaking a verse, his head turned toward the distant forest edge where the snare is; the SISTER below listens, her head bowed. Low angle, majestic, evening clouds."),
(["HUNTER","NEPHEW"],"The forest edge: the HUNTER, with his rope and staff-spear, strides through the tall grass toward the snared NEPHEW, who strains against the rope; seen from behind the hunter's back so the deer is small in the distance. Tense, hushed, no blood."),
(["HUNTER"],"A forest path leading away: the HUNTER walks off toward his village carrying leaf-wrapped bundles hanging from a bamboo carrying-pole over his shoulder (no carcass, no blood shown); behind him the empty snare dangles from the sapling. Long shadows, dusk."),
(["BUDDHA","STUBBORN","MONKS"],"The Dhamma hall at Jetavana: the BUDDHA, finishing the story, looks with compassion at the STUBBORN monk and tells him he was stubborn not only now but also before; the STUBBORN monk bows his head; MONKS listen. Seen over the shoulders of the monks."),
(["BUDDHA","MONKS"],"Closing scene at Jetavana: the BUDDHA concludes, identifying who was who; the MONKS bow with joined palms. High view from behind the Buddha over the assembly in an open-air pavilion under great trees at sunset. The crown of the BUDDHA's head is a smooth ROUNDED dome of tight black curls with NOTHING on top of it."),
]
R={
9:(["TEACHER"],"COMPLETELY DIFFERENT COMPOSITION from the previous picture (do NOT repeat the daytime path view): a bird's-eye view looking straight down from high in the tree canopy at SUNSET; far below, the TEACHER stag stands small and alone beside the trunk of the old tree, his long shadow stretching across empty ferns; orange-red evening light, the forest path empty. Many days have passed and the nephew still has not come."),
11:(["NEPHEW"],"COMPLETELY DIFFERENT COMPOSITION: close, low view: the NEPHEW is CAUGHT — the rope noose is pulled TIGHT around his right foreleg, the rope stretched taut up to the bent sapling, which is jerked down; the young buck rears back and twists, straining against the rope with wide frightened eyes; leaves and dust flying. No wound, no blood."),
15:(["TEACHER","SISTER"],"REDRAW — COMPLETELY DIFFERENT COMPOSITION: seen from LOW behind the SISTER doe, looking up past her bowed head toward the TEACHER stag, who stands above on a mossy rock, his head raised, speaking a verse toward the distant forest edge. Cool grey-blue twilight with soft silvery light (NOT orange sunset), so that the SISTER's coat is clearly COOL ASH-GREY with NO spots at all, white belly, white muzzle-ring, NO antlers."),
}
for k,v in R.items(): S[k-1]=v   # 다시 그린 장면(2026-12-11)
n=len(S); P=[]
for i,(cs,sc) in enumerate(S,1):
    P.append(STY+header+"\n\nCharacters in this picture: "+"; ".join(f"{c} = {cast[c]}" for c in cs)+f"\n\nSCENE {i}/{n} — "+sc)
json.dump({"header":header,"cast":cast,"scenes":[f"{i} — {s[1]}" for i,s in enumerate(S,1)],"prompts":P},open('scenes.json','w'),ensure_ascii=False,indent=1)
json.dump({"C":cast,"S":S},open('/tmp/cs15.json','w'),ensure_ascii=False)
print(n)
