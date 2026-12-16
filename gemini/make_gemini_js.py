# 제미나이 페이지에 붙여 넣을 도우미 한 덩어리(gemini/all.js)를 만든다.
# 사용: python3 gemini/make_gemini_js.py  → gemini/all.js
import json,re,os
D=os.path.dirname(os.path.abspath(__file__)); J=os.path.dirname(D)
src=open(os.path.join(J,'011-lakkhana/make.py'),encoding='utf-8').read()
def grab(name):
    v=re.search(r'^'+name+r'="(.*)"$',src,re.M).group(1)
    return v.encode().decode('unicode_escape').encode('latin1').decode('utf-8')
STY=grab('STY').replace(" No logos, no watermark, no sparkle symbol.","")
H=grab('header').replace(" No logos, no watermark, no sparkle symbol.","")
assert 'watermark' not in STY+H and 'sparkle' not in STY+H
build="""
// 인물표 C={이름:설명}, 장면 S=[[[인물...],'장면 문장'],...] 로 프롬프트를 만들어 localStorage[key]에 넣는다.
window.__build=(key,C,S)=>{const N=S.length;const P=S.map(([cs,sc],i)=>window.__STY+window.__H+'\\n\\nCharacters in this picture: '+cs.map(c=>c+' = '+C[c]).join('; ')+'\\n\\nSCENE '+(i+1)+'/'+N+' — '+sc);localStorage.setItem(key,JSON.stringify(P));window.__KEY=key;return P.length;};
// 다시 그리기용: 장면 번호 n과 문장을 주면 그 프롬프트 하나를 만든다(N=전체 장 수).
window.__one=(C,cs,n,N,sc)=>window.__STY+window.__H+'\\n\\nCharacters in this picture: '+cs.map(c=>c+' = '+C[c]).join('; ')+'\\n\\nSCENE '+n+'/'+N+' — '+sc;
window.__setMode=async(name)=>{document.querySelector('[aria-label^="모드 선택"]').click();await new Promise(z=>setTimeout(z,1500));const it=[...document.querySelectorAll('[role=menuitemradio]')].find(e=>e.innerText.includes(name));it&&it.click();await new Promise(z=>setTimeout(z,1500));return document.querySelector('[aria-label^="모드 선택"]')?.innerText;};
"""
out="// === 새로 그린 자따까 — 제미나이 도우미 (all.js, 자동 생성) ===\n"
out+="window.__STY="+json.dumps(STY,ensure_ascii=False)+";\nwindow.__H="+json.dumps(H,ensure_ascii=False)+";\n"
for f in ['helpers.js','helpers_extra.js']:
    t=open(os.path.join(J,f),encoding='utf-8').read().replace("window.__KEY='__KEYNAME__';","window.__KEY=window.__KEY||'';")
    out+=t+"\n"
out+=open(os.path.join(D,'zip.js'),encoding='utf-8').read()+build+open(os.path.join(D,'ui2026.js'),encoding='utf-8').read()+"\n'helpers ok';\n"
open(os.path.join(D,'all.js'),'w',encoding='utf-8').write(out); print(len(out))
