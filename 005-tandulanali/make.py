import json
header="🎨 Draw a new illustration now (image output only). This is a NEW story with NEW characters. Same art style as the earlier pictures in this chat: hand-drawn ink outlines, light cross-hatching, soft watercolor washes, warm colors, textured paper, 16:9 landscape. DYNAMIC CINEMATIC composition: dramatic camera angle, strong diagonals, movement, dramatic light; dignified and serious, no comic effects, no speed lines. Absolutely no text, letters, numbers or speech bubbles. Keep all faces away from the picture edges and out of the bottom fifth of the picture. Ancient India only."
cast={
"BUDDHA":"the Buddha (a low ROUNDED usnisa covered with the same tight black curls and NOTHING on top of it — NO pointed tip, NO flame, NO jewel, NO knob or finial on the crown; black tightly curled hair, calm face, orange Theravada robe with right shoulder bare, no forehead mark, soft halo)",
"DABBA":"Dabba, the steward monk (about 30, tall, slender, serene composed face, shaved bare head, orange Theravada robe with right shoulder bare, no forehead mark)",
"UDAYI":"Udayi, a clumsy monk (about 40, heavy-set, round fleshy face, bushy eyebrows, slightly bulging eyes, shaved bare head, orange Theravada robe with right shoulder bare, no forehead mark)",
"ANANDA":"Ananda (about 35, gentle kind face, shaved bare head, orange Theravada robe with right shoulder bare, no forehead mark)",
"MONKS":"other monks (shaved bare heads, orange Theravada robes, right shoulder bare, no forehead marks)",
"NOVICES":"young novices (boys about 10-14, shaved heads, orange robes)",
"KING":"King Brahmadatta (about 45, plump, greedy narrow eyes, curled moustache, tall golden crown, heavy gold necklaces, purple and gold royal robes)",
"VALUER":"the royal valuer, the Bodhisatta (about 40, wise calm face, neat short black beard, white turban, white clothes, DARK GREEN shawl; an ordinary man, no halo)",
"FOOL":"the foolish country man (about 40, heavy-set, dull vacant face, bushy eyebrows, slightly bulging eyes, messy hair, coarse brown cloth; later given fine clothes that do not suit him)",
"DEALER":"the horse-dealer from the north (about 45, tall, weathered face, long beard, red turban, fur-trimmed long coat, leather boots)",
"MINISTERS":"court ministers (men in white turbans and fine robes with colored sashes)",
}
S=[
(["DABBA","MONKS"],"Jetavana monastery at dawn. In the open ticket-hall, the steward monk DABBA calmly hands out small wooden meal-tickets from a woven basket to a line of MONKS. HIGH ANGLE, soft morning light."),
(["UDAYI","DABBA","MONKS"],"The ticket-hall. UDAYI, holding a ticket for poor rice, shouts angrily and waves his arms, making a commotion; DABBA stays calm; other MONKS turn in surprise. Strong diagonal."),
(["UDAYI","MONKS"],"The ticket-hall. The MONKS hand the basket of meal-tickets to UDAYI, telling him to do it himself; UDAYI takes it with a proud, satisfied face."),
(["UDAYI"],"CLOSE-UP: UDAYI stares in confusion at two bowls of rice, one fine and one coarse, unable to tell which is which, holding a fistful of tickets."),
(["UDAYI","MONKS"],"The monastery courtyard. UDAYI scratches marks with a stick on the wall and on the ground to show where each group of monks should stand, though fewer and more MONKS come each day and the marks no longer match. HIGH ANGLE."),
(["UDAYI","MONKS"],"The ticket-hall. Senior MONKS patiently explain to UDAYI which groups should get the best rice; UDAYI stubbornly points at his scratched marks on the wall, refusing to listen."),
(["NOVICES","UDAYI","MONKS"],"The ticket-hall in uproar. The young NOVICES push UDAYI out of the hall, shouting that he is not fit for the job; MONKS look on; tickets scatter on the floor. DYNAMIC LOW ANGLE."),
(["BUDDHA","ANANDA"],"The Buddha's fragrant hut nearby. The BUDDHA, hearing the noise, turns to ANANDA, who bows and explains what is happening. Calm, warm light."),
(["VALUER"],"Long ago in Baranasi, the royal treasury courtyard. The wise VALUER carefully examines a fine elephant, horses and a tray of jewels, and pays the owners a fair price in coins; the owners are pleased."),
(["KING"],"A palace balcony. The greedy KING, frowning, looks down from his window at coins flowing out of the treasury, thinking that the fair valuer will empty his treasure. LOW ANGLE."),
(["KING","FOOL"],"From the palace window the KING spots the dull, greedy FOOL walking across the palace courtyard below, and beckons to him with a sly smile. HIGH ANGLE from the window over the king's shoulder."),
(["KING","FOOL","VALUER"],"The throne hall. The KING appoints the FOOL as the new royal valuer, giving him a fine shawl of office; the FOOL grins stupidly; the wise VALUER, set aside, watches quietly from the side."),
(["FOOL"],"The treasury courtyard. The FOOL, now valuer, waves his hand carelessly, setting absurd prices at whim for a merchant's goods; the merchant is dismayed."),
(["DEALER"],"The road into Baranasi. The horse-dealer from the north arrives leading a great herd of five hundred fine horses, dust rising, city walls ahead. Wide dynamic view."),
(["FOOL","DEALER"],"The royal stables. The FOOL values the whole herd of horses at a single small measure of rice; a servant hands the stunned DEALER one small measuring pot of rice while the horses are led away into the stables."),
(["DEALER","VALUER"],"The wise VALUER's house. The troubled DEALER asks for advice; the VALUER, seated, calmly explains a plan, one finger raised."),
(["DEALER","FOOL"],"A quiet lane. The DEALER secretly gives the FOOL a heavy purse as a bribe and whispers to him; the FOOL greedily accepts, nodding."),
(["KING","FOOL","DEALER","VALUER","MINISTERS"],"The great throne hall full of MINISTERS. The DEALER bows before the KING and asks him to have the FOOL tell the value of the measure of rice; the wise VALUER stands among the courtiers. Grand perspective."),
(["FOOL","KING","MINISTERS"],"The throne hall. The FOOL, holding up the small measure of rice, proudly declares that it is worth the whole city of Baranasi, inside and outside the walls; the KING stares in disbelief. LOW ANGLE on the fool."),
(["MINISTERS","KING","FOOL"],"The throne hall. The MINISTERS clap their hands and laugh openly, mockingly praising the valuer's great wisdom; the KING, red-faced with shame, covers his face; the FOOL looks around bewildered. Dynamic diagonal."),
(["MINISTERS","KING","FOOL","VALUER"],"The throne hall. One of the MINISTERS steps forward and, with a mocking smile, recites a verse to the king about the measure of rice, while the other ministers laugh; the KING sits deeply ashamed; the FOOL stands holding the small pot of rice; the wise VALUER stands quietly at the side, not laughing. Warm side light."),
(["KING","VALUER","FOOL"],"The throne hall. The ashamed KING drives the FOOL out of the hall and gives the shawl of office back to the wise VALUER, who bows. Strong diagonal composition."),
(["BUDDHA","UDAYI","MONKS"],"Back at Jetavana. The BUDDHA, seated, finishes the story and explains it to the gathered MONKS; UDAYI sits among them with his head lowered. Peaceful conclusion, soft light."),
]
n=len(S); P=[]
for i,(cs,sc) in enumerate(S,1):
    P.append(header+"\n\nCharacters in this picture: "+"; ".join(f"{c} = {cast[c]}" for c in cs)+f"\n\nSCENE {i}/{n} — "+sc)
json.dump({"header":header,"cast":cast,"scenes":[f"{i} — {s[1]}" for i,s in enumerate(S,1)],"prompts":P},open('scenes.json','w'),ensure_ascii=False,indent=1)
js="window.__H="+json.dumps(header,ensure_ascii=False)+";window.__C="+json.dumps(cast,ensure_ascii=False)+";window.__S="+json.dumps([[c,s] for c,s in S],ensure_ascii=False)+";const P=window.__S.map(([cs,sc],i)=>window.__H+'\\n\\nCharacters in this picture: '+cs.map(c=>c+' = '+window.__C[c]).join('; ')+'\\n\\nSCENE '+(i+1)+'/'+window.__S.length+' — '+sc);localStorage.setItem('__s5',JSON.stringify(P));"
open('/tmp/p5.js','w').write(js+open('/home/claude/jataka_new/helpers.js').read().replace('__KEYNAME__','__s5')+"[P.length, document.querySelector('button[aria-label^=\"모드 선택\"]')?.getAttribute('aria-label'), window.__run(1,%d)]"%n)
print(n)
