import cv2,json,os
from pr import K,E,sh
M="the young merchant with the RED turban wears a modern buttoned shirt with a collar opening by mistake. Remove this shirt completely: he is BARE-CHESTED with natural brown skin, with ONE plain unstitched WHITE cotton cloth with a thin green border draped over his left shoulder, and a thin gold necklace. He keeps the same red turban, the same green waist-sash, the same shoulder bag and the same white dhoti. No sleeves, no collar, no buttons."
CR="the men in the watching crowd"
P={
'026_17':"the modern grey METAL BUCKET in the hand of the man at the left, and any other metal bucket at the right. Replace each by a round brown CLAY POT with a rope handle. Change nothing else.",
'027_22':sh("the men in the street crowd","Do not change the drummer with the red turban. The women keep their saris."),
'028_13':sh(CR+" on both sides","Men who have a big shawl keep it, but with a bare chest under it. Do not change the brahmin and the white ox. The women keep their saris; children wear a simple cotton wrap."),
'028_14':sh(CR+" at the right","Men who have a big shawl keep it. Do not change the rich man in the purple cloth, the brahmin or the ox. The women keep their saris."),
'028_15':sh(CR+" at the left and right","Men who have a big shawl keep it. The small child wears only a cotton wrap. Do not change the ox and carts. The women keep their saris."),
'028_16':sh(CR+", near and far","Men who have a big shawl keep it, but with a bare chest under it. Do not change the brahmin and the rich man in the purple cloth. The women keep their saris."),
'028_24':sh(CR+" on both sides","Men who have a big shawl keep it, but with a bare chest under it. Do not change the brahmin and the white ox. The women keep their saris; children wear a simple cotton wrap."),
'028_25':sh(CR+" on both sides","Men who have a big shawl keep it, but with a bare chest under it. Do not change the brahmin and the white ox. The women keep their saris."),
'028_26':sh(CR+", near and far","Men who have a big shawl keep it, but with a bare chest under it. Do not change the brahmin, the rich man in the purple cloth and the ox. The women keep their saris."),
'030_03':sh("the turbaned man standing at the right in the street and the men behind him","Do not change the monks and the women."),
'030_10':"the black alms bowl standing on the mat on the veranda floor beside the small table. It must rest on a simple RING-SHAPED BOWL-STAND of woven cane, clearly visible under the bowl. Same bowl, same place.",
'030_15':sh("the white-bearded farmer, and the servant at the right edge who holds a box","ALSO the ribbon-tied box in the servant's hands becomes a plain round woven basket with fruit. Do not change the noble visitor with the white and gold clothes. The women keep their saris."),
'030_20':sh("the white-bearded farmer at the gate, the two drummers, and all the men among the guests, near and far","The men keep their coloured turbans; their shoulder cloths may be yellow, red or white. The boy at the gate is bare-chested. The women keep their saris."),
'030_21':sh("the small men standing near the house in the background","Do not change the two oxen. The women keep their saris."),
}
for n in(13,14,15,16,17,19,20,21,22):P[f'029_{n}']=M+(" ALSO the workmen wear no shirts: bare-chested with a short white dhoti." if n in(13,19,21) else "")+" Do not change the black ox."
if __name__=='__main__':
  assert sorted(P)==sorted(__import__('fix2lists').G2)
  O={}
  for k,t in P.items():
    O[k]=K+t+E;f=f'er/{k}.png' if os.path.exists(f'er/{k}.png') else f'base/{k}.png'
    cv2.imwrite(f'up/{k}.jpg',cv2.resize(cv2.imread(f),(1792,1008),interpolation=3),[1,86])
  json.dump(O,open('up/prompts2.json','w'));s=0;cur=['/home/claude/fix9/up/prompts2.json']
  for k in sorted(P):
    z=os.path.getsize(f'up/{k}.jpg')
    if s+z>3.6e6:print(json.dumps(cur));cur=[];s=0
    cur.append(f'/home/claude/fix9/up/{k}.jpg');s+=z
  print(json.dumps(cur))
