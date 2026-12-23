# 법구경 주석서 이야기 — 에이전트 작업 지침 (한 에이전트 = 한 편)
맡은 편 번호를 SID(예: 04-05)라 한다. 다른 에이전트가 다른 편을 동시에 한다.
## 절대 하지 말 것
- git 명령(pull·add·commit·push·checkout 등) 금지. 올리기는 주 대화가 한다.
- 고쳐도 되는 파일은 네 것뿐: /home/claude/tr/dhp/d<번호>.py, /home/claude/sb/ko/Dhammapada/<SID>.json, /home/claude/sb/fix/Dhammapada/patch/<SID>-NN.png, /tmp/x/<SID>/. 공용 도구(tools/, pipeline/)·CLAUDE.md·프로젝트 문서·메모리는 고치지 않는다. 다른 에이전트를 부르지 않는다. 웹 검색·브라우저도 쓰지 않는다.
- sīmā·boundary(경계)가 나오면 옮기지 말고 보고에 적는다.
## 순서
0. 스킬 anthropic-skills:storybooks-translate-story, anthropic-skills:storybooks-review-rounds 를 읽는다. 단 준비(0·1절)는 끝났고 6·7절(올리기)은 하지 않는다. /home/claude/dhammadana/CLAUDE.md 의 '글상자 자리·테두리', 'seed', '호칭', '글자 크기' 줄도 grep 으로 본다.
1. `export XD=/tmp/x/<SID>` (모든 명령에 붙일 것 — 안 하면 다른 에이전트 그림을 덮어씀). `cd /home/claude/sb/tools/translate && XD=/tmp/x/<SID> python3 mont.py Dhammapada <SID>` → $XD/o*.jpg 를 모두 Read 로 본다. 영어는 그림에서 직접 읽는다(data/ocr 은 낱말이 빠져 있음).
2. 원전: /home/claude/tr/dhp/pali/<SID>.txt (6차 결집본 『법구경 주석서』 M 1권, [M1.0232] = 1권 232쪽). 모두 읽고 원작 그림의 인물·사건·숫자·대사·그림 속 인물 차림과 대조한다. 긴 이야기면 그림에 나오는 대목 중심.
3. 대본: 본보기 /home/claude/tr/dhp/d0404.py (좌표는 800px 그림 그대로, B 가운데·BL 왼쪽 맞춤, cover=None 으로 영어 글자만 지움). 어두운 그림 위 흰 글 보기: /home/claude/sb/tools/translate/examples/Dhammapada-04-03.py (thr=110~120, grow=2, smooth=12). 이야기 제목·줄거리는 /home/claude/dhammadana/storybooks/data/ko.json book_detail.Dhammapada.stories.'<SID>.htm'.
4. 그리기·보기: `python3 d<번호>.py`, `XD=… python3 pvg.py <SID>` → $XD/g*.jpg, `python3 sizes.py <SID> Dhammapada`, `python3 qa.py <SID> Dhammapada`, `python3 engscan.py Dhammapada <SID>`.
5. 검수는 고칠 곳이 0인 회차가 나올 때까지. 회차마다 전체를 다시 보고, 2회차부터는 글상자 둘레를 크게 잘라 본다(지운 자국, 남은 영어 꼬리, 얼굴·그림 지움).
## 글 기준
- 본문 글자 16 이상(sizes.py 기준) 목표, 한 줄만 길어 전체가 작아지면 줄을 다시 끊는다. 12 아래 금지. 제목은 본문보다 뚜렷이 크게. 줄은 뜻 단위로 끊는다.
- 해설은 합쇼체, 대화는 인물 관계에 맞는 높임법. 뜻을 빼거나 더하지 않는다. `**` 쓰지 않는다. 자연스러운 한국어로.
- 빠알리 이름은 된소리 음역. 이미 쓴 표기는 `grep -oh '낱말' /home/claude/sb/ko/Dhammapada/*.json` 으로 확인해 맞춘다.
- 정한 표기: 비구 이름의 Elder → '○○ 장로', Ven. → '○○ 존자', 비구니 '○○ 장로니', 스님을 부르는 말 '존자시여/존자', 부처님께는 '세존이시여', Teacher → 스승, Thirty-Three/Tāvatiṃsa → 삼십삼천, 신의 아들(devaputta) → 천신, accharā → 천녀, Stream-entry → 수다원과, seṭṭhi 는 직책이 분명하면 재정관·아니면 부자, 빠세나디 왕, 말리까, 와사바캇띠야, 목갈라나 장로, 아난다 장로, 사왓티, 라자가하, 제따와나, monastery → 승원, 요자나(숫자는 한글로: 마흔다섯 요자나), 업, 담마. 산스끄리뜨형은 빠알리형으로. 관용어(벽지불·범천·비구·보시·아라한·바라문)는 그대로.
- 게송: 그림의 로마자 빠알리는 덮지 않고, 번역은 영어가 아니라 빠알리 원문에서 직접 옮긴다.
- 원작이 원전과 다를 때: 원작 그림의 글대로 옮기고 고치지 않는다. 오류만 보고한다(줄인 것은 오류가 아님, 틀린 것만. 갈릴 수 있으면 '확인 필요').
## 마지막 보고 (한국어, 짧게)
① 그림 수, 회차별 고친 곳 수(마지막 0), 본문 글자 크기 범위 ② 새로 정한 이름·용어(빠알리 → 한글) ③ 게송 번역문 ④ 쪽마다 '제목 / 본문 한글 글' 은 적지 말 것(파일에서 봄) ⑤ 원작 오류 후보: 종류·쪽·원본 파일 이름(data/ocr 의 img)·원작 영어 그대로·원전 빠알리 구절과 M쪽·우리가 옮긴 글·영어 한 줄(메일용) ⑥ 운영자가 정할 일이나 자신 없는 곳. 확인하지 못한 것은 못 했다고 적는다.
