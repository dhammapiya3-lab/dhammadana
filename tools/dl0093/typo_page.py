import json
D,IM=json.load(open('ob.json'))
for d in D: d['no']=d['i']+1
css=open('/dev/stdin').read() if 0 else ''
H='''<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><title>위빠싸나 빠라구 — 인쇄본 글자 확인 목록</title>
<meta name="claude:search" content="『위빠싸나 빠라구』 종이책에 잘못 찍힌 것으로 보이는 글자를 쪽 그림과 함께 보고, 고칠지 그대로 둘지 고르는 목록. 고른 답을 복사할 수 있다.">
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
:root{color-scheme:light;--bg:#f7f4ee;--card:#fffdf8;--ink:#2a241d;--mut:#665b4c;--line:#d9cfbe;--acc:#8a4413;--on:#fff;--bad:#a32018;--ok:#1d6338}
@media(prefers-color-scheme:dark){:root:not([data-theme=light]){color-scheme:dark;--bg:#1b1815;--card:#26221d;--ink:#ece4d8;--mut:#b9ad9b;--line:#4a4237;--acc:#e0a468;--on:#1b1815;--bad:#ff9d90;--ok:#8fd3a5}}
:root[data-theme=dark]{color-scheme:dark;--bg:#1b1815;--card:#26221d;--ink:#ece4d8;--mut:#b9ad9b;--line:#4a4237;--acc:#e0a468;--on:#1b1815;--bad:#ff9d90;--ok:#8fd3a5}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.65 "Noto Sans KR","Apple SD Gothic Neo","Malgun Gothic",sans-serif;word-break:keep-all;overflow-wrap:anywhere}
main{max-width:780px;margin:0 auto;padding:28px 16px 170px}h1{font-size:25px;line-height:1.35;margin:0 0 12px}h2{font-size:21px;margin:44px 0 4px;scroll-margin-top:12px}p{margin:8px 0}.mut{color:var(--mut);font-size:15px}
ol.how{padding-left:22px;margin:10px 0}nav,.all{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0}
nav a,button{min-height:44px;padding:8px 14px;border:1px solid var(--line);border-radius:8px;background:var(--card);color:var(--ink);font:inherit;font-size:16px;text-decoration:none;cursor:pointer;display:inline-flex;align-items:center}
:is(button,a,textarea,input):focus-visible{outline:3px solid var(--acc);outline-offset:2px}
.it{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px;margin:12px 0}
.wh{font-size:15px;color:var(--mut)}.fx{font-size:19px;margin:4px 0}.fx del{color:var(--bad);text-decoration:none;font-weight:700}.fx ins{color:var(--ok);text-decoration:none;font-weight:700}.fx span{color:var(--mut);font-size:16px}
.it img{display:block;max-width:100%;height:auto;background:#fff;border-radius:4px;margin:10px 0}
.ch{display:flex;gap:8px}.ch button{flex:1;justify-content:center;max-width:170px;padding:8px 6px}button[aria-pressed=true]{background:var(--acc);color:var(--on);border-color:var(--acc);font-weight:700}
.it input{width:100%;min-height:44px;margin-top:8px;padding:6px 10px;font:inherit;font-size:16px;background:var(--bg);color:var(--ink);border:1px solid var(--line);border-radius:8px}
.bar{position:fixed;left:0;right:0;bottom:0;background:var(--card);border-top:1px solid var(--line);padding:10px 16px calc(10px + env(safe-area-inset-bottom))}.bar>div{max-width:748px;margin:0 auto;display:flex;flex-wrap:wrap;gap:8px 12px;align-items:center;justify-content:space-between}.bar [hidden]{display:none}
.bar button{background:var(--acc);color:var(--on);font-weight:700}textarea{width:100%;height:130px;font-size:16px;background:var(--bg);color:var(--ink);border:1px solid var(--line)}
</style></head><body><main>
<h1>『위빠싸나 빠라구』 인쇄본 글자 확인 목록</h1>
<p>종이책에 잘못 찍힌 것으로 보이는 글자 __N__개입니다. 지금 사이트 본문은 모두 인쇄본 그대로이고, 정해 주신 것만 고칩니다.</p>
<ol class="how"><li>그림의 빨간 상자가 그 글자입니다.</li><li>‘고침’, ‘그대로’, ‘다르게’ 가운데 하나를 누르세요. ‘다르게’는 바른 글을 직접 적는 칸이 열립니다.</li><li>맨 아래 ‘내 답 복사’를 누르고 대화창에 붙여 넣어 주세요.</li></ol>
<p class="mut">고른 것은 이 기기에 기억되어 나중에 이어서 하실 수 있습니다. 쪽은 종이책 쪽 번호이고 괄호 안은 PDF 쪽입니다. 띄어쓰기만 다른 곳(할만한, 만족 할만큼 등)과 이 책이 늘 쓰는 표기(삿띠, 위숟디, 산욕따, 쌔카야다나, sankhāra 등), 표준어인 ‘훌쭉하다’는 넣지 않았습니다.</p>
<nav id="nav" aria-label="묶음 바로 가기"></nav><div id="list"></div></main>
<div class="bar"><div><span id="cnt" role="status"></span><button id="cp">내 답 복사</button></div><div id="fb" hidden><textarea id="ta" readonly aria-label="내 답"></textarea></div></div>
<script>
{
const D=__D__;
const IM=__IM__;
const G=[['k','잘못 찍힌 글자','잘못 찍힌 것이 거의 분명한 곳입니다.'],['q','뜻을 여쭐 곳','인쇄된 글자는 분명한데 뜻이 이상한 곳입니다. 바른 꼴은 짐작이니 하나씩 보아 주세요.'],['b','맞춤법','뜻은 통하지만 지금 맞춤법과 다른 곳입니다.'],['c','문장부호',''],['r','로마자 빠알리어','표준 로마자 표기와 다른 곳입니다.']];
const K='dl0093-typo-1';let S={};try{S=JSON.parse(localStorage.getItem(K))||{}}catch(e){}
const $=i=>document.getElementById(i),E=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
$('nav').innerHTML=G.map(g=>`<a href="#g-${g[0]}">${g[1]} ${D.filter(d=>d.g===g[0]).length}</a>`).join('');
$('list').innerHTML=G.map(g=>`<section><h2 id="g-${g[0]}">${g[1]}</h2>${g[2]?`<p class="mut">${g[2]}</p>`:''}${g[0]==='q'?'':`<div class="all"><button data-all="${g[0]}" data-v="y">이 묶음 모두 고침</button><button data-all="${g[0]}" data-v="n">이 묶음 모두 그대로</button></div>`}${D.filter(d=>d.g===g[0]).map(d=>`<div class="it" id="i${d.no}"><div class="wh">${d.no}번 · ${d.p}쪽 (PDF ${d.p+1}쪽) 위에서 ${d.l}째 줄${d.ps.length?` · 모두 ${d.c}곳: ${[...new Set(d.ps)].join('·')}쪽`:''}</div><p class="fx"><span>${E(d.pre)}</span><del>${E(d.a)}</del><span>${E(d.post)}</span><br>→ <ins>${E(d.b)}</ins></p>${d.m?`<p class="mut">${E(d.m)}</p>`:''}<img loading="lazy" width="${d.w}" height="${d.h}" alt="인쇄본 ${d.p}쪽, 빨간 상자 안에 ‘${E(d.a)}’" src="data:image/webp;base64,${IM[d.i]}"><div class="ch" role="group" aria-label="${d.no}번 답"><button data-i="${d.no}" data-v="y">고침</button><button data-i="${d.no}" data-v="n">그대로</button><button data-i="${d.no}" data-v="o">다르게</button></div><input id="o${d.no}" hidden placeholder="바른 글을 적어 주세요" aria-label="${d.no}번 바른 글"></div>`).join('')}</section>`).join('');
const save=()=>{try{localStorage.setItem(K,JSON.stringify(S))}catch(e){}};
const show=()=>{document.querySelectorAll('[data-i]').forEach(b=>b.setAttribute('aria-pressed',(S[b.dataset.i]||'')[0]===b.dataset.v));D.forEach(d=>{const o=$('o'+d.no),v=S[d.no]||'';o.hidden=v[0]!=='o';if(!o.hidden&&o!==document.activeElement)o.value=v.slice(1)});const n=D.filter(d=>S[d.no]).length;$('cnt').textContent=`${D.length}개 가운데 ${n}개 고름`};
$('list').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;if(b.dataset.all)D.filter(d=>d.g===b.dataset.all).forEach(d=>S[d.no]=b.dataset.v);else{const i=b.dataset.i;S[i]=(S[i]||'')[0]===b.dataset.v?'':b.dataset.v;if(!S[i])delete S[i]}save();show();if(b.dataset.v==='o'&&S[b.dataset.i])$('o'+b.dataset.i).focus()});
$('list').addEventListener('input',e=>{if(e.target.id[0]==='o'){S[e.target.id.slice(1)]='o'+e.target.value;save()}});
$('cp').addEventListener('click',async()=>{const f=v=>D.filter(d=>(S[d.no]||'')[0]===v),L=a=>a.map(d=>d.no).join(', ')||'없음';
const t=`『위빠싸나 빠라구』(DL-0093) 인쇄본 글자 확인 답\\n고침: ${L(f('y'))}\\n그대로: ${L(f('n'))}\\n다르게: ${f('o').map(d=>`${d.no}(${d.p}쪽 ${d.a} → ${S[d.no].slice(1)})`).join(', ')||'없음'}\\n아직 안 고름: ${L(D.filter(d=>!S[d.no]))}`;
$('ta').value=t;try{await navigator.clipboard.writeText(t);$('cp').textContent='복사했습니다';setTimeout(()=>$('cp').textContent='내 답 복사',2500)}catch(e){$('fb').hidden=false;$('ta').select()}});
show();
}
</script></body></html>'''
j=lambda o:json.dumps(o,ensure_ascii=False).replace('</','<\\/')
import os;os.makedirs('pg',exist_ok=True)
open('pg/index.html','w').write(H.replace('__N__',str(len(D))).replace('__D__',j(D)).replace('__IM__',j(IM)))
