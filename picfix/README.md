# picfix — 이미 올린 그림 고치기 (공용 도구)
- `picfix.py`: 원본 준비 → 이마 표시 지우기 → 제미나이에 넣을 그림 만들기 → 바뀐 곳만 붙이기 → 한·영 합성. 쓰는 법은 `python3 picfix.py`(명령 없이)로 나온다.
- `faces.py`(2027-01-02): **이마 표시(점·줄·U자)를 얼굴마다 찾아 지운다.** 눈으로만 훑으면 많이 놓친다(1~30번에서 98장을 놓쳤음). `scan` → 모음 그림에서 고름 → `pick`·`add` → `erase` → 다시 `scan`. 처음 한 번 `pip install --break-system-packages mtcnn-onnxruntime`.
- 뒤쪽 작은 사람·작은 물건은 통째로 넣으면 제미나이가 안 고친다. `crops.json` 에 적어 `picfix.py cut` → 제미나이 → `ug` → `cpaste`.
- `gemini_fix.js`: 제미나이 탭 도우미. `gemini/page.js` 를 넣은 다음에 넣는다. `__auto(Date.now())` 로 끝까지, `__ship('이름.zip')` 으로 받기, `__redo(['001_14'])` 로 다시 그리기.
- 순서와 판단 기준은 스킬 `jataka-picture-fix` 와 프로젝트 문서 「자따까_새그림_종합지침」 10장.
- `fix6-…`·`fix7-…`·`fix8-…`·`fix9-1-30/` 은 그때그때 쓴 기록. 새 작업은 picfix 를 쓴다. 지시문 본보기는 `fix9-1-30/pr.py`·`pr2.py`, 이마 표시 자리 본보기는 `ell.py`·`ell2.py`, 미리보기 쪽 본보기는 `prev.py`.
- 주의: 별이 있는 그림을 제미나이에 넣어 받은 결과를 붙이면 모서리 별이 따라온다. `starcheck.py` 가 놓친 적이 있으니(1번 12장) 모서리를 눈으로 볼 것.
- 드라이브 원본 몇십 장만 받을 때: 크롬 `navigate` 로 `https://drive.google.com/uc?export=download&id=<파일ID>` 를 한 장씩 연다(browser_batch 나 페이지 안 스크립트로 여러 장은 막힘). 이름이 `scene_07 (2).jpg` 처럼 겹치니 파일 크기로 어느 이야기인지 가린다.
- 제미나이 결과의 선이 계단처럼 거칠게 나올 때가 있다(27번 22장). 크게 확대해 보고 다시 그린다.
