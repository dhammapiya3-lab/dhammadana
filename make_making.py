"""「새로 그린 자따까」 만든 방법·프롬프트 공개 쪽(HTML 조각) 만들기
python3 make_making.py OUT.html"""
import json, sys, html, re
E = html.escape
import os
J = os.path.dirname(os.path.abspath(__file__)) + '/'
STORIES = [
    ('01 아빤나까 자따까 — 물 없는 사막', 'Apaṇṇaka Jātaka (Ja 1)', J + '001b-apannaka/scenes.json', J + 'captions_001.json', J + 'en/captions_001_en.json'),
    ('02 완누빠타 자따까 — 모래 길의 우물', 'Vaṇṇupatha Jātaka (Ja 2)', J + '002-vannupatha/scenes.json', J + 'captions_002.json', J + 'en/captions_002_en.json'),
    ('03 세리와니자 자따까 — 황금 그릇', 'Serivāṇija Jātaka (Ja 3)', J + '003-serivanija/scenes.json', J + 'captions_003.json', J + 'en/captions_003_en.json'),
    ('04 쭐라셋티 자따까 — 죽은 쥐 한 마리', 'Cūḷaseṭṭhi Jātaka (Ja 4)', J + '004-culasetthi/scenes.json', J + 'captions_004.json', J + 'en/captions_004_en.json'),
    ('05 딴둘라날리 자따까 — 쌀 한 되', 'Taṇḍulanāḷi Jātaka (Ja 5)', J + '005-tandulanali/scenes.json', J + 'captions_005.json', J + 'en/captions_005_en.json'),
    ('06 데와담마 자따까 — 천신의 법', 'Devadhamma Jātaka (Ja 6)', J + '006-devadhamma/scenes.json', J + 'captions_006.json', J + 'en/captions_006_en.json'),
    ('07 깟타하리 자따까 — 나무하는 여인', 'Kaṭṭhahāri Jātaka (Ja 7)', J + '007-katthahari/scenes.json', J + 'captions_007.json', J + 'en/captions_007_en.json'),
    ('08 가마니 자따까 — 서두르지 않는 이', 'Gāmaṇi Jātaka (Ja 8)', J + '008-gamani/scenes.json', J + 'captions_008.json', J + 'en/captions_008_en.json'),
    ('09 마가데와 자따까 — 흰 머리카락 하나', 'Maghadeva Jātaka (Ja 9)', J + '009-maghadeva/scenes.json', J + 'captions_009.json', J + 'en/captions_009_en.json'),
    ('10 수카위하리 자따까 — 편히 잠드는 이', 'Sukhavihāri Jātaka (Ja 10)', J + '010-sukhavihari/scenes.json', J + 'captions_010.json', J + 'en/captions_010_en.json'),
    ('11 락카나 자따까 — 지혜로운 사슴과 어리석은 사슴', 'Lakkhaṇa Jātaka (Ja 11)', J + '011-lakkhana/scenes.json', J + 'captions_011.json', J + 'en/captions_011_en.json'),
    ('12 니그로다미가 자따까 — 새끼 밴 암사슴 대신 목숨을 내놓은 사슴왕', 'Nigrodhamiga Jātaka (Ja 12)', J + '012-nigrodhamiga/scenes.json', J + 'captions_012.json', J + 'en/captions_012_en.json'),
    ('13 깐디 자따까 — 마음이 묶여 산을 내려간 사슴', 'Kaṇḍi Jātaka (Ja 13)', J + '013-kandi/scenes.json', J + 'captions_013.json', J + 'en/captions_013_en.json'),
    ('14 와따미가 자따까 — 꿀 바른 풀에 끌려 궁 안까지 온 사슴', 'Vātamiga Jātaka (Ja 14)', J + '014-vatamiga/scenes.json', J + 'captions_014.json', J + 'en/captions_014_en.json'),
    ('15 카라디야 자따까 — 일곱 번 배울 때를 넘긴 조카 사슴', 'Kharādiya Jātaka (Ja 15)', J + '015-kharadiya/scenes.json', J + 'captions_015.json', J + 'en/captions_015_en.json'),
    ('16 띠빨랏타미가 자따까 — 배운 대로 죽은 척해 살아난 조카 사슴', 'Tipallatthamiga Jātaka (Ja 16)', J + '016-tipallatthamiga/scenes.json', J + 'captions_016.json', J + 'en/captions_016_en.json'),
    ('17 말루따 자따까 — 추위는 바람에서 온다', 'Māluta Jātaka (Ja 17)', J + '017-maluta/scenes.json', J + 'captions_017.json', J + 'en/captions_017_en.json'),
    ('18 마따까밧따 자따까 — 죽은 이를 위한 공양', 'Matakabhatta Jātaka (Ja 18)', J + '018-matakabhatta/scenes.json', J + 'captions_018.json', J + 'en/captions_018_en.json'),
    ('19 아야찌따밧따 자따까 — 신께 빌고 갚는 제물', 'Āyācitabhatta Jātaka (Ja 19)', J + '019-ayacitabhatta/scenes.json', J + 'captions_019.json', J + 'en/captions_019_en.json'),
    ('20 날라빠나 자따까 — 갈대로 물을 마신 원숭이 왕', 'Naḷapāna Jātaka (Ja 20)', J + '020-nalapana/scenes.json', J + 'captions_020.json', J + 'en/captions_020_en.json'),
    ('21 꾸룽가 사슴 자따까 — 사냥꾼의 꾀를 알아챈 사슴', 'Kuruṅgamiga Jātaka (Ja 21)', J + '021-kurungamiga/scenes.json', J + 'captions_021.json', J + 'en/captions_021_en.json'),
    ('22 꾹꾸라 자따까 — 친척들을 살린 현명한 개', 'Kukkura Jātaka (Ja 22)', J + '022-kukkura/scenes.json', J + 'captions_022.json', J + 'en/captions_022_en.json'),
    ('23 보자자니야 자따까 — 화살을 맞고도 물러서지 않은 준마', 'Bhojājānīya Jātaka (Ja 23)', J + '023-bhojajaniya/scenes.json', J + 'captions_023.json', J + 'en/captions_023_en.json'),
    ('24 아잔냐 자따까 — 창에 맞고도 다시 전차를 끈 준마', 'Ājañña Jātaka (Ja 24)', J + '024-ajanna/scenes.json', J + 'captions_024.json', J + 'en/captions_024_en.json'),
    ('25 띳타 자따까 — 늘 쓰던 나루에 들어가지 않은 말', 'Tittha Jātaka (Ja 25)', J + '025-tittha/scenes.json', J + 'captions_025.json', J + 'en/captions_025_en.json'),
    ('26 마힐라무카 자따까 — 도둑의 말을 듣고 사나워진 코끼리', 'Mahiḷāmukha Jātaka (Ja 26)', J + '026-mahilamukha/scenes.json', J + 'captions_026.json', J + 'en/captions_026_en.json'),
    ('27 아빈하 자따까 — 개를 그리워한 코끼리', 'Abhiṇha Jātaka (Ja 27)', J + '027-abhinha/scenes.json', J + 'captions_027.json', J + 'en/captions_027_en.json'),
    ('28 난디위살라 자따까 — 좋은 말에 힘을 낸 소', 'Nandivisāla Jātaka (Ja 28)', J + '028-nandivisala/scenes.json', J + 'captions_028.json', J + 'en/captions_028_en.json'),
    ('29 깐하 자따까 — 할머니를 위해 품을 판 검은 소', 'Kaṇha Jātaka (Ja 29)', J + '029-kanha/scenes.json', J + 'captions_029.json', J + 'en/captions_029_en.json'),
    ('30 무니까 자따까 — 죽음의 밥을 먹은 돼지', 'Munika Jātaka (Ja 30)', J + '030-munika/scenes.json', J + 'captions_030.json', J + 'en/captions_030_en.json'),
    ('31 꿀라와까 자따까 — 새 둥지를 위해 돌린 수레', 'Kulāvaka Jātaka (Ja 31)', J + '031-kulavaka/scenes.json', J + 'captions_031.json', J + 'en/captions_031_en.json'),
    ('32 낫짜 자따까 — 공작의 춤', 'Nacca Jātaka (Ja 32)', J + '032-nacca/scenes.json', J + 'captions_032.json', J + 'en/captions_032_en.json'),
    ('33 삼모다마나 자따까 — 그물을 들고 날아간 메추라기들', 'Sammodamāna Jātaka (Ja 33)', J + '033-sammodamana/scenes.json', J + 'captions_033.json', J + 'en/captions_033_en.json'),
    ('34 맛차 자따까 — 그물에 걸린 물고기의 한탄', 'Maccha Jātaka (Ja 34)', J + '034-maccha/scenes.json', J + 'captions_034.json', J + 'en/captions_034_en.json'),
    ('35 왓따까 자따까 — 불을 물리친 새끼 메추라기', 'Vaṭṭaka Jātaka (Ja 35)', J + '035-vattaka/scenes.json', J + 'captions_035.json', J + 'en/captions_035_en.json'),
    ('36 사꾸나 자따까 — 연기를 보고 떠난 새들', 'Sakuṇa Jātaka (Ja 36)', J + '036-sakuna/scenes.json', J + 'captions_036.json', J + 'en/captions_036_en.json'),
    ('37 띳띠라 자따까 — 가장 나이 많은 자고새', 'Tittira Jātaka (Ja 37)', J + '037-tittira/scenes.json', J + 'captions_037.json', J + 'en/captions_037_en.json'),
]
def pre(t): return f'<pre class="prompt">{E(t)}</pre>'

out = []
A = out.append
A('''<h1>「새로 그린 자따까」를 만든 방법</h1>
<p class="lead">이 그림책을 만들 때 쓴 지침과 AI에게 준 프롬프트를 모두 공개합니다. 같은 방법으로 다른 자따까나 다른 이야기를 그림책으로 만드시는 분께 도움이 되기를 바랍니다. 이 쪽의 글과 프롬프트도 그림책과 같이 <b>CC BY-SA 4.0</b>으로 자유롭게 쓰실 수 있습니다.</p>
<nav class="mk-toc"><a href="#flow">1. 만드는 순서</a> · <a href="#scenes">2. 장면 나누기</a> · <a href="#style">3. 그림 지침</a> · <a href="#prompt">4. 프롬프트 짜임</a> · <a href="#check">5. 그림 검수</a> · <a href="#caption">6. 해설 짓기</a> · <a href="#ai">7. 다른 AI에게 맡길 때</a> · <a href="#stories">8. 이야기별 프롬프트 전문</a></nav>

<h2 id="flow">1. 만드는 순서</h2>
<ol>
<li><b>원전 확인</b> — 저본은 <b>빠알리 삼장 6차 결집본(VRI 찻타 상가야나 CST)의 『자따까』 주석서</b>입니다. 장면을 나누기 전에 빠알리 원문을 먼저 읽고, 해설의 이름·숫자·대사·순서를 모두 빠알리 원문에 맞춥니다. 영어 번역본은 저본으로 쓰지 않습니다.</li>
<li><b>장면 나누기</b> — 원전의 사건을 빠짐없이, 한 장에 한 사건씩 나눕니다(2장). <b>인과관계를 생략하지 않습니다</b>: 원문에 나오는 “누구에게서 무슨 소식을 듣고 → 어떤 준비를 했고 → 그래서 어떤 결과가 났는지”를 건너뛰지 않고 장면과 해설로 차례대로 보여 줍니다(예: 쭐라셋티 자따까에서 물길 벗의 소식 → 수레를 빌려 인장 반지를 맡기고 짐을 외상으로 삼 → 천막과 문지기 셋 → 상인들이 동업자가 되었다가 몫을 넘겨받음). <b>누가 읽어도 이해할 수 있게</b> 씁니다: 해설만 차례로 읽어도 이야기 전개가 설득력 있게 이해되어야 하고, 인물이 왜 그렇게 생각하고 행동했는지, 그것이 무엇이 좋은지가 드러나야 합니다. 어려운 말(법랍 등)은 풀어 쓰고, 앞뒤가 맞지 않는 말은 넣지 않습니다. <b>옛이야기를 청하는 대목</b>은 원문 순서대로 씁니다: 부처님께서 지금 일과 전생 일을 잇는 말씀을 하시면(따옴표로 그대로 넣음), 원문에 적힌 사람(장자·비구들·아난다 존자 등)이 그 이야기를 들려주시길 청합니다. “까닭을 청하자”처럼 무엇을 청했는지 모호하게 쓰지 않습니다.</li>
<li><b>사실적인 논리</b> — 그림 속 물건·사람·상황이 그 시대, 그 사람의 처지에서 실제로 그럴 법하게 그립니다. 행상은 한 가지 물건만 팔지 않으므로 바구니에 여러 가지 싼 물건(구슬 목걸이, 팔찌, 귀고리, 빗, 머리핀, 작은 거울, 천 조각 등)을 섞어 담고, 장사꾼은 저울과 돈 자루 같은 연장을 지닙니다. 가난한 집은 가난하게, 부잣집은 넉넉하게, 앞 장면의 물건과 상황은 다음 장면에도 이어지게 합니다. 원문에 물건 이름이 없으면 상식에 맞게 채우되, 원문에 없는 사건은 지어내지 않습니다.</li>
<li><b>인물의 특징을 일관되게</b> — 한 인물은 모든 장면에서 같은 사람으로 알아볼 수 있게 그립니다. 인물 설정표에 수염 유무(없으면 '수염 없음'이라고 분명히), 머리 모양, 얼굴, 나이, 옷 색, 늘 지니는 물건을 빠짐없이 적어 모든 장면에 붙이고, 검수할 때 같은 인물이 나오는 장면을 나란히 놓고 비교합니다.</li>
<li><b>인물 설정표 짓기</b> — 인물마다 나이·얼굴·머리·옷 색·지닌 물건을 정합니다(4장).</li>
<li><b>그리기</b> — Google Gemini에서 한 대화 안에서 한 장씩 그립니다. 그림에는 글자를 넣지 않습니다.</li>
<li><b>검수</b> — 그림을 장면 문장과 한 장씩 대조하고, 틀린 그림은 다시 그립니다(5장).</li>
<li><b>해설 짓기</b> — 그림마다 우리말 해설과 영어 해설을 짓습니다(6장).</li>
<li><b>합성</b> — 테두리를 두르고 아래쪽 상자에 해설을 얹어 1920×1080 그림으로 만듭니다.</li>
</ol>

<h2 id="scenes">2. 장면 나누기</h2>
<p>자따까는 늘 세 부분으로 되어 있고, 장면 순서도 이것을 따릅니다.</p>
<table><tr><th>부분</th><th>빠알리</th><th>내용</th></tr>
<tr><td>현재 이야기</td><td>paccuppannavatthu</td><td>부처님 당시 무슨 일로 이 이야기를 하셨나</td></tr>
<tr><td>과거 이야기</td><td>atītavatthu</td><td>“옛날 바라나시에서 브라흐마닷따 왕이 다스릴 때 보살은…” — 본 이야기</td></tr>
<tr><td>맺음</td><td>samodhāna</td><td>“그때의 ○○는 지금의 ○○이고, 지혜로운 이는 바로 나였다” + 듣던 이들의 깨달음</td></tr></table>
<ul>
<li><b>장 수는 원전의 사건 수에 맞춥니다.</b> 사건을 빠뜨리지 않되, 원전에 없는 장면을 지어 채우지 않습니다. (아빤나까 30장, 완누빠타 24장)</li>
<li>한 장에는 <b>한 장면, 한 사건</b>만 담습니다. 두 사건을 넣으면 AI가 섞어 그립니다.</li>
<li>이야기의 교훈이 드러나는 장면은 꼭 넣습니다. 예: 보살이 약카의 붉은 눈과 그림자 없음을 알아보는 장면.</li>
<li>같은 무대가 이어지면 시간대(아침·한낮·저녁·밤)를 바꿔 장면이 구별되게 합니다.</li>
<li>잔인한 장면은 암시만 합니다. 피나 상처는 그리지 않고, 흩어진 흰 뼈 정도로 보여 줍니다.</li>
</ul>

<h2 id="style">3. 그림 지침</h2>
<ul>
<li><b>그림체</b>: 손으로 그린 잉크 선, 성긴 빗금, 부드러운 수채, 따뜻한 색, 종이 질감, 16:9 가로.</li>
<li><b>역동적 구도</b>: 아래에서 올려다보기·위에서 내려다보기·어깨 너머·가까이 보기 같은 다양한 각도, 대각선 구도, 움직이는 순간(바람에 날리는 옷, 모래 먼지), 극적인 빛(노을, 횃불, 달빛 역광). 다만 속도선·만화 효과·과장된 얼굴은 넣지 않고 진지하고 품위 있게 그립니다.</li>
<li><b>글자 없음</b>: 그림 안에 글자·숫자·말풍선·생각 풍선을 넣지 않습니다. 생각이나 상상은 말풍선이 아니라 실제 풍경으로 그립니다.</li>
<li><b>인물 모습 일관</b>: 장면마다 같은 인물 설정을 붙여 보냅니다. 주인공끼리는 옷 색으로 확실히 구별하고, 주인공의 상징색은 다른 인물에게 쓰지 않습니다.</li>
<li><b>테라와다 승복</b>: 비구는 삭발한 맨머리에 주황 가사, 오른쪽 어깨를 드러냅니다. 비구니는 겉가사 아래 오른쪽 어깨를 덮는 블라우스를 입습니다. 출가자 이마에는 아무 표시도 없습니다.</li>
<li><b>부처님</b>: 육계와 검은 곱슬머리, 이마 표시 없음, 은은한 광배.</li>
<li><b>보살</b>: 부처님의 표시가 없는 보통 사람이나 동물로 그리고, 광배도 없습니다.</li>
<li><b>고대 인도</b>: 도티, 터번, 숄, 큰 바퀴의 나무 소달구지, 커다란 흙 물독. 현대 물건과 다른 지역의 것(예: 낙타 행렬)은 넣지 않습니다.</li>
<li><b>가장자리와 아래쪽 비우기</b>: 얼굴과 중요한 물건은 네 변에서 떨어뜨리고 아래 1/5에 두지 않습니다. 나중에 테두리와 해설 상자가 놓이는 자리입니다.</li>
<li>그림 오른쪽 아래의 작은 반짝이 표시(✦)는 Gemini가 AI 그림임을 알리는 표시로, 지우지 않습니다.</li>
</ul>

<h2 id="prompt">4. 프롬프트 짜임</h2>
<p>장면 한 장마다 아래 세 덩어리를 이어 붙여 Gemini에 보냈습니다. 한 이야기는 <b>한 대화 안에서, 한 번에 한 장씩</b> 그려야 그림체와 인물 모습이 이어집니다. 머리말과 인물 설정을 길게 붙이면 그림 없이 글로만 답하는 일이 잦아, 그 장면에 나오는 인물의 설정만 짧게 붙였습니다.</p>
''')
A(pre('''[머리말 — 그림체·역동적 구도·글자 없음·얼굴 위치]

Characters in this picture: [이 장면에 나오는 인물만, 설정표의 모습 그대로]

SCENE NN/전체 — [때·곳. 카메라 각도(대문자). 누가 무엇을 한다. 분위기.]'''))
A('''<ul>
<li>인물 이름은 설정표와 같은 대문자 이름(BODHISATTA, YAKKHA…)으로 씁니다.</li>
<li>그리지 말아야 할 것도 적습니다. 예: “The BODHISATTA does NOT appear in this picture.”, “NOT gory: no blood, no wounds.”</li>
<li>다시 그릴 때는 <code>SCENE 23/30 (REDRAW) — …</code>처럼 쓰고, 틀린 점을 대문자로 강조합니다. 예: “the indigo-blue shawl appears ONLY ONCE in the picture”.</li>
<li>그림 대신 글로만 답하면 앞에 <code>Please draw this picture now (image, not text).</code> 또는 <code>Generate an image (no text reply):</code>를 붙여 다시 청합니다.</li>
</ul>

<h2 id="check">5. 그림 검수</h2>
<p>받은 그림은 모두 장면 문장과 한 장씩 대조했습니다. AI가 자주 틀린 것과 고친 방법입니다.</p>
<table><tr><th>자주 틀리는 것</th><th>고치는 말</th></tr>
<tr><td>주인공이 한 그림에 두 번 나옴</td><td>“appears ONLY ONCE”, “NONE of his men wear any blue cloth”</td></tr>
<tr><td>나오지 말아야 할 인물이 나옴</td><td>“X does NOT appear in this picture”</td></tr>
<tr><td>생각 풍선·말풍선</td><td>“NOT a thought bubble — real landscape far ahead”</td></tr>
<tr><td>이야기 단서가 안 보임 (약카의 그림자)</td><td>“everyone casts a shadow EXCEPT the yakkha”</td></tr>
<tr><td>배치가 틀림 (수레가 둥글게 서지 않음)</td><td>“tight CIRCLE like a fortress wall”, “view from slightly above”</td></tr>
<tr><td>시대·지역이 맞지 않음 (낙타)</td><td>“bullock carts only, no camels”</td></tr>
<tr><td>글자가 들어감</td><td>“Absolutely NO text, letters or numbers”</td></tr></table>
<p>그 밖에 옷 색이 설정표와 같은지, 승복이 테라와다식인지, 보살에게 광배가 없는지 봅니다.</p>

<h2 id="caption">6. 해설 짓기</h2>
<ul>
<li>한 장에 한두 문장, 그림 아래 상자에 두 줄 안에 들어가게 씁니다.</li>
<li>그림에 실제로 보이는 것과 맞게 씁니다. 그림이 문장과 다르게 나왔으면 해설을 그림에 맞춥니다.</li>
<li><b>원전에 없는 내용을 지어내지 않습니다.</b> 맺음의 인물 대응(“그때의 ○○는 …”)은 주석서 그대로 씁니다.</li>
<li><b>우리말 해설</b>: 합쇼체(“~했습니다”). 대사는 인물 관계에 맞게(보살이 일꾼에게는 해라체 등). 빠알리 고유명사는 원어 음역(아나타삔디까, 제따와나, 사왓티, 바라나시, 약카, 데와닷따, 요자나). 관용으로 굳은 말(비구, 범천, 벽지불, 바라문)은 그대로 쓰고, 성자 계위는 수다원·사다함·아나함·아라한으로 씁니다.</li>
<li><b>해설 줄바꿈</b>: 해설은 두 줄 안에 넣되, 줄은 <b>말이 자연스럽게 끊기는 자리</b>에서 나눕니다 — 쉼표·마침표 뒤, 따옴표가 닫힌 뒤, “~하자,” “~하며” 같은 이음말 뒤. 따옴표 안이나 낱말 묶음(“그릇 / 다섯 개”) 사이에서는 나누지 않고, 두 줄 길이를 되도록 비슷하게 맞춥니다. 영어 해설도 같은 원칙으로 나눕니다.</li>
<li><b>영어 해설</b>: 쉬운 현대 영어. 불교 용어와 이름은 산스끄리뜨형이 아닌 <b>빠알리형</b>으로 씁니다 — kamma(karma 아님), Dhamma, Nibbāna, Bodhisatta, Arahant, Bārāṇasī, yakkha, yojana. 부호는 ṁ·ḷ·장음 부호를 붙입니다.</li>
</ul>

<h2 id="ai">7. 다른 AI에게 맡길 때 쓰는 지시문</h2>
<h3>장면과 인물 설정표를 짓게 할 때</h3>
''')
A(pre('''너는 테라와다 불교 자따까 그림책의 장면 설계자다.
아래 자따까(6차 결집본 주석서 빠알리 원문 첨부)를 그림 장면으로 나눠라.

규칙:
1. 순서: ① 현재 이야기 → ② 과거 이야기 → ③ 맺음("그때의 ○○는 지금의 ○○, 지혜로운 이는 나였다" + 듣던 이들의 깨달음).
1-1. 저본은 6차 결집본 빠알리 『자따까』 주석서. 영역본이 아니라 빠알리 원문을 먼저 읽고 장면을 나눈다.
2. 원전의 사건을 빠짐없이, 한 장에 한 장면·한 사건. 원전에 없는 사건·인물을 지어내지 않는다. 장 수는 사건 수에 맞춘다.
2-1. 인과관계를 생략하지 않는다. 원문의 원인(누구에게서 무슨 말을 듣고, 무엇을 준비하고) → 결과(그래서 어떻게 되었는지)를 장면과 해설에 모두 담는다. 한 장에 몰아넣어 이유가 빠지면 장을 나눈다.
2-2. 누가 읽어도 이해할 수 있게 쓴다. 해설만 차례로 읽어도 전개가 설득력 있게 이해되고, 인물이 왜 그렇게 했는지·그것이 무엇이 좋은지가 드러나야 한다. 어려운 말은 풀어 쓰고, 앞뒤가 맞지 않는 말은 넣지 않는다.
2-3. 옛이야기로 넘어가는 대목은 원문 순서대로 쓴다: 부처님 말씀(따옴표로 직접) → 원문에 적힌 사람이 그 이야기를 들려주시길 청함. “까닭을 청하자”처럼 모호하게 쓰지 않는다.
2-4. 사실적인 논리로 그린다: 그 시대·그 사람의 처지에서 실제로 그럴 법하게(장사꾼은 여러 가지 물건과 저울 같은 연장, 가난한 집은 가난하게, 앞뒤 장면의 물건·상황이 이어지게). 원문에 없는 사건은 지어내지 않는다.
2-5. 인물의 특징을 일관되게 그린다: 설정표에 수염 유무(없으면 'CLEAN-SHAVEN, NO beard, NO moustache')·머리·얼굴·나이·옷 색·지닌 물건을 빠짐없이 적고, 모든 장면에 같은 설정표를 붙인다. 나이·처지가 바뀌면 바뀌는 것만 적는다.
3. 이야기의 교훈이 드러나는 장면은 반드시 넣는다. 잔인한 장면은 암시만(피·상처 없이).
4. 먼저 영어로 CHARACTER REFERENCE SHEET를 만든다: 인물마다 나이·얼굴·머리·옷 색·지닌 물건. 주인공끼리 색이 겹치지 않게, 주인공의 상징색은 다른 인물에게 쓰지 않는다.
   - Buddha: uṣṇīṣa, black tightly curled hair, orange Theravāda robe with right shoulder bare, no forehead mark, soft halo.
   - Bodhisatta: ordinary person or animal, no halo, no Buddha marks.
   - Monks: shaved uncovered heads, orange robes, no forehead marks. Nuns: a blouse covering the right shoulder under the outer robe.
5. 장면마다 영어 한 문단: "SCENE NN/전체 — 때와 곳. 카메라 각도(LOW ANGLE, HIGH ANGLE, OVER-THE-SHOULDER, CLOSE-UP). 누가(설정표의 대문자 이름) 무엇을 한다. 분위기." 그리지 말아야 할 것도 적는다.
6. 장면마다 우리말 해설(합쇼체, 한두 문장)과 영어 해설(빠알리형 용어)을 붙인다. 두 줄로 넘치면 말이 자연스럽게 끊기는 자리(쉼표·마침표 뒤, 따옴표가 닫힌 뒤)에서 줄을 나눈다.'''))
A('<h3>그림을 그리게 할 때</h3><p>한 대화에서 한 장씩, 4장의 세 덩어리(머리말 + 그 장면의 인물 설정 + 장면 문단)를 붙여 보냅니다. 아래 8장의 실제 프롬프트를 그대로 본보기로 쓰셔도 됩니다.</p><h3>검수하게 할 때</h3>')
A(pre('''첨부한 그림과 아래 장면 문장을 대조해, 다르게 그려진 점을 모두 적어라.
특히: 같은 인물이 두 번 나오는지, 나오지 말아야 할 인물이 있는지, 글자·말풍선·생각 풍선,
옷 색이 설정표와 다른지, 테라와다 승복(오른쪽 어깨, 맨머리, 이마 표시 없음),
보살에게 광배가 있는지, 이야기 단서가 보이는지.
고칠 점이 있으면 "SCENE NN/전체 (REDRAW) — …" 형식으로 다시 그릴 영어 문장을 써라(틀린 점을 대문자로 강조).'''))

A('<h2 id="stories">8. 이야기별 프롬프트 전문</h2><p>실제로 Gemini에 보낸 머리말, 인물 설정, 장면 문단과 완성본에 얹은 해설입니다. 장면을 누르면 펼쳐집니다.</p>')
for title, pali, sp, kp, ep in STORIES:
    d = json.load(open(sp)); ko = json.load(open(kp)); en = json.load(open(ep))
    n = len(d['scenes'])
    A(f'<h3>{E(title)} <small lang="en">· {E(pali)} · {n}장</small></h3>')
    A('<p><b>머리말</b> (모든 장면 앞에)</p>' + pre(d['header']))
    if d.get('rules'): A('<p><b>옛 인도 옷·물건 규칙</b> (모든 장면 끝에)</p>' + pre(d['rules']))
    A('<p><b>인물 설정</b> (장면에 나오는 인물만 골라 “Characters in this picture:” 뒤에 붙임)</p>' +
      pre('\n'.join(f'{k} = {v}' for k, v in d['cast'].items())))
    A('<div class="mk-scenes">')
    for i, sc in enumerate(d['scenes'], 1):
        body = re.sub(r'^\d+\s*—\s*', '', sc)
        A(f'<details><summary>{i:02d}. {E(ko.get(str(i), ""))}</summary>'
          + pre(f'SCENE {i}/{n} — {body}')
          + f'<p class="mk-cap"><b>우리말 해설</b> {E(ko.get(str(i), ""))}</p>'
          + f'<p class="mk-cap" lang="en"><b>English</b> {E(en.get(str(i), ""))}</p></details>')
    A('</div>')
A('<p class="muted">그림: Google Gemini · 장면 설계·프롬프트·해설: 붓다담마 법보시 도서관이 Anthropic의 AI Claude를 사용해 짓고 검수함 · CC BY-SA 4.0</p>')
open(sys.argv[1], 'w').write('\n'.join(out))
print('ok', sum(len(x) for x in out))
