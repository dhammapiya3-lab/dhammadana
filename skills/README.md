# 법보시 도서관 작업 스킬

법보시 도서관(dhammadana.kr)을 만들고 고치면서 정리한 작업 순서입니다. Claude 에게 "이 순서대로 해 줘"라고 알려 주는 안내서(스킬)라서, 비슷한 사이트를 만드는 분이 그대로 쓰거나 고쳐 쓸 수 있습니다. 라이선스: CC BY-NC-SA 4.0 (저장소의 [LICENSE](../LICENSE)·[NOTICE.md](../NOTICE.md)).

| 스킬 | 언제 쓰나 |
|---|---|
| [dhammadana-parallel-text](dhammadana-parallel-text/SKILL.md) | 책에 '원서 대조'(한국어 본문 ↔ 원서 문단·문장 짝)를 만들거나 고치고 검수할 때 |
| [dhammadana-ai-translate-rules](dhammadana-ai-translate-rules/SKILL.md) | AI 번역 도우미의 번역 지침(용어·빠알리 음역·말투·한자 금지)을 고치거나 시험할 때 |
| [dhammadana-audiobook-paragraph-fix](dhammadana-audiobook-paragraph-fix/SKILL.md) | 기계 음성 오디오북에서 바뀐 문단만 다시 만들어 끼울 때 |
| [dhammadana-talk-materials](dhammadana-talk-materials/SKILL.md) | '법문 바로 듣기' 재생목록을 확인하고 강의자료를 강의마다 붙일 때 |
| [dhammadana-simple-view](dhammadana-simple-view/SKILL.md) | 시각장애인용 '단순 화면'과 화면 낭독기·키보드·단축키 동작을 만들거나 고치고 검사할 때 |
| [dhammadana-library-mcp](dhammadana-library-mcp/SKILL.md) | 도서관 MCP 도구로 책을 찾고 읽어 주거나(화면 낭독기 이용자 포함) 용어·빠알리어 한글 소리·확인된 AI 번역을 볼 때 |
| [pwa-home-screen-install](pwa-home-screen-install/SKILL.md) | '홈 화면에 추가'(앱처럼 설치) 안내 창을 만들거나 설치 문의를 풀 때 |

## 쓰는 법

- **claude.ai**: 설정 → 기능(Capabilities) → 스킬에서 스킬 폴더를 zip 으로 묶어 올립니다.
- **Claude Code**: 폴더를 `~/.claude/skills/` 또는 작업 저장소의 `.claude/skills/` 에 복사합니다.

## 쓰기 전에 알아 둘 것

- 스킬 안의 파일 이름·도구(`tools/…`, `CLAUDE.md`, `docs/…`)는 이 저장소 기준입니다. 이 저장소를 받아 쓰시면 그대로 맞습니다. 다른 사이트에 쓰시려면 경로를 바꿔 주세요.
- 스킬에 나오는 「…매뉴얼」 문서 몇 개는 운영자의 프로젝트 문서라 이 저장소에 없습니다. 스킬과 CLAUDE.md 만으로도 순서를 따라갈 수 있습니다.
- 관리자 열쇠·AI 열쇠 같은 비밀 값은 스킬에 없습니다. 직접 쓰실 때는 본인 것을 쓰세요.
