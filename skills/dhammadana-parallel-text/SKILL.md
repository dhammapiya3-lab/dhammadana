---
name: "dhammadana-parallel-text"
description: "법보시 도서관(dhammadana.kr) 책에 '원서 대조'(한국어 본문 ↔ 원서 짝)를 새로 만들거나 다시 만들거나 짝을 고치고 검수할 때 사용."
---

# 원서 대조 만들기·고치기·검수 (법보시 도서관)

저장소: dhammadana. 운영자는 컴퓨터 작업에 익숙하지 않으니 **쉬운 한국어로, 단계별로** 보고한다.

## 먼저 읽을 것 (늘)
1. `sh tools/whatsnew.sh` — 다른 대화 변경·지침(CLAUDE.md) 변경 확인. 지침이 바뀌었으면 운영자에게 알림.
   - **main 이 아닌 작업 갈래(예: dl0055-review)에서 일할 때는 주의**: whatsnew.sh 가 main 으로 rebase 하려다 충돌로 멈출 수 있다(2026-12-06). 멈추면 곧바로 `git rebase --abort` 하고, 갈래에서는 `git fetch origin main` 뒤 `git log`·`git diff <마지막 확인> origin/main -- CLAUDE.md` 로만 확인한다. 짝 자료는 그 책 본문이 있는 갈래에 올린다(main 에 합치기 전이면 갈래에).
2. CLAUDE.md 의 '원서 대조해서 읽기'·'원서 대조 짝 검사 — 지침'·'여러 원서 함께 대조' 항목.
3. 프로젝트 문서 「원서-대조-만들기-검수-매뉴얼」 — 자세한 순서·옵션·함정은 모두 여기. 이 스킬과 다르면 매뉴얼·지침이 기준.
4. 그 책의 `docs/books/<ID>.md` 「원서 대조」 (예전 명령·손 짝·남은 일).

## 원칙
- 한국어 본문과 원서 글은 **한 글자도 바꾸지 않는다** — 짝(글자 자리)만 `content/parallel/<ID>.<말>.json` 에 (말: en·my·th·pi).
- 판권 면에 없는 판본 정보는 지어 넣지 않는다. 원서 출처 주소는 운영자가 준 것만.
- 운영자가 말하지 않으면 원서 TTS 는 만들지 않는다. DL-0001 원서 차례는 손대지 않는다.
- 구조 검사만으로 '검수 끝'이라 하지 않는다 — 내용 검수를 고칠 곳 0 이 될 때까지 되풀이.

## 순서 (요약 — 자세한 것은 매뉴얼)
1. **판본 읽기**: 원서 판권 면 → 책 JSON `parallel_editions` [{lang,title,by,edition,url,note}], PDF 쪽 ↔ 인쇄 쪽 관계.
2. **원서 글 뽑기** → `tools/out/parallel/<ID>.<말>.paras.json` (글자층 PDF: `tools/parallel/en_dl<번호>.py`, 스캔본: 「미얀마어-PDF-필사-검수-매뉴얼」, VRI 빠알리: `pi_dl<번호>.py`). 뽑은 글자가 PDF 와 같은지 확인. 원서 각주는 쪽을 넘어도 하나로.
3. **짝짓기**: `tools/parallel/run_dl<번호>.sh` 에 명령을 모두 적고 `align.py` (--pin·--seg·--spin·--move·--ko-skip 등). 미얀마어·태국어는 영어 짝을 다리로(pivot_my.py·pivot_th.py). LaBSE 가 없는 환경이면 다시 돌리지 말고 5번 도구로만 고친다.
4. **차례 줄**: `python3 tools/parallel/toc.py <ID> <말>` (손 짝 toc_pins.json).
5. **고치는 도구 — 늘 이 순서** (두 번 돌려도 같음):
   - `python3 tools/parallel/fix_heads.py <ID> <말> --write` — 제목·본문 섞임 나눔
   - `python3 tools/parallel/ofn_fix.py <ID> <말> --write` — 목록 `ofn_<ID>.<말>.tsv` (name·mark·split·append·kind·attach·sub·orphan-sup; 각주 이름 '*3'→위첨자 *, 'p26-1'→1)
   - `python3 tools/parallel/repair.py <ID> <말> --write` — 목록 `repair_<ID>.<말>.tsv` (cut·join·absorb·regroup…item…end·ok)
   - `python3 tools/parallel/mark_verse.py <ID> <말> --write` — 게송 v, 아닌 것은 `verse_skip.tsv`
6. **짝 검사**: `python3 tools/parallel/check_pairs.py <ID>` → 나온 곳을 모두 읽고 0 으로 (① 번호 항목 같은 번호끼리 ② 제목·본문 섞지 않음 ③ 원서 각주 이름·표시 ④ 게송 표시). 다시 돌린 짝은 앞 짝(git)과 견줌.
7. **내용 검수**: 1회차 낮은 짝·check_pairs 나온 곳·손 짝 둘레 모두 읽음 → 2회차 바뀐 짝 전부 HEAD 와 견줌 + 무작위 30 → 고친 것이 있으면 또 한 회차, 0 이 될 때까지. 화면: `NAV_PAR=para python3 tools/check_nav.py <ID>`, `NAV_PAR=sent …`, 휴대폰 크기도, 원서 각주 창 몇 곳.
8. **한국어 본문을 고쳤으면**: 문단 수가 같으면 `python3 tools/parallel/shift.py <ID> <고치기 전 본문 JSON>` (빠뜨리면 문장 끝이 잘림), 문단이 바뀌었으면 run 스크립트 다시 + 5~7.
9. **마무리**: 소식 글 `content/news/2026-11-25-parallel.md` 목록·권수, `docs/books/<ID>.md` 「원서 대조」 기록, 모든 책에 해당하는 새 규칙은 CLAUDE.md 에 한 줄 + 매뉴얼도 함께 고침. commit (`git commit`) → `git pull --rebase` → push → `sh tools/whatsnew.sh --mark`.

## 보고 양식
- 문장 짝 수·평균 뜻 비슷함, 원서에만·한국어판에만 있는 부분.
- **구조 검사**(check_pairs·check_nav 결과)와 **내용 검수**(몇 회, 회차마다 고친 수, 마지막 0)를 나눠서.
- 확인하지 못한 것·대략 처리한 것, 운영자께 여쭐 곳 목록(고칠 것으로 세지 않음).

## 자주 겪은 함정
- 번호 목록이 쪽을 넘으며 한 칸씩 밀림 → repair cut.
- 한국어판이 목록 순서를 바꿈 → regroup.
- 제목이 앞 문장 짝에 붙음 → fix_heads.
- 본문 교정 뒤 shift.py 빠뜨림 → 8번.
- 오래된 커밋으로 짝 자료를 되돌리면 그 뒤 손으로 고친 것이 사라짐 → 지금 파일에서 필요한 곳만.
- 미얀마어는 관계없는 문장도 점수가 높게 나옴 → --base 또는 영어 다리.