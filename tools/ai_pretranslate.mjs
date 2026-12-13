// 밤에 원서 대조 문단을 미리 AI 번역해 저장해 두기 (운영자 요청, 2026-12-07 'AI 로 문단마다 미리 조금씩 번역해 두면')
// .github/workflows/ai-pretranslate.yml 이 한국 시각 새벽 1시쯤 돌림. 비밀 열쇠는 쓰지 않음 — 서버(/api/ai q.pre)가 스스로 막음:
// 한국 시각 1~7시에만, 사이트 하루 한도의 절반까지만(방문자 몫을 남김), Gemini 무료 모델로만(OpenRouter 는 쓰지 않음).
// 차례: 미얀마어 원서 → 영어 원서 → 그 밖, 말마다 지난 30일 많이 읽은 책부터(/api/ai?top=1), 그다음 나머지 책. 책 안에서는 원서 문단 차례대로, 이미 저장된 문단은 건너뜀.
// 쓰는 법: node tools/ai_pretranslate.mjs [--max 150] [--dry]
import fs from 'node:fs';
const API = process.env.AI_API || 'https://dhammadana.pages.dev/api/ai';
const arg = (n, d) => { const i = process.argv.indexOf(n); return i > 0 ? process.argv[i + 1] : d; };
const MAX = +arg('--max', 150), DRY = process.argv.includes('--dry'), T_END = Date.now() + (+arg('--minutes', 320)) * 60e3;
const sleep = ms => new Promise(r => setTimeout(r, ms));
const post = async b => { const r = await fetch(API, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(b) }); return r.json().catch(() => ({ err: 'json', status: r.status })); };
const KIND = new Set(['p', 'v', 'pv']);
const clean = t => String(t || '').replace(/\[\^[^\]]*\]/g, '').replace(/\*\*|__/g, '').trim();
const letters = t => (clean(t).match(/[\p{L}\p{M}]/gu) || []).length;

let top = []; try { top = (await (await fetch(API + '?top=1')).json()).books || []; } catch (e) {}
const files = fs.readdirSync('content/parallel').filter(f => /^[A-Z]+-\d+\.[a-z]+\.json$/.test(f) && !f.includes('.spread.'));
const books = [...new Set(files.map(f => f.split('.')[0]))].sort((a, b) => { const ia = top.indexOf(a), ib = top.indexOf(b); return (ia < 0 ? 1e9 : ia) - (ib < 0 ? 1e9 : ib) || a.localeCompare(b); });
console.log('책 차례:', books.join(' '));
let saved = 0, bad = 0;
// 원서 말 차례 (운영자 요청, 2026-12-07): 미얀마어 원서 먼저, 그다음 영어 원서, 그 밖(빠알리어·태국어)은 마지막 — 말마다 많이 읽은 책부터
const LORD = ['my', 'en'], langOf = f => f.split('.')[1];
const langs = [...new Set(files.map(langOf))].sort((a, b) => (LORD.indexOf(a) + 1 || 99) - (LORD.indexOf(b) + 1 || 99));
for (const L of langs) for (const id of books) {
  let title = id; try { title = JSON.parse(fs.readFileSync(`content/books/${id}.json`, 'utf8')).title || id; } catch (e) {}
  for (const f of files.filter(f => f === `${id}.${L}.json`)) {
    const D = JSON.parse(fs.readFileSync('content/parallel/' + f, 'utf8')), lang = D.lang || f.split('.')[1];
    const all = (D.orig || []).map((o, i) => ({ o, i })).filter(({ o }) => KIND.has(o.k || 'p') && letters(o.t) >= 20 && clean(o.t).length <= 3000);
    const paras = all.map(({ o }) => clean(o.t)), oxs = all.map(({ i }) => `${lang}:${i}`);
    for (let i = 0; i < paras.length; i += 100) {
      if (Date.now() > T_END || saved >= MAX) { console.log('끝: 시간·개수 한도', { saved, bad }); process.exit(0); }
      const chunk = paras.slice(i, i + 100), ox = oxs.slice(i, i + 100), pk = await post({ pre: 1, peek: chunk, bk: id });   // bk: 책마다 말투가 다르면 저장본 열쇠가 다름 (2026-12-08)
      if (!pk.miss) { console.log('peek 실패', pk); process.exit(0); }
      for (const j of pk.miss) {
        if (DRY) { console.log('[dry]', id, lang, chunk[j].slice(0, 60)); saved++; continue; }
        // Gemini 무료 모델이 잠깐 모두 바쁘거나 분당 한도(429)에 걸리면 바로 끝내지 않고 10분 쉬었다가 같은 문단을 다시 (2026-12-08 —
        // 첫 실행이 1개 저장 뒤 '모두 답하지 않음'으로 끝났음). 하루 한도 절반(stop+n)·시간 밖(wait)이면 끝냄.
        let r, tries = 0;
        for (;;) {
          r = await post({ pre: 1, mode: 'tr', text: chunk[j], lang, book: `『${title}』`, bk: id, ox: ox[j] });
          if (!(r.pre === 'stop' && r.n === undefined && /답하지 않음/.test(r.msg || '')) || ++tries > 6 || Date.now() + 10 * 60e3 > T_END) break;
          console.log('쉼 10분 (모델이 모두 바쁨):', (r.tr || '').slice(0, 300)); await sleep(10 * 60e3);
        }
        if (r.pre === 'saved') saved++; else if (r.pre === 'bad') bad++;
        else if (r.pre !== 'have') { console.log('멈춤:', r.pre || r.err, r.msg || '', r.tr || '', { saved, bad }); process.exit(0); }
        console.log(id, lang, r.pre, r.m || '', r.ms || '', chunk[j].slice(0, 50).replace(/\s+/g, ' '));
        if (saved >= MAX || Date.now() > T_END) break;
        await sleep(12000);   // 무료 모델 분당 한도를 넘지 않게 (2026-12-08 6초 → 12초)
      }
    }
  }
}
console.log('모두 저장됨', { saved, bad });
