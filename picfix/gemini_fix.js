// 제미나이에서 그림을 하나씩 새 대화로 고쳐 받기 (2026-12-28). page.js 를 먼저 넣은 뒤 이 파일 내용을 javascript_tool 로 실행.
window.__F=window.__F||{};window.__caps=window.__caps||{};window.__done=window.__done||{};window.__zz=ms=>new Promise(z=>setTimeout(z,ms));
if(!document.getElementById('__my')){const i=document.createElement('input');i.type='file';i.multiple=true;i.id='__my';i.setAttribute('aria-label','MY PICTURES');i.style.cssText='position:fixed;left:10px;top:10px;z-index:99999;background:#ff0;width:200px;height:30px';i.addEventListener('change',async()=>{for(const f of [...i.files]){if(f.name.endsWith('.json'))window.__P=Object.assign(window.__P||{},JSON.parse(await f.text()));else __F[f.name.replace('.jpg','')]=f;}});document.body.appendChild(i);}
// 받은 그림의 이름이 다음 장과 섞이지 않게, 요청할 때의 이름을 붙잡음
window.fetch=async(...a)=>{const kk=window.__curKey;const r=await window.__origFetch(...a);try{const u=(a[0]&&a[0].url)||String(a[0]);if(/rd-gg/.test(u)&&kk){r.clone().blob().then(b=>{if(b.size>100000)window.__caps[kk]=b;});}}catch(e){}return r;};
window.__newchat=async()=>{const b=[...document.querySelectorAll('a,button')].find(e=>/새 (채팅|대화)$/.test((e.getAttribute('aria-label')||e.innerText||'').trim()));if(b)b.click();await __zz(2500);return !!b;};
window.__imc=()=>[...document.querySelectorAll('[data-testid=image-media-container],[data-test-id=image-media-container]')].filter(c=>[...c.querySelectorAll('img')].some(i=>i.naturalWidth>300));
// 그림이 정말 붙었는지 보고 보냄(안 붙은 채 보내면 엉뚱한 그림이 나옴)
window.__tile=k=>[...document.querySelectorAll('button[aria-label]')].some(b=>{const l=b.getAttribute('aria-label');return l.startsWith(k)&&/삭제/.test(l);});
window.__attach=async k=>{for(let t=0;t<4;t++){const ed=__ED();ed.focus();const dt=new DataTransfer();dt.items.add(new File([__F[k]],k+'.jpg',{type:'image/jpeg'}));ed.dispatchEvent(new ClipboardEvent('paste',{clipboardData:dt,bubbles:true,cancelable:true}));for(let i=0;i<10;i++){await __zz(1000);if(__tile(k)){await __zz(2500);return;}}}throw new Error('NOATT');};
window.__edit=async k=>{window.__curKey=null;if(!await __newchat())return 'NONEW';if(!__ED())return 'NOED';await __attach(k);await __setText(__P[k]);const nq=__UQ().length;let ok=false;for(let t=0;t<12&&!ok;t++){await __zz(1500);const b=document.querySelector('button[aria-label="메시지 보내기"]');b&&!b.disabled&&b.click();await __zz(1800);ok=__UQ().length>nq;}if(!ok)return 'NOTSENT';
const t0=Date.now();while(Date.now()-t0<240000){await __zz(3000);if(__imc().length){await __zz(2500);break;}const r=__MR().pop();const tx=r?r.innerText.trim():'';if(!__busy()&&tx.length>40&&Date.now()-t0>25000)return 'TEXT '+tx.slice(0,200);}
if(!__imc().length)return 'TIMEOUT';
for(let tr=0;tr<3;tr++){document.body.dispatchEvent(new KeyboardEvent('keydown',{key:'Escape',bubbles:true}));await __zz(500);const c=__imc().pop();c.scrollIntoView({block:'center'});await __zz(1000);const b=c.querySelector('button[aria-label="옵션 더보기"]');if(!b)continue;b.click();let it=null;for(let q=0;q<10&&!it;q++){await __zz(400);it=[...document.querySelectorAll('[role=menuitem]')].find(e=>/다운로드/.test(e.innerText));}if(!it)continue;window.__curKey=k;it.click();for(let q=0;q<45&&!__caps[k];q++)await __zz(1000);if(__caps[k]){window.__curKey=null;return 'OK '+__caps[k].size;}}
return 'NOCAP';};
window.__lim=x=>/limit|한도|초기화|resets/i.test(x);
window.__all=async ks=>{window.__elog=[];window.__stop=false;for(const k of ks){if(__stop)break;if(__caps[k])continue;let r;try{r=await __edit(k);}catch(e){r='ERR '+e.message;}__elog.push(k+' '+r);if(__lim(r))break;}__elog.push('END');};
// 남은 것을 끝까지: 한도에 걸리면 15분마다 다시 해 봄. at = 시작할 때(밀리초), 바로 하려면 Date.now()
window.__auto=async at=>{window.__alog=window.__alog||[];while(Date.now()<at)await __zz(5000);for(let r=0;r<120;r++){const t=Object.keys(__P).sort().filter(k=>__F[k]&&!__caps[k]);if(!t.length){__alog.push('ALL DONE');return;}await __all(t);const l=__elog.some(__lim);__alog.push(new Date().toTimeString().slice(0,5)+' '+__elog.filter(x=>/ OK /.test(x)).length+'장'+(l?' 한도':'')+' '+__elog.filter(x=>!/ OK |END/.test(x)).map(x=>x.slice(0,40)).join(';'));await __zz(l?900000:20000);}};
window.__redo=ks=>{for(const k of ks){delete __caps[k];delete __done[k];}};
// 받은 것을 묶어 다운로드 폴더로(장이 많으면 45초를 넘으므로 기다리지 말고 폴더를 볼 것)
window.__ship=async name=>{const ks=Object.keys(__caps).filter(k=>!__done[k]).sort();const r=await __zipJ(ks,name);ks.forEach(k=>{__done[k]=1;__caps[k]=new Blob(['x']);});return r+' '+ks.join(',');};
'fix ok '+typeof __ED+' '+typeof __zipJ+' '+typeof __origFetch
