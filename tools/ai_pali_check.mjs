// 빠알리 음역 바로잡기(fixPali) 회귀 검사 — 운영자가 알려 준 틀린 꼴을 모두 보기로 (2026-12-08 '아쿠살라 짓, akusala-citta')
// 쓰는 법: node tools/ai_pali_check.mjs  (모두 통과해야 올림)
import { fixPali } from '../public/assets/aiprompt.js';
const CASES = [
  ['아쿠살라 짓, akusala-citta 이 일어난다.', '아꾸살라 찟따(akusala-citta)', 'my'],
  ['အကုသိုလ်စိတ် (akusala-citta): 아쿠살라 짓', '(akusala-citta): 아꾸살라 찟따', 'my'],
  ['고타마(Gotama) 붓다와 사리풋타(Sāriputta)', '고따마(Gotama) 붓다와 사리뿟따(Sāriputta)', 'en'],
  ['위빠사나 (vipassanā) 수행', '위빳사나(vipassanā) 수행', 'en'],
  ['불선(akusala)한 마음(citta)', '불선(akusala)한 마음(citta)', 'my'],
  ['အရဟတော (arahant): 아라한', '(arahant): 아라한\n', 'my'],
  ['ပစ္စေကဗုဒ္ဓါ (paccekabuddha): 빳쩨카붓다', '(paccekabuddha): 빳쩨까붓다', 'my'],
  ['해로운 마음(아쿠살라 짓, akusala-citta)으로', '해로운 마음(아꾸살라 찟따, akusala-citta)으로', 'my'],
  ['해로운 마음(아꾸살라 찟따, akusala-citta)으로', '해로운 마음(아꾸살라 찟따, akusala-citta)으로', 'my'],
  ['열반(nibbāna)에 이른다', '열반(nibbāna)에 이른다', 'pi'],
];
let bad = 0;
for (const [inp, want, lang] of CASES) { const got = fixPali(inp + '\n', '', lang, []); if (!got.includes(want)) { bad++; console.log('✗', inp, '→', got, '(기대:', want + ')'); } }
console.log(bad ? `${bad}곳 실패` : `모두 통과 (${CASES.length})`); process.exit(bad ? 1 : 0);
