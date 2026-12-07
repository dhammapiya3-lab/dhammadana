import json,re
src=open('/home/claude/jataka_new/012-nigrodhamiga/make.py').read()
exec(src.split('cast={')[0])   # STY, header 그대로
cast={
"BUDDHA":"the Buddha (a low ROUNDED usnisa covered with the same tight black curls and NOTHING on top of it — NO pointed tip, NO flame, NO jewel, NO knob or finial on the crown; black tightly curled hair, calm face, orange Theravada robe with right shoulder bare, no forehead mark, soft halo)",
"MONKS":"monks (shaved bare heads, clean-shaven, orange Theravada robes, right shoulder bare, no forehead marks)",
"LAYMAN":"a householder of Savatthi of good family (about 60, thin weathered face with deep lines, CLEAN-SHAVEN with NO beard and NO moustache, short grey hair, plain white dhoti and a pale-ochre shawl)",
"OLDMONK":"the old monk, the same man after ordination (about 60, thin weathered face with deep lines, CLEAN-SHAVEN with NO beard and NO moustache, SHAVED head, orange Theravada robe with right shoulder bare, a plain black clay alms bowl, no forehead mark)",
"WIFE":"his former wife (about 55, handsome strong-willed face, black hair streaked with grey in a neat bun, DEEP-GREEN cotton sari, a few silver bangles)",
"CHILDREN":"their grown son and daughter (about 25 and 22; the son CLEAN-SHAVEN in a white dhoti, the daughter in a yellow sari)",
"TEACHERS":"his preceptor and teacher (two senior monks about 65 and 50, CLEAN-SHAVEN, shaved heads, orange Theravada robes, right shoulder bare)",
"COUNTRYMAN":"a man from the countryside (about 40, stocky, round face, thick black moustache, freshly bathed, new white dhoti and white turban)",
"COMPANIONS":"a few rough country companions (simple homespun cotton, seated eating)",
"SERVANT":"the old man-servant of the house (about 65, bald, short white beard, plain off-white dhoti)",
"VILLAGERS":"Savatthi townspeople giving alms (simple cotton clothes)",
"STAG":"the foolish mountain deer (a young stag with a DARK-BROWN shaggy coat, small two-point antlers, wide naive eyes)",
"DOE":"the young doe from the village edge (slender, LIGHT GOLDEN-TAN coat with white belly and throat, large alert ears, NO antlers, clever eyes)",
"DEER":"a herd of spotted deer (does, young stags, fawns)",
"HUNTER":"a Magadhan hunter (about 35, lean and sun-darkened, short black beard, RED head-cloth, brown loincloth, a long bamboo bow and a quiver of arrows)",
"MEN":"Magadhan villagers lying in wait (white turbans, cotton loincloths, bows)",
"KIDS":"the hunter's small children (about 5 to 9, simple cotton clothes)",
"DEITY":"the tree deity, the Bodhisatta (a young MAN about 30 with a clearly MASCULINE face and broad shoulders, serene, CLEAN-SHAVEN, long black hair, flowing PALE-GOLD and leaf-green garments, a simple crown of forest leaves; ABSOLUTELY NO halo, NO glowing disc or ring behind his head — he is not a Buddha)",
"DEITIES":"other forest deities (graceful men and women spirits in pale soft garments, half-visible among the trees, holding flowers and incense)",
}
S=[
(["BUDDHA","LAYMAN","MONKS"],"Jetavana monastery at Savatthi, evening Dhamma talk under great trees: low angle from among the seated listeners; the LAYMAN sits in the crowd with joined palms, deeply moved, gazing up at the BUDDHA who teaches from a raised seat. Warm lamplight."),
(["LAYMAN","WIFE","CHILDREN"],"A comfortable town house in Savatthi: the LAYMAN hands a bunch of keys and a small chest of coins to his WIFE and grown CHILDREN, entrusting the household wealth to them before leaving home; the WIFE accepts with a hard, unreadable look. Seen over the WIFE's shoulder, morning light from a courtyard door."),
(["BUDDHA","OLDMONK","MONKS"],"Jetavana: the new OLDMONK, head freshly shaved, kneels in his new orange robe and bows before the BUDDHA, who has granted him the going-forth; a senior monk stands by. High angle, serene."),
(["OLDMONK","TEACHERS","MONKS","VILLAGERS"],"Alms round in a Savatthi house: a long line of MONKS seated on low seats; the OLDMONK, as the most junior, sits at the very end on a small rough plank stool beside his TEACHERS' line; a householder scrapes the last broken rice-gruel from a pot with a ladle into his bowl, which holds only stale dry snacks and burnt rice. Wide diagonal view down the line."),
(["OLDMONK","WIFE"],"The former home: the OLDMONK stands at the door holding out his bowl; his former WIFE takes the bowl respectfully, and beside her on a mat are fine dishes she has prepared — rice gruel, rice, soups and curries in brass bowls; she empties his poor food aside. The old man's eyes fix hungrily on the good food. Warm kitchen light."),
(["OLDMONK","WIFE"],"From inside the house: the WIFE stands in a half-open doorway watching the OLDMONK walk away down the lane with his bowl after eating; her face is thoughtful and calculating, one hand on the door frame. Late morning sun, long shadows."),
(["WIFE","COUNTRYMAN","COMPANIONS"],"Inside the same house, staged scene: the stocky COUNTRYMAN, freshly bathed and in new white clothes, sits like the master of the house on a cushioned seat; his COMPANIONS sit nearby eating and drinking small portions; through the front door an ox-cart stands with the oxen tied to its wheels; in a back room behind a cloth curtain the WIFE bakes cakes on a griddle. Cutaway-style wide view."),
(["OLDMONK","SERVANT"],"Front door of the house, low angle from the street: the OLDMONK stands silently at the threshold holding his bowl; the old SERVANT bows and gestures politely for him to move on, again and again; the OLDMONK does not move. Midday glare, the ox-cart beside the door."),
(["OLDMONK","WIFE","SERVANT"],"Close view at the inner doorway: the WIFE lifts the cloth curtain and looks out with feigned surprise at the OLDMONK, recognising him; the SERVANT steps aside. Dramatic side light through the curtain."),
(["OLDMONK","WIFE"],"Inside, after the meal: the OLDMONK sits on a low seat with his empty bowl; the WIFE kneels and bows to him with joined palms, speaking calmly and formally, as if saying farewell; through the doorway the COUNTRYMAN's ox-cart waits. Seen from behind the WIFE."),
(["OLDMONK","WIFE"],"Close-up on the OLDMONK's stricken face, his hand pressed to his chest as if his heart would burst; the WIFE, out of focus in the foreground, rises to go. Strong chiaroscuro."),
(["OLDMONK","WIFE"],"The OLDMONK, half-rising, reaches out and pleads with the WIFE not to go, telling her he will leave the robes and asking her to send a lay cloth to a certain place; the WIFE nods in agreement. Diagonal composition, late afternoon light."),
(["OLDMONK","TEACHERS"],"A monastery cell at Jetavana: the OLDMONK holds out his folded robe and alms bowl to his two TEACHERS, wanting to hand them back; the TEACHERS look at him in alarm and question him. Shafts of light through a small window."),
(["OLDMONK","TEACHERS","BUDDHA","MONKS"],"Path to the Buddha's dwelling: the two TEACHERS lead the reluctant OLDMONK by the arms toward the BUDDHA, who sits in his doorway and looks up; the OLDMONK hangs back unwillingly. Seen from behind the BUDDHA's shoulder."),
(["BUDDHA","OLDMONK","TEACHERS"],"Inside the Buddha's dwelling: the BUDDHA gently questions the OLDMONK, who kneels and admits with lowered head that he is dissatisfied because of his former wife; the TEACHERS sit to one side. Intimate, calm lamplight."),
(["BUDDHA","OLDMONK","MONKS"],"The Dhamma hall: the BUDDHA speaks to the OLDMONK, revealing a past life; the other MONKS raise joined palms, respectfully asking him to tell that story. Wide high view of the hall, soft evening light."),
(["DEER"],"Long ago in the kingdom of Magadha near Rajagaha: ripening golden grain fields with watchmen's platforms; a herd of DEER leaves the fields and climbs into the forested foothills of the mountains to escape the danger. Sweeping aerial landscape view."),
(["STAG","DOE"],"Forest at the mountain foot: the dark-brown mountain STAG, who has always lived in the wild hills, meets the light golden-tan DOE from the village edge; they stand close, muzzles almost touching, among ferns and rocks. Gentle dappled light."),
(["STAG","DOE","DEER"],"The season to return: the herd of DEER files down a rocky slope from the mountain foot toward the villages below; the STAG, infatuated, follows close behind the DOE, leaving his hills. Strong diagonal downhill composition, morning mist."),
(["STAG","DOE"],"A turn in the descending path: the DOE stops and turns to the STAG, warning him earnestly to go back up the mountain because the village edge is dangerous; the STAG stands stubbornly, refusing to turn back. Low angle, tense mood."),
(["MEN","HUNTER"],"Along the forest path near the villages: Magadhan MEN hide in small huts and blinds covered with leafy branches beside the deer trail, bows ready; in the nearest blind the HUNTER crouches, peering through the leaves. Hushed early-morning light, seen from inside a blind."),
(["STAG","DOE"],"On the trail: the DOE lifts her head and sniffs the air, sensing the smell of man; she lets the STAG go ahead in front while she drops back behind him. Close, suspenseful, the leafy blind faintly visible ahead."),
(["HUNTER","STAG","DOE"],"The HUNTER, half out of his leafy blind, has just loosed a single arrow; the STAG collapses on the trail (no blood, no wound shown); in the background the DOE leaps away and flees as swift as the wind. Dynamic diagonal, motion of leaves."),
(["HUNTER"],"Later in a clearing: the HUNTER sits by a small fire whose flames have died down to glowing embers, roasting pieces of meat on sticks (no carcass, no blood shown), eating and drinking water from a gourd. Smoke curling in shafts of light."),
(["HUNTER","KIDS"],"Village hut at dusk: the HUNTER arrives home carrying leaf-wrapped bundles hanging from a bamboo carrying-pole on his shoulder (no blood shown); his small KIDS run out laughing to greet him. Warm golden dusk light."),
(["DEITY"],"In the same forest grove: the radiant DEITY stands among the branches of a huge old banyan, looking down from above at the now-empty trail where the deer fell, grave and compassionate. High angle past the deity's shoulder."),
(["DEITY"],"Close view of the DEITY, eyes closed in reflection under the great banyan, contemplating that the foolish deer died neither because of mother nor father but because of desire; in a soft haze behind him the scene of the deer following the doe down the hill. Quiet, luminous."),
(["DEITY","DEITIES"],"The whole forest grove: the DEITY teaches in a sweet ringing voice that fills the woods, standing high in the banyan; around him the other forest DEITIES applaud and offer flowers and fragrant incense. Majestic upward view, beams of light through the canopy."),
(["BUDDHA","OLDMONK","MONKS"],"Back in the Dhamma hall at Jetavana: the BUDDHA explains the Noble Truths; the OLDMONK sits upright with a clear, peaceful, relieved face, having attained stream-entry; MONKS listen. Gentle morning light."),
(["BUDDHA","MONKS","OLDMONK"],"Closing scene in the Dhamma hall: the BUDDHA concludes the story, identifying who was who; the OLDMONK and the MONKS bow with joined palms. Serene wide view, warm light."),
]
R={
6:(["OLDMONK","WIFE"],"COMPLETELY DIFFERENT COMPOSITION from the previous pictures of this house (do NOT reuse the doorway-and-pillar interior view): camera OUTSIDE in the dusty lane, low angle; the OLDMONK walks toward the camera along the lane holding his bowl, having eaten; far behind him, small in the background, the WIFE stands in the open doorway of the house watching him go, her face thoughtful and calculating. Late morning sun, long shadows across the lane."),
22:(["STAG","DOE"],"REDRAW: CLEAR STAGING — both deer walk in the SAME direction along the forest trail, AWAY from the viewer toward a leafy hunter's blind half-hidden ahead; the dark-brown STAG walks IN FRONT, the golden-tan DOE a few steps BEHIND him, her head raised, nostrils flared, sniffing the air in alarm. Low camera behind the doe, over her shoulder."),
25:(["HUNTER","KIDS"],"REDRAW: COMPLETELY DIFFERENT COMPOSITION — camera inside the dim hut looking out through the doorway at dusk: the HUNTER arrives carrying leaf-wrapped bundles on a bamboo carrying-pole over his shoulder (no blood shown); his small KIDS rush out joyfully toward him, silhouetted against the golden sky."),
26:(["DEITY"],"REDRAW: the DEITY stands on a great mossy branch of a huge old banyan, seen from below, gazing down gravely and compassionately at the empty forest trail below where the deer fell; morning light through leaves. NO halo."),
27:(["DEITY"],"REDRAW: close view of the DEITY seated against the massive banyan trunk, eyes half-closed in reflection, one hand raised slightly as if weighing a thought; soft leaf-filtered light, roots and ferns around him. NO halo, NO ring of light behind his head."),
28:(["DEITY","DEITIES"],"REDRAW: the whole forest grove: the DEITY stands high in the banyan, arms open, teaching in a ringing voice that fills the woods; around him the other forest DEITIES applaud and offer flowers and fragrant incense. Majestic upward view, beams of light through the canopy. NO halos on anyone."),
29:(["BUDDHA","OLDMONK","MONKS"],"REDRAW: COMPLETELY DIFFERENT COMPOSITION from all earlier hall pictures (do NOT reuse them) — close three-quarter view of the OLDMONK's face as he sits listening with joined palms, his face now calm, clear and relieved, eyes bright with understanding; the BUDDHA small and softly blurred in the background; morning sunlight streaming in through pillars."),
30:(["BUDDHA","MONKS","OLDMONK"],"REDRAW: COMPLETELY DIFFERENT COMPOSITION from all earlier hall pictures (do NOT reuse them) — high view from behind the BUDDHA's shoulder looking out over the assembly in the open-air pavilion at Jetavana under great trees at sunset: rows of MONKS bow with joined palms, the OLDMONK in the front row bowing to the ground."),
}
for k,v in R.items(): S[k-1]=v   # 다시 그린 장면(2026-12-07)
n=len(S); P=[]
for i,(cs,sc) in enumerate(S,1):
    P.append(STY+header+"\n\nCharacters in this picture: "+"; ".join(f"{c} = {cast[c]}" for c in cs)+f"\n\nSCENE {i}/{n} — "+sc)
json.dump({"header":header,"cast":cast,"scenes":[f"{i} — {s[1]}" for i,s in enumerate(S,1)],"prompts":P},open('scenes.json','w'),ensure_ascii=False,indent=1)
json.dump({"C":cast,"S":S},open('/tmp/cs13.json','w'),ensure_ascii=False)
print(n)
