import json
D=json.load(open('/tmp/cs27.json'))
HALL=" The Dhamma hall of Jetavana: an open hall with brick pillars and a tiled roof, trees outside."
NOBOWL=" This is INSIDE THE MONASTERY, NOT an alms round: the monks have NO alms bowls — NO bowl in their hands, in front of them, beside them or on the ground."
CROWN=" The crown of the BUDDHA's head is a smooth ROUNDED dome of tight black curls with NOTHING on top of it."
STALL=" The royal elephant stable of Benares: thick wooden posts, a thatched roof, straw on the floor."
NOTSHED=" COMPLETELY DIFFERENT COMPOSITION from the earlier stable pictures — NOT the side view of the elephant standing under the shed with the stone trough in front and the brick wall behind;"
PAL=" The palace of Benares."
R={
6:(["BUDDHA","MONKS"],"COMPLETELY DIFFERENT COMPOSITION from the previous hall picture — NOT the wide view of the hall from the corner with the monks in a group: the BUDDHA is just entering the Dhamma hall, walking in through the pillars from the bright garden, one hand slightly raised as he asks what they are talking about; in the near foreground the backs and shaved heads of the seated MONKS, who turn round toward him and raise their joined palms. View from LOW inside the hall toward the entrance, warm backlight."+HALL+NOBOWL+CROWN),
10:(["DOG","ELEPHANT"],NOTSHED+" a CLOSE view from LOW on the straw floor: in the foreground the DOG, now well fed and glossy, eats rice from a heap on the straw; just behind him the huge front feet and the lowered trunk of the ELEPHANT, who is eating from the same heap at the same time — the two eating side by side as friends; the elephant's face looks down kindly from above. Warm golden light."+STALL),
14:(["ELEPHANT","KEEPERS"],NOTSHED+" a view from INSIDE the stall looking OUT past the elephant's head: a CLOSE view of the sad ELEPHANT's face in profile, eye half-closed, ears drooping, trunk hanging limp onto the untouched grass and rice; beyond him, in the bright doorway, two KEEPERS stand watching with worried faces, one holding a full bucket of water. Dim, grey, gloomy light inside."+STALL),
23:(["VILLAGER","DOG"],"COMPLETELY DIFFERENT COMPOSITION: in front of his thatched hut the VILLAGER kneels on one knee and UNTIES the rope from the DOG's neck, letting him go; the loose rope hangs in his hand and the dog is already turning away, FREE, about to run off; the villager looks uneasy, glancing over his shoulder toward the lane. Close three-quarter view from the side, afternoon light. A small village: thatched mud huts, a dusty lane, a well, palm trees."),
25:(["DOG","ELEPHANT"],NOTSHED+" a very CLOSE view of the ELEPHANT's great face from the FRONT, filling the picture: he has set the DOG on top of his head between the domes of his forehead, and big tears run down from his eyes; the dog sits up there pressing close, licking his forehead; the elephant's trunk curls up toward the dog with deep feeling. Warm emotional light, background soft and blurred."+STALL),
26:(["DOG","ELEPHANT"],NOTSHED+" a view from ABOVE, looking down from the roof beams: on the straw floor the DOG eats eagerly from a heap of rice, and the ELEPHANT stands over him, his trunk resting gently on the floor beside the dog, waiting and NOT eating yet; a second heap of food lies untouched near the elephant. Golden afternoon light slanting in."+STALL),
27:(["KING","MINISTER","COURT"],"COMPLETELY DIFFERENT COMPOSITION from the other palace pictures — NOT the throne on the left with pillars and the archway on the right: on an open palace terrace under the sky, the KING stands and, smiling with delight, places a rich gold necklace around the neck of the MINISTER, who bows his head; COURT attendants behind hold trays of gold and fine cloth; in the distance below, the elephant stables. View from LOW on the terrace steps, bright evening light."+PAL),
}
out=[[k,v] for k,v in R.items()]
json.dump(out,open('/tmp/r27.json','w'),ensure_ascii=False)
print(json.dumps(out,ensure_ascii=False))
