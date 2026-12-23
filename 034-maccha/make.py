import json,re,os
src=open('/home/claude/jataka_new/012-nigrodhamiga/make.py').read()
exec(src.split('cast={')[0])   # STY, header 그대로
cast={
"BUDDHA":"the Buddha (a low ROUNDED usnisa covered with the same tight black curls and NOTHING on top of it — NO pointed tip, NO flame, NO jewel, NO knob or finial on the crown; black tightly curled hair, calm face, orange Theravada robe with right shoulder bare, no forehead mark, soft halo)",
"MONK":"the discontented monk (about 35, Indian, brown skin, NOT East Asian, shaved bare head, CLEAN-SHAVEN, a long thin melancholy face with tired eyes, plain ORANGE Theravada robe, right shoulder bare, no forehead mark)",
"MONKS":"monks (shaved bare heads, clean-shaven, Indian faces with brown skin, NOT East Asian, the SAME ORANGE Theravada robes, right shoulder bare, no forehead marks)",
"WIFE":"his former wife (about 30, Indian, brown skin, NOT East Asian, a sweet round face, black hair in a low bun with a jasmine garland, a modest ROSE-PINK cotton sari that covers her fully, thin gold bangles)",
"KING":"King Brahmadatta (about 50, Indian, brown skin, NOT East Asian, broad face, full black moustache and NO beard, golden crown-turban, DEEP-BLUE silk robe, gold necklaces)",
"CHAPLAIN":"the royal chaplain, a brahmin, the Bodhisatta (about 45, Indian, light-brown skin, NOT East Asian, a noble kind oval face, CLEAN-SHAVEN with NO beard and NO moustache, black hair tied in a small topknot at the back of the head, a white sacred thread across his bare chest, a fine WHITE dhoti with a DARK-GREEN border and a plain DARK-GREEN shawl; an ordinary man, NO halo, NO forehead mark, NOT a monk)",
"SERVANTS":"his servants (three young Indian men, brown skin, NOT East Asian, CLEAN-SHAVEN, short black hair, plain UNDYED cream loincloths; one carries a folded towel and clean clothes, one a brass water pot, one a plain palm-leaf parasol)",
"FISHERS":"the fishermen (three sinewy Indian men, dark brown skin, NOT East Asian, bare chests, bare feet: the OLD one about 60 with a short GREY beard and a dull-red head-cloth; the STOUT one about 40 with a thick black moustache and a mustard-yellow head-cloth; the YOUNG one about 20, CLEAN-SHAVEN, bare-headed with curly black hair; all in short brown loincloths)",
"FISH":"the big fish (a real, natural, very large male Indian river carp, as long as a man's arm, broad GOLDEN-BRONZE scales, REDDISH-ORANGE fins, dark back)",
"MATE":"his mate, the female fish (a real, natural Indian river carp, clearly smaller and slimmer, SILVERY-WHITE scales with pale grey fins)",
}
CROWN=" The crown of the BUDDHA's head is a smooth ROUNDED dome of tight black curls with NOTHING on top of it."
MON=" This is INSIDE THE MONASTERY of Jetavana, NOT an alms round: NO alms bowl anywhere — NOT in anyone's hands, NOT on the ground."
REAL=" The fish are natural, realistic fish: NOT cartoon, NO eyelashes, NO human face, NO clothes, NO smile."
UW=" UNDERWATER view in a clear GREEN river, sunbeams slanting down, waving water weeds, sand and round stones."
BANK=" A broad pale SAND BANK of a wide slow Indian river, late-morning sunlight."
ALIVE=" The fish is ALIVE and whole: NO blood, NO wound."
X="COMPLETELY DIFFERENT COMPOSITION — "
S=[
# ── 현재 이야기 (1~4)
(["MONK","MONKS"],"At Jetavana the MONK sits alone and listless on the root of a tree in the foreground at the left, chin on his hand, gazing emptily into the distance; far behind him in the sunlit grove other MONKS walk in quiet meditation or sit studying together. Eye-level view, cool shade on him, golden light behind."+MON),
(["BUDDHA","MONK","MONKS"],"In a simple open pillared hall the BUDDHA, seated on a low seat, looks kindly at the MONK, who kneels before him with joined palms and lowered head and admits that he has lost heart for the monk's life; two or three MONKS sit at the side. HIGH three-quarter view from between the pillars, long shafts of morning light on the floor."+MON+CROWN),
(["WIFE"],"What the monk remembers: in the warm little kitchen of a Savatthi house the WIFE kneels beside a clay hearth and with a gentle look holds out a brass dish of steaming rice and curry which she has cooked with her own hands, toward the viewer. Soft, hazy golden light, steam curling up, clay pots and spices around her. ONLY the wife: NO monk, NO other person."),
(["BUDDHA","MONK"],"CLOSE view, LOW ANGLE: the BUDDHA, large at the right, one hand slightly raised, speaks gravely and compassionately; at the left the MONK, seen in profile, has lifted his face and listens in surprise. Behind them dark-green leaves and a bright sky. NOT the pillared hall."+MON+CROWN),
# ── 과거 이야기 (5~27)
(["KING","CHAPLAIN"],"Long ago in the palace of Baranasi: the KING on his lion throne at the left leans forward to listen to the CHAPLAIN, who stands beside him calm and dignified, a palm-leaf manuscript in his hand, giving counsel. Rich carved pillars, fans, a window with a view of the river and the city; a few courtiers small in the background. Diagonal view from below the steps of the throne."),
(["FISHERS"],"On the river the three FISHERS cast a net: the STOUT one stands braced in the bow of a narrow wooden boat and flings a big weighted net, which opens in a wide circle against the morning sky; the OLD one holds the boat steady with a pole, the YOUNG one looks on. Dramatic LOW ANGLE from the water surface, glittering drops."),
(["FISH","MATE"],"The big FISH and his MATE play together: they swim in a graceful curve round each other, the golden FISH close behind the silvery MATE, small bubbles rising. Joyful, light. NO net in this picture."+UW+REAL),
(["MATE","FISH"],"The MATE, swimming in front, large in the foreground, senses the smell of the net and turns sharply aside to swim round it; the big cord NET hangs in the water like a dark grey curtain on the right side of the picture. The FISH follows some way behind her at the left, noticing nothing."+UW+REAL),
(["FISH"],"CLOSE, dramatic view from INSIDE the net looking out through its open mouth: the big golden FISH shoots head-on straight into the deep bag of the net, the meshes narrowing around him on all sides. ONLY one fish: the mate is NOT visible."+UW+REAL),
(["FISHERS","FISH"],"The three FISHERS feel the weight and haul the net up into the boat together, leaning far back with straining arms; in the dripping net above the water the big golden FISH thrashes, water spraying in the sun. Side view from the water, strong diagonal, the boat tilting."+REAL+ALIVE),
(["FISHERS","FISH"],X+"on the shore, NOT in the boat: HIGH ANGLE from above. The STOUT fisherman has just thrown the big golden FISH alive onto the dry pale sand, where it lands with a spray of sand; the wet net lies in a heap beside it, the boat is drawn up at the water's edge, the other two walk up the bank."+BANK+REAL+ALIVE),
(["FISHERS"],"CLOSE view at ground level: the OLD fisherman squats and blows on a small fire of driftwood that is burning down to GLOWING RED EMBERS, his face lit from below, smoke drifting; behind him the YOUNG one brings an armful of dry sticks. The fish is NOT in this picture."+BANK),
(["FISHERS"],X+"NO fire in the foreground: the STOUT fisherman sits on the edge of the beached wooden boat and sharpens a long wooden SPIT to a point with a curved knife, pale shavings flying; view from below along the pointed stick, which comes diagonally toward the viewer, bright sky behind him. ONLY this one man. NO fish."),
(["FISH"],"The big golden FISH lies on its side on the hot dry sand, large across the middle of the picture, mouth open, gasping; in the background, blurred, the glowing embers and the dark legs of the fishermen. View from very low, at the height of the sand, heat shimmering."+BANK+REAL+ALIVE),
(["MATE"],"The MATE alone: the small silvery fish hangs still in the dim empty green water in the middle of a wide picture, facing the empty distance, waiting; only waving weeds and a few pale sunbeams around her. Lonely, wide view. NO other fish, NO net."+UW+REAL),
(["FISH"],"EXTREME CLOSE-UP of the head of the golden FISH on the sand, its round dark eye turned toward the shining river, which lies wide and bright just beyond, out of reach; the river glitters in the eye. The fish is lamenting. NO people, NO fire."+REAL+ALIVE),
(["CHAPLAIN","SERVANTS"],"At that very time the CHAPLAIN comes down broad old stone steps between trees toward the river to bathe, with his SERVANTS around him, one holding the palm-leaf parasol over him. View from the river side looking UP the steps, sunlight through the leaves. NO fishermen, NO fish."),
(["CHAPLAIN","SERVANTS","FISH"],"On the sand bank the CHAPLAIN stops in mid-step, head turned, one hand raised to his ear: he understands the speech of every creature and hears the lament. In the FOREGROUND at the bottom left, clearly above the bottom fifth, the golden FISH lies small on the sand; his SERVANTS behind him look puzzled, hearing nothing."+BANK+REAL+ALIVE),
(["CHAPLAIN"],"CLOSE-UP portrait of the CHAPLAIN in three-quarter view, looking down with deep compassion and quiet resolve, one hand on his chest; soft light on his face, the river blurred behind him. ONLY him: NO servants, NO fish."),
(["CHAPLAIN","FISHERS"],"The CHAPLAIN has walked up to the three FISHERS at their small fire and speaks to them with a friendly, slightly teasing smile, one open hand held out; the FISHERS, surprised to see so great a man, scramble up from the ground and join their palms. Wide side view, smoke rising between them, the boat behind."+BANK),
(["CHAPLAIN","FISHERS"],X+"OVER THE SHOULDER of the CHAPLAIN, seen from behind at the right: the OLD fisherman and the YOUNG one eagerly hold out to him two big wicker baskets full of many silvery fish, offering him whichever he likes; the STOUT one bows behind them. Shining wet fish in the baskets, NOT the golden fish. NO fire."+BANK),
(["CHAPLAIN","FISHERS","FISH"],X+"HIGH ANGLE from above: the CHAPLAIN points down at ONE fish only, the big golden FISH lying alone on the sand near the middle of the picture; the three FISHERS stand round it in a half circle, nodding and gesturing that he may take it. NO baskets being offered."+BANK+REAL+ALIVE),
(["CHAPLAIN","FISH"],"LOW ANGLE: the CHAPLAIN carries the big golden FISH carefully in BOTH HANDS before his chest and strides toward the water's edge, his green shawl blowing in the wind, wet sand and shallow waves shining at his feet. ONLY him and the fish. Bright sky."+REAL+ALIVE),
(["CHAPLAIN","FISH"],X+"NOT walking: the CHAPLAIN SITS on the river bank at the water's edge and holds the FISH low in both hands, half in the shallow water, bending over it and speaking to it earnestly like a father. Intimate CLOSE side view at the height of the water, soft reflections."+REAL+ALIVE),
(["CHAPLAIN","FISH"],X+"SPLIT VIEW half above and half below the water line: below, in the foreground, the big golden FISH darts away free into the deep green water with a sweep of his tail; above, the CHAPLAIN kneels at the edge with both open hands still in the water, watching him go. Bubbles, sunbeams."+REAL+ALIVE),
(["CHAPLAIN","SERVANTS"],"The CHAPLAIN bathes: he stands waist-deep in the calm river, his chest bare with the white sacred thread, and pours water over his head from cupped hands, drops glittering in the sun; his SERVANTS wait on the stone steps behind with towel and fresh clothes. View from the water. NO fish."),
(["CHAPLAIN","SERVANTS"],"Seen from BEHIND: the CHAPLAIN in fresh white clothes and green shawl, with his SERVANTS and the parasol, walks along a shady road toward the great gate, walls and towers of the city of Baranasi, townspeople and an ox-cart passing. Wide view, warm noon light. NO river in the foreground."),
# ── 맺음 (28~29)
(["BUDDHA","MONK","MONKS"],"Back at Jetavana: the MONK kneels in the foreground, his face now bright and clear, freed from doubt, palms joined, light falling on him; the BUDDHA sits teaching before him under a great tree, MONKS around them listening. View from the side at seated eye level, golden light through the leaves. Outdoors, NOT in a hall."+MON+CROWN),
(["BUDDHA","MONK","MONKS"],X+"the BUDDHA seen from three-quarter FRONT, LOW ANGLE, large in the middle, a gentle smile, one hand raised in teaching, explaining who was who in the story; the MONK and the other MONKS sit in a half circle seen from behind in the foreground. Quiet evening sky with the first stars, small oil lamps."+MON+CROWN),
]
if os.path.exists('redraw.py'):
    from redraw import R
    S=[(cs,R.get(i,sc)) for i,(cs,sc) in enumerate(S,1)]
n=len(S); P=[]
for i,(cs,sc) in enumerate(S,1):
    P.append(STY+header+"\n\nCharacters in this picture: "+"; ".join(f"{c} = {cast[c]}" for c in cs)+f"\n\nSCENE {i}/{n} — "+sc)
json.dump({"header":header,"cast":cast,"scenes":[f"{i} — {s[1]}" for i,s in enumerate(S,1)],"prompts":P},open('scenes.json','w'),ensure_ascii=False,indent=1)
json.dump({"C":cast,"S":S},open('/tmp/cs34.json','w'),ensure_ascii=False)
print(n)
