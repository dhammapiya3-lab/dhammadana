# 도서관 MCP (AI 도구) — 만든 법·쓰는 법·시험

운영자 요청 2026-12-07. AI 도우미(Claude 등)가 도서관 책을 찾고, 장 글을 읽고, 용어 사전·운영자가 확인한 저장 번역을 보게 하는 도구 모음(MCP 서버).

## 공개 (운영자 결정, 2026-12-07)

처음에는 "용어 정리가 완성된 다음에"(잠긴 채로 올림)였다가, 같은 날 "MCP는 지금 공개해도 돼"로 바뀌어 공개함.

- dhammadana.kr/mcp 는 2026-12-07 공개함(운영자 결정 'MCP는 지금 공개해도 돼'). 잠시 닫으려면 Cloudflare → Pages → dhammadana → 설정 → 변수에 `MCP_OPEN` = `0` 을 넣고 다시 배포 → '준비 중입니다'(404). 미리보기 주소·로컬은 늘 열림.
- 닫아 두어도 미리보기 주소(`<가지>.dhammadana.pages.dev/mcp`)와 로컬에서는 동작 — 시험용. (`dhammadana.pages.dev` 자체는 실제 사이트와 같으므로 잠김.)
- 용어 사전(content/terms.json)은 아직 없음 — 들어오면 lookup_term 이 저절로 씀(그 전에는 '용어 사전 준비 중' 답). 소식 글·소개 페이지 안내는 운영자가 원할 때 쓴다.

## 구조

| 파일 | 하는 일 |
|---|---|
| `functions/mcp.js` | MCP 서버. 주소 `/mcp`. Streamable HTTP 를 상태 없이(세션 번호 없음) — POST 로 JSON-RPC 를 받아 JSON 으로 답함. 로그인·열쇠 없음, 비밀 값 안 씀, 질문을 저장하지 않음. |
| `tools/mcp_data.mjs` | 빌드가 부름 → `dist/mcp/books.json`(책 정보·장 목록), `dist/mcp/text/<ID>.txt`(장 글, 장 사이 `\f`), `dist/mcp/terms.json`(용어 사전이 있으면). |
| `build.mjs` `bookTxt(b, true, cuts)` | 장 글은 단순 화면 '듣기용 글 파일'과 같은 글 — 쪽 표시 없음, 줄 첫머리 꾸밈 기호 뺌, 각주는 `[각주 N]`, 그림은 설명·`say` 글. 책 글자는 바꾸지 않음. |

- 복사를 막은 책(`no_copy`)은 글을 주지 않음(글 파일 TXT 와 같은 규칙).
- 로마자 빠알리어 뒤에는 빌드가 `한글 소리` 표시를 넣어 둠(app.js `latMark` 와 같은 가르기 — DPD 낱말 목록·영어 낱말 목록·`paliKo`). 서버는 `pali_sound` 가 켜지면 `vipassanā(위빳사나)` 로, 꺼지면 지움. **app.js `latMark`·`langOf`·`BUR` 를 고치면 mcp_data.mjs 의 같은 코드도 고친다.** 음역 자체는 aiprompt.js `paliKo` 를 그대로 부름.
- 긴 장은 서버가 문단 경계에서 약 4,000자(`PART`)씩 나눔. 읽던 자리 표시는 `책번호:장:부분`(예 `DL-0012:3:2`).
- 저장된 AI 번역은 PAPER 창고 `ai/book/<ID>.tr.json` 색인 → `ai/cache/<열쇠>.json` 에서 **운영자가 확인한 것(`ok`, `off` 아님)만**, '### 번역' 칸만. 확인하지 않은 번역·책별 초벌 번역 모음은 운영자 전용이라 주지 않음(운영자 결정 2026-12-07 '나중에 공개').
- `robots.txt` 에 `/mcp` 를 뺌.

## 도구

| 도구 | 하는 일 |
|---|---|
| `search_books` | 제목·지은이·스승·수행전통·주제·출판사·소개에서 찾기. 비우면 모든 책(20권씩, offset). `teacher`·`tradition` 거르기 |
| `get_book` | 책 정보(지은이·출판·이용 조건·소개·주소) + 장 목록(쪽, 몇 부분) |
| `read_chapter` | 장 글 한 부분 + 끝에 '읽던 자리' |
| `continue_reading` | 읽던 자리에서 다음 부분(장 끝이면 다음 장), `again` 이면 다시 |
| `search_in_book` | 책 한 권 본문 찾기 — 빠알리어 부호·대소문자 무시(sikkhapada = sikkhāpada, 나뉜 부호 글자도), 장·부분·앞뒤 글 |
| `lookup_term` | 용어 사전 — 없으면 '만드는 중' 안내 |
| `pali_to_hangul` | 로마자(또는 미얀마 문자) 빠알리어 → 한글 소리(규칙표), `stem` 이면 사전 꼴로 |
| `get_saved_translations` | 운영자가 확인한 AI 번역(책별, 원서 문단 차례) |

### 화면 낭독기(단순 화면) 이용자를 위해 넣은 것 — skills/dhammadana-simple-view 규칙

- 글은 꾸밈 없는 글(쪽 표시·기호 없음), 위치는 말로('25장 가운데 5번째 장, 4부분 가운데 2번째').
- 로마자 빠알리어 한글 소리(`pali_sound`) — 사이트 `.ph-say` 와 같은 소리.
- 책·장 목록으로 옮겨 다니기, 읽던 자리로 이어 읽기(서버는 기억하지 않음 — AI 도우미가 표시를 기억).
- 서버 `instructions` 가 AI 도우미에게 낭독기 이용자에게는 표·기호 없이 전하라고 알림.

## 용어 사전 붙이기

용어 사전 작업(별도 대화)이 끝나면 **`content/terms.json`** 에 항목 배열로 둔다(또는 `{entries: [...]}`). 빌드가 그대로 `dist/mcp/terms.json` 으로 옮김. 항목 모양(시범 자료와 같음):

```json
{ "id": "citta", "ko": "마음", "pali": "citta", "say": "찟따", "forms": ["마음", "찟따"],
  "easy": "쉬운 풀이", "word": "낱말 뜻", "more": ["① …"],
  "basis": [{ "t": "빠알리 원전 인용(한국어)", "src": "출처" }],
  "ref": ["참고 자료 줄"], "see": [{ "id": "mano", "label": "mano 마노" }] }
```

찾기는 `id·ko·pali·say·forms` 를 발음 기호·대소문자 무시하고 견줌(같은 것 먼저, 그다음 일부가 같은 것). `basis` 는 '기준 문헌 (빠알리 원전)', `ref` 는 '참고 자료'로 나눠 보임(운영자 규칙). 모양이 바뀌면 functions/mcp.js `lookup_term` 을 고친다.

## 시험

1. `npm run build` → '도서관 MCP 자료: 책 N권, 장 글 N개 …' 줄 확인.
2. 로컬 서버: functions/mcp.js 의 onRequestPost 를 node http 로 감싸 env.ASSETS 를 dist 파일로 돌려주게 하고(2026-12-07 작업 공간 /tmp/mcpt/serve.mjs), 공식 MCP SDK 클라이언트(`@modelcontextprotocol/sdk` StreamableHTTPClientTransport)로 initialize·tools/list·tools/call.
3. 2026-12-07 첫 시험: SDK 1.32 로 연결·도구 8개 확인. 글 있는 모든 책을 read_chapter → continue_reading 으로 처음부터 끝까지 읽어(5,088번) 받은 글이 장 글과 빈칸 말고 같음, 한글 소리 표시가 새지 않음, 한 부분 최대 4,000자. 잠금 시험: 주소가 dhammadana.kr 이고 MCP_OPEN=0 이면 404. 가장 큰 책(DL-0057) '마음' 찾기 4,606곳 약 20ms.
4. 미리보기 주소에서: claude.ai 설정 → 커넥터 → 사용자 지정 커넥터에 `https://<가지>.dhammadana.pages.dev/mcp` 를 넣어 실제로 써 봄.

## 쓰는 사람 안내

- claude.ai·Claude 앱: 설정 → 커넥터 → 사용자 지정 커넥터 추가 → 주소 `https://dhammadana.kr/mcp`.
- Claude Code: `claude mcp add --transport http dhammadana https://dhammadana.kr/mcp`.
- 사용법 스킬: `skills/dhammadana-library-mcp/`.
