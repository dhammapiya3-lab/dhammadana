import json,re,os
src=open('/home/claude/jataka_new/012-nigrodhamiga/make.py').read()
exec(src.split('cast={')[0])   # STY, header 그대로
cast={
"BUDDHA":"the Buddha (Indian face, brown skin, NOT East Asian; a low ROUNDED usnisa covered with the same tight black curls and NOTHING on top of it — NO pointed tip, NO flame, NO jewel, NO knob or finial on the crown; black tightly curled hair, calm face, orange Theravada robe with right shoulder bare, no forehead mark, soft halo)",
"MONKS":"monks (shaved bare heads, clean-shaven, Indian faces with brown skin, NOT East Asian, all in the SAME ORANGE Theravada robes, right shoulder bare, no forehead marks, NO halo)",
"ANANDA":"the Elder Ananda (about 45, Indian, brown skin, NOT East Asian, a gentle handsome oval face, SHAVED bare head, CLEAN-SHAVEN, the same ORANGE Theravada robe, right shoulder bare, no forehead mark, NO halo)",
"VILLAGERS":"Magadha villagers (Indian, brown skin, NOT East Asian; men in plain white dhotis, women in modest faded green and red cotton saris; barefoot)",
"CHICK":"the baby quail, the Bodhisatta (a real, natural NESTLING, plump and round like a ball, soft fluffy YELLOW-BUFF down with a few darker brown stripes on the back, tiny stubby wings with NO flight feathers, small weak pinkish legs, short beak, clear dark eyes; NO white eyebrow stripe, NO red throat, NO halo, NO crown)",
"PARENTS":"his mother and father (two real, natural adult wild Indian quails, small plump short-tailed ground birds with streaked brown and buff feathers, only a little larger than the chick)",
"BIRDS":"other wild forest birds (real, natural: parakeets, mynas, doves, small brown birds)",
}
CROWN=" The crown of the BUDDHA's head is a smooth ROUNDED dome of tight black curls with NOTHING on top of it."
NB=" This is NOT an alms round: NO alms bowl anywhere, NOT in anyone's hands, NOT on the ground."
REAL=" The birds are natural, realistic birds: NOT cartoon, NO eyelashes, NO human expression, NO clothes, NO smile, NO tears."
NEST=" The NEST is a shallow cup of dry grass on the GROUND between tall grass tufts that tower over it. NO people."
FIRE=" The forest fire is one huge roaring wall of orange flame under one great cloud of dark smoke. NO burning animals or people."
SAFE=" Around them the grass is still GREEN and fresh; farther off the ground is burnt black with thin smoke, NO flames."
X="COMPLETELY DIFFERENT COMPOSITION — "
S=[
# ── 현재 이야기 (1~13)
(["BUDDHA","MONKS","VILLAGERS"],"Morning alms round in a small village of Magadha with thatched mud houses: the BUDDHA at the head of a line of MONKS stands before a doorway while a village woman respectfully puts rice into his bowl; other VILLAGERS wait with joined palms. EACH MONK CARRIES EXACTLY ONE ALMS BOWL. Three-quarter view along the line, low sun, long shadows."+CROWN),
(["BUDDHA","MONKS"],"The BUDDHA walks in front along a winding path into a DRY forest of tall trees and yellow grass, a long line of MONKS following him far into the distance. HIGH ANGLE from a treetop, hot midday light, dust. NO fire, NO smoke."+NB+CROWN),
(["MONKS"],"A great forest fire has broken out: on the forest path a few MONKS, small in the foreground and seen from BEHIND, stop and look up in alarm at the gigantic fire that rolls toward them through the trees and fills the sky. LOW ANGLE, red light, birds high up in the smoke. NO Buddha in this picture."+FIRE+NB),
(["MONKS"],"CLOSE view at ground level: two frightened young MONKS crouch and hurriedly twirl a wooden FIRE-DRILL stick between their palms on a small flat board, a first thin thread of smoke rising, dry grass heaped beside it; a third MONK looks back over his shoulder in fear at the orange glow far behind the trees. NO Buddha."+NB),
(["MONKS"],X+"eye level, from the side: two older calm MONKS have stepped up; one stretches out his open hand to stop the two young MONKS kneeling at the fire-drill, the other points firmly along the path to the right, where they should go. Orange glow and smoke at the left edge. NO Buddha."+NB),
([],"A vast symbolic landscape, NO monks: on the shore of an immense shining ocean stands ONE small Indian man in a white dhoti, seen from the side, looking DOWN at the sand at his own feet and noticing nothing. Before him the huge radiant morning SUN rises over the sea in the east, a pale full MOON stands high in the middle of the sky, and a colossal mountain towers up beyond the water. Extremely wide view, the man tiny."),
(["BUDDHA","MONKS"],"From both sides, from in front and from behind along the path, MONKS hurry together toward the BUDDHA, who stands perfectly calm in the middle in a grassy clearing, large and clearly visible from the front; the gathering forms a circle round him. LOW three-quarter view, robes blowing in the hot wind, smoke in the sky behind."+NB+CROWN),
(["BUDDHA","MONKS"],X+"seen from BEHIND the BUDDHA, over his shoulder: he stands upright and still with the MONKS close behind and beside him, facing the gigantic wall of fire that rushes roaring toward them across the grass. Strong contrast of quiet figures and wild flames. The fire is still well in front of them."+FIRE+NB+CROWN),
(["BUDDHA","MONKS"],X+"BIRD'S-EYE VIEW from very high above: in the middle a wide perfectly ROUND patch of GREEN grass and living trees with the BUDDHA and the MONKS standing tiny in its centre; all around the edge of this circle the fire has just gone out and sinks into white steam and thin smoke; outside, black burnt land. NO flames inside the circle."+NB),
(["BUDDHA","MONKS"],"The MONKS in the foreground, full of wonder, join their palms and speak to one another, looking at the black burnt edge of the ground which ends sharply at the green grass just beside their feet; the BUDDHA stands a little way behind at the right, serene. Eye-level view."+SAFE+NB+CROWN),
(["BUDDHA","MONKS"],"CLOSE view, LOW ANGLE: the BUDDHA, standing, large at the left, one hand slightly lowered with the open palm toward the green earth, speaks to the MONKS, whose attentive faces are seen at the right. Clearing sky with last drifting smoke."+NB+CROWN),
(["ANANDA"],"Under a big leafy tree on the green grass ANANDA kneels and carefully smooths out an ORANGE outer robe folded in FOUR into a thick square seat on the ground. ONLY ANANDA, seen close from the side; soft light through the leaves."+NB),
(["BUDDHA","ANANDA","MONKS"],"The BUDDHA sits cross-legged on the folded orange robe under the big tree; ANANDA sits at his side and many MONKS sit round him in a half circle with joined palms, one MONK in front bowing forward to make a request. Wide HIGH three-quarter view."+SAFE+NB+CROWN),
# ── 과거 이야기 (14~27)
(["CHICK","PARENTS"],"Long ago in the same forest: in the nest the CHICK has just broken out of his egg, the two halves of a speckled eggshell lie beside him; the PARENTS bend over him from both sides. CLOSE view at the height of the grass, tender early-morning light."+NEST+REAL),
(["CHICK","PARENTS"],X+"seen from behind the nest rim: one PARENT has just landed with a small seed in the tip of the beak and puts it into the wide-open beak of the CHICK lying in the nest; the other PARENT comes walking through the grass with more food. Side light, dew. NO eggshells."+NEST+REAL),
(["CHICK"],"ONLY the CHICK, alone in the picture: he stretches out his tiny stubby featherless wings, but he cannot fly, and his weak little legs fold under him, so that he lies on his belly in the nest. EXTREME CLOSE view from slightly above. NO fire."+NEST+REAL),
([],"The forest fire comes: wide dramatic view of the dry forest in the hot season, the fire racing through high yellow grass and between tall trees toward the viewer, sparks whirling, the sky dark with smoke. NO people, NO animals, NO birds."+FIRE),
(["BIRDS"],"LOW ANGLE looking up between the trees: whole flocks of BIRDS burst out of their nests in the branches and flee crying across the smoky orange sky in one great diagonal, wings beating; the glow of the fire at the lower left. NO quail nest, NO people."+REAL),
(["CHICK","PARENTS"],"View from BEHIND the small CHICK in the nest in the foreground, who lies looking after his PARENTS: the two adult quails fly away low over the grass into the distance at the right, leaving him alone. Smoke and orange glow at the left."+NEST+REAL),
(["CHICK"],"The CHICK lies alone in the nest, small in the foreground, his neck stretched up, and looks at the immense wall of fire rolling toward him through the trees. Very LOW wide view from the side, the tiny bird against the giant flames, still some distance away."+FIRE+NEST+REAL),
(["CHICK"],X+"NOT the wall of fire: HIGH ANGLE looking straight DOWN from above into the nest: the CHICK in the middle, quite alone, looking up; around him only empty trampled grass, two small brown feathers left by his parents, drifting ash, long dark shadows with a red glow from one side."+NEST+REAL),
(["CHICK","BUDDHA"],"What the CHICK thinks of: he lies small in the nest at the bottom left, looking up; above him in the smoky sky, in a soft golden vision, several Buddhas of the distant past, each like the BUDDHA described, sit cross-legged in meditation at the foot of great trees, one behind another, fading into light."+REAL+" The crown of every Buddha's head is a smooth ROUNDED dome of tight black curls with NOTHING on top, no forehead mark."),
(["CHICK"],"CLOSE-UP portrait of the CHICK in profile, facing left, quiet and resolute, his clear dark eye shining, reflecting the fire as a small spark; everything else blurred, warm dark background. NO vision, NO Buddha."+REAL),
(["CHICK"],X+"seen from the FRONT at nest height: the CHICK lies upright on his belly in the nest, head raised, beak open, speaking, both tiny stubby wings spread out to the sides and his small feet showing; behind him the wall of flames now stands very near, framing him in light. He is unhurt, his down is NOT burning."+FIRE+NEST+REAL),
(["CHICK"],X+"from BEHIND the CHICK, very low: the flames directly in front of him bend BACKWARD away from the nest as if pushed by a strong wind, and a widening strip of unburnt GREEN grass opens between the nest and the fire. Dramatic diagonal, sparks flying away from him."+FIRE+NEST+REAL),
([],"A comparison image: a man's brown hand, only the hand and forearm visible, plunges a burning torch of twisted grass into the clear water of a clay basin; the flame goes out at once, hissing, a burst of white steam rising. Dark background, EXTREME CLOSE view."),
(["CHICK"],"Quiet after the fire: a wide view of a large round island of fresh GREEN grass and leafy trees in the middle of burnt BLACK land with thin smoke; in the foreground, inside the green, the CHICK sits peacefully in the nest in a clear beam of sunlight. Eye level near the ground, blue sky opening. NO flames."+NEST+REAL),
# ── 맺음 (28~31)
(["BUDDHA","MONKS"],"Back in the present: CLOSE three-quarter view of the BUDDHA sitting cross-legged on the folded orange robe under the big tree, one hand raised gently in teaching; a few MONKS seen from behind in the soft foreground."+SAFE+NB+CROWN),
(["MONKS"],"Faces of the listening MONKS, seated close together in rows on the green grass, seen from the FRONT in a diagonal: some with eyes closed in deep peace, some radiant with joy, palms joined, golden light falling on them. The BUDDHA is NOT visible."+NB),
(["BUDDHA","ANANDA","MONKS"],X+"wide LOW side view at sunset: the BUDDHA sits at the right under the big tree and explains who was who in the story, ANANDA and the MONKS sit before him at the left in profile; beyond them the green circle of grass and the dark burnt land under a red evening sky."+NB+CROWN),
]
if os.path.exists('redraw.py'):
    from redraw import R
    S=[(cs,R.get(i,sc)) for i,(cs,sc) in enumerate(S,1)]
n=len(S); P=[]
for i,(cs,sc) in enumerate(S,1):
    P.append(STY+header+"\n\nCharacters in this picture: "+"; ".join(f"{c} = {cast[c]}" for c in cs)+f"\n\nSCENE {i}/{n} — "+sc)
json.dump({"header":header,"cast":cast,"scenes":[f"{i} — {s[1]}" for i,s in enumerate(S,1)],"prompts":P},open('scenes.json','w'),ensure_ascii=False,indent=1)
json.dump({"C":cast,"S":S},open('/tmp/cs35.json','w'),ensure_ascii=False)
print(n)
