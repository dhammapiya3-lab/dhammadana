// 제미나이 새 채팅(https://gemini.google.com/app)을 열고 이 파일 전체를 javascript_tool 로 실행.
// 순서: file_upload(첫 번째 파일 칸, 그림들) → await __goN(쪽 설명, 머리말)+' '+await __w(28000) → 필요하면 await __w(38000)
// 받기: __KS=[대답 차례대로 이름, 안 받을 것은 null]; __g(); 끝나면(__glog 에 DONE) await __dl('이름.zip')
// 요청마다 IMG 와 개수를 보고 쪽이 밀리지 않았는지 확인. 한 번 호출은 45초를 넘기지 말 것.
window.__caps={};
if(!window.__origFetch){window.__origFetch=window.fetch;window.fetch=async(...a)=>{const r=await window.__origFetch(...a);try{const u=(a[0]&&a[0].url)||String(a[0]);if(/rd-gg/.test(u)&&window.__curKey){r.clone().blob().then(b=>{if(b.size>100000)window.__caps[window.__curKey]=b;});}}catch(e){}return r;};}
window.__ED=()=>document.querySelector('[data-test-id=prompt-input]');
window.__UQ=()=>[...document.querySelectorAll('[data-test-id=user-query]')];
window.__MR=()=>[...document.querySelectorAll('[data-testid=model-response],[data-test-id=model-response]')];
window.__busy=()=>!!document.querySelector('button[aria-label="대답 생성 중지"]');
window.__chk=()=>__UQ().length+'/'+__MR().length;
const LIKE=`the same man, painted in the style of the page:
- tall skull with high domed crown and very high bare forehead; straight, low brows close to the eyes; small, narrow, deep-set eyes under heavy lids, steady look;
- straight strong nose, BROAD and fleshy at the base; long upper lip; WIDE straight firmly closed mouth, corners slightly down, fuller lower lip;
- flat firm cheeks, BROAD strong jaw, wide rounded chin, not gaunt; large ears standing out, SHORT NATURAL EARLOBES.
NOT a generic monk, NOT a smooth doll-like or Buddha-like face.
`;
const RULES=`HANDS: Theravāda monks do not make mudras: no fingertip circle, no raised palm, no arm reaching down over the knee, no symbolic gesture, for anyone in the picture. Hands rest naturally as described below.
ROBES: EVERY Burmese monk in the picture wears exactly the same robe colour: DEEP DARK MAROON, a dark brownish wine red, folds nearly brown-black. NOT mauve, NOT lilac, NOT pink, NOT purple. Heads completely shaved, no mark on the forehead. Nuns in pink stay in PINK with the right shoulder and arm covered by a pink long-sleeved blouse; lay people in white stay in WHITE.
KEEP EXACTLY: the Burmese temple-mural style of the page with its ink outlines, mineral colours and fine detail; its framing, border, background, sky, clouds, rocks, trees, lay people, text panels, and every figure's position and size. Other monks keep their own different faces. No new lettering or objects.

THIS PAGE: `;
// ① 젊은 시절(안경 없음): 올릴 그림 = photo/face_young.jpg, 그 쪽, youth.jpg
window.H_YOUNG=`Three images are attached to THIS message. Image 1: photograph of the Venerable Mahāsi Sayādaw in his thirties. Image 2: a page of a respectful illustrated biography, about his EARLY YOUTH. Image 3: three APPROVED portraits of him as a youth from this same book. REPLACE the face of the Sayādaw in Image 2 with THIS youth's face, clearly recognisable even at small size. Redraw Image 2 (image output only, 16:9, same framing). Ignore the ages in all earlier pictures of this chat.

AGE COMES FIRST: here he is a YOUTH OF TWENTY, some fifteen years younger than in Image 1: smooth, full, unlined cheeks; NO crease from nose to mouth, NO forehead lines, NO bags under the eyes, NO hollows; clear bright eyes; slender young body; warm brown even complexion.

ALSO IMPORTANT — A TRUE PORTRAIT LIKENESS, `+LIKE+`NO GLASSES on this page: remove them; his eyes and brows are bare.
`+RULES;
// ② 서른 후반~마흔(안경 없음, 4·5편): ①에서 나이만 바꿈
window.H_FORTY=H_YOUNG.replace('about his EARLY YOUTH','about his life').replace(/AGE COMES FIRST: here he is a YOUTH OF TWENTY, some fifteen years younger than in Image 1:/,'AGE: here he is a vigorous man in his THIRTIES, just as in Image 1, a man in his prime, never an old man:').replace("THIS youth's face","THIS man's face");
// ③ 6편부터(안경): 올릴 그림 = photo/face_young.jpg, photo/face_old.jpg, approved.jpg, 그 쪽
window.H_GLASSES=`Four images are attached to THIS message. Image 1: photograph of the Venerable Mahāsi Sayādaw as a younger man. Image 2: photograph of the same man in old age. Image 3: an APPROVED PAINTING of him, the model for his face, glasses and robe colour. Image 4: a page of a respectful illustrated biography of him. Redraw Image 4 (image output only, 16:9, same framing).

MOST IMPORTANT — A TRUE PORTRAIT LIKENESS, `+LIKE+`GLASSES: heavy solid BLACK full frame, black lower rims too (take them off only when he meditates with eyes closed).
`+RULES;
// ④ 다른 스님만 나오는 쪽: 올릴 그림 = approved.jpg, 그 쪽
window.H_OTHERS=`Two images are attached to THIS message. Image 1: an APPROVED PAINTING, the model for the robe colour only. Image 2: a page of a respectful illustrated biography. Redraw Image 2 (image output only, 16:9, same framing). The monks in Image 2 are other monks, NOT the man in Image 1: keep their own faces, no glasses.
`+RULES;
// ⑤ 부분만 고치기: 인물 둘레만 16:9 로 잘라 1600×900 으로 키운 그림 한 장
window.H_DETAIL='One image is attached to THIS message: a detail of a Burmese temple-mural style painting. Redraw it (image output only, 16:9) with exactly the same framing, background, colours, lines, lettering and figure sizes, changing ONLY this: ';
// ⑥ 스물일곱 살(4편, 안경 없음): 올릴 그림 = photo/face_young.jpg, 그 쪽, youth.jpg — 4편에서 한 번에 잘 나옴
window.H_27=H_YOUNG.replace('about his EARLY YOUTH','about his life as a young monk in 1931').replace("THIS youth's face","THIS man's face").replace('here he is a YOUTH OF TWENTY, some fifteen years younger than in Image 1: smooth, full, unlined cheeks','here he is a YOUNG MAN OF TWENTY-SEVEN, younger than in Image 1: smooth, firm, unlined cheeks');
// ⑦ 부분 그림에서 사야도 얼굴·안경만 바꾸기: 올릴 그림 = approved.jpg, 부분 그림
window.H_DGL='Two images are attached to THIS message. Image 1: an APPROVED PAINTING of the Venerable Mahāsi Sayādaw, the model for his face and glasses. Image 2: a detail of a Burmese temple-mural style painting. Redraw Image 2 (image output only, 16:9) with exactly the same framing, background, colours, lines, lettering and figure sizes, changing ONLY this: ';
// 스리랑카 스님 가사(운영자가 준 사진의 색): "SRI LANKAN monks: bright saffron ORANGE-RED usual in Sri Lanka, a warm vivid vermilion orange (about #D9501E) with deeper red-orange folds"
// 두 어깨를 덮는 가사: 말만으로는 소매 달린 옷이 되기 쉬움 → model/robe.jpg 를 함께 올리고 "ONE single large unsewn cloth ... NO sleeves, NO cuffs, NO collar"
// ⑧ 나이별(28·33·37살, 안경 없음): 올릴 그림 = photo/face_young.jpg, 그 쪽, youth.jpg — H_27 의 나이만 바꿈
window.H_AGE=(age,about)=>H_27.replace('YOUNG MAN OF TWENTY-SEVEN','YOUNG MAN OF '+age).replace('his life as a young monk in 1931',about);
// ⑨ 재가자만 나오는 쪽: 그 쪽 한 장만 올리고 "Redraw it ... There are no monks here ... REDRAW THEIR HANDS" + RULES
// ⑩ 안경 쓴 30~40대(6~9편): approved.jpg 로 그리면 얼굴이 늙게 나옴 → 먼저 그 쪽을 그린 뒤, 얼굴 둘레만 16:9 로 잘라 아래 프롬프트로 얼굴만 젊게 (올릴 그림 = face_young.jpg, 부분 그림, youth.jpg). 아주 잘됨.
window.YF=(age)=>`Three images are attached to THIS message. Image 1: photograph of the Venerable Mahāsi Sayādaw in his thirties. Image 2: a detail of a Burmese temple-mural style painting of him. Image 3: three approved portraits of him when young. Redraw Image 2 (image output only, 16:9) with exactly the same framing, background, colours, ink lines, robe, head size, head position and angle, changing ONLY his FACE: it is painted far too old. Here he is a MAN OF ${age}: take the face from Image 1, smooth firm unlined skin, NO creases from nose to mouth, NO forehead lines, NO bags under the eyes, NO sagging cheeks or jaw, warm brown even complexion, like Image 3 but a few years more mature. Broad strong jaw, broad nose, wide firm mouth. KEEP the heavy solid black-framed glasses. Natural short earlobes. `;
window.__put=async(t)=>{const ed=__ED();ed.focus();document.execCommand('selectAll');await new Promise(z=>setTimeout(z,200));document.execCommand('insertText',false,t);await new Promise(z=>setTimeout(z,800));return ed.innerText.length;};
window.__goN=async(t,H)=>{await new Promise(z=>setTimeout(z,4000));const nq=__UQ().length;window.__nr=__MR().length;const n=await __put(H+t);for(let k=0;k<8;k++){const b=document.querySelector('button[aria-label="메시지 보내기"]');b&&b.click();await new Promise(z=>setTimeout(z,2000));if(__UQ().length>nq)return 'sent '+n;}return 'NOT SENT '+n;};
window.__w=async(ms)=>{const t0=Date.now();while(Date.now()-t0<ms){await new Promise(z=>setTimeout(z,2000));const rs=__MR();if(rs.length>window.__nr){const r=rs[rs.length-1];if([...r.querySelectorAll('img')].some(i=>i.naturalWidth>300)&&!__busy())return 'IMG '+rs.length;const tx=r.innerText.trim();if(!__busy()&&tx.length>40&&!r.querySelector('[data-testid=image-media-container]'))return 'TEXT '+tx.slice(0,300);}}return 'waiting';};
window.__g=async()=>{window.__glog=[];const rs=__MR();for(let i=0;i<__KS.length;i++){const key=__KS[i];if(!key||__caps[key]||!rs[i])continue;const c=rs[i].querySelector('[data-testid=image-media-container]');if(!c)continue;for(let tr=0;tr<3&&!__caps[key];tr++){document.body.dispatchEvent(new KeyboardEvent('keydown',{key:'Escape',bubbles:true}));await new Promise(z=>setTimeout(z,600));c.scrollIntoView({block:'center'});await new Promise(z=>setTimeout(z,1200));const b=c.querySelector('button[aria-label="옵션 더보기"]');if(!b){__glog.push('nob');continue;}b.click();let it=null;for(let k=0;k<10&&!it;k++){await new Promise(z=>setTimeout(z,400));it=[...document.querySelectorAll('[role=menuitem]')].find(e=>/다운로드/.test(e.innerText));}if(!it)continue;window.__curKey=key;it.click();for(let k=0;k<40&&!__caps[key];k++)await new Promise(z=>setTimeout(z,1000));await new Promise(z=>setTimeout(z,3000));}__glog.push(key+':'+(__caps[key]?.size||'none'));}__glog.push('DONE');};
window.__dl=async(name)=>{const T=(()=>{const t=new Uint32Array(256);for(let n=0;n<256;n++){let c=n;for(let k=0;k<8;k++)c=c&1?0xEDB88320^(c>>>1):c>>>1;t[n]=c>>>0;}return t;})();const crcf=u=>{let c=0xFFFFFFFF;for(let i=0;i<u.length;i++)c=T[(c^u[i])&255]^(c>>>8);return(c^0xFFFFFFFF)>>>0;};const jpg=async b=>{const m=await createImageBitmap(b);const v=new OffscreenCanvas(m.width,m.height);v.getContext('2d').drawImage(m,0,0);return await v.convertToBlob({type:'image/jpeg',quality:.95});};const parts=[],cen=[];let off=0;const enc=new TextEncoder(),ks=Object.keys(__caps);for(const k of ks){const d=new Uint8Array(await(await jpg(__caps[k])).arrayBuffer()),nm=enc.encode(k+'.jpg'),cr=crcf(d);const h=new DataView(new ArrayBuffer(30));h.setUint32(0,0x04034b50,true);h.setUint16(4,20,true);h.setUint32(14,cr,true);h.setUint32(18,d.length,true);h.setUint32(22,d.length,true);h.setUint16(26,nm.length,true);parts.push(h.buffer,nm,d);const c=new DataView(new ArrayBuffer(46));c.setUint32(0,0x02014b50,true);c.setUint16(4,20,true);c.setUint16(6,20,true);c.setUint32(16,cr,true);c.setUint32(20,d.length,true);c.setUint32(24,d.length,true);c.setUint16(28,nm.length,true);c.setUint32(42,off,true);cen.push(c.buffer,nm);off+=30+nm.length+d.length;}let cs=0;for(const x of cen)cs+=x.byteLength;const e=new DataView(new ArrayBuffer(22));e.setUint32(0,0x06054b50,true);e.setUint16(8,ks.length,true);e.setUint16(10,ks.length,true);e.setUint32(12,cs,true);e.setUint32(16,off,true);const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([...parts,...cen,e.buffer],{type:'application/zip'}));a.download=name;document.body.appendChild(a);a.click();a.remove();return ks.join()+' '+off;};
'ok'
// ⑪ ★ 7~9편에서 쓴 가장 좋은 방법(2027-01-02): 올릴 그림 = photo/face_young.jpg, model/gl37.jpg, 그 쪽. 젊은 얼굴과 안경이 한 번에 나옴. 나이는 영어로(예: H_G('FORTY'))
window.H_G=(age)=>`Three images are attached to THIS message. Image 1: photograph of the Venerable Mahāsi Sayādaw in his thirties. Image 2: an APPROVED PAINTING of him from this same book, the model for his face, age, glasses and robe colour. Image 3: a page of a respectful illustrated biography of him. Redraw Image 3 (image output only, 16:9, same framing). REPLACE the face of the Sayādaw in Image 3 with the face of Image 2, clearly recognisable even at small size.

AGE: here he is a MAN OF ${age}: smooth firm unlined skin, NO creases from nose to mouth, NO forehead lines, NO bags under the eyes, NO sagging cheeks; warm brown even complexion. Never an old man.

LIKENESS: `+LIKE+`GLASSES: heavy solid BLACK full frame, black lower rims too (taken off only when he meditates with eyes closed).
`+RULES;
// 귓불이 길고 살빛이 창백한 쪽(8편)은 쪽 설명 끝에 EAR 를 붙임
window.EAR=" The page shows him with LONG HANGING BUDDHA EARLOBES and very pale skin: change both. His ears end in SHORT natural lobes at the height of his nostrils, nothing hangs below; his skin is warm light brown. No glow or halo.";
// ⑫ 얼굴만 젊게(작은 얼굴은 꼭 한 번 더): 올릴 그림 = face_young.jpg, gl37.jpg, 부분 그림. 명상하는 쪽은 .replace('Heavy solid black-framed glasses as in Image 2.','He MEDITATES: EYES CLOSED, and NO GLASSES here.')
window.YF2=(age)=>`Three images are attached to THIS message. Image 1: photograph of the Venerable Mahāsi Sayādaw in his thirties. Image 2: an approved painted portrait of him. Image 3: a detail of a Burmese temple-mural style painting of him. Redraw Image 3 (image output only, 16:9) with exactly the same framing, background, colours, ink lines, robe, head size, head position and angle, changing ONLY his FACE. Here he is a MAN OF ${age}: take the face from Images 1 and 2, smooth firm unlined skin, NO creases from nose to mouth, NO forehead lines, NO bags under the eyes, NO sagging cheeks or jaw, warm brown even complexion. Broad strong jaw, broad nose, wide firm mouth. Heavy solid black-framed glasses as in Image 2. Natural short earlobes. `;

// ⑬ 가사 모양·색만 고치기(10편, 아주 잘됨): 올릴 그림 = model/robe.jpg, 그 쪽(또는 부분). "두 어깨를 덮게" 또는 "색만 짙은 자주로"
window.H_ROBE="Two images are attached to THIS message. Image 1: an APPROVED PAINTING, the model ONLY for how the robe is worn and for its colour. Image 2: a Burmese temple-mural style painting. Redraw Image 2 (image output only, 16:9) with exactly the same framing, border, background, colours, lines, lettering, faces, glasses, heads, positions and figure sizes, changing ONLY this: ";
