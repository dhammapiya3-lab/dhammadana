# 라이선스 안내 (무엇이 어떤 라이선스인지)

**법보시 도서관의 모든 사이트 기능은 CC BY-NC-SA 4.0으로 자유롭게 활용하실 수 있습니다.**

이 저장소에는 우리가 만든 것과, 다른 분들이 허락해 주신 법보시 자료가 함께 들어 있습니다. 둘은 라이선스가 다릅니다.

## 1. 우리가 만든 것 — CC BY-NC-SA 4.0

[LICENSE](LICENSE) 파일(Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International)이 적용됩니다. 한국어 설명: https://creativecommons.org/licenses/by-nc-sa/4.0/deed.ko

- 사이트 코드: `build.mjs`, `functions/`, `public/assets/`, `public/admin/`, `public/sw.js`, `public/api/`, `tools/`, `.github/`
- 작업 스킬과 안내서: `skills/`, `docs/`, `CLAUDE.md`, `README.md`
- 사이트가 직접 만든 자료: 검색 표기 사전(`content/variants.json`), 분류·코스·설정(`content/topics.json`, `courses.json`, `settings.json` 등), 사이트 소개·소식 글(`content/pages/`, `content/news/`), 용어 설명, AI 초벌 번역 등

쓰실 때 지킬 것:
1. **출처 표시** — "붓다담마 법보시 도서관 (https://dhammadana.kr)"
2. **비영리** — 팔거나 영리 목적으로 쓰지 않습니다.
3. **같은 조건** — 고쳐 만든 것도 CC BY-NC-SA 4.0으로 나눕니다.

## 2. 도서관 자료 — 자료마다 표시된 라이선스

아래는 위 라이선스에 들어가지 않습니다. 책 소개 페이지에 자료마다 라이선스가 적혀 있고, 대부분 **CC BY-NC-ND**(출처 표시·비영리·변경 금지)입니다.

- 책 본문: `content/texts/`, 색인 표: `content/indexes/`
- 책 정보 안의 책 소개 글·차례(책에서 옮긴 글): `content/books/`
- 원서 글(원서 대조): `content/parallel/` — 원서마다 출판사·판본의 조건을 따릅니다
- 표지·본문 그림·스승 사진·단체 로고: `public/covers/`, `public/uploads/`, `public/images/`
- 파일 저장소(files.dhammadana.kr)의 PDF·EPUB·HWP·점자 파일·오디오북

## 3. 다른 분이 만든 글꼴과 프로그램 — 각자의 라이선스

- 글꼴: `public/fonts/` — Gothic A1·Jua(SIL Open Font License 1.1, 같은 폴더의 LICENSE 파일), KoPub World(`public/fonts/kopub/LICENSE.md`), KoddiUD 온고딕(한국장애인개발원 — `public/fonts/koddiud/LICENSE.md`, 원본 그대로·판매 금지·수정 금지), PaliHangul(나눔명조를 바탕으로 빠알리어 한글 표기 부호를 더한 글꼴 — 나눔명조와 같은 SIL Open Font License 1.1, `public/fonts/PaliHangul-LICENSE.txt`), Noto Sans Myanmar(미얀마어 화면 /my/ — SIL Open Font License 1.1, `public/fonts/noto-myanmar/OFL.txt`)
- `public/admin/cm-editor.js` — CodeMirror 6 묶음(MIT)
- `public/assets/zawgyi.js`·`tools/zawgyi/src/` — Google myanmar-tools 1.2.0 의 저지(Zawgyi) 알아보기·바꾸기(Apache License 2.0, `tools/zawgyi/LICENSE-myanmar-tools.md`)
- npm 꾸러미 `marked`(MIT), 브라우저에서 불러 쓰는 `fflate`(MIT)

---

*English summary:* Everything we made (code, skills, docs, site-made data) is licensed under **CC BY-NC-SA 4.0** (see LICENSE). Library materials (book texts, original-language texts, covers, images, PDFs, audio) keep the license shown for each item, mostly CC BY-NC-ND. Fonts and bundled libraries keep their own licenses.
