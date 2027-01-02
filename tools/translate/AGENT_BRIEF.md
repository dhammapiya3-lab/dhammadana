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
- 원작이 원전과 다를 때: 원작 그림의 글대로 옮기고 고치지 않는다. 오류만 보고한다(줄인 것은 오류가 아님, 틀린 것만. 갈릴 수 있으면 '확인 필요'). 다만 운영자는 원작 글을 무조건 따르지 않기를 바람(2026-12-26): 틀린 곳마다 **고칠 안(우리말)** 을 함께 보고하고, 주 대화가 운영자에게 보여 확인받은 뒤에 고친다.
## 마지막 보고 (한국어, 짧게)
① 그림 수, 회차별 고친 곳 수(마지막 0), 본문 글자 크기 범위 ② 새로 정한 이름·용어(빠알리 → 한글) ③ 게송 번역문 ④ 쪽마다 '제목 / 본문 한글 글' 은 적지 말 것(파일에서 봄) ⑤ 원작 오류 후보: 종류·쪽·원본 파일 이름(data/ocr 의 img)·원작 영어 그대로·원전 빠알리 구절과 M쪽·우리가 옮긴 글·영어 한 줄(메일용) ⑥ 운영자가 정할 일이나 자신 없는 곳. 확인하지 못한 것은 못 했다고 적는다.
- 검수 끝에 `python3 /home/claude/sb/tools/translate/review/dhp_lost.py <SID>` 로 글과 함께 지워진 그림(옷·물감 번짐)을 찾고, 걸린 자리는 같은 폴더 dhp_crop.py 로 크게 볼 것.
## 이번 묶음(5.11~5.13)에서 함께 쓰는 표기·주의 (2026-12-24)
- 아지와까 잠부까, 깟사빠 부처님, 락카나 장로(Lakkhaṇa), 목갈라나 장로(부름말 '도반이여'·'도반 목갈라나여'), 독수리봉(Vulture's Peak), 웰루와나, 라자가하, 바라나시, 아귀(peta)·뱀 아귀·망치 육만 개 아귀, 아위찌 지옥, 벽지불(paccekabuddha), 수넷따 벽지불, 초막(leaf hut), 발우, 비구들. 부처님이 비구들에게 하시는 말씀은 '~하느니라'가 아니라 '비구들이여, … 하다/이다'체(05-08.json·05-09.json 말투를 볼 것).
- 원작 영어의 비유·과장된 제목은 뜻이 통하는 자연스러운 우리말로. 부처님·장로를 가볍게 부르는 말투 금지.
- 검수 끝에 큰 원본에서도 볼 것: 원본은 `cd /home/claude/sb/tools/translate/review && XD=/tmp/x/<SID> python3 dhp_big.py <SID> [쪽…]` 이 큰 원본을 받아 원본(왼쪽)·한글판(오른쪽)을 $XD/bigNN.jpg 로 만듦(800px 에서 안 보이던 영어 자국이 남는 일이 있음). 사람 얼굴·옷 위 영어 자국은 조각(patch)으로: 본보기 `examples/patch_Dhammapada-05-08-09.py`. 조각 파일 이름은 자기 SID 로 시작.
- 본문 글씨 16 이상, 한글이 배경과 뚜렷이 구별되는지 볼 것. 보고만 하고 끝낼 것(파일을 새로 만들어 보고서를 쓰지 않음).
## 5.14~6.1 에서 배운 것 (2026-12-24)
- 앞 표기: 찟따 장자, 암바따까 동산, 수담마 장로, 와나와시 띳사(사미), 마하세나, 라다 장로, 열반(닙바나 X), 큰 제자들(mahāsāvaka), 법좌, 숲속 승원.
- 낱말을 한꺼번에 바꾸면(닙바나→열반) 조사(로→으로)가 틀리니 바꾼 뒤 grep 으로 볼 것.
- 원작이 가운데 맞춤인 글은 한글도 가운데로. 제목 자리의 흐린 영어 빛은 wipe(wgrow 6)로 지움(examples/Dhammapada-05-14.py).
- 큰 원본을 받다가 그림 대신 "One moment" 같은 확인 화면이 오면 다시 받거나 우회하지 말고 보고할 것.
- 앞 묶음에서 놓친 것: 글과 함께 물감 번짐·옷소매가 지워지거나 검게 뭉개진 자리(dhp_lost.py 로 꼭 확인), 배경에 남은 영어 뿌연 빛.
- 원본 그림 800px 는 /home/claude/rev/Dhammapada/<SID>/NN.jpg. 컴퓨터 코어가 2개뿐이니 무거운 명령을 여럿 동시에 돌리지 말 것. 그림은 필요한 만큼만 Read 할 것.
## 6.2~6.4 에서 배운 것 (2026-12-24)
- **종이 바탕 위 글은 처음부터 `wipe` 로 지울 것**(본보기 examples/Dhammapada-06-02.py 의 B·P). cover=None+grow 로 지우면 제목·본문 둘레에 옅은 얼룩(노란·회색 점)이 남음.
- 검수에 `python3 tools/translate/review/dhp_con.py <SID> 1,2,3 나올그림.jpg`(대비를 키워 원본·한글판을 나란히) — 눈에 잘 안 띄는 얼룩이 드러남. 회차마다 모든 쪽을 볼 것.
- `erase/hires.py` 는 폴더 이름이 Mahasi 로 적혀 있으니 Dhammapada 로 바꾼 사본으로 돌릴 것.
- 표기: 끼따기리, 추방 갈마(pabbājanīyakamma), 찬나 장로, 가장 무거운 벌(brahmadaṇḍa), 좋은 벗, 마하깝삐나 장로(붙여 씀), 아노자 왕비, 꾹꾸따와띠, 정등각자, 불사(amata), 감흥의 말씀을 읊다, 우두머리 베 짜는 이.
## 6.5~6.7 에서 배운 것 (2026-12-24)
- 종이 티(옅은 줄·점)가 한글 글자에 붙으면 획처럼 보임(6.5편 3·4쪽) → 지우는 네모를 그 자리까지 넓힌다.
- 전생 이야기가 나오면 『자따까 주석서』(VRI s0513a1.att.xml 등)도 찾아 대조한다. 법구경 주석서에는 이름만 나오고 줄거리는 자따까 쪽에 있음(밥부 자따까 137번 = 6.7편).
- 표기: 빤디따 사미, 마하둑가따, 권유하는 이(samādapaka), 사대천왕, 달의 신·해의 신, 물길을 내는 이·화살 만드는 이·목수, 라꾼다까 밧디야 장로, 작은아버지(cūḷapita), 번뇌가 다한 이, 설법당(dhammasabhā), 까나, 출세간의 재산·세간의 재산, 석공(pāsāṇakoṭṭaka).
## 6.8~6.10 에서 배운 것 (2026-12-24)
- 한 줄 제목이 그림(줄기 등) 때문에 둘로 나뉘면 낱말·구절 가운데서 끊지 말고 뜻 단위로 나눈다('모든 존재가 변하지 | 않는…' X → '변하지 않는 마음을 | 모든 존재가 기르기를'). boxes 는 읽는 순서(왼쪽 → 오른쪽)로 적는다('듣기'가 이 순서로 읽음).
- 큰 원본은 확인 화면이 오면 거기서 그만둔다. dhp_lost.py 는 800px 원본을 쓰는 사본을 $XD 에 만들어 돌리면 됨. 미리보기 /tmp/pv/<SID>/NN.jpg 는 파일 하나에 그림 두 장이라 쪽 번호와 다름.
- 표기: 웨란자, 신두 준마, 나귀, 걸러 낸 물(vālodaka), 참사람(sappurisa), 선한 이들(santo), 담미까, 법다운(dhammika)·법답지 않게(adhammena), 번영(samiddhi), 아내→남편 '서방님', 저 언덕(pāra)·이쪽 기슭(tīra), 죽음의 영역(maccudheyya), 해태와 혼침(thinamiddha).
## 6.11~7.2 에서 배운 것 (2026-12-24)
- 글 오른쪽 끝이 그림 가장자리(800px)에서 25 안으로 들어가지 않게 줄을 끊는다. 줄을 다시 끊은 뒤에는 저절로 꺾인 줄이 없는지 꼭 다시 본다.
- haṃsa 는 다른 책들과 같이 '백조', rājahaṃsa 는 '백조의 왕' (기러기·왕기러기 X).
- 표기: 어두운 법(kaṇha dhamma)·밝은 법(sukka), 홀로 떠나 있음(viveka), 마음의 더러움(cittaklesa), 깨달음의 요소, 움켜쥠을 놓아 버림(ādānapaṭinissagga), 번뇌가 다한 이, 완전한 열반에 이르렀다(parinibbuta, 살아 있는 아라한), 지와까, 맛다꿋치, 여정을 마친 이(gataddhi), 매듭(gantha), 타는 괴로움(pariḷāha), 깨달음의 자리(bodhimaṇḍa), 유행(cārikā), 성자의 계보(ariyavaṃsa), 거처(niketa).
- dhp_big.py 는 /home/claude/orig 폴더가 있어야 돈다(mkdir -p). 확인 화면이 오면 그만둔다.
## 7.3~7.5 에서 배운 것 (2026-12-24)
- 앞선 표기 찾기: `python3 /home/claude/sb/tools/translate/review/dhp_kw.py '낱말' '낱말2'` (한글 grep 은 오류가 남). 원본·한글판 나란히: `review/dhp_side.py <SID>` → /tmp/x/<SID>/sideN.jpg (세 쪽씩).
- 제목 글자는 도구 상한이 33(800px)이라 em 을 더 키워도 커지지 않음. 오른쪽 맞춤은 지원하지 않으니 왼쪽 맞춤으로.
- 글 오른쪽 끝이 옆 그림에 바짝 붙으면 줄을 하나 더 끊는다. lay disciple 은 '재가 신자', compassion 은 '연민', 옷감(dussa)은 '장'으로 센다.
- 표기: 벨랏타시사 장로, 잘리니(천녀), 미가라마따 강당, 공한 해탈(suññato)·표상 없는 해탈(animitto), 노니는 곳(gocara), 쌓아 둠(sannicaya), 음식을 바르게 두루 앎(pariññātabhojana), 감각기능(indriya)·감각의 문을 지키는, 그러한 이(tādi), 자만(māna), 선정의 행복, 잠부 열매, 완척(hattha), 여든 대장로.
## 7.6~7.8 에서 배운 것 (2026-12-24)
- Chief Disciple 은 법구경에서 '상수제자'(대제자 책만 '으뜸 제자'). dhammasaṃvega(spiritual urgency)는 '절박감'.
- '바람'(āsā)은 부는 바람으로 읽힐 수 있으니 '바라는 마음'으로.
- 꾸미는 말이 두 가지로 읽히는지 볼 것('믿음을 부정할 수 없는 …' X → '자신만의 부정할 수 없는 …').
- 표기: 짠달라 젊은이, 성문 기둥(indakhīla), 뿔 잘린 황소, 뱀의 사체, 미혹한 사람(moghapurisa), 거스르다(virujjhati), 계행이 훌륭한(subbata), 칫솔 나뭇가지(dantakaṭṭha), 뒷간·세면장, 삭도(khura), 바른 앎(sammadaññā), 만들어지지 않은 것(akata), 다시 태어남의 이음(sandhi), 최상의 사람(uttamaporisa), 직접 아는 지혜.
## 7.9~8.1 에서 배운 것 (2026-12-26)
- 어두운 그림 위 흰 글자는 획만 메우면 가로 줄무늬·네모 자국이 남음 → 메운 뒤 글자리 전체를 넓게 흐리고 가장자리를 천천히 사라지게(examples/patch_Dhammapada-07-10.py 의 14쪽).
- ramaṇīya/rāmaṇeyyaka(delightful)는 '즐거운 (곳)'으로 통일(대제자 14편·7.9·7.10). '기쁨을 주는' X.
- 한 낱말만 남은 줄('어머니는')이 생기지 않게 끊는다. 'echoing his own' 같은 영어 구문을 그대로 옮기지 말 것.
- 표기: 아카시아 숲, 비인간(amanussa), 쉬어 갈 집, 가장 큰 이득(lābhagga), 버려진 동산(jiṇṇauyyāna), 기녀, 애욕을 떠난 이(vītarāga), 감각적 욕망을 찾는 이(kāmagavesī), 망나니(coraghātaka, 직책 소개는 '사형 집행인'), 구리 이빨 사내, 우유죽, 수순하는 인내(anulomakhanti), 약키니, 좋은 벗, 육계.
## 이번 묶음(8.2~8.4)에서 함께 쓰는 표기 (2026-12-26)
- 100번 게송(8.1편)과 문장 틀을 맞춤. 101: 뜻 없는 구절로 이루어진 게송이 천이라 해도, / 듣고서 고요해지는 게송 한 구절이 더 낫다. 102: 뜻 없는 구절로 이루어진 게송을 백 편 읊는다 해도, / 듣고서 고요해지는 법의 구절 하나가 더 낫다. 103: 싸움터에서 천 명씩 천 번 / 사람들을 이긴다 해도, / 자기 하나를 이기는 이, / 그가 참으로 가장 뛰어난 승리자이다. 104: 자기를 이기는 것이 참으로 낫다, / 다른 사람들을 이기는 것보다. / 자기를 길들이고 늘 절제하며 사는 사람, 105: 천신도 간답바도, / 마라와 범천도 / 그러한 이의 승리를 / 패배로 바꿀 수 없다. (줄 끊기는 자리에 맞게, 뜻은 그대로. 원전과 대조해 더 바른 것이 있으면 보고)
- 그림에 게송의 영어 풀이가 이야기 속 대사로 풀려 있어도(게송 번호가 있든 없든) 게송 번역은 위 글과 같은 낱말로.
- analytic knowledges 무애해, Arahatship 아라한과, Sambuddha 정등각자, Fortunate One 세존, pollutants(kilesa) 번뇌, disciples 제자, stūpa/thūpa 탑, Deva 천신, Gandhabba 간답바, Māra 마라, self-restrained 절제.
- 8.2: 바히야 다루찌리야, 숩빠라까(항구 suppārakapaṭṭana), 백이십 요자나, 약키니, '빨리 깨닫는 이 가운데 으뜸'(khippābhiññā). 대제자 책 ko/Foremost-Monks/27-Bahiya-Daruciriya.json 과 이름을 맞춤.
- 8.3: 꾼달라께시 장로니(the Nun/Elder nun), 출가 전에는 '꾼달라께시' 또는 '부자의 딸'(merchant's daughter, seṭṭhidhītā), 도둑 절벽(corapapāta), 유행자(paribbājikā), 잠부 나뭇가지(rose-apple), 잠부디빠, 천 가지 논(vādasahassa — 그림 글 보고 정함), 사리뿟따 장로. 대제자 책 ko/Foremost-Nuns/09-Bhadda-Kundalakesa.json 참고(그 책은 다른 전승이라 이름만).
- 8.4: gain 얻음 · loss 잃음(ko.json 제목과 맞춤), 노름·주사위, 제따와나, 바라문. 부처님께 드리는 말은 높임, 부처님이 바라문에게 하시는 말씀은 '바라문이여, … 이다/하다'체. 'dear Gotama'(bho Gotama)는 dhp_kw.py 로 앞 표기를 찾아 맞춤.
- 배운 것: M() 좌표의 y 가 562 아래(그림 위쪽 끝)로 나가면 글이 **아무 경고 없이 사라짐**(8.3편 4쪽 제목) → 글상자를 옮긴 뒤에는 꼭 그 쪽을 눈으로 볼 것. 줄 수를 늘리면 글씨가 줄어드니 상자 아래끝도 함께 늘리고 sizes.py 를 다시 볼 것.
- 큰 원본(dhp_big.py)은 이번에도 확인 화면이 와서 못 받음 → 큰 그림 검수는 주 대화가 사이트에 올린 뒤에 함.
- 표기: 천 가지 교리(vādasahassa), 잠부 나뭇가지 유행자, 유행자들의 교단, 자양분(āhāra), 산의 천신, 전생의 혈육(blood-relative), 특별한 경지(visesa), 구도자, 노름꾼, 죽음의 왕 마라, 천상의 악사들, 고따마 존자시여(bho Gotama).
## 이번 묶음(8.5~8.7)에서 함께 쓰는 표기 (2026-12-26)
- 세 편은 짜임이 같음(사리뿟따 장로가 외삼촌·조카·벗 바라문을 부처님께 모셔 감). 같은 영어는 같은 우리말로.
- 게송 106: 달마다 천 냥을 들여 / 백 년 동안 제사를 올린다 해도, / 자기를 닦은 한 사람을 / 잠깐이라도 공경한다면, / 그 공경이 더 낫다, / 백 년 동안 올린 제사보다.
- 게송 107: 어떤 사람이 숲에서 / 백 년 동안 불을 섬긴다 해도, / 자기를 닦은 한 사람을 / 잠깐이라도 공경한다면, / 그 공경이 더 낫다, / 백 년 동안 올린 제사보다.
- 게송 108: 복을 바라는 이가 이 세상에서 한 해 동안 / 어떤 보시와 제사를 올린다 해도, / 그 모두가 사분의 일에도 미치지 못한다. / 올곧은 이들에게 예경하는 것이 더 낫다. (줄은 자리에 맞게, 뜻은 그대로. 주석서 풀이와 대조해 더 바른 것이 있으면 보고. 여러 쪽에 나뉘어 나와도 같은 낱말로)
- thousand coins 천 냥, Nigantha ascetics 니간타 고행자들, sacrifice 제사(yañña·yāga; 문맥이 보시면 원작 글대로 보되 '제사'가 기본), alms 보시, tend the (sacrificial) fire 불을 섬기다, world of Brahmā 범천의 세계, way 길, worship/homage/honor(pūjā) 공경, worship(abhivādana, 108) 예경, developed self(bhāvitatta) 자기를 닦은 사람, upright(ujugata) 올곧은 이, believing heart(pasannacitta) 믿는 마음, disciple 제자, single instant 한순간, Bamboo Grove·Veḷuvana 웰루와나(대나무 숲), merit 공덕, Stream-entry 수다원과, Teacher(satthā) 스승, my teachers(ācariyā) 저의 스승들(부처님 '스승'과 헷갈리지 않게), 외삼촌·조카·벗.
- 말투: 장로 → 바라문 '바라문이여, … 합니까?/하십시오'(외삼촌·벗에게는 높임, 조카에게도 정중하게), 바라문 → 장로 '존자시여, …합니다', 장로 → 부처님 '세존이시여', 바라문 → 부처님 '그렇습니다, 고따마 존자시여'(āma bho Gotama), 부처님 → 바라문 '바라문이여, …인가?/이다'체. 'are you correctly reported?'(evaṃ kira) = '그대가 그렇게 한다는 것이 사실인가?'.
- **원작 글이 원전과 달라도 고치지 말고 고칠 안만 보고**(운영자가 법구경을 모두 마친 뒤 한꺼번에 검토). 그림(인물 수염·옷·불상 모습 등)이 원전과 어긋나는 것도 분명한 것만 보고.
- 큰 원본(dhp_big.py)은 확인 화면이 와서 못 받으니 시도하지 말 것. 큰 그림 검수는 주 대화가 사이트에 올린 뒤에 함. dhp_con.py(대비 키움)는 모든 쪽을 꼭 볼 것.
- 표기 더함: ritual 의식(의례 X), empty ritual 헛된 의식, 착한 일(good deed), 천 냥어치의 보시, 밥 한 숟가락(kaṭacchubhikkhā), 견해를 청정하게 함, 불의 제사, 출처: Ancient Buddhist Texts / 벌링게임, 『불교 전설』(Buddhist Legends).
- 배운 것: 괄호 풀이가 든 긴 줄('웰루와나(대나무 숲)에')은 저절로 꺾여 '숲)에'만 남기 쉬움 → '웰루와나 / (대나무 숲)에 머무실 때'. 대사 둘을 지붕·얼굴 위로 내리지 말고 옆으로 넓혀 줄 수를 줄인다. 같은 연기·배경이 다른 쪽에도 있으면 그 쪽에서 조각을 떠 와 영어 자국을 덮는다(8.6편 3쪽).
## 이번 묶음(8.8~8.10)에서 함께 쓰는 표기 (2026-12-26)
- 8.9편과 8.10편은 짜임이 같음(도둑 오백 명이 감동해 출가 → 부처님께 감 → 게송). 같은 영어는 같은 우리말로. 게송 110·111은 문장 틀을 똑같이 맞춤.
- 게송 109: 예경하기를 몸에 익히고 / 늘 어른을 공경하는 이에게 / 네 가지 법이 늘어나니, / 수명과 아름다움과 행복과 힘이다.
- 게송 110: 계행이 나쁘고 삼매 없이 / 백 년을 산다 해도, / 계행을 지니고 선정을 닦는 이의 / 하루 삶이 더 낫다.
- 게송 111: 지혜 없고 삼매 없이 / 백 년을 산다 해도, / 지혜를 지니고 선정을 닦는 이의 / 하루 삶이 더 낫다. (줄은 자리에 맞게, 뜻은 그대로. 주석서 풀이와 대조해 더 바른 것이 있으면 보고)
- 8.8: Dīghāyu 디가유, Dīghalambika 디가람비까(결집본은 dīghalaṅghika — 이본이니 오류 아님), 고행, 고행자, Paritta 빠릿따, protective texts·protective chanting 보호의 게송, protection 보호, pavilion 정자, bench 긴 걸상, Avaruddhaka 아와룻다까, Yakkha 약카, Vessavaṇa 웻사와나 천왕, boon 소원으로 얻은 것, superior·powerful Devas 위력 있는 천신들, lesser spirits 위력이 작은 천신들, twelve leagues 열두 요자나, Āyuvaḍḍhana 아유왓다나, '오래 살기를!'(dīghāyuko hotu), 백이십 년, the virtuous 덕 있는 이들. 바라문 → 고행자 '존자시여', 바라문 → 부처님 '고따마 존자시여'(그림에 Sir 뿐이면 '존자시여'). 도면 속 손글씨 이름표(Center Bench·Circle of Monks)도 한글로, 화살표·선은 살릴 것.
- 8.9: Novice Saṅkicca 상낏짜 사미(큰 제목은 ko.json 과 같이 '사미 상낏짜 이야기'), thieves·bandits 도둑, bandit leader·headman 도둑 우두머리(부름말 '우두머리여'), 게송 밖 virtue 계행(문맥이 맞으면 덕), absorption 선정, Mount Sineru 는 dhp_kw.py 로 앞 표기를 찾아 맞춤, princely rank(khattiya) 캇띠야 출신, forest spirit 숲의 신, acacia stump 아카시아 그루터기, Atimuttaka 아띠뭇따까(원전은 Adhimutta — 원작대로 두고 보고), 530 오백서른, 사미 → 비구들 '존자시여/존자들이시여', 도둑 → 사미 '존자시여'. 제목의 따옴표(“The Strike” 등)는 원작대로 두지 말고 다른 쪽 제목과 같게 따옴표 없이. 13쪽 종이에 그려진 옛 글자(데와나가리)는 그림이니 지우지 말 것.
- 8.10: Elder Khāṇu Koṇḍañña 카누 꼰단냐 장로, Khāṇu(Stump) 카누(그루터기), absorption (Jhana) 선정, meditation subject 명상 주제(dhp_kw.py 로 앞 표기 확인), Amanussa 비인간, lay disciples(부름말 upāsakā) 재가 신자들이여, one gone forth(pabbajita) 출가한 사람, go forth 출가하다, bhikkhu 비구, pupils(antevāsika) 제자, psychic power(ānubhāva) 신통력, analytic knowledges 무애해. 3쪽 원작 영어 글자 깨짐('strength:anth')은 오류로 보고. 13쪽은 로마자 게송뿐이면 덮지 않음.
- 부처님 → 비구들 '비구들이여, … 이다/하다'체. 부처님을 가리킬 때 Teacher·Master → 스승(높임).
- 미리보기(800px)에서 한 줄이던 글이 큰 그림에서 꺾일 수 있으니, 상자 폭에 꽉 차는 줄은 미리 하나 더 끊거나 상자를 조금 넓힐 것.
- **원작 글이 원전과 달라도 고치지 말고 고칠 안만 보고.** 큰 원본(dhp_big.py)은 시도하지 말 것. dhp_con.py(대비 키움)는 모든 쪽을 볼 것.
- 표기 더함(8.8~8.10): 너럭바위(piṭṭhipāsāṇa), 도둑 우두머리(corajeṭṭhaka), 카누(그루터기) 꼰단냐, 평정, 한뜻으로, 시네루 산, 캇띠야 출신, 장애(hindrances), 존재로 이끄는 것(bhavanetti), 사문 고따마(The Ascetic Gotama), 독송(chanting), 여드레째 날, 정자, 가운데 긴 걸상. 게송 번호는 '(법구경 게송 109)' 꼴로.
- 사미 이름은 본문에서 늘 '상낏짜 사미' 순서(제목만 '사미 상낏짜 이야기').
- 배운 것: 첫 줄이 그림 위쪽 끝에 붙지 않게(위에서 20 이상 띄움). '막 한 마을을'처럼 '막'이 뒷말에 붙어 헷갈리는 어순을 피할 것. 연꽃·옛 글자 종이처럼 무늬 위 큰 글자는 획만 지운 조각을 만듦(examples/patch_Dhammapada-08-09-13.py·08-10-14.py).
## 이번 묶음(8.12·8.13)에서 함께 쓰는 표기 (2026-12-26)
- 110~115번 게송은 같은 틀. 게송 113: 일어남과 사라짐을 보지 못하고 / 백 년을 산다 해도, / 일어남과 사라짐을 보는 이의 / 하루 삶이 더 낫다. 게송 114: 불사의 경지를 보지 못하고 / 백 년을 산다 해도, / 불사의 경지를 보는 이의 / 하루 삶이 더 낫다. (줄은 자리에 맞게, 뜻은 그대로. 게송 번호는 '(법구경 게송 113)' 꼴. 원전과 대조해 더 바른 것이 있으면 보고)
- 함께: Kisā Gotamī 끼사 고따미, Paṭācārā 빠따짜라, 출가 뒤 이름은 '○○ 장로니'(대화·본문에서 이름만 있으면 이름만), merchant(seṭṭhi) 부자, four hundred million 사억의 재산, radiant image 빛나는 모습(보내시다), Perfumed Chamber 향실, Observance Hall 포살당, the Deathless 불사, Nibbāna 열반, Stream-entry 수다원과, Stream-enterer 수다원, going forth 출가, ordained 구족계를 받다(문맥에 따라 출가), Dharma 법, King of Death 죽음의 왕, 스승(Teacher).
- 8.12: 제목은 '빠따짜라 장로니 이야기'. five aggregates 다섯 무더기, Aciravatī 아찌라와띠 강, perfections 바라밀, 100,000 aeons 십만 겁, seven-story palace 칠층 저택, hawk 매, anthill 개미집(원전 vammika), “Sister, return to your right mind.” “누이여, 정신을 차려라.”(satiṃ paṭilabha bhagini), Venerable Sir 세존이시여, 'lady'(amma) 여인이여. 13쪽 로마자 게송은 덮지 않음. 9쪽 뒤쪽·10쪽 가운데는 게송이니 빠알리(pali 파일의 Catūsu samuddesu…, Na santi puttā tāṇāya… 법구경 288)에서 직접 옮길 것. 288번: 자식도 지켜 주지 못하고 / 아버지도 친척도 그러하니, / 죽음에 붙잡힌 이를 / 친족은 지켜 주지 못한다. ko/Foremost-Nuns/04-Patacara.json 의 이름·낱말과 어긋나지 않게(그 책은 다른 전승이라 줄거리는 이 그림대로). 14쪽 제목 Awakening 깨달음(그림 위쪽에 다른 영어가 잘려 있거나 덮여 있는지 볼 것).
- 8.13: 'Kisa'는 여위었다는 뜻, charcoal 숯, white mustard seed 흰 겨자씨, wise man 현명한 사람, merit 공덕, neighbor 이웃. 부처님께 드리는 말 '세존이시여', 현명한 사람 → 고따미는 정중하게(원전은 '딸이여' 하는 마음). ko/Foremost-Nuns/12-Kisa-Gotami.json 의 이름과 맞춤. 8쪽·10~12쪽은 어두운 그림 위 흰 글(흰 글씨로, 뿌연 빛까지 지울 것. 아기·등불·얼굴 가리지 말 것). 10쪽 본문은 아래로 갈수록 줄이 짧아짐(책상을 피함). 12쪽 오른쪽 아래 반짝이 표식은 원작에 있는 것이니 손대지 말 것.
- 부처님 → 제자·재가자 '…이다/하다/하라'체, 게송 밖 말씀도 품위 있게. 상실을 다룬 이야기이니 담담하고 정중한 말로, 과장하지 말 것.
- **원작 글이 원전과 달라도 고치지 말고 고칠 안만 보고.** 큰 원본(dhp_big.py)은 시도하지 말 것. dhp_con.py(대비 키움)는 모든 쪽을 볼 것. 상자 폭에 꽉 차는 줄은 큰 그림에서 꺾일 수 있으니 여유를 둘 것.
- 8.12·8.13에서 더함: 한 꼬집(accharaggahaṇa), 등겨(kuṇḍaka), 겉옷, 죽기 마련인 이들(mortals), 눈앞에 나타나신 모습(The Vision), 등불 명상. 배운 것: 소용돌이처럼 무늬가 많은 그림 위 큰 흰 글자는 흐려 메우면 뿌연 자리가 표가 남 → 둘레 무늬를 옮겨 와 메우는 cv2.xphoto SHIFTMAP 이 훨씬 자연스러움(examples/patch_Dhammapada-08-13-12.py). 불빛 둘레 가로 금은 그 자리만 넓게 번지게.
- **만들기 어려운 장면(스스로 목숨을 끊으려는 모습 등)이 나오면 (운영자 지침, 2026-12-26)**: 편을 그냥 빼지 말 것. 에이전트는 그 쪽을 만들지 말고 주 대화에 알리며, 원전에 충실하면서 그 장면을 바로 보여 주지 않는 쪽별 수정안(새 그림 장면·우리말 글·원전 구절과 M쪽)을 함께 보고한다. 운영자가 확인한 뒤에 만든다. 본보기: 프로젝트 문서 `법구경8.11_원전대로_수정안.md`(8.11편은 운영자 확인 뒤 2~6쪽을 제미나이로 새로 그려 올림, 2027-01-02. 방법: 원작 그림을 오려 붙인 구도 밑그림 + 인물 그림을 제미나이에 함께 올림).
## 이번 묶음(8.14·9.1·9.2)에서 함께 쓰는 표기 (2027-01-03)
- 원전 M1 = 1권, M2 = 2권(9장부터). 부처님 → 제자 '…이다/하다/하라'체, 해설은 합쇼체. '존자시여'는 스님께, 부처님께는 '세존이시여'.
- 게송 115: 가장 높은 법을 보지 못하고 / 백 년을 산다 해도, / 가장 높은 법을 보는 이의 / 하루 삶이 더 낫다. (113·114와 같은 틀. dhammamuttama = 아홉 가지 출세간법 → 영어 'supreme state' 를 따르지 말고 '가장 높은 법')
- 게송 116: 착한 일은 서둘러 하고, / 악에서 마음을 막아야 하리. / 공덕을 더디게 짓는 이의 / 마음은 악을 즐기기 때문이다.
- 게송 117: 사람이 악을 지었더라도 / 그것을 거듭거듭 하지 말라. / 거기에 마음을 두지 말라. / 악이 쌓이는 것은 괴로움이다.
  (줄은 자리에 맞게, 뜻은 그대로. 게송 번호는 '(법구경 게송 115)' 꼴. 원전과 대조해 더 바른 것이 있으면 보고. 이야기 본문에 게송 구절이 인용되면 같은 낱말로)
- 함께: merit 공덕, Perfumed Chamber 향실, radiant image 빛나는 모습, analytic knowledges 무애해, Arahatship 아라한과, Stream-entry 수다원과('Sotāpanna' 괄호는 원작 표기대로 두되 오류로 보고 — 수다원과는 sotāpattiphala), monastery 승원, 스승(Teacher).
- 8.14: Bahuputtikā 바후뿟띠까, 출가 뒤 '바후뿟띠까 장로니'. “자식이 많은 여인”. 일곱 아들·일곱 딸, lay disciple 재가 신자, nunnery(bhikkhunīupassaya) 비구니 승원(dhp_kw.py 로 앞 표기 먼저 확인), higher ordination 구족계, heedful 방일하지 않는(앞 표기 확인), walking practice 경행, pillar 기둥. ko/Foremost-Nuns/07-Sona.json 과 낱말이 크게 어긋나지 않게(그 책은 다른 전승이라 줄거리는 이 그림대로). 3쪽에 남은 'Cormorant Garamond'(글꼴 이름)는 원작의 실수이니 지우고 옮기지 말며 오류로 보고. 제목의 따옴표는 따옴표 없이.
- 9.1: Culla Ekasāṭaka 쭐라 에까사따까(ko.json 제목과 맞춤), undergarment 아랫옷·upper garment 겉옷, selfishness·selfish thoughts(macchera) 인색함·인색한 마음(영어 'selfish' 를 '이기심'으로 옮기지 말 것 — 원전 maccheracitta, 뜻이 같은 번역어 선택이므로 오류 아님), believing thought(saddhācitta) 믿는 마음, first/middle/last watch 초경·중경·후경 대신 '밤의 첫 무렵·가운데 무렵·마지막 무렵'(ko.json 줄거리 '밤의 마지막 무렵'과 맞춤, 제목도 같은 말로), “I have conquered!”(jitaṃ me) “내가 이겼다!”, pair of garments 옷 한 벌(yuga — 두 벌·네 벌·여덟 벌·열여섯 벌·서른두 벌·서른 벌), Realised One 여래, canopy(vitāna) 차양, Gift of Fours(sabbacatukka) '네 가지씩의 선물'·Gift of Eights '여덟 가지씩의 선물'·Gift of Sixteens '열여섯 가지씩의 선물', coins 냥, five forms of joy(pañcavaṇṇā pīti) 다섯 가지 희열, King Pasenadi 빠세나디 왕. 11쪽 'two thousand coins'는 원전(십만의 값어치 담요 두 장)과 견줘 그림 글을 꼼꼼히 읽고 보고. 15쪽은 사람 차림(요즘 셔츠)이 이상하면 보고만. 14쪽 도표 이름표도 모두 한글로.
- 9.2: Seyyasaka 세이야사까 장로, Lāḷudāyi 랄루다이 장로(5.5편의 우다이 장로와 다른 이름으로 적힘 — 그대로), co-resident(saddhivihārika) '함께 사는 제자'(원전 뜻은 은사를 모시고 사는 제자. 영어 'companion' 은 벗/동료로 그대로 옮기고, 제자와 은사 사이라는 점은 고칠 안으로 보고), holy life 청정범행, vows of chastity 청정범행의 서약(뜻이 통하게), discontent(anabhirati) 불만족, Saṅghādisesa 상가디세사(승잔) — 처음 한 번만 괄호, 둘째부터는 '계율'. 3쪽 'intentional emission of semen' 은 율장 용어로 점잖고 짧게 '일부러 정액을 내는 것'. 자극적으로 풀어 쓰지 말 것. 'Foolish man'(moghapurisa) '미혹한 사람이여', wicked(pāpa) 악, unskillful 해로운(akusala), 'Yes, venerable Sir'(āma bhante) '그렇습니다, 세존이시여'. 9쪽의 로마자 게송은 덮지 않음. 8쪽 괄호 (dukkha) 는 그대로.
- **원작 글이 원전과 달라도 고치지 말고 고칠 안만 보고.** 큰 원본(dhp_big.py)은 시도하지 말 것. dhp_con.py(대비 키움)는 모든 쪽을 볼 것. 상자 폭에 꽉 차는 줄은 큰 그림에서 꺾일 수 있으니 여유를 둘 것. 800px 에서 한글 뒤에 남은 영어는 큰 그림에서 더 잘 보이므로(8.11편이 3회차까지 걸림) engscan 과 크게 자른 그림으로 두 번 확인할 것.
- mont.py 는 이미 돌려 둠(/tmp/x/<SID>/o*.jpg).
- 표기 더함(8.14~9.2): 비구니 처소(nunnery — 앞 표기 8곳과 맞춤, '비구니 승원' X), 안주인, 겉옷·아랫옷, 인색한 마음(maccheracitta), 믿는 마음, 네 가지씩의 선물, 차양, 상가디세사(승잔), 랄루다이 장로, 함께 사는 제자. 낱말 pāpa 는 한글로 '빠빠'라 적지 말고 로마자로.
- 배운 것: 괄호 풀이 앞에서 줄이 끊기지 않게('괴로움 / (dukkha)으로' X). 본문 마지막 줄이 아래 인물의 머리(육계)에 닿으면 마지막 줄이 짧아지게 줄을 다시 끊는다(9.1편 14쪽). 제목이 위쪽 끝에서 18 이상 떨어지는지 볼 것. Dhamma 를 듣다 = '법을 듣다'.
## 이번 묶음(9.3~9.5)에서 함께 쓰는 표기 (2027-01-03)
- 원전 M2 = 2권. 부처님 → 제자·재가자 '…이다/하다/하라'체, 해설은 합쇼체. 스님께 '존자시여', 부처님께 '세존이시여'.
- 게송 118 (117번과 같은 틀): 사람이 공덕을 지었다면 / 그것을 거듭거듭 해야 하리. / 거기에 마음을 두어야 하리. / 공덕이 쌓이는 것은 행복이다.
- 게송 119: 악한 이도 좋은 일을 본다, / 악이 익기 전까지는. / 그러나 악이 익을 때 / 악한 이는 나쁜 일들을 보게 된다.
- 게송 120: 선한 이도 나쁜 일을 본다, / 선이 익기 전까지는. / 그러나 선이 익을 때 / 선한 이는 좋은 일들을 보게 된다.
- 게송 121: ‘그것은 내게 오지 않으리라’ 하며 / 악을 가볍게 여기지 말라. / 물방울이 떨어져 / 물항아리도 가득 차나니, / 어리석은 이는 조금씩 조금씩 쌓아 / 악으로 가득 찬다. (그림의 로마자는 'na maṁ taṁ āgamissati', 6차 결집본은 'na mandaṃ āgamissati' — 이본이니 오류 아님. 첫 낱말 Māppamaññetha / Māvamaññetha 도 이본)
  (줄은 자리에 맞게, 뜻은 그대로. 게송 번호는 '(법구경 게송 118)' 꼴. 원전과 대조해 더 바른 것이 있으면 보고. 이야기 속에 게송 구절이 인용되면 같은 낱말로)
- 함께: 제따와나, monastery 승원, merit 공덕, Stream-entry 수다원과, Stream-enterer 수다원, 스승(Teacher·Master), Dhamma 법, 필수품(requisites), wicked(pāpa) 악, monk·bhikkhu 비구.
- 9.3: Goddess Lāja·Devadhītā 천녀 라자(ko.json 제목과 맞춤), nymphs(accharā)도 천녀이니 겹치지 않게 '다른 천녀 천 명의 시중을 받았습니다'처럼, parched rice(lāja) 볶은 쌀, Realm of the Thirty-Three 삼십삼천('도솔천' X), Pipphali Cave 삡팔리 동굴, 마하깟사빠 장로(Venerable 도 여기서는 '장로'), absorption 선정, divine eye 천안, five limbs 온몸을 다섯 군데 땅에 대는 절(짧게 '오체투지'), “So be it.” “그렇게 되기를.”, celestial mansion(vimāna) 천상의 궁전, major and minor duties(vattapaṭivatta) 크고 작은 시중, golden vessel 황금 그릇, salvation 은 원작대로 '구원'으로 옮기고 원전(sampattiṃ thāvaraṃ 얻은 번영을 굳건히 함)을 고칠 안으로 보고, female disciple(upaṭṭhāyikā) — 원작 낱말대로 옮기고 원전은 보고, keyhole 열쇠 구멍, in contempt(원전에 없음) 은 원작대로 옮기고 보고. 천녀 → 장로 '존자시여, …합니다', 장로 → 천녀 '천녀여, … 하시오'(정중하되 단호하게). 1·5·6쪽은 흰 종이/그림 섞임, 4·7~9·11쪽은 어두운 그림 위 흰 글(뿌연 빛까지 지움), 12쪽은 남색 바탕 주황 글 — 로마자는 덮지 않고 'Dhammapada 118' 과 영어만 바꿈, 글자색은 원작 주황.
- 9.4: 제목은 ko.json 과 어긋나지 않게(부자와 여신), Anāthapiṇḍika 아나타삔디까, goddess·Devatā 여신, 540 million 오억 사천만, 180 million 일억 팔천만(천만 koṭi × 54·18), great merchant 큰 부자, rice porridge 쌀죽, porridge and vinegar(kaṇājakaṃ bilaṅgadutiyaṃ) 는 원작대로 '죽과 식초'로 옮기고 원전과 다르면 보고, Brahmin Velāma 웰라마 바라문, the Order 승가, fourth gate 넷째 문, Holy Ones 성자들, ascetic Gotama 사문 고따마, Noble Disciple 성스러운 제자, City Guardian 도시의 수호신, Four Great Kings 사대천왕, Sakka King of Devas 천신들의 왕 삭까, ownerless wealth 주인 없는 재물, storehouse 창고. 여신 → 아나타삔디까: 6쪽은 타이르는 말투 '부자여, … 하시오', 11쪽은 공손하게. 아나타삔디까 → 여신 단호한 하오/하라체. 10쪽은 영어가 그림 모양을 따라 굽은 글 — render.py 는 상자마다 `angle`(기울기)을 지원하니(보기 examples/common_pf.py) 줄마다 기울여 원작 모양을 따르거나, 어색하면 물결·금화·인물을 가리지 않게 반듯한 줄로 놓는다. 7쪽 오른쪽 아래 반짝이 표식은 원작에 있는 것이니 손대지 않는다. 14쪽 영어 굵은 글씨는 보통 글씨로. 9·11·12쪽은 테두리 있는 글판 — 테두리를 지우지 말 것.
- 9.5: 1쪽 큰 제목 '물항아리는 한 방울 한 방울 차오른다', 작은 제목은 ko.json 제목과 맞춤('필수품을 아끼지 않은 비구 이야기'), (법구경 게송 121). bedding and chairs 침상과 의자, “not worth wasting thought or bile over”(na etassa cittaṃ atthi, na pittaṃ) — 그림 영어의 뜻을 자연스럽고 점잖게, 원전과 견줘 보고. 4쪽과 6쪽의 같은 대사는 같은 말로(비구들끼리는 '도반이여/도반들이여', 부처님께는 '세존이시여' 높임). water-vessel·water pot 물항아리, training rule 계율(학습계목), 원작의 두 색 글(검정·진홍)은 색을 살린다. 11쪽은 로마자 게송뿐이니 덮지 않는다. 15쪽 Source: 출처: 『법구경 주석서』 9.5.
- **원작 글이 원전과 달라도 고치지 말고 고칠 안만 보고.** 큰 원본(dhp_big.py)은 시도하지 말 것. dhp_con.py(대비 키움)는 모든 쪽을 볼 것. 상자 폭에 꽉 차는 줄은 큰 그림에서 꺾일 수 있으니 여유를 둘 것.
- mont.py 는 이미 돌려 둠(/tmp/x/<SID>/o*.jpg).
- 표기 더함(9.3~9.5): 논지기 여인(sālikhettapālikā), 크고 작은 시중, 분수를 모르다, 도시의 수호신(nagarapariggāhaka devaputta), 떼인 빚, 악의 무더기(pāparāsi), 한데(ajjhokāsa), 계율(학습계목).
- 배운 것: '허물일 / 뿐입니다'처럼 매인 말(뿐·수·것)만 다음 줄로 넘기지 말 것 — 자리가 좁으면 앞 줄부터 다시 나눈다. 밝은 가장자리가 있는 초록 판 위 흰 글은 글 뒤 바탕만 부드럽게 어둡게(examples/patch_Dhammapada-09-03.py 의 13쪽).
