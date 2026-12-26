# 원작 그림책 번역 도구 (Claude 작업용)

스킬 `storybooks-translate-story`·`storybooks-review-rounds` 가 쓰는 도구. 자세한 순서는 스킬에 있음.

- `paths.py` — 작업 폴더 자리(SB=storybooks-src, REV=storybooks-review 원본 그림). 기본 /home/claude/sb, /home/claude/rev
- `mont.py 책 이야기` — 원본 그림을 두 장씩 1000px 몽타주로(/tmp/x/oN.jpg). 번역 대본의 좌표는 이 몽타주 기준(M()이 800px 로 바꿈)
- `common.py` — 대본용 도구: S·SL(밝은 덮개)·D(어두운 덮개)·X(덮기만)·M(좌표)·run()
- `build.py`·`auto.py` — 번역 파일(ko/<책>/<이야기>.json) 만들기 + 미리보기(/tmp/pv/<이야기>/)
- `pvg.py 이야기` — 미리보기를 네 장씩 모아 보기(/tmp/x/gN.jpg)
- `engscan.py 책 이야기` — 글자 인식으로 남은 영어 찾기(일부러 둔 빠알리 게송은 걸림 — 무시)
- `qa.py 이야기 책` — render.py 자동 검수 결과
- `specks.py 책` — 글을 빼고 덮개만 그려 덮개 안에 남은 점·꼬리 자국 찾기(가장자리 자국은 못 잡음)
- `examples/` — 실제로 쓴 대본 보기
- `sizes.py 이야기 책` — 쪽마다 실제로 그려진 글자 크기(800px 기준) 목록. 16 목표, 12 아래면 고침
- `examples/common_mh.py` — 마하시 책용(2026-12-23): 지우는 네모(r)와 글 쓰는 네모(t)를 나눔 — 글씨를 키우려고 글 자리를 넓혀도 테두리·얼굴이 지워지지 않음. EM([네모들],글) 은 줄마다 너비가 다른 둥근 판·휜 띠용. 보기: `examples/Mahasi-03.py`
  - `PB(판 네모, 제목, 제목크기, 제목 지우는 네모, 본문(줄바꿈 없이), 본문 지우는 네모, …)` (2026-12-23): 좁은 판에 제목과 본문을 겹치지 않게 앉히고, 가장 큰 글씨와 줄바꿈(쉼표·마침표 뒤 우선, `/` 는 꼭 끊는 자리)을 저절로 정함. `one=True` = 제목·본문 영어를 한 네모로 지움(사이에 g·y 꼬리 얼룩이 안 남음), `keep=[…]` = 모서리 무늬 남기기. 보기: `examples/Mahasi-15.py`
- `examples/common_sas.py` — 바탕 판 위 글(사사나왕사처럼)용: E·EL = 덮개 없이 영어 글자만 지우고(바탕 무늬·빛줄기 그대로) 한글을 씀, EW·EK = 남은 자국 지우기만, LB = 이름표, P = 판 하나 한 색 덮개. 금빛 테두리 글자 속이 남으면 grow=4~5. 보기: `examples/Sasanavamsa-01.py`

## review/ — 되풀이 검수 도구 (2026-12-14, 아시아의 빛·네 부자)
`cd /home/claude/sb` 에서 `python3 tools/translate/review/<도구>` 로 실행.
- `rall.py 책 [이야기..]` — ko 파일로 모든 쪽을 다시 그림(/tmp/r/책/이야기/NN.jpg) + 여섯 장씩 모아 보기(/tmp/r/책/six_이야기_K.jpg)
- `cmp.py 책 out.jpg "이야기:쪽:x0,y0,x1,y1" ...` — 원본(위)·지금(아래)을 잘라 크게(rall 뒤에)
- `try.py 책 이야기 쪽 상자N '{json}' ... x0,y0,x1,y1` — 상자 하나의 설정을 여러 가지로 바꿔 그려 비교(/tmp/try.jpg, 위부터 원본·지금·바꾼 것들). null 은 그 열쇠 빼기
- `bigerase.py 책` — 상자가 함께 지우는 큰 그림 덩어리 찾기(nobig 을 켰을 때 달라지는 곳)
- `specks2.py 책` — specks.py 에서 원래 그림 그대로인 곳은 빼고 '새로 생긴' 점·얼룩만(tools/translate 에서 PYTHONPATH=.:../../pipeline 로)
- `stampchk.py 책` — data/rendered_stamp.json 이 지금 ko 파일과 맞는지(다시 그리기가 끝났는지)
render.py 새 선택(상자에 넣을 때만): `smooth: N`(둘레 색을 넓게 흐려 메움 — 어두운 그림자·수채 바탕에서 줄무늬 없이), `blurbox: N`(지운 뒤 상자 안을 고른 띠로).
- `review/conv.py 책 이야기..` — 밝은 바탕 덮개(cover 색) 상자를 '영어만 지우기'(cover:null whole)로, 글씨 크기·줄 수 같을 때만. 금빛 글은 thr 60 + smooth 25 가 깨끗(법구경 12-14), 회색 그림 위 검은 글은 thr 120 + nobig
- `review/covchk.py 책 [이야기..]` — 덮개 색과 둘레 색 차이·둘레 표준편차
- 주황·단색 바탕 이름표는 `fill: true`(바탕색으로 칠하기)가 가장 깨끗(네 부자 2편 11쪽)
- `patch: '저장소 안 그림 자리'` + `patch_rect: [800px 네모]` + `rect`·`ko` — 그림(꽃 등) 위에 밝은·어두운 영어가 섞여 상자 하나로 못 지울 때, 미리 깨끗이 지운 그림 조각을 덧대고 그 위에 글을 씀(2026-12-23, 법구경 4.1 6쪽). 조각 만들기 보기: `examples/patch_Dhammapada-04-01-06.py`
- `zoom.py 이야기 나올그림.jpg 쪽:x0,y0,x1,y1 …` — 원본(왼쪽)과 한글판(오른쪽)을 나란히 크게(법구경, 좌표 800px). 2회차 검수에 씀 (2026-12-23)
- render.py `keep: [[x0,y0,x1,y1], …]` — 상자(rect) 안에서 지우지 않고 남길 자리(잎·얼굴 등). 상자를 글줄 사이에서 둘로 나누면 이웃 글자가 번져 얼룩이 생기므로, 나누지 말고 이것을 쓴다. 지우는 네모와 글 쓰는 네모를 나누려면 `parts` (보기: `examples/Dhammapada-04-04.py` 의 P) (2026-12-23)
- `smooth` 는 thr·dark 없는 밝은 바탕에서 검은 줄이 생길 수 있음 — 밝은 바탕에는 쓰지 않는다 (법구경 4.4)
- **여러 편을 동시에** (2026-12-23): 에이전트마다 `XD=/tmp/x/<이야기>` 를 붙여 mont.py·pvg.py 를 돌린다(그림이 서로 덮이지 않게). git 은 주 대화만.
- **여러 편 동시 작업용 에이전트 지침**: AGENT_BRIEF.md (주 대화가 /home/claude/tr/dhp/ 에 복사하고, 편마다 원전 글을 pali/<이야기>.txt 로 뽑아 준 뒤 한 편씩 맡김. 돌아오면 주 대화가 원본과 나란히 다시 보고 용어를 맞춘 뒤 한꺼번에 올림)
- `examples/common_mun.py` — 아잔 만 책용(2026-12-23): common_mh 와 같되 정한 줄 바꿈이 저절로 꺾이지 않게 글씨 크기를 글 자리에 맞춤, 글 자리 높이는 저절로 늘림. 15 아래면 '작음' 알림. 보기: `examples/Ajahn-Mun-03.py`
- `review/strip.py out.jpg 이야기:쪽[:x0,y0,x1,y1] ..` — 원본(위)·글 뺀 그림(아래)을 나란히: 테두리·그림이 함께 지워진 곳과 얼룩 찾기(책 이름은 파일 안 Ajahn-Mun). `review/zz.py 이야기 쪽..` — 고친 쪽만 모아 보기(/tmp/x/z.jpg). `review/lines.py 이야기 책` — 영어 줄 자리 찾기. `review/edgechk.py 책` — 지우는 네모 가장자리에서 바뀐 곳 목록(많이 잡힘, 참고용)

## wipe — 영어 글자만 한꺼번에 지우기 (2026-12-23, 마하시 16편부터)
- render.py 상자 값 `wipe: [[x0,y0,x1,y1],…]`(800px, 영어를 넉넉히 감싼 네모) — 네모 밖으로 이어진 테두리·무늬·그림은 지우지도, 메우는 색으로 쓰지도 않음. `wipe: []` = 지우지 않고 글만 씀. 함께 쓰는 값: `wgrow`(글자 둘레 그림자까지 넓혀 지움 4~9), `wcore`(진한 획 기준, 바탕과 비슷한 금빛 첫 글자는 14), `wthr`, `wcut`(테두리에 붙은 글자를 네모에서 잘라 지움 — 네모를 테두리 안쪽에 바짝).
- 대본에서는 run 앞에 `AUTO(T,SID)` 한 줄(examples/common_mh.py, 보기 Mahasi-16~21.py). E·PB 는 그대로 쓰면 됨.
- `erase/wipe_out.py 이야기…` — 지우는 네모 밖에서 바뀐 곳 찾기. `erase/hires.py 나올.jpg 이야기:쪽 …` — 큰 그림 크기(2645px)로 늘려 그려 보기: 800px 에서는 멀쩡해도 큰 그림에서 남는 영어를 미리 찾음(꼭 돌릴 것).

- 아잔 만 9편부터 (2026-12-24): 대본 끝에 `AUTO(T,SID,book=BK)`(wipe) — 지우는 네모를 넉넉히 잡아도 됨. 금 간 벽에 글자가 붙어 남으면 그 상자에 `w=dict(wcut=True)`. 그림 위 기운 글자는 `examples/patch_Ajahn-Mun.py` 로 지운 조각(fix/Ajahn-Mun/patch)을 덧대고 `FREE(…, angle)`. `review/zm.py 나올그림.jpg 이야기:쪽:x0,y0,x1,y1 …` — 원본(왼쪽)·한글판(오른쪽)을 지금 ko 파일로 바로 그려 크게(아잔 만 책)
- **올라간 진짜 큰 그림 받기** (2026-12-24): `https://files.dhammadana.kr/storybooks/<책>/<이야기>/big/NN.jpg`, 원본은 `https://dharma-storybooks.net/<책>/<OCR json 의 img>` — 작업 공간에서 curl 로 바로 받아짐. 원본·글 뺀 것·한글판을 나란히 놓고 봄.
- **글이 아래로 처짐**: 글꼴(고운돋움) 때문에 글이 rect 가운데보다 글씨 크기의 0.17배 아래에 앉음 → 테두리 있는 판에서는 rect 를 `0.17*em` 만큼 올려 잡을 것(마하시 16~21 은 고침, 작은 이름표는 아래 테두리에 닿기 쉬움). `review/touch.py` = 글이 테두리에 닿은 곳 찾기.
- `em` 은 넓은 rect 에서 16 아래로 안 내려감 → 16보다 작게 쓰려면 `fs`. 단색 이름표에 `wipe` 를 쓸 때 네모가 이름표 밖 종이까지 나가면 옅은 얼룩이 생김 → 이름표 안쪽에 바짝(마하시 16편 8쪽).
- 빛나는 금빛 제목(그림자까지 넓게 지워야 함)은 `patch` 로 둘레 색을 이어 메움: `examples/patch_Mahasi-19-12.py`

## 큰 원본으로 한꺼번에 검수 (2026-12-24, 디빠 마)
- `review/orig_all.py 책 [이야기 번호..]` — 큰 원본(cache/orig/<책>)에 ko 파일을 그려 여섯 장씩 모아 보기(/tmp/ob/<책>/s_NN_K.jpg)와 남은 영어 낱말. **800px 미리보기에서 멀쩡해도 큰 그림에서 영어가 통째로 남는 쪽이 있음**(디빠 마 09편 5쪽, 굵은 삼베 결). 글자 인식도 놓칠 수 있으니 눈으로 볼 것.
- 새 책 원본은 원작 사이트의 책 PDF 하나(그림이 원본 크기 그대로 들어 있음)를 받아 `pdfimages -f 2 -j` 로 뽑아 cache/orig/<책>/images/ 에 원래 이름으로 넣으면, 받기 작업을 기다리지 않고 `NOPROBE=1 python3 pipeline/fetch_ocr.py 책`·`preview.py 책` 을 바로 돌릴 수 있음(PDF 첫 쪽은 표지, 장 수가 목록과 같은지 확인).
- 휜 띠·천 결·나무 간판 위 영어 지운 조각: `examples/patch_Dipa-Ma-*.py`. `review/zm.py`·`strip.py` 는 `BOOK=책` 으로 책을 고름.
- **열 가지 바라밀(Perfections, 2026-12-24)**: `examples/common_pf.py`(common_mun + 글 0.15배 올림 + 정한 크기 그대로 fs) — FR(지우지 않고 글만, 기울기)·RC(기운 글)·CELL(표 칸)·go(). 보기 `examples/Perfections-01~10.py`.
- `review/left_pf.py` = 원본 큰 그림에서 지우는 네모 안에 남은 영어 획 찾기(끝이 False 인 것이 진짜 의심, 800px 에서는 안 보이고 큰 그림에서만 남는 것을 잡음), `review/touch_pf.py` = 글이 테두리에 닿은 곳(값 700 위는 꼭 볼 것), `review/full_pf.py` = 원본 크기로 모두 그려 글자 인식. 원본 그림은 /home/claude/orig/<파일> 에 둠. 원작 책 PDF 하나에서 `pdfimages -j` 로 꺼내면 사이트 원본과 같음(39장 대조해 모두 같음 확인).
- 아잔 만 19~22편 (2026-12-24): `review/hz.py` — 큰 원본으로 그려 원본·한글판을 나란히. 둥근 띠 위 휜 글자는 극좌표로 펴서 지운 조각(`examples/patch_Ajahn-Mun-19.py`). 좁은 판에서 16 아래로 쓸 때는 AUTO 뒤에 그 상자의 `fs` 를 정함(안 하면 줄이 꺾임, `examples/Ajahn-Mun-22.py`). `angle` 은 + 가 왼쪽 아래→오른쪽 위.
- 아잔 만 1~22편을 `review/left.py Ajahn-Mun` 로 훑어 800px 에서 안 보이던 곳을 고침(2·7·10·12·14·15편). 금 간 줄에 글자가 붙으면 그 글자만 작은 네모 + wcut. 작은 이름표는 wipe 가 큰 그림에서 통째로 못 지울 수 있으니 조각(`examples/patch_Ajahn-Mun-12.py`)으로. patch 는 가장자리 약 5(800px)가 흐려 섞이므로 글자보다 8 넘게 넉넉히.
- **옛 방식 책을 큰 그림으로 고치기** (2026-12-24, 마하시 1~15편): `review/bigcheck/` 를 /tmp 에 복사해 씀(책 이름 Mahasi 는 파일 안). ① `dl.sh` 큰 원본 받기(/tmp/orig, /tmp/big/list 준비) ② `wipeconv.py` 상자마다 지우던 것(얼룩·테두리 손상)을 쪽마다 `wipe` 하나로, 쪽별 설정은 /tmp/wopt.json ③ `rr.py 폴더 blank|full [쪽…]` 큰 원본에 그림 ④ `cen.py`→`shift.py` 글 덩이가 판 가운데보다 처진 만큼 올림 ⑤ `wsheet.py orig,blank2,cur 나올이름 쪽…` 원본|지운 것|지금 나란히 ⑥ `ocr.py` 남은 영어, `touch.py` 닿은 글. 쪽 한 장에 밝은·어두운 바탕이 섞이면 `sep` 으로 따로 지워야 색이 안 번짐(9편 4쪽)
- 아잔 리(Ajahn-Lee, 2026-12-24): `examples/common_lee.py`(common_pf 와 같음, `PT` 덧대기), 보기 `examples/Ajahn-Lee-01~04.py`. 원본은 책 PDF(https://dharma-storybooks.net/Ajahn-Lee/Ajahn-Lee.pdf, 244쪽 = 표지 1 + 그림 243)에서 `pdfimages -j`. `review/left_pf.py`·`touch_pf.py` 는 `BOOK=책 ONLY="01 02"` 로 다른 책도 됨(원본은 cache/orig/<책>). 어두운 나뭇잎 위 밝은 글자는 `patch_Ajahn-Lee-01.py`.

## 법구경 큰 원본 검수 (2026-12-24, 5.11~5.13편)
- `review/dhp_big.py 이야기 [쪽…]` — 큰 원본을 /home/claude/orig 에 받아 원본·한글판 나란히($XD/bigNN.jpg). `review/dhp_crop.py 나올그림.jpg 이야기:쪽:x0,y0,x1,y1 …` — 한 자리만 크게. `review/dhp_lost.py 이야기…` — 글과 함께 지워진 그림(옷·물감 번짐) 찾기: 제목 금빛 글자도 걸리니 걸린 자리는 눈으로 확인.
- 그림 위 흰 글자: 획만 골라(top-hat) 지운 조각을 덧대고 글 상자는 `wipe: []` — 옷·얼굴이 검게 뭉개지지 않음(`examples/patch_Dhammapada-05-11-11.py`).
- 아잔 만 23~26편 (2026-12-24): E 의 em 은 폭만 보고 줄어드니(높이는 저절로 늘림) 두루마리·좁은 판은 줄 수를 먼저 줄이고 AUTO 뒤에 `fs` 를 정함(`examples/Ajahn-Mun-25.py` 끝). 판 위 테두리에 붙은 첫 줄 글자가 남으면 첫 줄만 `w=dict(wcut=True)` 네모로 따로. 획만 골라 지우는 조각(여러 다각형)·간판을 줄마다 옆 색으로 칠하기: `examples/patch_Ajahn-Mun-26.py`.

## 글판을 무늬째 키우기·줄바꿈 자동 (2026-12-24, 아잔 차)
- `examples/common_ch.py`: `A(지우는 네모, 판 테두리, 줄바꿈 없는 글, ch=모서리 깎임, mg=틈)` — 판 모양(깎인 모서리·둥근 판)에 맞춰 줄을 저절로 끊고 가장 큰 글씨로 앉힘. `TB(…제목, 본문…)` = 제목+본문. D 가 붙으면(DA·DTB·DZT) 어두운 판의 밝은 글.
- `examples/zoomplate.py`·`ZT(…, sc=배율)`: 판이 좁아 글씨가 14 아래로 작아질 때, 원본 판을 무늬째 도려내 키워 얹고 옛 자리는 둘레 그림으로 메움(조각은 fix/Ajahn-Chah/patch/편-쪽z.png). 얼굴에 닿지 않게 ax·ay·dx·dy 로 자리를 정하고, 도려낸 모양이 틀리면 poly 로 꼭짓점을 줌. 만든 조각은 꼭 눈으로 볼 것.
- `examples/patch_Ajahn-Chah.py`: 그림 위에 바로 쓰인 영어 지우기 — 기본은 비슷한 그림 조각으로 메움(SHIFTMAP), `hat=`(둘레보다 밝거나 어두운 획만), `soft=`(넓게 깔린 글 자리를 부드럽게). `review/` 의 orig_all·left 는 책 이름을 줘서 그대로 씀.
- 아잔 만 27~30편 (2026-12-24): 나무 줄기처럼 결이 있는 그림 위 글자는 wipe 가 네모꼴로 뭉개므로 획만 메운 조각(`examples/patch_Ajahn-Mun-27.py`). 이름표에 큰 글자가 꽉 차 가장자리 글자가 남으면 `w=dict(wcut=True)`. `touch_pf.py`·`left_pf.py` 는 BOOK·ONLY 를 매번 export 해야 함(안 하면 다른 책을 찾다가 멈춤).
- 아잔 차 2·5~12편 (2026-12-24, 책 끝): `common_ch.py` 의 ZT 에 `top`(판 위쪽에 남기는 높이 — 그대로 두는 태국 글자 줄), `side`(양옆 무늬 너비), `up`(글을 올림). '아잔 ○'·'왓 빠○'는 줄 끝에서 갈라지지 않음, 다른 말은 \u00a0 로 묶음. `zoom(clr=[네모…])` = 키운 판 밖에 남은 옛 판 조각을 둘레 색으로 지움. 끝이 테두리에 붙은 글자가 남으면 `w=dict(wcut=True)`(zoom 안에서는 `wk=dict(cut=True)`), 어두운 판에 글자 그림자 얼룩이 남으면 `w=dict(wgrow=6)`. 지우는 네모는 영어 첫·끝 글자보다 넉넉히(두루마리는 판 네모보다 바깥까지, 11편의 `ex`).
- `review/dhp_con.py 이야기 쪽,쪽,… 나올그림.jpg` (2026-12-24, 법구경 6.2~6.4) — 밝은 바탕의 대비를 크게 키워 원본(왼쪽)·한글판(오른쪽)을 나란히: 지운 자리의 옅은 얼룩 찾기.
- `review/stain.py 책 원본폴더 한글폴더` (2026-12-26) — 글을 지운 자리에 원본에 없던 얼룩이 생겼는지 바탕색끼리 견줘 찾음(/tmp/stain_책_N.jpg). `review/con.py 나올그림.jpg 책 편-쪽 …` — 대비를 3배로 키워 원본(왼쪽)·한글판(오른쪽)을 나란히. 얼룩처럼 보여도 원본에 있던 번짐일 수 있으니(자따까말라 12편) 고치기 전에 꼭 견줄 것.
- 원작 사이트가 PDF 대신 'One moment, please' 화면을 보내면 다시 받지 말고, `jobs/review_big.txt`·`jobs/review_stories.txt` 에 책 이름을 적어 올림 → 자동 작업이 **보관함에 있는 원본만으로** storybooks-review 가지에 800px, `_big/<책>/` 에 1600px 을 만듦(원작 사이트에 새로 요청하지 않음).

## 반떼 지 자서전 (Bhante-G, 2026-12-26)
- `examples/common_bg.py`: `P(지우는 네모(들), 글 쓰는 네모, 줄바꿈 없는 글, em, a='l'|'c', dark)` — 가장 큰 글씨와 고른 줄바꿈을 저절로 정함(문단은 `\n`, 붙일 말은 `_`). 좌표는 800px 그림 그대로. 보기 `Bhante-G-01~05.py`. 큰 원본으로 보기: `review/orig_all.py Bhante-G 01 …`.
- 원본 그림: 원작 사이트가 확인 화면을 보내 운영자가 책 PDF 를 직접 받아 줌 → `pdfimages -j` 로 꺼내 cache/orig 에 둠. 자동 작업은 `storybooks-orig` 가지에서 받음(jobs/run.sh). **새 편을 올릴 때는 그 편의 원본을 storybooks-orig 에 먼저 올리고(앞 묶음은 빼도 됨 — 보관함에 남음) 번역을 올릴 것.**
