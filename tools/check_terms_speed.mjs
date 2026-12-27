// 용어 사전 표제어 누르기 빠르기 검사 (운영자 요청 2026-12-27 '표제어를 눌렀을 때 로딩 속도를 더 빠르게')
// 서버 답이 0.45초 걸리는 것처럼 흉내 내어(실제 사이트에서 잰 값), 누른 뒤 설명이 보일 때까지 걸린 시간을 잼 — 컴퓨터·휴대폰 크기.
// 찾기 칸에 글자를 넣을 때 멈칫하지 않는지, 글 속 용어도 미리 받는지도 봄 (운영자 요청 2026-12-27 '검색할 때도 무거운 느낌').
// 쓰는 법: npm run build → node tools/check_terms_speed.mjs [dist 폴더]   (playwright 가 있어야 함)
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { createRequire } from 'node:module'; import { execSync } from 'node:child_process';
const need = m => { try { return createRequire(import.meta.url)(m); } catch { return createRequire(path.join(execSync('npm root -g').toString().trim(), 'x.js'))(m); } };
const { chromium } = need('playwright');
const DIST = path.resolve(process.argv[2] || 'dist'), DELAY = 450, LIMIT = 150;
const MT = { html: 'text/html; charset=utf-8', js: 'text/javascript; charset=utf-8', css: 'text/css', json: 'application/json', txt: 'text/plain; charset=utf-8', svg: 'image/svg+xml', woff2: 'font/woff2' };
const srv = http.createServer((q, r) => setTimeout(() => {
  let f = path.join(DIST, decodeURIComponent(new URL(q.url, 'http://x').pathname)); if (fs.existsSync(f) && fs.statSync(f).isDirectory()) f = path.join(f, 'index.html');
  if (!f.startsWith(DIST) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'content-type': MT[f.split('.').pop()] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r);
}, DELAY)).listen(0);
const BASE = `http://localhost:${srv.address().port}`;
const br = await chromium.launch(); let bad = 0;
const say = (ok, t) => { if (!ok) bad++; console.log(`${ok ? '✓' : '✗'} ${t}`); };
for (const [name, opt] of [['컴퓨터', { viewport: { width: 1280, height: 860 } }], ['휴대폰', { viewport: { width: 390, height: 800 }, hasTouch: true, isMobile: true }]]) {
  const cx = await br.newContext({ ...opt, serviceWorkers: 'block' }); await cx.route(u => u.hostname !== 'localhost', x => x.abort());
  const pg = await cx.newPage(); const errs = []; pg.on('pageerror', e => errs.push(e.message));
  await pg.goto(BASE + '/terms/'); await pg.waitForSelector('#tAbc button'); await pg.waitForTimeout(1500);
  await pg.evaluate(() => document.querySelector('#tList').scrollIntoView({ block: 'center' })); await pg.waitForTimeout(1500);   // 사람처럼 목록이 보이게 내린 뒤
  // 누르고 → 설명 글(.t-easy)이 창에 보일 때까지 (화면 안에서 잼). 마우스를 먼저 올리지 않고 바로 누름
  const open = sel => pg.evaluate(([sel]) => new Promise(res => {
    const a = document.querySelector(sel), t = performance.now(); a.click();
    const id = a.dataset.tsee, ok = () => id ? document.querySelector(`.t-sub[data-for="${CSS.escape(id)}"] .t-easy`) : document.querySelector('#termPop.on .t-pop-b > .t-card .t-easy');
    const w = () => ok() ? res(Math.round(performance.now() - t)) : performance.now() - t > 9000 ? res(9999) : setTimeout(w, 4); w();
  }), [sel]);
  for (const k of [2, 5, 8]) {
    const ms = await open(`#tList li:nth-child(${k}) a`); say(ms <= LIMIT, `${name} 표제어 ${k}번째: ${ms}ms`);
    if (k === 5) { await pg.waitForTimeout(900); if (await pg.$('[data-tsee]')) { const m2 = await open('[data-tsee]'); say(m2 <= LIMIT, `${name} 함께 보기: ${m2}ms`); } }
    await pg.waitForTimeout(100); await pg.click('#termPop .t-x');
  }
  await pg.click('#tList li:nth-child(3) a'); await pg.waitForTimeout(2500);
  say(await pg.evaluate(() => !document.querySelector('[data-lat]')), `${name} 한글 소리 자리가 모두 채워짐`);
  // 글 속 용어(책 읽기·그림책): 화면에 보이면 미리 받아, 마우스를 올리지 않고 바로 눌러도 빨리 열림
  const mk = await pg.evaluate(async () => { document.querySelector('#termPop .t-x')?.click(); const d = document.createElement('p'); d.id = 'mkT'; d.textContent = '사성제와 팔정도를 배우고 위빳사나 수행을 합니다.'; document.querySelector('.terms-page').prepend(d); scrollTo(0, 0); await window.ddTerms.mark(d); await new Promise(r => setTimeout(r, 1800)); const t = d.querySelector('span.tg'); if (!t) return 9999; const t0 = performance.now(); await window.ddTerms.getE(+t.dataset.ti); return Math.round(performance.now() - t0); });
  say(mk <= LIMIT, `${name} 글 속 용어: ${mk}ms`);
  // 찾기 칸에 글자를 넣을 때: 느린 휴대폰(CPU 4배 느리게)에서 글자 하나마다 화면이 멈추는 시간
  const cdp = await cx.newCDPSession(pg); await cdp.send('Emulation.setCPUThrottlingRate', { rate: 4 });
  await pg.focus('#tq'); await pg.waitForTimeout(3000);
  const ty = await pg.evaluate(async () => { const q = document.querySelector('#tq'), o = []; for (const v of ['ㅇ', '위', '위빠', '위빳사나', 's', 'sa', 'sat', 'sati', '업']) { q.value = v; const t = performance.now(); q.dispatchEvent(new Event('input', { bubbles: true })); o.push(Math.round(performance.now() - t)); await new Promise(r => setTimeout(r, 400)); } return o; });
  say(Math.max(...ty) <= LIMIT, `${name} 찾기 글자마다: ${ty.join(' · ')}ms`);
  say(!errs.length, `${name} 화면 오류 없음${errs.length ? ' — ' + errs[0] : ''}`); await cx.close();
}
await br.close(); srv.close(); console.log(bad ? `고칠 곳 ${bad}` : '모두 통과'); process.exit(bad ? 1 : 0);
