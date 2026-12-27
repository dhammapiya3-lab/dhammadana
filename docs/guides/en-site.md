# 영어 화면 `/en/` (운영자 요청 2026-12-27)

영어 사용자를 위한 별도 화면. 미얀마어 화면(`/my/`)의 부품을 함께 쓴다 — 고치기 전에 읽을 것.

## 구조
- `tools/en_site.mjs` — 책(소개·읽기)·찾기·내 서재·로그인·교재 페이지를 만들고 맨 끝에서 `/my/` → `/en/`, `dd-my-` → `dd-en-` 로 바꿈(기록이 미얀마어 화면과 섞이지 않음). 미얀마 글자가 한 글자라도 남으면 빌드가 멈춤.
- 글자(메뉴·안내) `content/en-ui.json`, 모양 `tools/en_site.css`(my.css 뒤에 더함), 동작 `public/assets/my.js` 그대로.
- **미얀마어 부품(my_site·my_textbook·my.js·my.css)을 고치면** 두 화면 모두 확인: `python3 tools/check_my_order.py`, `python3 tools/check_en_site.py`, `python3 tools/check_en_textbook.py`.

## 책 넣기 — `content/en-site.json`
- 영어 원서가 기준: 영어 원서 차례대로, 옆에 한국어 번역(문장마다·문단마다). 짝은 `content/parallel/<ID>.en.json` 그대로(건드리지 않음).
- **전체를 대조할 수 있는 책만** (운영자 결정). 일부만 옮긴 편역본·발췌본은 `excluded` 에 까닭과 함께.
- **원서 이용 조건이 CC·퍼블릭 도메인이거나, 원서에 무료 배포(free distribution) 문구가 있는 책까지만** (운영자 결정 2026-12-27). 문구를 못 찾은 책은 `excluded_terms` — 허락을 받으면 `books` 로 옮김. `terms` 는 원서에 적힌 조건을 영어로 간추린 것(지어 적지 않음).
- **DL-0066 『초보자를 위한 아나빠나사띠 수행 안내서』는 운영자 결정(2026-12-27)으로 넣음** — 원서에는 'This book is a gift of Dhamma' 라고만 있고 무료 배포·복제 허락 문구는 없음(`terms` 에도 그 사실대로만 적음).
- 넣은 뒤 `npm run build` → `python3 tools/check_en_site.py` (영어 문단 빠짐·순서·두 보기 글자가 같은지) 확인할 곳 0.

## 한국어 교재 `/en/textbook/`
- 『Beginning Korean 1·2』·『Korean in One Bite』·『Korean Through Folktales』 — 설명은 **영어 원본 글**, 빈칸·고르기·정답·소리·영상은 미얀마어판과 같은 자리.
- 원고 `tools/en_textbook/<bk1|bk2|bite|folk>_en.md` (여기를 고침) → `python3 tools/en_textbook/build.py` → `content/en-textbooks/*.json` + `public/en-textbook/` PDF·DOCX·TXT → `npm run build` → `python3 tools/check_en_textbook.py` (미얀마어판과 빈칸·고르기·정답·영상·그림 수가 같은지) 확인할 곳 0.
- 원고는 처음에 미얀마어 원고(`tools/my_textbook/*_my.md`)를 뼈대로 원본 영어(`*_pages.txt`)를 뜻 비교 모델로 맞춰 만들고, 읽으며 고쳤음. 원본에 영어 설명이 없던 낱말(그림으로만 보이던 것) 등에 도서관이 더한 영어는 `†` — AI 가 쓴 것.
- 정답은 `content/my-textbook-answers.json` 을 함께 씀. 미얀마어로 적힌 정답은 같은 번호의 영어 보기로 바뀜(my_textbook.mjs 의 EN).
- **미얀마어 원고의 문제·빈칸을 고치면 영어 원고도 함께** 고친다.

## 문장마다 모양 · 영어 듣기 (운영자 요청 2026-12-27)

- '문장마다'는 미얀마어 화면과 같은 모양 — 영어 문장 바로 아래 그 한국어 문장(컴퓨터·휴대폰 모두). 처음에는 컴퓨터에서 좌우 두 칸이었으나 운영자 요청으로 맞춤. 두 칸은 '문단마다'에서.
- **영어 원문도 듣기**: my.js 의 `const SAYEN = false` 를 enJs 가 true 로 바꾼 영어 화면에서만 켜짐(미얀마어 화면 동작은 그대로 — 고친 뒤 두 화면이 읽는 글을 앞뒤로 견줌). 아래 재생 막대에 말 고르기 단추: English(처음 값) → 한국어 → EN → KO(영어 문장 다음 그 한국어), 기억 dd-en-slang. 빠르기는 말마다 따로(영어 dd-en-erate 처음 1, 한국어 dd-en-srate 처음 0.85). 글을 골라 '여기부터 듣기'를 누르면 고른 말로. '하나씩'에서도 EN → KO 는 짝을 함께 읽음. 번역본에만 있는 장(.only)은 늘 한국어. 영어 목소리가 없으면 안내 창이 'English' 로 바뀌어 나옴.
- 영어 읽을 글(cleanE): 아포스트로피는 살리고 괄호 안도 읽음, 빠알리 부호는 떼어 읽음(ā → a, ñ → ny). 문장 나누기에서 Mr.·U.·e.g. 같은 줄임말 뒤는 끊지 않음.
- 꾸밈 표시 `__…__`(밑줄)은 영어 화면에 글자로 보이지 않게 뺌.

## 장을 영어 원서대로 나누기 — en-site.json `chapters` (2026-12-28, DL-0091)
영어 화면의 장은 보통 한국어 본문 차례의 큰 항목으로 저절로 나눈다. 한국어판이 장 순서를 바꾼 책은(원서 7장을 맨 끝으로 옮긴 DL-0091) 옮긴 장 뒤가 모두 한 장으로 묶이므로, 그 책에 `chapters` [["그 장 첫 원서 문단의 첫머리", "한국어 이름(없으면 빈 글)", "영어 장 이름(적지 않으면 그 장 첫 원서 제목)"], …] 을 원서 차례대로 적는다. 첫머리를 못 찾으면 빌드가 멈춘다. 새 책을 넣은 뒤에는 책 소개 차례(Contents)에 원서의 장이 다 있는지, 한 장이 책의 대부분을 차지하지 않는지 늘 본다(check_en_site.py 는 이것을 잡지 못함). DL-0073 『Knowing and Seeing』도 같은 방법으로 나눔(저자 서문이 한국어판 맨 뒤라 Talk 1~9 가 한 장에 묶여 있던 것 — 운영자 요청 2026-12-28).
