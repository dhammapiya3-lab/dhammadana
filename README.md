# 테라와다불교 법보시 도서관

부처님과 테라와다 스승들의 가르침을 우리말로 옮긴 법보시 서적을 찾고, 내려받고, 읽는 곳 — https://dhammadana.kr

- 운영: 我無말들(아무말들) 출판사
- 운영 안내: [docs/운영안내.md](docs/운영안내.md)

## 자유롭게 가져다 쓰세요

**법보시 도서관의 모든 사이트 기능은 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.ko)으로 자유롭게 활용하실 수 있습니다.**

다른 법보시 도서관·경전 사이트·불교 앱을 만드시는 분이 이 사이트의 기능을 그대로 가져가거나 고쳐 쓰셔도 됩니다. 지킬 것은 세 가지입니다.

1. **출처를 밝혀 주세요** — "붓다담마 법보시 도서관 (https://dhammadana.kr)"
2. **비영리로만** — 팔거나 돈을 버는 데 쓰지 않습니다.
3. **같은 조건으로** — 고쳐 만든 것도 CC BY-NC-SA 4.0으로 나눕니다.

단, **책 본문·원서 글·표지·그림·PDF·오디오북 같은 도서관 자료는 자료마다 표시된 라이선스**(대부분 CC BY-NC-ND)를 따릅니다. 무엇이 어느 쪽인지는 [NOTICE.md](NOTICE.md)에 정리했습니다.

## 가져다 쓸 만한 기능

| 기능 | 어디에 있나 |
|---|---|
| 전자책처럼 읽는 화면(목차·각주 창·글자 크기·밤 모드·양쪽 보기·책 안 찾기) | `public/assets/app.js`, `site.css` |
| 원서 대조(한국어 ↔ 영어·빠알리어·미얀마어·태국어 문단·문장 짝) | `tools/parallel/`, `content/parallel/` 모양은 CLAUDE.md '원서 대조해서 읽기' |
| 듣기(TTS)·빠알리어 한글 음역·기계 음성 오디오북 | `app.js`(PALI·sayable), `tools/audiobook_*.mjs·py` |
| AI 번역 도우미(원서 문장을 골라 번역·문법 분석) | `public/assets/aitr.js`, `aiprompt.js`, `functions/api/ai.js`, 안내 `docs/guides/ai-translate.md` |
| 시각장애인용 단순 화면·화면 낭독기 지원 | `build.mjs`(simple…), 안내 `docs/guides/screen-reader.md` |
| '홈 화면에 추가'(앱처럼 설치)·인터넷 없이 읽기 | `public/sw.js`, `manifest.webmanifest`, 안내 `docs/guides/install-app.md` |
| 앱 연동 목록 API | `public/api/v1/README.md` |
| PDF·한글 파일에서 책 본문 만들기·검수 도구 | `tools/` |

## Claude 스킬

이 사이트를 만들고 고치며 정리한 작업 순서를 [skills/](skills/) 폴더에 모았습니다. Claude(claude.ai·Claude Code)에 넣어 쓰면 같은 방식으로 일할 수 있습니다.

## 만들어 보기

```
npm install
npm run build      # content/ 를 읽어 dist/ 를 만듦
npm run dev        # http://localhost:4321 에서 미리 보기
```

- 호스팅: Cloudflare Pages(빌드 명령 `npm run build`, 출력 `dist`), 큰 파일은 Cloudflare R2.
- 서버 기능(`functions/`)은 Cloudflare Pages Functions 입니다. AI 번역 열쇠(GEMINI_API_KEY·OPENROUTER_API_KEY) 같은 비밀 값은 저장소에 없고 Cloudflare 설정에만 둡니다. 직접 쓰실 때는 본인 열쇠를 넣으세요.
- 관리 화면(`/admin/…`)은 이 저장소에 '쓰기' 권한이 있는 GitHub 열쇠로만 열립니다. 가져다 쓰실 때는 `functions/api/_auth.js` 의 저장소 이름을 바꾸세요.
- 자세한 구조와 규칙은 [CLAUDE.md](CLAUDE.md)에 있습니다.

## 문의

사이트 오류·개선 제안·자료 제공: dhammapiya3@gmail.com
