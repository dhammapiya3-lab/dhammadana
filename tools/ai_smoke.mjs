// 서버 번역 길 연기 시험 — Gemini·R2 를 가짜로 바꿔 /api/ai 가 예외 없이 답하는지 (2026-12-08: aiprompt.js 를 고치다 MY_TIPS 를 지워 미얀마어 번역이 10분쯤 멈췄던 일 뒤에 만듦). aiprompt.js·ai.js 를 고치면 올리기 전에: node tools/ai_smoke.mjs
import * as M from '../functions/api/ai.js';
const store={};
const PAPER={get:async k=>store[k]?{json:async()=>JSON.parse(store[k])}:null,put:async(k,v)=>{store[k]=v},delete:async k=>{delete store[k]},list:async()=>({objects:[],truncated:false})};
globalThis.fetch=async(u,o)=>{ console.log('FETCH',String(u).slice(0,80)); return new Response('data: {"candidates":[{"content":{"parts":[{"text":"### 번역\\n수행합니다."}]}}]}\n\n',{headers:{'content-type':'text/event-stream'}}); };
const req=new Request('https://x/api/ai',{method:'POST',headers:{'content-type':'application/json',origin:'https://dhammadana.kr'},body:JSON.stringify({mode:'tr',text:'မှန်တဲ့စိတ်၊ ကောင်းတဲ့စိတ်',lang:'my',bk:'DL-0010',ox:'my:28',fresh:1,nosave:1})});
const fn=M.onRequestPost||M.onRequest;
try{ const r=await fn({request:req,env:{PAPER,GEMINI_API_KEY:'k'},waitUntil:()=>{}}); console.log(r.status, (await r.text()).slice(0,200)); }catch(e){ console.log('THROW',e.stack); }
