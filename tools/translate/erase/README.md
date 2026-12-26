# 덮개 대신 영어 글자 획만 지우기 (2026-12-23, 위대한 해탈 20편)
판(글상자) 바탕의 돌결·그늘·테두리를 살리려고, 네모 덮개를 없애고 원본의 영어 줄마다 바짝 잡은 네모(`erase`) 안의 글자 획만 지운 뒤, 글은 `rect` 에 쓴다.

render.py 상자 값
- `erase: [[x0,y0,x1,y1(,m)],…]` (800px 기준). m 없음 = 둘레와 다른 가는 획만(상자 밖으로 이어진 테두리·그림은 그대로), 1 = 네모 안의 다른 획 모두, 2 = 네모 전체
- `ethr` = 둘레와 얼마나 달라야 획으로 보나(기본 26). 바탕 무늬가 거칠면 50~75
- 이름표·고리처럼 테두리에 바짝 붙은 글은 낱말마다 네모를 테두리 안쪽에 여러 개로(42편 12쪽, 44편 8쪽)

순서 (작업 공간 /home/claude 에 복사해서 씀. 원본 큰 그림은 /home/claude/pw/cache/orig — pipeline/preview.py 를 pw 에서 돌리면 원작 사이트에서 받음. 'HTML' 이 저장된 파일은 지우고 다시 돌림)
1. `conv4.py` — ko 를 HEAD 로 되돌린 뒤 글자 인식으로 영어 줄을 찾아 erase·rect 를 만듦 (**이미 올린 뒤에는 다시 돌리지 말 것** — HEAD 가 옛 덮개 판일 때만)
2. `fix4.py` — 손으로 정한 자리·줄 끊기·더 지울 곳 (낱말이 같은지 확인함)
3. `full.py [편-쪽…]` — 큰 원본으로 그림(/tmp/f), `sheet.py /tmp/f /tmp/fs` 여섯 장씩
4. 검사: `ocr_left.py`(글 없이 지운 그림을 글자 인식), `ink.py`(남은 획), `center.py`(판 가운데서 벗어남), `cmpsize.py`(글씨 크기 전후), `pz.py`·`rsheet.py`(원본과 나란히·눈금 확대)
- border/lines2.py 는 800px 축소본으로 재므로 이 방식에서는 가짜 경고가 많음 → 큰 그림으로 확인

덧붙임
- fix5~8.py: 올린 ko 를 바로 고친 기록(글자 없는 자리까지 지워 무늬가 뭉개진 약 25곳)
- **`hurt.py` 를 꼭 돌릴 것** — 영어 낱말이 없던 자리인데 그림이 바뀐 곳을 원본|지운 뒤로 모아 보여 줌(/tmp/hurt_N.jpg). 모아 보기로는 놓친 손상을 여기서 찾았음. `dots.py` = 남은 마침표 같은 작은 점

## 깨달음 이후 (2026-12-23, 13편 164쪽) — `After-Awakening/`
- 책을 바꿀 때: conv2.py·full.py·pz.py 의 책 이름, hurt.py 의 옛 커밋을 바꿈. `mkdir -p /tmp/w` 먼저. conv4 결과를 /tmp/base 에 복사 → `auto_left.py`(남은 획을 글자색으로 찾아 작은 네모로 더 지움 → /tmp/base2) → `fixA.py`(+fixA_data.py, 손으로 정한 자리) → full.py
- **`clean.py [편-쪽…]`** — 글을 뺀 그림을 원본과 나란히 판만 잘라 보여 줌(/tmp/cs_N.jpg). 얼룩·테두리 손상이 가장 잘 보임. 회차마다 쓸 것
- render.py 새 상자 값(넣은 상자에만 작동)
  - `rowfill: [[네모]…]` = 밝은 판의 어두운 영어를 가까운 바탕색으로 메움. 판 위쪽 그늘에 글이 걸린 곳에서 erase 보다 깨끗함. 네모는 판 안쪽만(테두리·세로 그늘이 들어가면 번짐). `rwide` = 옆으로 긴 낮은 판, `rvert` = 줄표(—)·T 가로획이 남을 때
  - `angle` = 글을 기울임(36편 14쪽), `fs` = 글자 크기 상한(16 아래로 줄일 때. em 은 16 아래로 안 내려감)
- 판이 좁아 글이 넘치면 판을 늘린 조각을 덧댐: fixA.py 의 PATCH(slab) → fix/After-Awakening/patch/ (06편 5쪽, 21편 9·10·11쪽)

## 으뜸 남자 재가 신자들 (2026-12-24, 10편 157쪽) — `Foremost-Laymen/`
색 덮개 책을 가장 빨리 바꾸는 길. **800px 원본(storybooks-review)만 있으면 됨** — 원작 사이트에서 큰 그림을 한꺼번에 받지 말 것(잇달아 받으면 막히고 "One moment, please" 웹 쪽이 옴).
- /home/claude/fl 에 복사해 씀. 책 이름(B)과 기준 커밋(BASE, 덮개 판일 때)을 바꿈
1. `words.py` 원본 영어 낱말 자리(6분) → 2. `panel.py` 판 안쪽을 재고 render.py 의 `wipe` 로 영어만 지움, 줄은 뜻 단위로 다시 끊음(글은 안 바꿈). 한 판에 제목·본문이 있으면 판을 나눠 가짐 → 손으로 정할 쪽은 `man.py`(p 글 자리, R 지울 네모, raw+cap+ko 줄·크기 직접, tight 영어 줄에만 바짝, b 상자 값 더하기)
3. `draw.py [편-쪽…]` 그리기 → `crops.py` 글판만 크게 모아 보기, `chk.py` 글줄이 선에 걸림·남은 영어, `hurt.py` 영어가 아닌데 지워진 곳, `big.py out.jpg 편-쪽…` 진짜 큰 원본으로 몇 쪽만 시험
- 판에 무늬·그림이 붙어 있으면 `tight` 를 켤 것(기본은 판 전체를 지우개 자리로 써서 가장자리 그림이 지워질 수 있음)

## 으뜸 여자 재가 신자들 (2026-12-24, 9편 175쪽) — `Foremost-Laywomen/`
Foremost-Laymen 방법을 다듬은 것. **색 덮개 책은 이제 이 폴더를 복사해 쓸 것**(책 이름과 기준 커밋 ee25914 를 바꾸고 man.py 는 새로).
1. 원본: 원작 책 PDF 하나(`https://dharma-storybooks.net/<책>/<책>.pdf`)를 받아 `pdfimages -j` → `pdfmap.py` 로 쪽 짝짓기(순서가 하나씩 밀릴 수 있음, 빠진 쪽은 사이트에서 몇 장만) → `pdfsetup.py` 로 rev(800)·orig(1600)·full(2645). 원본 미리보기 작업을 기다릴 필요 없음
2. `words.py` → `words2.py`(글상자마다 잘라 한 번 더 인식 — 빠진 줄이 거의 없어짐. 결과에서 OCR 낱말 목록에 있는 것만 남김) → `panel.py` → `meas.py`(지운 그림과 원본의 차이로 영어 자리와 그 가운데를 정확히 잼) → `panel.py` 한 번 더. 글이 원작 영어의 가운데에 앉고, 글씨 0.16배 올림까지 들어 있음
3. 손으로: man.py 의 `BR('편-쪽','줄/줄/줄')`(/ 가 줄바꿈, 낱말이 바뀌면 same.py 가 알림), `RR`(지울 네모), `LB`·`CC`(이름표 크기·가운데), `p`(글 자리)
4. 검사: `same.py`(낱말 비교) → `drawb.py`+`cropsb.py`(진짜 큰 원본으로 그려 글판 확대) → `six.py`(온쪽 여덟 장씩) → `chk.py`(남은 영어·선 겹침) → `hurt.py`(지워진 장식) → `longl.py`(통째로 지워진 테두리 선)
- 모서리 장식·잎이 든 판, 테두리에 바짝 붙은 어두운 판은 RR 로 영어 줄에만 바짝. 테두리가 군데군데 끊기면 `wcut` 를 켜고 네모를 테두리 안쪽에

## 으뜸 비구니들 (2026-12-24, 13편 283쪽) — `Foremost-Nuns/`
Foremost-Laywomen 방법 그대로, 고친 점만. **다음 색 덮개 책은 이 폴더를 복사해 쓸 것**(책 이름, 기준 커밋 d883bca, 작업 폴더 /home/claude/fn 을 바꾸고 man.py·mkbase.py 의 SEED·panel.py 의 JOIN/TITLE 은 새로).
- 순서: pdfmap(짝 맞추는 그림은 storybooks-qa 가지) → pdfsetup → `mkbase.py`(덮개 판을 fn/base 에 풀고 seed 상자에 네모를 줌) → words → words2 → `run.sh`(panel→meas→panel→same) → drawb → six·cropsb → `go.sh`(한 바퀴 모두, 약 13분 — 뒤에서 돌릴 것)
- panel.py: 제목+본문이 이어진 상자는 글자 높이·굵기로 영어 줄을 제목/본문으로 스스로 나눔
- 새 검사: `cmp.py out.jpg 편-쪽:x0,y0,x1,y1 …`(원본 위·새 그림 아래, 고친 곳 확인용), `specks.py`(지운 그림의 영어 자리 둘레에 남은 점·꼬리)
- man.py 요령: `W([[네모]])` 는 글 없이 그 네모만 지움(테두리에 붙은 한 글자·마침표) — 반드시 `post=` 로(`pre=` 는 재는 번호가 밀려 글이 깨짐). `tight` 는 영어 인식이 빠진 줄이 있으면 영어가 남으므로 R 을 직접 줄 때는 켜지 말 것

## 자따까말라 (2026-12-24, 34편 500쪽) — `Jatakamala/`
Foremost-Nuns 를 다듬은 것. **글이 판 없이 그림(수채화) 위에 바로 있는 책은 이 폴더를 복사해 쓸 것**(책 이름, 기준 커밋 7bc7caa, 작업 폴더 /home/claude/jm 을 바꾸고 man.py·extra.json 은 새로). 돌리는 순서는 같음(pdfmap → pdfsetup → mkbase → words → words2 → run.sh → drawb → six·cropsb).
- panel.py 새 기능: 그 쪽 영어 낱말표(data/ocr)로 진짜 글줄만 고름(장식을 글자로 읽은 줄을 버려 그림이 안 지워짐), 인식이 놓친 낱말을 글자색으로 이어 찾음(grow), 제목·본문을 한 덩이로 위아래 자리 잡음(TP), 글이 그림에 닿으면 '그림에 닿음'으로 알림. 지우개는 글줄마다 따로(tight 가 기본)
- 새 검사 `left2.py`(resid.py 를 먼저 돌려 /tmp/cl 을 만듦): 글 없이 지운 그림에 남은 영어·낱글자를 모아 /tmp/left_N.jpg. **`addx.py 번호…`** 로 그 번호를 extra.json 에 넣으면 다음 panel.py 가 지움 — 남은 영어를 0으로 만드는 가장 빠른 길
- man.py: `T('편-쪽',i,가운데x,위y,'줄/줄',크기)` 글 자리·줄·크기를 직접, `X('편-쪽',[[네모]])` 그 네모만 지움, `TX` 글을 두 덩이로 나눌 때. 무늬 위 글자처럼 지우개로 안 되는 곳은 조각을 만들어 fix/Jatakamala/patch/ 에 두고 b=dict(patch=…,patch_rect=…,wipe=None)
- 뒤에서 돌리는 작업은 10분에 끊기므로 drawb(4분)·resid(1분 반)·left2(3분)를 나누어 돌릴 것

## 율장 이야기 (2026-12-26, 40편 가운데 31·39편 50쪽만) — `Vinaya-Stories/`
Jatakamala 를 복사한 것(기준 커밋 2306b7a, 작업 폴더 /home/claude/vs). 원본이 보관함에 31·39편만 있어 도구의 파일 찾기를 `3[19]*.json` 으로 좁혀 돌렸음 → 저장소 판은 `*.json` 그대로이니 있는 편에 맞게 바꿀 것.
- 돌판에 글이 새겨진 책이라 영어 인식이 가끔 한두 글자를 놓침 → R 에 영어 줄마다 네모(위로 넉넉히). 판 테두리에 닿는 곳만 `b=CUT`(wcut), 넓은 네모에 CUT 을 쓰면 테두리가 깎임. 그늘 위 글은 획만 메운 조각(`patch31.py`).
- **올리기 전에 `up.py 편이름:쪽:x0,y0,x1,y1 …` 로 2645px 로 늘려 그려 볼 것** — 1600px 미리보기에서 지워진 이름표 영어(39편 11쪽)가 진짜 큰 그림에서는 그대로 남았음. 테두리에 바짝 붙은 작은 이름표는 지우개(wipe) 말고 획만 메운 조각(`patch39.py`, 크기와 상관없음). 올린 뒤에는 `live.py` 로 올라간 큰 그림에서 남은 영어를 찾음.

### 율장 이야기 나머지 38편 656쪽 (2026-12-26)
원본은 운영자가 받은 책 PDF 두 개(309+398쪽 = 표지 1 + 그림 706)에서 `pdfimages -j`. 400MB 넘는 파일은 나누어 받음(.dat 조각을 cat 으로 이음). 원본은 storybooks-orig 가지에 60장씩 나누어 올림(`pushorig.sh`).
**다음 색 덮개 책도 이 폴더를 복사해 쓸 것.** 순서: pdfmap → pdfsetup → mkbase → words(16분) → words2(8분) → **inkw.py** → run.sh → finish.py(20분, 뒤에서) → patchz.py → zfix.py → place.py → 검사(left3 → x3sheet, dmg, chk1, six15).
- `inkw.py`: 글자 인식 대신 판 바탕에 둘러싸인 먹색 획을 찾아 글줄 네모를 만듦(→ /tmp/w/fl3.json). 인식이 놓친 낱말이 거의 없어짐
- `finish.py`(+`mp.py` 손으로 정한 쪽): 글 자리·줄바꿈·크기를 함께 찾음(테두리·그림에 걸리지 않는 곳). 입력 snap/cur(새 배치)·snap/old(`OLD=1 bash run.sh`). `reflow` 가 제목과 문장을 나누는데 가끔 틀림 → 제목 목록은 place.py 의 TI
- `patchz.py 편-쪽…`(+`zopt.py`): **네모째 지우면 그림(손·잎·테두리)이 뭉개지는 쪽은 글자 획만 골라 메운 조각**으로. z=더 지울 자리, no=건드리지 않을 자리, y=no 안에서도 지울 자리, poly=휘어진 글자 자리, abs=이보다 어두운 것만, light=밝은 글자. 둥근 고리 위 글자는 `ring16.py`(극좌표)
- `dmg.py`: 글자가 아닌 그림이 지워진 곳을 원본|지운 뒤로 보여 줌(/tmp/dmg_N.jpg). 결과 dmg.json 을 zopt 의 no 로 되먹이면(`_auto`) 대부분 되살아남. `left3.py`+`x3sheet.py`: 남은 영어 조각 모아 보기
- `place.py`: 판 안을 직접 잰 자리(P: 가운데x,y,폭,높이), 이름표(LB), 줄까지 정한 글(KO), 조금 옮기기(DY). **rect 높이가 줄 수×크기×1.25 보다 작으면 render 가 글씨를 줄이므로** 끝에서 넉넉히 키움
- 되살릴 자료: data/fl3.json·x3.json → /tmp/w, data/f2 → snap/f2 → `zfix.py; place.py`
