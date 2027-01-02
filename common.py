# 새 이야기 make.py 가 함께 쓰는 것(2027-01-02, 39번부터).  본보기: make_template.py
#   from common import *   →  cast={...}; S=[...]; save('NNN-이름',cast,S)
# save 는 인물표·장면 글을 먼저 살펴(check) 고칠 곳이 있으면 멈춘다. 까닭이 있어 그대로 둘 때만 save(...,ok=['낱말']).
# 이미 만든 이야기의 글만 살피기:  python3 common.py 031-kulavaka
import json,re,os,sys
J=os.path.dirname(os.path.abspath(__file__))
def _js(name):
    for l in open(J+'/gemini/page.js',encoding='utf-8'):
        if l.startswith('window.'+name+'='): return json.loads(l[len('window.'+name+'='):].rstrip().rstrip(';'))
STY,header,RULES=_js('__STY'),_js('__H'),_js('__RULES')
BUDDHA="the Buddha (Indian face, brown skin, NOT East Asian; a low ROUNDED usnisa covered with the same tight black curls and NOTHING on top of it — NO pointed tip, NO flame, NO jewel, NO knob or finial on the crown; black tightly curled hair, calm face, long plain BARE earlobes of skin colour with NO earrings and NO holes, orange Theravada robe with right shoulder bare, no forehead mark, soft halo)"
MONKS="monks (shaved bare heads, clean-shaven, Indian faces with DARK BROWN skin, large deep-set eyes and long high-bridged noses, NOT East Asian, all in the SAME plain ORANGE Theravada robes, right shoulder bare, no forehead marks, NO halo)"
WORKERS="working men (Indian, brown skin, BARE-CHESTED, one unstitched cloth over a shoulder, white or brown dhotis, simple cloth turbans)"
GUARDS="the king's guards (Indian, brown skin, white cotton turbans, a white cloth wrapped round the chest, a red sash, white dhotis, spears and round leather shields; NO metal on head or body)"
NOBOWL=" This is INSIDE THE MONASTERY, NOT an alms round: NO alms bowl anywhere, NOT in anyone's hands, NOT on the ground."
STAND=" The alms bowl rests on a simple ring-shaped bowl-stand, NEVER on the bare ground."
REAL=" The animals are natural, realistic animals at their true sizes: NOT cartoon, NO human expression, NO clothes."
X="COMPLETELY DIFFERENT COMPOSITION — "
BAD={r'shirts?|t-shirts?|tunics?|vests?|waistcoats?|jackets?|trousers|pants|shorts|buttons?':'꿰맨 옷 → 어깨에 걸친 천과 도티(draped unstitched cloth, dhoti)',
 r'armou?r|helmets?|chain ?mail|breastplates?':'쇠 갑옷·투구 → 흰 터번, 가슴에 두른 천, 가죽 방패',
 r'lanterns?|glass':'유리·등롱 → open clay/brass oil-lamp',
 r'umbrellas?':'우산 → palm-leaf parasol, 왕은 white royal parasol',
 r'ribbons?|gift box(?:es)?':'리본·상자 → basket, cloth bundle',
 r'buckets?|padlocks?':'쇠 양동이·자물쇠 → clay jar, 없앰',
 r'books?|scrolls?|paper':'종이·책 → long narrow palm leaves',
 r'bindi|tilaka?|sindoor|caste mark|forehead jewel':'이마 표시 → 없앰',
 r'watermark|sparkles?':'이 낱말을 쓰면 오히려 그려 넣음 → 뺌'}
def check(cast,S,ok=()):
    out=[]
    texts=[('인물표 '+k,v) for k,v in cast.items()]+[('장면 %d'%i,s[1]) for i,s in enumerate(S,1)]
    for w,t in texts:
        for pat,msg in BAD.items():
            for m in re.finditer(r'\b(?:'+pat+r')\b',t,re.I):
                if re.search(r"\b(?:NO|NOT|without|never)\b[^.,;:)]*$",t[:m.start()],re.I) or m.group().lower() in ok: continue
                out.append(f'{w}: "{m.group()}" — {msg}')
    for k,v in cast.items():
        if re.search(r'\b(?:guards?|soldiers?|army|armies|gate-?keepers?)\b',v,re.I) and not re.search(r'turban|head-?cloth',v,re.I) and k not in ok:
            out.append(f'인물표 {k}: 병사·문지기의 옷차림이 없음 — GUARDS 본보기처럼 적기')
        if re.search(r'\b(?:work(?:ers|men)|farmers?|servants?|porters?|labourers?|villagers|carters?|boat(?:man|men))\b',v,re.I) and not re.search(r'bare-?chest|upper cloth|shoulder|sari|loin-?cloth',v,re.I) and k not in ok:
            out.append(f'인물표 {k}: 일꾼·마을 사람의 윗옷이 없음 — WORKERS 본보기처럼 적기')
    for i,(cs,sc) in enumerate(S,1):
        for c in cs:
            if c not in cast: out.append(f'장면 {i}: 인물표에 없는 이름 {c}')
        if 'sail' in sc.lower() and not re.search(r'one (?:square )?(?:mast|sail)|single',sc,re.I): out.append(f'장면 {i}: 돛배는 ONE mast, ONE square sail 을 적기')
        if re.search(r'monaster|jetavana|dhamma hall',sc,re.I) and not re.search(r'bowl',sc,re.I): out.append(f'장면 {i}: 승원 장면 — 발우를 적지 않음. 탁발이 아니면 NOBOWL 붙이기')
    return out
def prompts(cast,S):
    n=len(S); return [STY+header+"\n\nCharacters in this picture: "+"; ".join(f"{c} = {cast[c]}" for c in cs)+f"\n\nSCENE {i}/{n} — "+sc+"\n\n"+RULES for i,(cs,sc) in enumerate(S,1)]
def save(name,cast,S,ok=()):
    bad=check(cast,S,ok)
    if bad: print('\n'.join(bad)); sys.exit(f'고칠 곳 {len(bad)}곳 — 고친 다음 다시 돌리기(까닭이 있으면 ok=[...])')
    json.dump({"header":header,"rules":RULES,"cast":cast,"scenes":[f"{i} — {s[1]}" for i,s in enumerate(S,1)],"prompts":prompts(cast,S)},open(f'{J}/{name}/scenes.json','w'),ensure_ascii=False,indent=1)
    json.dump({"C":cast,"S":S},open('/tmp/cs%s.json'%name[:3].lstrip('0'),'w'),ensure_ascii=False); print(len(S),'장, 글 검사 통과')
if __name__=='__main__':
    for d in sys.argv[1:]:
        j=json.load(open(f'{J}/{d}/scenes.json')); S=[]
        for p in j['prompts']:
            a,b=p.split('\n\nSCENE ',1); cs=[c for c in j['cast'] if c+' = ' in a]; S.append((cs,b.split(' — ',1)[1].replace('\n\n'+j.get('rules','~'),'')))
        r=check(j['cast'],S); print(f'== {d}: {len(r)}곳'); print('\n'.join(r))
