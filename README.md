# 새로 그린 자따까 — 작업 도구 (jataka-tools)

이 폴더는 '새로 그린 자따까' 그림책을 만드는 도구 전체입니다. 그림 파일(png/jpg/zip)은 빼고, 다시 만들 수 있는 것만 담았습니다.
- 백업 위치 1: GitHub `dhammapiya3-lab/dhammadana` 저장소의 **`jataka-tools` 브랜치**
- 백업 위치 2: 운영자 컴퓨터 `C:\Users\HP\Downloads\자따까_새그림\_도구\`
- 작업 공간 위치: `/home/claude/jataka_new/` (스크립트들이 이 경로를 기준으로 삼음)

## ★ 공용 도구 (2026-12-23) — 이야기마다 새로 쓰지 말고 이것을 쓴다
| 때 | 명령 |
|---|---|
| 새 대화 시작 | `git clone -q --depth 1 -b jataka-tools <주소> /tmp/jt && bash /tmp/jt/start.sh` (도구·글꼴·사이트 저장소까지 한 번에) |
| 새 이야기 | **`make_template.py`를 `NNN-이름/make.py`로 복사**(39번부터. 앞 이야기 것을 복사하지 않음 — 옛 옷 낱말이 따라옴). `save()`가 셔츠·조끼·갑옷·유리 등불·발우 빠뜨림을 그리기 전에 찾아 멈춤. 모든 장면 끝에는 `gemini/rules.txt`(옛 인도 옷·물건·빈 이마)가 저절로 붙음, `captions_NNN.json`·`en/captions_NNN_en.json`, `story_NNN.json`(제목·소개, `story_033.json`을 본보기로) |
| 제미나이 페이지 | `gemini/page.js`(짧은 판)만 붙여 넣음 → `__build` → `__run(1,N)` → `__grabN('jN',[번호],N)` → `__sheet(키들,3)`로 화면에서 먼저 봄 → `__zipJ(키들,'jN_a.zip')`. 탭을 닫지 않으면 다시 넣지 않아도 됨. **페이지를 새로 열었을 때는 `(0,eval)(localStorage.__pagejs)` 한 줄이면 됨**(2026-12-24에 page.js를 그 크롬에 저장해 둠; 안 되면 page.js를 붙여 넣기 — 2026-12-24 저녁에는 제미나이 페이지의 Trusted Types 보안 설정에 막혀 붙여 넣어야 했음) |
| 첫 세 장 시험 | `__run(1,3)`만 먼저 그려 이마·옷·뒤쪽 사람을 크게 보고, 괜찮으면 나머지를 그림 |
| 다듬기·합성·미리보기 | `python3 finish.py NNN-이름 [장…]` (표식 지우기, `dots.json` 이마 점, 이야기만의 손질은 `hook.py`) |
| 이마 표시 찾기(새 이야기·올린 이야기 모두) | `picfix/faces.py` (scan → pick·add, 새 이야기는 그다음 finish.py) |
| **별 표식 검사** | `python3 starcheck.py NNN-이름/out NNN-이름/out_en --sheet /tmp/star.jpg` — `finish.py` 끝에 저절로 돌고, `push.sh`는 의심이 있으면 올리지 않음. 묶음 그림은 꼭 눈으로도 봄 |
| **이미 올린 그림 고치기** | `picfix/picfix.py` 와 `picfix/gemini_fix.js` (`picfix/README.md` 를 먼저 볼 것) — 2026-12-28 |
| 묶음 보기 | `python3 sheet.py 'NNN-이름/scene_%02d.jpg' /tmp/a.jpg 3 1 2 3 …` |
| 올리기("올려줘" 뒤) | `bash push.sh story_NNN.json` (그림·목록·소개·'만든 방법' 새 덩어리, 충돌하면 스스로 다시) |
| 백업 | `bash backup.sh NNN-이름` (GitHub `jataka-tools` + `/tmp/jataka_tools.zip`) |

다시 그린 그림은 `raw/rNN.jpg`로 두면 `finish.py`가 먼저 쓴다.

## 새 대화에서 되살리기
1. `add_repo`로 `dhammapiya3-lab/dhammadana`를 붙인다(push 권한).
2. `git clone -b jataka-tools <받은 주소> /tmp/jt && mkdir -p /home/claude/jataka_new && cp -r /tmp/jt/. /home/claude/jataka_new/`
   - GitHub가 안 되면: 운영자 컴퓨터 `자따까_새그림\_도구\jataka_tools.zip`을 `device_stage_files`로 가져와 `/home/claude/jataka_new/`에 푼다.
3. `bash /home/claude/jataka_new/restore.sh` (글꼴 복사, 파이썬 꾸러미 설치, `gemini/all.js` 다시 만들기)
4. 사이트 올리기용 저장소 두 개:
   - 그림: `dhammapiya3-lab/dhammadana` 브랜치 `storybooks-src` → `/home/claude/dhammadana`
   - 목록·소개: `dhammapiya3-lab/dhammadana` 브랜치 `storybooks` → `/home/claude/site`

## 들어 있는 것
| 파일 | 하는 일 |
|---|---|
| `compose.py` | 그림+해설을 1920×1080 쪽으로 합성. `python3 compose.py NNN-이름 captions_NNN.json NNN-이름/out N [장번호…]` — 장마다 줄 수를 찍음(3줄 넘으면 해설 줄이기). 영어판은 `CAPFONT=fonts/LiberationSerif-Regular.ttf` |
| `dewm.py` | 오른쪽 아래 제미나이 표식(✦) 지우기 — 역알파(`wm_alpha_fit.npy`) + 테두리 메우기 (1~11번에 씀) |
| `dewm3.py` | 개선판(12번부터): `ghost()` 그림 안에 덧그려진 별 지우기, `main()` 표식 지우기, `corner_fix()` 액자 모서리 다시 맞춤. 순서: ghost → main → corner_fix |
| `wm_alpha_fit.npy` | 표식 모양(160×160 알파) |
| `make_making.py` | 사이트 '만든 방법·프롬프트 공개' 쪽 HTML 만들기. 새 이야기는 STORIES 목록에 한 줄 더함 |
| `NNN-이름/make.py` | 이야기별 인물표(cast)·장면(S) → `scenes.json`(프롬프트) |
| `NNN-이름/ghosts.json` | 덧그린 별 위치(있을 때) |
| `captions_NNN.json`, `en/captions_NNN_en.json` | 한국어·영어 해설 |
| `gemini/all.js` | 제미나이 페이지에 붙여 넣는 도우미 한 덩어리(아래) — `gemini/make_gemini_js.py`로 다시 만듦 |
| `fonts/` | 고운돋움(한국어 해설), Liberation Serif(영어 해설) |
| `restore.sh` | 되살리기 |

## 제미나이 도우미 (`gemini/all.js`)
제미나이 대화 https://gemini.google.com/app/49b0adbfbf581d81 를 Claude in Chrome으로 열고, `javascript_tool`로 `all.js` 내용을 그대로 실행한다(페이지를 새로 열 때마다 다시).
- `__STY`, `__H`: 그림체 고정 머리말·공통 머리말 (낱말 'watermark/sparkle' 넣지 않음)
- `__build(key, C, S)`: 인물표·장면으로 프롬프트를 만들어 localStorage에 넣음 → `__run(1,N)`
- `__one(C, 인물들, n, N, 문장)`: 다시 그릴 장면 프롬프트 하나
- `__setMode('Hydrogen')`: 모드 고르기
- `__run(from,to)`: 차례로 그리기. 진행은 `__dlog`. **40초씩 기다리는 javascript_tool 호출로 계속 지켜볼 것**(안 보면 아주 느려짐). 'limit resets'가 나오면 멈춤(오후 몇 시에 풀리는지 화면 아래에 나옴)
- `__grabX([[키, 정규식]])`: 원본 크기 그림을 `__caps`에 모음(정규식에 맞는 마지막 장면) / `__zip(키들, 'jN.zip')`: 무압축 zip으로 내려받기 → 운영자 컴퓨터 `Downloads`
- 큰 묶음은 `(async()=>{await __grabX(L); await __zip(...)})()`로 돌려 두고 상태만 40초씩 확인(그냥 기다리면 45초에서 끊김)

## 그림 받은 뒤
```
cd /home/claude/jataka_new/NNN-이름 && mkdir -p raw && cd raw && unzip -o /mnt/user-data/uploads/Downloads/jN.zip && cd ..
python3 -c "import sys,cv2;sys.path.insert(0,'..');import dewm3
for n in range(1,N+1):
    im=cv2.imread('raw/키_%02d'%n); dewm3.main(im); dewm3.corner_fix(im)
    cv2.imwrite('scene_%02d.png'%n,im); cv2.imwrite('scene_%02d.jpg'%n,im,[1,92])"
```
덧그린 별이 있으면 원본 모서리를 모아 보고 `dewm3.ghost(im,dx,dy,배율,(옮길x,옮길y))`를 main 앞에 넣는다(12번 `ghosts.json` 참고).

## 2026-12-08 부처님 정수리
- 14 와따미가 37장에서 육계 위에 뾰족한 꼭지(갈색 원뿔)가 그려져 지움(014-vatamiga/fix). 옛 판은 컴퓨터 014_와따미가\old\scene_37.jpg.
- 모든 make.py의 BUDDHA 설정에 "ROUNDED usnisa … NOTHING on top — NO pointed tip, NO flame, NO jewel, NO knob or finial"을 넣음. 다음 이야기도 이 문장을 그대로 씀.
- 검수 때 부처님 정수리를 확대해 뾰족한 것이 없는지 봄.


## 2026-12-11 (15 카라디야)
- 제미나이 원본이 2720×1530으로 오기 시작함. 이 크기는 오른쪽 아래 표식이 W-124, H-120에 0.5배로 있어 `dewm3.main` 대신 `dewm15.main2(im)`을 씀(세기 자동 맞춤). 덧그린 별은 없었음.
- 부처님 이마 점 지우기: `015-kharadiya/dots.py`의 `dot(im,x,y,r)` (점 둘레 짙은 덩어리 → 5px 넓혀 INPAINT_NS).
- `__pickA`(두 그림 중 고르기 화면 자동 선택)가 gemini/zip.js에 들어가 all.js에 자동으로 포함됨.

## 2026-12-15 (21번 꾸룽가미가)
- '만든 방법' 쪽(`storybooks/data/making/New-Jataka.html`)은 12-14에 사이트에서 직접 고친 내용(6·10·14번 등 발우 다시 그린 안내, 프롬프트 수정)이 있어 `make_making.py`로 **통째로 다시 만들면 그 내용이 사라짐.** 새 이야기는 `make_making.py`로 만든 결과에서 그 이야기 부분(`<h3>NN …`부터 끝 `<p class="muted">그림: Google Gemini` 앞까지)만 잘라 사이트 파일의 같은 자리(맨 끝 안내문 앞)에 끼워 넣는다.
- 장 수가 같은 옛 이야기(011 락카나 20장)가 있어 원본 받을 때 마지막 것을 고름(새 이야기를 다 그린 뒤 받기).

## 2026-12-19 밤 (28번 난디위살라)
- 자동 모드(Nano Banana 3)로 29장을 한 번에 그림. 4·10·14·20번은 구도가 겹쳐서, 17번은 소가 수레에 매인 채라서 다시 그림. 8번은 꾸미기 전 장면인데 꽃다발과 손자국이 그려져 두 번 다시 그림 → 장면 문장에 '그때 무엇이 없어야 하는지'(NO garland 등)도 적을 것.
- 다시 그린 장 받기: `__grabX([['r08',/SCENE 8\/29 — REDRAWN AGAIN/]])`처럼 다시 그린 문장 첫머리(REDRAWN …)로 구별.
- 부처님 이마 점 2·3·4·29장 지움(`dots28.json`).

## 2026-12-24 별 표식(✦)이 다시 남지 않게 (운영자 요청 — 지침)
- 계기: 1번 아빤나까 완성본에 별이 남아 있었음 — 5·6·8·16·17장 그림 안의 별, 30장 모두 오른쪽 아래 액자 모서리의 흰 활꼴(표식 끝이 액자에 걸린 것).
- **완성본(테두리·해설을 입힌 뒤)에서 확인한다.** 원본에서 지웠다고 끝내지 않는다. ① `starcheck.py` 의심 0곳 ② 묶음 그림에서 모든 장의 오른쪽 아래를 눈으로 봄(그림 안의 별 + 모서리 흰 자국). 자동 검사는 글 상자에 반쯤 가린 별·아주 밝은 바탕의 자국을 놓칠 수 있음.
- 다시 그린 장·바꾼 장도, 한국어판과 영어판 모두 다시 검사한다.
- 앞 그림을 제미나이에 넣어 다시 그리게 할 때는 별이 없는 그림을 넣는다 — 별이 있는 그림을 넣으면 별까지 따라 그림.
- 완성본만 있을 때 지우는 법: 흰색이 고르게 덮인 것이므로 `(그림-a*255)/(1-a)`로 되살린다(모서리 a=.51, 그림 안의 별 .35~.42; 별 모양 |x|^.66+|y|^.66=R^.66). 옆 그림을 옮겨 붙이는 것보다 무늬가 그대로 살아남. 쓴 스크립트: `starfix/`(1번 run2.py, 2~6번 run3.py — 글 상자는 건드리지 않음).
- 6~10번(2026-12-24): 액자 모서리에 더 작은 별(중심 1825.6,989.7 · R 18.5 · 진하기 .33)의 윗부분이 걸려 있었는데 예전 `starcheck.py`가 놓침 → 검사에 `small()`을 더함(이미 고친 254장으로 시험: 고치기 전 의심 238, 고친 뒤 0). 쓴 스크립트: `starfix/fix610.py`·`apply610.py`(장별 진하기 `ov610.txt`). 작은 별은 묶음 그림에서도 작아 보이니 모서리만 3배로 키워서 본다.

## 2026-12-26 원본(글 없는 그림)은 구글드라이브에 (운영자 요청)
- 한 편을 올린 뒤 `NNN-이름/scene_*.jpg`를 드라이브 `5401 - 법보시 도서관 > 원본 그림 > 새로 그린 자따까 > NNN_이름`에 한 장씩 넣는다(폴더 '새로 그린 자따까' ID `109R3499ZVgaoeIttxXfb2GP7fT3vxwEW`).
- `Google_Drive create_file`: title, contentMimeType `image/jpeg`, **disableConversionToGoogleType true(빠뜨리면 구글 문서로 바뀜)**, parentId, base64Content `sha256:<해시>:<절대 경로>`. 파일 하나 7MB까지(묶음 zip 은 안 됨).
- 제미나이 대화에서 다시 받으면 이틀쯤 지난 그림은 1344x756 으로 작게 온다. 그린 날 바로 받아 둘 것.
