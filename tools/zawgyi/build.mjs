// 저지(Zawgyi) 글꼴 알아보기·유니코드로 바꾸기 — 브라우저용 파일 public/assets/zawgyi.js 를 만듦
// 원본: Google myanmar-tools 1.2.0 (npm, Apache-2.0 — LICENSE-myanmar-tools.md) 의 src/*.ts + resources
// 원본 gulpfile 처럼 자리표시를 채우고(@if NODEJS 덩어리는 뺌) esbuild 로 바꿈.
// 다시 만들기: npx --yes esbuild@0.24.0 --version 이 되는 곳에서  node tools/zawgyi/build.mjs
import fs from 'fs'; import path from 'path'; import { execFileSync } from 'child_process';
const D = path.dirname(new URL(import.meta.url).pathname), S = p => fs.readFileSync(path.join(D, 'src', p), 'utf8');
let det = S('zawgyi_detector.ts').replace('<BASE64_DATA_PLACEHOLDER>', fs.readFileSync(path.join(D, 'src/zawgyiUnicodeModel.dat')).toString('base64'))
  .replace(/\/\/ @if NODEJS[\s\S]*?\/\/ @endif/g, '').replace(/\/\/ @if !NODEJS|\/\/ @endif/g, '');
let conv = S('zawgyi_converter.ts');
for (const [k, f] of [['Z2U', 'Z2U.js'], ['U2Z', 'U2Z.js'], ['ZNorm', 'ZNorm.js']])
  conv = conv.replace(`declare function getAllRules${k}(): TranslitRule[][]; // PLACEHOLDER`, () => S(f));  // 함수로 — 글 속 $1 이 바뀌지 않게
const tmp = fs.mkdtempSync('/tmp/zgb-');
fs.writeFileSync(path.join(tmp, 'zawgyi_detector.ts'), det); fs.writeFileSync(path.join(tmp, 'zawgyi_converter.ts'), conv);
fs.writeFileSync(path.join(tmp, 'entry.ts'), `import { ZawgyiDetector } from './zawgyi_detector'; import { ZawgyiConverter } from './zawgyi_converter';
let d: any = null; const c = new ZawgyiConverter();
(window as any).ddZawgyi = { prob: (s: string) => { d = d || new ZawgyiDetector(); return d.getZawgyiProbability(s); }, z2u: (s: string) => c.zawgyiToUnicode(s) };`);
const out = path.join(D, '../../public/assets/zawgyi.js');
execFileSync('npx', ['--yes', 'esbuild@0.24.0', path.join(tmp, 'entry.ts'), '--bundle', '--minify', '--format=iife', '--target=es2017', '--outfile=' + out], { stdio: 'inherit' });
fs.writeFileSync(out, '/* Zawgyi detector·converter — Google myanmar-tools 1.2.0, Apache License 2.0 (https://github.com/google/myanmar-tools) */\n' + fs.readFileSync(out, 'utf8'));
console.log('ok', out, fs.statSync(out).size);
