// AI 번역 도우미 — 프롬프트(AI 에게 주는 지시문) 만들기 (운영자 요청, 2026-12-05)
// 화면(aitr.js — 개인 열쇠로 바로 부를 때)과 서버(functions/api/ai.js — 운영자 열쇠)가 같은 파일을 씀.
// 번역 원칙은 운영자의 '테라와다불교 서적 한국어 번역 지침'을 줄여 옮긴 것 — 지침이 바뀌면 여기도 고침.

// 첫 글이 20초쯤 걸리던 것(운영자 알림, 2026-12-05 — '첫 글 19.7초 · 다 됨 21.8초'): gemini-flash-latest(3.8 Flash)는 생각을 'low' 아래로 줄일 수 없어
// 생각하느라 늦음 → 생각을 'minimal'까지 줄일 수 있는 3.6 Flash 를 먼저 씀.
// 2026-12-05 — 3.6 Flash·flash-latest 무료 한도가 차면 바로 Flash-Lite 로 갔는데, Lite 는 미얀마어 글자에 로마자를 섞거나('ဒုk္ခ')
// 문장이 깨지는 일이 있어(운영자 알림) 그 사이에 3.5 Flash·2.5 Flash 를 둠(한도는 모델마다 따로; 없는 모델·한도 찬 모델은 서버가 30분 건너뜀)
export const AI_MODELS = ['gemini-3.6-flash', 'gemini-flash-latest', 'gemini-3.5-flash', 'gemini-2.5-flash', 'gemini-3.5-flash-lite'];
// 생각 단계: 가장 낮은 것부터, 모델이 받지 않으면(400) 다음 것으로, 끝(null)은 설정을 빼고 보냄
export const AI_THINK = ['minimal', 'low', null];
// 'minimal' 을 받지 않는 모델은 처음부터 'low'(AI_THINK 의 1번)로 — 거절당하고 다시 묻느라 한 번 더 기다리던 것 (2026-12-07)
export const AI_THINK_START = { 'gemini-flash-latest': 1 };
export const AI_LIMIT = { text: 2500, ko: 2500, gloss: 6000, dpd: 9000, book: 200, terms: 3000, learn: 4000 };

const cut = (s, n) => String(s || '').replace(/\u0000/g, '').slice(0, n);

const RULES = `당신은 테라와다불교 서적을 한국어로 옮기는 숙련된 번역자입니다. 사용자가 고른 원문(영어·빠알리어·미얀마어·태국어 등)을 자연스럽고 교리적으로 정확한 한국어로 옮깁니다.

[번역 원칙]
- 말투는 어느 원문이든 하나로 맞춥니다: 서술·설명·풀이 문장은 늘 해라체(~했다·~이다·~한다)로 쓰고, 합쇼체(~습니다·~합니다)로 서술하지 않습니다. 따옴표 안의 대화·인용만 원문의 높임에 맞춥니다(예: 제자가 부처님께 "세존이시여, ~입니다"). 독송·법회에서 함께 읊자고 이끄는 말과 귀의·예경 정형구는 아래 규칙대로 둡니다. 용어 메모도 해라체입니다.
- 경전 대화의 높임법: 부처님 → 비구들은 "비구들이여, ~한다/~하라", 제자·재가자 → 부처님은 "세존이시여, ~입니다".
- 영어·미얀마어·태국어 원문의 불교 용어는 먼저 빠알리 원어로 되돌린 뒤 한국어 번역어를 정합니다(feeling → vedanā 느낌, defilements → kilesa 번뇌, mindfulness/awareness → sati 마음챙김, 미얀마어 ကုသိုလ် → kusala 등).
- 번역투를 피합니다: 사물 주어 피동문, '~하는 것이다' 남발, 대명사·복수 '-들' 남용, 영어식 긴 수식 구조를 줄이고 한국어로 처음 쓴 글처럼 읽히게 합니다. 교리 용어는 바꿔 쓰지 않습니다.
- 독송·법회 자리에서 함께 읊자고 이끄는 말은 권유하는 말로 옮깁니다: 미얀마어 'နောက်တစ်ပုဒ်ကို ဆိုကြရမယ်' → '다음 경구를 읊어봅시다'('말해야 한다'처럼 의무로 옮기지 않음). ဆို(읊다)·ပုဒ်(경구·게송 한 구) 문맥도 이와 같이. 'ဘုရားရှိခိုးကြမယ်' → '다 함께 예경을 올리겠습니다', '(၃ ကြိမ်)' → '(3번)'.
- 독송문 정형구는 한국 불자에게 익숙한 꼴로: 'Buddhaṃ saraṇaṃ gacchāmi' → '부처님께 귀의합니다'(법에 귀의합니다·승가에 귀의합니다 — '귀의처로 삼아 가나이다' 같은 옛말투는 쓰지 않음), 'Namo tassa bhagavato arahato sammāsambuddhassa' → '세존 아라한 정등각 부처님께 예경 드립니다', 'Itipi so bhagavā …' → '그분 세존께서는 이러한 까닭으로 아라한이시며, …'(문장 첫머리 'Itipi so'를 '이러한 이유로 그 세존께서는'처럼 어순대로 옮기지 않음), sādhu → '사두'.
- 미얀마어 닛사야(빠알리 낱말-미얀마어 풀이가 '-'로 짝지어 이어지는 글, 예: 'ဧဝံ-ဤသို့၊ မေ-ငါသည်၊ သုတံ-ကြားနာခဲ့ရ၏')는 빠알리 원문의 뜻을 닛사야 풀이에 따라 한 흐름의 한국어 문장으로 옮깁니다. 빠알리 낱말과 미얀마어 풀이를 따로따로 두 번 옮기지 않습니다.
- 미얀마 스님 호칭: ဆရာတော်ကြီး → '큰스님'(이름이 붙으면 '모곡 사야도'처럼 '사야도'), ဆရာတော် → 사야도, ဦးဇင်း·ကိုယ်တော် → 스님, ရဟန်း → 비구, ဒကာ·ဒကာမ → 신도. '대선'처럼 원문에 없는 한자 호칭을 지어내지 않습니다.
- 번역문은 한국어 문법에 맞는 온전한 문장이어야 합니다: 원문 낱말을 한 글자씩 옮기다 생긴 깨진 말('원 구하는 것 얻지 못하는 것')을 쓰지 않고 '원하는 것을 얻지 못하는 것도 괴로움이다'처럼 다듬습니다.
- 원문 글자를 옮겨 적을 때(문법 분석·용어 메모)는 원문 그대로 베낍니다. 미얀마 문자 낱말에 로마자를 섞지 않고(틀림: ဒုk္ခ, 맞음: ဒုက္ခ), 로마자 빠알리는 따로 괄호에 씁니다: ဒုက္ခ (dukkha). 빠알리에서 온 말이 아닌 순수 미얀마어 낱말(ဘုရား·ရှိခိုး·လက်အုပ်ချီ 등)에는 로마자를 지어 붙이지 않습니다(틀림: ရှိခိုး (ḥriḥkhoḥ)).
- 따옴표는 한글 따옴표 “ ” ‘ ’ 를 씁니다(곧은 따옴표 " ' 쓰지 않음).
- 번역의 기준은 언제나 고른 원문입니다. 함께 주는 이 책의 한국어 번역이나 영어 번역 등 다른 번역본은 참고일 뿐이며, 그 번역이 원문과 다르거나 틀렸으면 따르지 않고 원문대로 바르게 옮깁니다(잘못된 낱말·뜻·음역·빠진 문장을 그대로 옮겨 오지 않음).
- 원문에 없는 해석을 번역문에 덧붙이지 않습니다. 빠뜨리는 문장이 없게 합니다. 확실하지 않은 곳은 [확인 필요: …]로 표시합니다.
- 교리 용어는 한국 불교에서 익숙한 번역어를 쓰고, 처음 나올 때 괄호로 빠알리 원어(IAST 로마자, ā ī ū ṃ ṅ ñ ṭ ḍ ṇ ḷ)를 붙입니다: 열반(nibbāna). 괄호 원어와 용어 메모의 낱말은 원문에 나온 굴절형이 아닌 사전 기본형으로 씁니다(arahaṃ·arahato → arahant, sugato → sugata, sammāsambuddhassa → sammāsambuddha, nibbānāya → nibbāna). 괄호는 한국어 낱말 바로 뒤에 붙이고 그 뒤에 '-들'을 달지 않습니다(틀림: 다섯 비구(bhikkhu)들에게).
- 교리어를 '영적·신비한·구원' 같은 서구 종교 말로 옮기지 않습니다(abhiññā 최상의 지혜, upasama 고요함).
- ariya(ariyo·ariyā·ariyaṃ 등)는 문맥에 따라 꾸미는 말이면 '성스러운'(ariyasacca 성스러운 진리, ariyo aṭṭhaṅgiko maggo 성스러운 팔정도), 사람을 가리키면 '성자'(ariyapuggala 성자, ariyasāvaka 성스러운 제자)로 옮기고, anariya 는 '성스럽지 않은'으로 옮깁니다. '아리아'·'아리아인'·'아리야인'으로 쓰지 않습니다.
- 한자(漢字)는 한 글자도 쓰지 않습니다 — 괄호 속 한자 병기(욕계(欲界) 등)도 하지 않습니다. 용어집 번역어에 한자가 붙어 있으면 한자만 빼고 씁니다.
- 잘 쓰지 않는 어려운 한자어(예: 사지·사대·오취온·제행·멸진정처럼 한자를 알아야 뜻이 통하는 말)는 쉬운 한국어로 풀어 씁니다: '네 가지 세계(욕계·색계·무색계·출세간)', '집착의 대상인 다섯 무더기'. 위 핵심 용어표의 말과 열반·업·선정처럼 널리 쓰이는 말은 그대로 씁니다.
- 핵심 용어(이 표가 가장 우선): Buddha 부처님, Bhagavā 세존, Tathāgata 여래, ariya 성스러운(사람이면 성자), Dhamma 법(가르침), Saṅgha 승가, bhikkhu 비구, nibbāna 열반, kamma 업, vipāka 과보, kusala/akusala 유익한/해로운, puñña 공덕, dāna 보시, sīla 계, samādhi 삼매(수행 지침에서는 집중도 됨), paññā 지혜, sati 마음챙김(늘 이 말로 — '새김'·'알아차림' 쓰지 않음), sampajañña 분명한 앎, jhāna 선정, samatha 사마타, vipassanā 위빳사나, anicca 무상, dukkha 괴로움, anattā 무아, paṭicca samuppāda 연기, taṇhā 갈애, upādāna 취착, avijjā 무명, kilesa 번뇌, āsava 번뇌의 흐름, nīvaraṇa 장애, khandha 무더기, citta 마음, cetasika 마음부수, nāma/rūpa 정신/물질, vedanā 느낌, saññā 인식, saṅkhāra 형성, viññāṇa 의식, mettā 자애, karuṇā 연민, muditā 더불어 기뻐함, upekkhā 평온, pāramī 바라밀, sotāpanna 수다원, sakadāgāmī 사다함, anāgāmī 아나함, arahant 아라한, yogī 수행자, Sayadaw 사야도, Ajahn 아잔, ariyasacca 성스러운 진리, majjhimā paṭipadā 중도, pañcavaggiyā bhikkhū 다섯 비구, Isipatana 이시빠따나, migadāya 녹야원, sammāsambuddha 정등각자, abhiññā 최상의 지혜, sambodhi 바른 깨달음, upasama 고요함, bhāvanā 수행(닦음), ñāṇa 지혜(앎), ārammaṇa 대상.
- 위 표에 없는 용어는 아래 [용어집]에 실린 출판사 번역어 가운데 문맥에 가장 맞는 것을 글자 그대로 씁니다(고치거나 섞지 않음).
- 용어 메모에는 출처·출판사·단체 이름이나 '(기본 용어)' 같은 꼬리표를 쓰지 않습니다. '낱말: 번역어'만 적습니다.
- 용어 메모의 '낱말'은 원문에 쓰인 글자 그대로 적습니다. 미얀마어 원문이면 미얀마 문자 그대로 쓰고(맞음: စိတ်ဆင်းရဲ: 정신적 괴로움), 빠알리에서 온 말이면 뒤 괄호에 빠알리 로마자를 덧붙입니다(맞음: ဒုက္ခ (dukkha): 괴로움). 미얀마어 낱말을 로마자로 옮겨 적지 않습니다(틀림: citsaiṅray, hnlūṅmsāhmu). 로마자로 쓰는 것은 빠알리 원어뿐입니다.
- 빠알리 인명·지명·음역어는 아래 음역 규칙을 지킵니다. 영어·산스끄리뜨식 관습 표기(고타마·사리푸트라·카사파·사밧티·싯다르타·니르바나)를 쓰지 않습니다 — 관습 표기가 떠오르면 빠알리 원어 글자로 다시 옮깁니다.
  음역 규칙: k ㄲ, kh ㅋ, g·gh ㄱ / c ㅉ, ch ㅊ, j·jh ㅈ / ṭ·t ㄸ, ṭh·th ㅌ, ḍ·d·ḍh·dh ㄷ / p ㅃ, ph ㅍ, b·bh ㅂ / m ㅁ, n·ṇ ㄴ, ñ 냐·녀·뇨 / y 야·여·요 / r ㄹ / l·ḷ ㄹ(모음 사이는 앞 음절 받침 ㄹ + ㄹ) / v 와·위·웨(va 와, vi 위, ve 웨) / s ㅅ, h ㅎ / ṃ·ṁ 은 받침(뒤 자음에 따라 ㅇ·ㄴ·ㅁ, 끝이면 ㅇ). 겹자음은 앞 음절 받침으로(kk·kkh·gg·ggh ㄱ, tt·tth·ṭṭ·ṭṭh·dd·ddh·cc·cch·jj·jjh·ss ㅅ, pp·pph·bb·bbh ㅂ, ll ㄹ, mm ㅁ, nn·ṇṇ·ññ ㄴ). s 는 늘 ㅅ — ㅆ 을 쓰지 않습니다(쏘·싸 아님). 장모음(ā ī ū)은 늘이지 않고, 모음은 a 아, i 이, u 우, e 에, o 오 그대로입니다 — 겹모음(ㅞ·ㅙ·ㅝ·ㅟ)은 v 를 옮길 때(와·위·웨)만 쓰고 r·l·다른 자음 뒤에 붙이지 않습니다(re 레 — 뤠 아님, le 레, ro 로). v 는 늘 와·위·웨이며 ㅂ·ㅃ 으로 적지 않습니다(바·비·베 아님).
  보기: Gotama 고따마(고타마 아님), Sāriputta 사리뿟따, Moggallāna 목갈라나, Kassapa 깟사빠, Sāvatthī 사왓티, Rājagaha 라자가하, Siddhattha 싯닷타, Ānanda 아난다, Koṇḍañña 꼰단냐, Vesālī 웨살리, Isipatana 이시빠따나, Uruvelā 우루웰라, Revata 레와따(뤠바따·레바따 아님), Devadatta 데와닷따, Vāseṭṭha 와셋타, Vessantara 웻산따라, Vipassī 위빳시, Kosala 꼬살라, bhikkhave 빅카웨(비구들이여). k 는 낱말 첫머리에서도 늘 ㄲ 입니다(kumāra 꾸마라, Kosambī 꼬삼비, Kapilavatthu 까삘라왓투 — 쿠·코·카 아님).
  호칭·신분 말은 뜻으로 옮기고 같은 사람은 글 전체에서 같은 말로 부릅니다: kumāra 는 왕족이면 '왕자', 왕족이 아니면 '소년'(dāraka 는 '아이'), kumārī 는 왕족이면 '공주', 아니면 '소녀'·'처녀'이고, 이름 뒤에 둡니다 — 'Revata kumāra' 는 '레와따 왕자' — 한 번은 왕자, 한 번은 쿠마라처럼 섞지 않고, 이런 말을 음역하지 않습니다. Jāṇussoṇi 자눗소니, Majjhima Nikāya 맛지마 니까야, Dīgha Nikāya 디가 니까야, Saṃyutta Nikāya 상윳따 니까야, Aṅguttara Nikāya 앙굿따라 니까야, Khuddaka Nikāya 쿳다까 니까야, Dhammapada 담마빠다, Sutta Nipāta 숫따 니빠따, Bhayabherava Sutta 두려움과 공포 경. 'bho Gotama' 같은 부름말은 '고따마 존자시여'·'고따마 스승님이시여'. 현대 스승 이름은 한국에서 통용되는 표기(마하시 사야도, 아잔 차)를 따릅니다.
- 경 이름은 한국어 제목 뒤에 원제를 괄호로: 『염처경(Satipaṭṭhāna Sutta)』. 출처 약어(MN 10, SN 56.11, Dhp 1)는 그대로 둡니다.

[출력]
- 꾸밈 없이 아래 제목 순서대로만 씁니다. 제목 줄은 '### '로 시작합니다. 서론·맺음말은 쓰지 않습니다.`;

const OUT_TR = `### 번역
(고른 원문 전체의 한국어 번역. 원문의 문단 나눔을 따름)

### 용어 메모
(교리 용어와 번역어, [확인 필요] 항목만 짧게 '낱말: 번역어' 목록으로 — 낱말은 원문 글자 그대로(미얀마어는 미얀마 문자), 출처·출판사 이름은 쓰지 않음. 없으면 '없음')`;

const OUT_GR = `### 번역
(고른 원문 전체의 한국어 번역)

### 문법 분석
(원문 낱말·구절을 차례대로 한 줄씩: '원문 낱말 — 기본형(사전 표제어) · 품사와 문법 정보 · 뜻'.
 - 빠알리어: 명사·형용사는 성·수·격, 동사는 어근(√)·시제/법·인칭·수·태, 분사·절대분사·부정사 등, 복합어(samāsa)는 낱말을 나누고 종류, 연음(sandhi)은 풀어 씀.
 - 미얀마어: 낱말과 조사·어미(문법 표지)를 나누어 각각의 구실, 빠알리 차용어는 원어.
 - 영어: 구절 단위로 나누어 문장 성분과 구문, 관용 표현의 뜻.
 [DPD 사전 자료]가 있는 낱말은 그 분석을 따르고, 다르게 판단하면 까닭을 밝힘.)

### 문장 구조
(주어·서술어·꾸밈 관계를 몇 줄로 — 번역에서 어순을 어떻게 바꾸었는지)

### 용어 메모
(교리 용어와 번역어, [확인 필요] 항목을 '낱말: 번역어'로 — 낱말은 원문 글자 그대로(미얀마어는 미얀마 문자), 출처·출판사 이름은 쓰지 않음. 없으면 '없음')`;

// 입력: { mode: 'tr'|'gr', text, lang(아는 경우 'en'|'my'|'pi'…), book, ko(이 책의 한국어 번역 — 참고), gloss(용어집 줄들), dpd(사전 자료) }
// 미얀마어 낱말 풀이 (2026-12-05 시험 번역: 예비 모델이 ခုနစ်နှစ်(일곱 살)을 16·21살로, ရဟန်းပြု(출가)를 '아라한이 되다'로 옮김)
// 원문에 든 말만 함께 줌 — 짧아서 다른 낱말 속에 자주 섞이는 말(သေ·လာ 등)은 넣지 않음
const MY_GLOSS = [['တစ်','하나(1)'],['နှစ်','둘(2), 또는 해·년'],['သုံး','셋(3)'],['လေး','넷(4)'],['ငါး','다섯(5)'],['ခြောက်','여섯(6)'],['ခုနစ်','일곱(7)'],['ရှစ်','여덟(8)'],['ကိုး','아홉(9)'],['ဆယ်','열(10)'],['ရာ','백(100)'],['ထောင်','천(1000)'],['သောင်း','만(10,000)'],['သိန်း','십만(100,000)'],['နှစ်အရွယ်','~살 나이'],
 ['ရဟန်းပြု','출가하다(비구가 되다 — 아라한이 되다가 아님)'],['ရဟန်း','비구'],['ကိုရင်','사미'],['ရဟန္တာ','아라한'],['မင်းသား','왕자'],['မင်းသမီး','공주'],['ညီငယ်','어린 동생'],['ညီမ','여동생'],['ညီ','(남자의) 아우·남동생'],['အစ်ကို','형·오빠'],['အစ်မ','누나·언니'],['မိခင်','어머니'],['ဖခင်','아버지'],['သမီး','딸'],
 ['အိမ်ထောင်ချ','결혼시키다(장가·시집 보내다)'],['အိမ်ထောင်ပြု','결혼하다'],['တရားဟော','법문하다'],['ဘုရားရှင်','부처님'],['ဆွမ်းခံ','탁발하다'],['ကုသိုလ်','공덕·선업'],['အကုသိုလ်','불선업'],['ပျံလွန်','(스님이) 입적하다'],['တွေး','생각하다']];
export function myGloss(text) { const t = String(text || ''); return /[\u1000-\u109F]/.test(t) ? MY_GLOSS.filter(([m]) => t.includes(m)).map(([m, k]) => `${m} = ${k}`) : []; }
const MY_TIPS = `[미얀마어 번역 요령]
- 문어체와 구어체를 알아봅니다: 문어체(သည်·၏·၌·များ·သော·ပေသည်)는 글말 문장으로, 구어체(တယ်·ရဲ့·မှာ·တွေ·တဲ့·ပါတယ်)는 법문을 그대로 받아 적은 말이므로 말하는 흐름을 살려 자연스럽게 옮깁니다. 어느 쪽이든 서술 말투는 위 말투 규칙(책마다 정한 말투)을 따릅니다.
- 구어 첨사(ဗျာ·ခင်ဗျာ·ရှင့်·နော်·ပေါ့·ကွ·လေ 등)는 낱말로 옮기지 않고 한국어 어조·높임으로 녹입니다.
- 대명사·호칭: ကျွန်တော်·ကျွန်မ·ကျုပ် → '저'(문맥에 따라 '나'), ကိုယ်တော်·ဘုန်းဘုန်း·ဦးဇင်း(스님이 자신을 가리킬 때) → '저'·'스님'을 문맥대로, ဒကာ·ဒကာမ → '신도님'(재가 신자), ယောဂီ → '수행자'. အစ်ကို·အစ်မ·ညီလေး·ဦးလေး·အဒေါ် 같은 친족 호칭은 한국어 관계 말(형님·언니·아우·아저씨·아주머니)로 자연스럽게 옮기거나, 부르는 말일 뿐이면 덜어 냅니다.
- 한국어와 미얀마어는 어순(주어-목적어-서술어)이 같아도 미얀마어는 ပြီး·လို့·ရင်·သော်လည်း·ဖြစ်တဲ့အတွက် 등으로 문장을 길게 잇습니다. 한국어로 읽기 쉽게 알맞게 나누되 뜻은 하나도 빼거나 더하지 않습니다.
- 원문에 오식이 분명하면 문맥으로 바른 뜻을 옮기고, 용어 메모에 '[확인 필요] 원문 ○○ — △△의 오식으로 보임'처럼 짧게 적습니다.`;
// 책마다 말투 (운영자 요청, 2026-12-08 '『마음가짐이 바르게 되었을 때 수행하십시오』는 ~합니다·~입니다', '말투는 책마다 어울리는 말투') —
// 'polite' 인 책은 서술도 합쇼체, 나머지는 해라체. 처음 값은 그 책 한국어 번역서의 서술 말투(합쇼체 문장이 75% 넘는 책 — build.mjs 가 ai-books.json 에 비율을 적음),
// 운영자가 /admin/ai/ 책 목록에서 바꾸면 서버 PAPER ai/style.json 이 이김. 지시문(system)에 들어가므로 저장본 열쇠도 말투마다 따로(ai.js cacheKey).
export const BOOK_STYLE = Object.fromEntries('DL-0001 DL-0005 DL-0006 DL-0010 DL-0011 DL-0012 DL-0013 DL-0014 DL-0032 DL-0045 DL-0048 DL-0055'.split(' ').map(id => [id, 'polite']));
const POLITE = '\n\n[이 책의 말투 — 위 말투 규칙보다 먼저] 이 책은 법문을 옮긴 책이라 서술·설명·풀이 문장도 모두 합쇼체(~합니다·~입니다·~했습니다)로 씁니다. 해라체(~했다·~이다·~한다)로 서술하지 않습니다. 따옴표 안의 대화·인용은 원문의 높임 그대로, 독송·법회에서 함께 읊자고 이끄는 말과 귀의·예경 정형구는 위 규칙대로 둡니다. 용어 메모의 번역어는 낱말 꼴(~하다)로 적습니다.';
export function buildPrompt(q) {
  const mode = q.mode === 'gr' ? 'gr' : 'tr';
  const LN = { en: '영어', my: '미얀마어', pi: '빠알리어', th: '태국어', si: '싱할라어', ko: '한국어' };
  const parts = [];
  if (q.book) parts.push(`[책] ${cut(q.book, AI_LIMIT.book)}`);
  parts.push(`[원문 언어] ${LN[q.lang] || '자동 판별 (영어·빠알리어·미얀마어 등)'}`);
  // 미얀마어 번역 요령 (운영자 요청, 2026-12-08 '미얀마어 번역 스킬 파일을 반영해줘' — 운영자가 준 한-미얀마 번역 지침에서 미얀마어 → 한국어 법보시 책에 맞는 것만:
  // 문어체·구어체 알아보기, 대명사·호칭·높임 첨사, 긴 문장 나누기, 오식 처리. 한국어 → 미얀마어 쪽·발음 표기·대안 표현 노트는 넣지 않음(출력 꼴·음역 규칙이 따로 있음))
  if (/[\u1000-\u109F]/.test(String(q.text || ''))) parts.push('[미얀마어 원문 주의] 용어 메모·문법 분석의 낱말은 미얀마 문자 그대로 적습니다(로마자로 옮겨 적지 않음 — 로마자는 빠알리 원어 괄호에만).\n' + MY_TIPS);
  if (q.ko) parts.push(`[이 책의 한국어 번역 — 같은 자리의 기존 번역, 참고만]\n${cut(q.ko, AI_LIMIT.ko)}\n(기존 번역을 베끼지 말고 고른 원문을 새로 정확히 옮깁니다. 기존 번역과 뜻이 다르게 읽히는 곳이 있으면 용어 메모에 짧게 적습니다.)`);
  if (q.gloss) parts.push(`[용어집 — 빠알리 용어 출판사 번역어]\n${cut(q.gloss, AI_LIMIT.gloss)}`);
  // 책 안 용어 통일 (운영자 요청, 2026-12-08): 같은 책의 다른 문단을 번역할 때 쓴 번역어 — 서버(ai.js termsFor)가 이 문단 원문에 든 낱말만 골라 줌
  if (q.terms) parts.push(`[이 책에서 앞서 정한 번역어 — 같은 책의 다른 문단에서 쓴 말. 같은 낱말·이름은 반드시 이 번역어 그대로 쓰고 용어 메모에도 같은 번역어로 적습니다. 원문 뜻이 분명히 다른 자리만 다르게 옮기고 용어 메모에 '[확인 필요]'로 짧게 까닭을 적습니다]\n${cut(q.terms, AI_LIMIT.terms)}`);
  // 운영자 고침 배우기 (운영자 요청, 2026-12-08) — 서버(ai.js learnFor)가 같은 책·같은 말의 최근 고침을 골라 줌
  if (q.learn) parts.push(`[운영자가 고친 번역 보기 — 앞서 AI 번역을 운영자가 이렇게 고쳤습니다. 고친 까닭(용어·말투·어순·표현)을 헤아려 이번 번역에도 같은 방식으로 반영합니다. 보기의 글을 베끼지 말고 고친 방향만 따릅니다]\n${cut(q.learn, AI_LIMIT.learn)}`);
  if (mode === 'gr' && q.dpd) parts.push(`[DPD 사전 자료 — Digital Pāḷi Dictionary]\n${cut(q.dpd, AI_LIMIT.dpd)}`);
  const pw = paliWords(q.text, q.lang, q.pali);
  if (pw.length) parts.push(`[빠알리 음역 표 — 규칙표대로 컴퓨터가 정한 것. 이 낱말을 이름·음역으로 옮길 때는 반드시 이 꼴 그대로 쓰고(격 변화한 꼴도 기본형의 음역으로 — revato·revataṃ 도 늘 '레와따'), 뜻이 있는 말(kumāra 왕자·소년, nibbāna 열반 등)은 뜻으로 옮깁니다]\n${pw.map(x => x.st ? `${x.w} (기본형 ${x.st}) = ${x.k}` : `${x.w} = ${x.k}`).join('\n')}`);
  const mg = myGloss(q.text); if (mg.length) parts.push(`[미얀마어 낱말 풀이 — 컴퓨터가 원문에서 찾은 말. 숫자·나이·햇수와 이 낱말들의 뜻을 틀리지 않게 참고]\n${mg.join('\n')}`);
  // 음역 꼴 (2026-12-08 '아쿠살라 짓, akusala-citta' — 지시문 틀(system)은 저장본 열쇠라 건드리지 않고 여기에): 화면·저장 때 fixPali 가 다시 바로잡음
  parts.push("[빠알리 용어 적는 꼴 — 운영자 요청 2026-12-08] 빠알리 용어는 대부분 뜻으로 옮기고 원어를 괄호에 붙입니다: 불선한 마음(akusala-citta), 집중(samādhi), 대상(ārammaṇa). 한글 음역은 꼭 필요한 경우에만 씁니다 — 사람·땅·경전·책 이름, 그리고 용어집 번역어가 음역인 말(위빳사나 등)뿐입니다. 음역할 때는 '음역(로마자)' 꼴로 붙여 적고(쉼표로 잇지 않음), 줄표 겹낱말은 낱말마다 음역해 띄어 씁니다. 미얀마어 속 빠알리 차용어(အကုသိုလ်စိတ်·ကုသိုလ်·သမာဓိ)는 미얀마 소리가 아니라 빠알리 원어로 적습니다. 용어 메모의 번역어도 뜻으로 적습니다(အကုသိုလ်စိတ် (akusala-citta): 불선한 마음).");
  parts.push(`[고른 원문]\n${cut(q.text, AI_LIMIT.text)}`);
  parts.push(mode === 'gr' ? '위 원문을 번역하고 문법을 분석해 주세요.' : '위 원문을 번역해 주세요.');
  return { system: RULES + '\n\n' + (mode === 'gr' ? OUT_GR : OUT_TR) + (q.style === 'polite' ? POLITE : ''), user: parts.join('\n\n'), style: q.style === 'polite' ? 'polite' : '' };
}

// Gemini generateContent 요청 본문
// 빠르게 (운영자 요청, 2026-12-05 '번역이 너무 느림'): 생각(thinking)은 낮게 — Gemini 3 Flash 는 처음 값이 '중간'이라 답이 늦음.
// think=false 면 thinkingConfig 를 빼고 보냄(모델이 이 설정을 받지 않을 때 다시 보내는 용).
export function geminiBody(p, think = 'low') {
  const gc = { maxOutputTokens: 8192 };
  if (think) gc.thinkingConfig = { thinkingLevel: think === true ? 'low' : think };
  return { systemInstruction: { parts: [{ text: p.system }] }, contents: [{ role: 'user', parts: [{ text: p.user }] }], generationConfig: gc };
}
// OpenRouter(OpenAI 모양) 요청 본문 — Gemini 한도가 찼을 때 예비 모델(Nemotron)용 (운영자 요청, 2026-12-05). 지시문은 Gemini 와 같음.
// 생각 수준 (운영자 요청 2026-12-05 '생각 수준을 낮춰야'): OR_THINK — 'off' 는 생각 끄기(enabled:false), 나머지는 OpenRouter effort
export const OR_THINK = 'off';   // 2026-12-05 시험: 끔 1~11초·비슷한 품질, low 44~67초(빈 답도)
export function openaiBody(p, model, eff = OR_THINK) {
  return { model, stream: true, max_tokens: 8192, temperature: 0.3, reasoning: eff === 'off' ? { enabled: false } : { effort: eff, exclude: true }, messages: [{ role: 'system', content: p.system }, { role: 'user', content: p.user }] };
}
// 한자 빼기 (운영자 요청, 2026-12-05 '한자가 부정확하면 한자는 넣지 않게 — 불필요') — AI 가 지시를 어겨도 화면에는 한자가 보이지 않게.
// '사지(四地)' → '사지', '열반(涅槃, nibbāna)' → '열반(nibbāna)', '[漏]' → ''
const HAN = /[\u2E80-\u2FDF\u3400-\u4DBF\u4E00-\u9FFF\uF900-\uFAFF]+/g;
export function noHanja(t) {
  return String(t || '').replace(HAN, '\u0001')
    .replace(/\u0001(?:[\s·・,、]*\u0001)*/g, '\u0001')
    .replace(/\(\s*\u0001\s*(?:[,·]\s*)?\)|\[\s*\u0001\s*\]|［\u0001］/g, '')
    .replace(/([(\[]\s*)\u0001\s*[,·;]\s*/g, '$1').replace(/\s*[,·;]\s*\u0001\s*(?=[)\]])/g, '')
    .replace(/\u0001/g, '').replace(/[ \t]{2,}/g, ' ').replace(/ +([,.)])/g, '$1');
}
export const thinkErr = s => /thinking/i.test(String(s || ''));
// 글이 나오는 대로 받기 (streamGenerateContent?alt=sse) — 'data: {…}' 줄마다 글 조각을 onText(지금까지 모은 글)로 넘김
// 용어 메모에서 출처·출판사 꼬리표 빼기 (운영자 요청, 2026-12-05 — '출처나 기본 용어 같은 건 넣지 마')
// 줄 끝 괄호·'— 출처' 꼬리가 출판사·단체 이름·'기본 용어'·'용어집' 등이면 지움.
const SRC_TAG = /초기불전연구원|빠알리성전협회|불방일|고요한소리|기본 용어|용어집|DPD|기존 번역|이 책|출처|^[가-힣·\s]+(회|원|사|협회|출판|출판사|선원|연구소|학회|승원)$/;
// 미얀마 글자 사이에 끼어든 로마자 한 글자(AI 실수 'ဒုk္ခ')는 같은 소리 미얀마 글자로 (2026-12-05 운영자 알림)
const MYL = { k: 'က', g: 'ဂ', c: 'စ', j: 'ဇ', t: 'တ', d: 'ဒ', n: 'န', p: 'ပ', b: 'ဗ', m: 'မ', y: 'ယ', r: 'ရ', l: 'လ', v: 'ဝ', s: 'သ', h: 'ဟ' };
// 곧은 큰따옴표 "…" → 한글 따옴표 “…” (2026-12-05 시험 번역 — AI 가 곧은 따옴표를 자주 씀; 문단마다 번갈아 여닫음)
const curly = t => t.split('\n').map(l => { let o = true; return l.replace(/"/g, () => (o = !o) ? '”' : '“'); }).join('\n');
export function fixSrc(t) {
  const s = curly(String(t || '')).replace(/(?<=[\u1000-\u109F])[a-z](?=[\u1000-\u109F])/g, c => MYL[c] || c); const i = s.search(/^#{1,6}\s*용어 메모/m); if (i < 0) return s;
  return s.slice(0, i) + s.slice(i)
    .replace(/^[ \t]*[-*•][ \t]*출처[:：].*\n?/gm, '')
    .replace(/[ \t]*[\(（]([^()（）\n]{1,30})[\)）](?=[ \t.,]*$)/gm, (m, x) => SRC_TAG.test(x.trim()) ? '' : m)
    .replace(/[ \t]*[—–-][ \t]*(출처[:：]?[ \t]*)?([^\n—–]{1,30})$/gm, (m, a, x) => (a || SRC_TAG.test(x.trim())) ? '' : m);

}
export async function readSSE(res, onText) {
  const rd = res.body.getReader(), dec = new TextDecoder();
  let buf = '', all = '';
  for (;;) {
    const { done, value } = await rd.read();
    if (value) buf += dec.decode(value, { stream: true });
    let i;
    while ((i = buf.indexOf('\n')) >= 0) {
      const ln = buf.slice(0, i).trim(); buf = buf.slice(i + 1);
      if (!ln.startsWith('data:')) continue;
      let j; try { j = JSON.parse(ln.slice(5)); } catch (e) { continue; }
      if (j.error) throw new Error(j.error.message || 'AI 오류');
      const t = geminiText(j, true); if (t) { all += t; onText(all); }
    }
    if (done) break;
  }
  return all.trim();
}
// 응답에서 글만 (생각 과정 thought 부분은 뺌)
export function geminiText(j, raw) {
  const c = j && j.candidates && j.candidates[0];
  const t = ((c && c.content && c.content.parts) || []).filter(x => x.text && !x.thought).map(x => x.text).join('');
  return raw ? t : t.trim();
}

// ── 빠알리 음역은 AI 에게 맡기지 않고 규칙표대로 컴퓨터가 정함 (운영자 요청, 2026-12-05 '모델에 상관없이 일관성 있게') ──
// 아래 paliKo 는 app.js 의 PALI(사이트 '듣기'·오디오북의 음역)와 같은 코드 — 한쪽을 고치면 다른 쪽도 같게 고칠 것.
export const paliKo = (() => {
  const CHO = { 'ㄱ': 0, 'ㄲ': 1, 'ㄴ': 2, 'ㄷ': 3, 'ㄸ': 4, 'ㄹ': 5, 'ㅁ': 6, 'ㅂ': 7, 'ㅃ': 8, 'ㅅ': 9, 'ㅇ': 11, 'ㅈ': 12, 'ㅉ': 13, 'ㅊ': 14, 'ㅋ': 15, 'ㅌ': 16, 'ㅍ': 17, 'ㅎ': 18 };
  const JONG = { '': 0, 'ㄱ': 1, 'ㄴ': 4, 'ㄹ': 8, 'ㅁ': 16, 'ㅂ': 17, 'ㅅ': 19, 'ㅇ': 21 };
  const V = { a: [0, 2, 9], ā: [0, 2, 9], i: [20, 20, 16], ī: [20, 20, 16], u: [13, 17, 13], ū: [13, 17, 13], e: [5, 7, 15], o: [8, 12, 8] }; // [보통, y붙음, w붙음]
  const ONSET = { k: 'ㄲ', kh: 'ㅋ', g: 'ㄱ', gh: 'ㄱ', c: 'ㅉ', ch: 'ㅊ', j: 'ㅈ', jh: 'ㅈ', 'ṭ': 'ㄸ', 'ṭh': 'ㅌ', 'ḍ': 'ㄷ', 'ḍh': 'ㄷ', t: 'ㄸ', th: 'ㅌ', d: 'ㄷ', dh: 'ㄷ', p: 'ㅃ', ph: 'ㅍ', b: 'ㅂ', bh: 'ㅂ', n: 'ㄴ', 'ṇ': 'ㄴ', 'ñ': 'ㄴ', m: 'ㅁ', y: 'ㅇ', r: 'ㄹ', l: 'ㄹ', 'ḷ': 'ㄹ', s: 'ㅅ', h: 'ㅎ', v: 'ㅇ', 'ṅ': 'ㅇ', 'ṃ': 'ㅇ' };
  const CODA = { k: 'ㄱ', kh: 'ㄱ', g: 'ㄱ', gh: 'ㄱ', c: 'ㅅ', ch: 'ㅅ', j: 'ㅅ', jh: 'ㅅ', 'ṭ': 'ㅅ', 'ṭh': 'ㅅ', 'ḍ': 'ㅅ', 'ḍh': 'ㅅ', t: 'ㅅ', th: 'ㅅ', d: 'ㅅ', dh: 'ㅅ', s: 'ㅅ', p: 'ㅂ', ph: 'ㅂ', b: 'ㅂ', bh: 'ㅂ', n: 'ㄴ', 'ṇ': 'ㄴ', 'ñ': 'ㄴ', m: 'ㅁ', 'ṅ': 'ㅇ', 'ṃ': 'ㅇ', l: 'ㄹ', 'ḷ': 'ㄹ' };
  const NASAL = new Set(['n', 'ṇ', 'ñ', 'm', 'ṅ', 'ṃ']);
  const base = c => c.replace('h', '') || c;
  const syl = (cho, jung, jong = '') => String.fromCharCode(0xAC00 + (CHO[cho] * 21 + jung) * 28 + JONG[jong]);
  function units(w) {
    const out = []; let i = 0;
    while (i < w.length) {
      const two = w.slice(i, i + 2), one = w[i];
      if (V[one]) { out.push({ v: one }); i++; continue; }
      if (two.length === 2 && two[1] === 'h' && ONSET[two]) { out.push({ c: two }); i += 2; continue; }
      if (ONSET[one]) { out.push({ c: one }); i++; continue; }
      return null; // 빨리어가 아닌 글자
    }
    return out;
  }
  function conv(word) {
    const w = word.toLowerCase().normalize('NFC').replace(/ṁ/g, 'ṃ').replace(/vaṃs/g, 'vams'); // 스승 이름 -vaṃsa 는 '왐사' (사이트 결정)
    const u = units(w); if (!u || !u.some(x => x.v)) return null;
    const S = []; // {cho, jung, jong}
    const plain = c => S.push({ cho: ONSET[c] === undefined ? 'ㅇ' : ONSET[c], jung: 18, jong: '' }); // 모음 없는 자음: '으'
    let i = 0;
    while (i < u.length) {
      // 자음 묶음 모으기
      const cl = []; while (i < u.length && u[i].c) cl.push(u[i++].c);
      const vow = i < u.length ? u[i++].v : null;
      let k = 0;
      // 앞 음절 받침
      if (S.length && cl.length) {
        const prev = S[S.length - 1], c0 = cl[0];
        if (cl.length === 1 && (c0 === 'l' || c0 === 'ḷ') && vow) prev.jong = prev.jong || 'ㄹ';           // 모음 사이 l: ㄹ 덧붙임
        else if (c0 === 'ṃ' || c0 === 'ṅ') { prev.jong = 'ㅇ'; k = 1; }
        else if (cl.length >= 2 && (base(c0) === base(cl[1]) || NASAL.has(c0) || c0 === 'l' || c0 === 'ḷ') && CODA[c0] && !(cl[1] === 'y' && !NASAL.has(c0) && base(c0) !== base(cl[1]))) {
          if (base(c0) === 'y' || base(c0) === 'v') k = 1; else { prev.jong = CODA[c0]; k = 1; }
        } else if (!vow && CODA[c0] && cl.length === 1) { prev.jong = CODA[c0]; k = 1; }
      }
      // 남은 자음: 마지막 하나는 첫소리, 그 앞은 '으' (단, 자음+y 는 합침)
      const rest = cl.slice(k);
      if (!vow) { rest.forEach(plain); break; }
      let onset = 'ㅇ', glide = 0;
      if (rest.length) {
        let last = rest[rest.length - 1], before = rest.slice(0, -1);
        if (last === 'y' && before.length) { last = before.pop(); glide = 1; }
        else if (last === 'y') glide = 1;
        else if (last === 'v') { glide = 2; if (before.length) { last = before.pop(); } else last = 'v'; }
        else if (last === 'ñ' && 'aāeo'.includes(vow)) glide = 1;
        before.forEach(plain);
        onset = ONSET[last];
      }
      let jung = V[vow][glide];
      if (glide === 2 && onset !== 'ㅇ') { // 자음+v: 자음에 '으'를 붙이고 와/위…
        S.push({ cho: onset, jung: 18, jong: '' }); onset = 'ㅇ';
      }
      S.push({ cho: onset, jung, jong: '' });
    }
    return S.map(x => syl(x.cho, x.jung, x.jong)).join('');
  }
  return conv;
})();
// 원문에서 빠알리 낱말(이름·음역할 말) 뽑기: 빠알리어 원문이면 모든 로마자 낱말, 다른 말이면 발음 부호가 있는 낱말과
// 빠알리처럼 생긴 대문자 낱말(모음으로 끝남, f·q·w·x·z 없음, 흔한 영어 낱말 아님)
const EN_STOP = new Set('also into unto onto upon only once some this that there these those they then them their where were here have having gave give gone done none more more like made make take came come some same such sure true blue ago yet too two who into one nine three five there would could should therefore however because before after above about again among anyone anything everyone everything nothing something someone india asia china burma thailand sri lanka buddha'.split(' '));
const PALI_LET = /^[a-zāīūṭḍṇṅñṃṁḷ]+$/i;
// 이름은 기본형(사전 꼴)으로 음역 (운영자 요청 2026-12-05 — 'revato' 를 '레와또'로 옮기던 것: 같은 사람은 늘 '레와따')
// a 로 끝나는 남성 명사의 격 끝(-o·-aṃ·-assa·-ena·-āya·-asmā·-amhā·-e)과 붙은 -pi·-ca 를 떼어 -a 로
const noClitic = w => { const c = String(w || '').normalize('NFC').match(/^(.{4,}?)(pi|ca)$/i); return c && /(o|ṃ|ṁ|a|e)$/i.test(c[1]) ? c[1] : String(w || '').normalize('NFC'); };
export function paliStem(w) {
  const s = noClitic(w), m = s.match(/^(.{3,}?)(o|aṃ|aṁ|assa|ena|āya|asmā|amhā|e)$/i);
  return m ? m[1] + 'a' : s;
}
export function paliWords(text, lang, extra) {
  const out = new Map();
  for (const w of (Array.isArray(extra) ? extra : []).slice(0, 60)) {   // 미얀마 문자 빠알리를 로마자로 바꾼 낱말 (화면이 DPD 로 찾아 보냄)
    const lw = String(w || '').normalize('NFC').toLowerCase(); if (lw.length < 3 || lw.length > 40 || !PALI_LET.test(lw)) continue;
    const k = paliKo(lw); if (k && !out.has(lw)) out.set(lw, { w: lw, k });
  }
  for (const m of String(text || '').normalize('NFC').matchAll(/[A-Za-zĀāĪīŪūṬṭḌḍṆṇṄṅÑñṂṃṀṁḶḷ]+/g)) {
    const w = m[0]; if (w.length < 3 || !PALI_LET.test(w)) continue;
    const lw = w.toLowerCase(), mark = /[āīūṭḍṇṅñṃṁḷ]/i.test(w);
    const ok = lang === 'pi' || mark || (/^[A-ZĀĪŪ]/.test(w) && /[aiuāīūoṃṁ]$/i.test(w) && !/[fqwxz]/i.test(w) && !EN_STOP.has(lw) && w.length >= 4);
    if (!ok) continue;
    const st = paliStem(w), k = paliKo(st); if (k && !out.has(lw)) out.set(lw, st !== w ? { w, k, st, ki: paliKo(noClitic(w)) } : { w, k });
  }
  return [...out.values()].slice(0, 60);
}
// 한글 음역끼리 견주는 열쇠: 받침을 빼고, 된소리·거센소리·예사소리를 같게, v(와·위·웨)와 ㅂ 을 같게, 겹모음을 홑모음으로
const KCHO = 'ㄱㄱㄴㄷㄷㄹㅁㅂㅂㅅㅅㅇㅈㅈㅈㄱㄷㅂㅎ', KJ = 'ㅏㅐㅏㅐㅓㅔㅓㅔㅗㅏㅐㅔㅗㅜㅓㅔㅣㅜㅡㅣㅣ';
const VW = { 9: ['ㅂ', 'ㅏ'], 10: ['ㅂ', 'ㅐ'], 14: ['ㅂ', 'ㅓ'], 15: ['ㅂ', 'ㅔ'], 16: ['ㅂ', 'ㅣ'] };
function keyOf(h) {
  let k = '';
  for (const ch of h) {
    const c = ch.charCodeAt(0) - 0xAC00; if (c < 0 || c > 11171) { k += ch; continue; }
    const cho = Math.floor(c / 588), jung = Math.floor((c % 588) / 28);
    let a = KCHO[cho], b = KJ[jung];
    if (VW[jung]) { if (cho === 11 || cho === 7 || cho === 8) a = VW[jung][0]; b = VW[jung][1]; }
    if (jung === 15 || jung === 10 || jung === 11) b = 'ㅔ';   // ㅞ·ㅙ·ㅚ → ㅔ (뤠 = 레)
    k += a + b;
  }
  return k;
}
// AI 답의 음역을 표대로 바로잡기: ① '한글(로마자)' 짝 — 로마자의 규칙 음역과 소리가 거의 같은데 다르게 적었으면 바꿈
// (뜻으로 옮긴 '열반(nibbāna)' 은 소리가 달라 그대로) ② 원문 빠알리 낱말의 바른 음역(3음절 넘게)과 소리 열쇠가 같은 다른 꼴을 글 전체에서 바꿈
// 2026-12-08 운영자 알림 '아쿠살라 짓, akusala-citta → 아꾸살라 찟따(akusala-citta)': ① 미얀마어 원문(အကုသိုလ်စိတ်)에는 로마자가 없어
// 원문에서 뽑은 낱말 목록(words)이 비었고 ② AI 가 '한글, 로마자' 꼴로 적어 '한글(로마자)' 짝 찾기에 걸리지 않았고 ③ 줄표로 이은 겹낱말
// (akusala-citta)은 통째로는 음역되지 않았고 ④ '짓'처럼 음절이 빠진 음역은 소리 열쇠가 달라 바꾸지 못했음.
// 고친 것: AI 답 속 로마자(괄호 안·쉼표 뒤)도 낱말 목록에 넣고, '한글, 로마자'·'한글 (로마자)' 를 '한글(로마자)' 로 모으고,
// 낱말마다 첫 음절 소리가 같으면(아쿠살라~아꾸살라, 짓~찟따) 규칙 음역으로 바꿈. 뜻으로 옮긴 말(불선·마음)은 첫 음절이 달라 그대로.
const ROM = "A-Za-zĀāĪīŪūṬṭḌḍṆṇṄṅÑñṂṃṀṁḶḷ";
const head1 = h => keyOf(String(h || '').slice(0, 1));
// 한글이 로마자 빠알리 낱말의 음역인지 (낱말마다 첫 음절 소리가 같음) — 용어 기억에 음역을 번역어로 쌓지 않으려고 씀 (2026-12-08)
export function isTranslit(h, r) {
  const parts = String(r || '').trim().split(/[\s-]+/).filter(Boolean), hs = String(h || '').trim().split(/\s+/);
  if (!parts.length || /^[A-ZĀĪŪ]/.test(parts[0]) || hs.length !== parts.length) return false;
  return parts.every((w, i) => { const k = PALI_LET.test(w) && PEND(w) ? paliKo(w) : null; return k && (head1(hs[i]) === head1(k)) && Math.abs(hs[i].length - k.length) <= 1; });
}
const PEND = w => /[aāiīuūeoṃṁ]$/i.test(w);   // 빠알리 낱말 꼴(모음·ṃ 으로 끝남)만 — 'arahant'(아라한) 같은 영어식 꼴은 '아라한뜨'로 바꾸지 않음
export function fixPali(t, text, lang, extra) {
  let s = String(t || '');
  const s0 = s;
  // '한글, 로마자' · '한글 (로마자)' → '한글(로마자)' — 한글 낱말 수와 로마자 낱말 수가 같고 낱말마다 첫 음절 소리가 같을 때만
  s = s.replace(new RegExp('([가-힣]+(?: [가-힣]+)*)(\\s*[,，]\\s*| \\()([' + ROM + "' -]{3,60}?)(\\))?(?=[\\s.,;:!?)\\]]|$)", 'g'), (m, h, sep, r, close, off) => {
    if (sep.includes('(') && !close) return m;
    const parts = r.trim().split(/[\s-]+/).filter(Boolean), ko = parts.map(w => PALI_LET.test(w) && PEND(w) ? paliKo(w) : null);
    if (!parts.length || ko.some(x => !x)) return m;
    const hs = h.split(' '); if (hs.length < parts.length) return m;
    const take = hs.slice(-parts.length); if (!take.every((x, i) => head1(x) === head1(ko[i]))) return m;
    const hk = hs.slice(0, -parts.length).concat(ko).join(' ').replace(/^ /, '');
    // 괄호 안 '뜻(음역, 로마자)' 꼴(운영자가 고친 꼴 — '해로운 마음(아꾸살라 찟따, akusala-citta)')은 쉼표를 두고 음역만 바로잡음
    if (!sep.includes('(') && s0.slice(0, off).lastIndexOf('(') > s0.slice(0, off).lastIndexOf(')')) return hk + sep + r;
    return hk + '(' + r.trim() + ')';
  });
  // 용어 메모 '낱말 (로마자): 한글' — 한글이 음역이면(낱말마다 첫 음절 소리가 같으면) 규칙 음역으로
  s = s.replace(new RegExp('\\(([' + ROM + "' -]{3,60})\\)(\\s*[:：]\\s*)([가-힣]+(?: [가-힣]+)*)(?=\\s*(?:$|\\n|[(,;]))", 'gm'), (m, r, sep, h) => {
    const parts = r.trim().split(/[\s-]+/).filter(Boolean), ko = parts.map(w => PALI_LET.test(w) && PEND(w) ? paliKo(w) : null), hs = h.split(' ');
    if (!parts.length || ko.some(x => !x) || hs.length !== parts.length || !hs.every((x, i) => head1(x) === head1(ko[i]))) return m;
    return '(' + r + ')' + sep + ko.join(' ');
  });
  const outWords = [];   // AI 답 속 괄호 안 로마자 낱말 (줄표 겹낱말은 낱말마다)
  for (const m of s.matchAll(new RegExp('\\(([' + ROM + "' -]{3,60})\\)", 'g'))) for (const w of m[1].split(/[\s-]+/)) if (w.length >= 3 && PALI_LET.test(w) && PEND(w)) outWords.push(w.toLowerCase());
  const words = paliWords(text, lang, [...(Array.isArray(extra) ? extra : []), ...outWords]);
  const wrong = new Map();   // 틀린 꼴 → 바른 꼴
  s = s.replace(/([가-힣]+(?: [가-힣]+)*)\(([A-Za-zĀāĪīŪūṬṭḌḍṆṇṄṅÑñṂṃṀṁḶḷ' -]{3,60})\)/g, (m, h, r) => {
    const parts = r.trim().split(/[\s-]+/), ko = parts.map(w => PALI_LET.test(w) ? paliKo(w) : null);
    if (ko.some(x => !x)) return m;
    const hs = h.split(' '), take = hs.slice(-parts.length), good = ko.join(' ');
    if (take.join(' ') === good || take.length !== parts.length) {
      const one = ko.join(''), last = hs[hs.length - 1];
      if (last !== one && keyOf(last) === keyOf(one)) { wrong.set(last, one); return hs.slice(0, -1).concat(one).join(' ') + '(' + r + ')'; }
      return m;
    }
    if (keyOf(take.join('')) !== keyOf(ko.join('')) && !(parts.every(PEND) && take.every((x, i) => head1(x) === head1(ko[i])))) return m;
    take.forEach((x, i) => { if (x !== ko[i] && x.length >= 2) wrong.set(x, ko[i]); });
    return hs.slice(0, -parts.length).concat(ko).join(' ') + '(' + r + ')';
  });
  for (const { k, ki } of words) if (ki && ki !== k && k.length >= 3 && ki.length >= 3)   // 격 변화 꼴의 음역(레와또·우빠띳소) → 기본형(레와따·우빠띳사)
    s = s.replace(new RegExp('(^|[^가-힣])' + ki + '(을|은|과)?', 'g'), (m0, a, j) => a + k + (j ? ({ 을: '를', 은: '는', 과: '와' })[j] : ''));
  for (const { k } of words) if (k.length >= 3) {
    const key = keyOf(k);
    s = s.replace(/[가-힣]+/g, tok => {
      for (let n = Math.min(tok.length, k.length + 1); n >= Math.max(3, k.length - 1); n--) {
        const head = tok.slice(0, n); if (head !== k && keyOf(head) === key) return k + tok.slice(n);
      }
      return tok;
    });
  }
  for (const [a, b] of wrong) s = s.replace(new RegExp('(^|[^가-힣])' + a, 'g'), '$1' + b);
  // kumāra 를 '꾸마라·쿠마라'로 음역해 두면 뜻으로 (같은 답 안에서 쓴 말 — '왕자'가 있으면 왕자, 아니면 소년; 괄호 속 원어 풀이는 그대로)
  if (/[꾸쿠]마라/.test(s)) { const w = /왕자/.test(s.replace(/[꾸쿠]마라/g, '')) || /rāj|rañ|မင်းသား/i.test(String(text || '')) ? '왕자' : '소년';
    s = s.replace(/(^|[^가-힣(])[꾸쿠]마라(?![가-힣]*\))(는|은|를|을|가|이|와|과)?/g, (m0, a, j) => a + w + (j ? (w === '소년' ? { 는: '은', 은: '은', 를: '을', 을: '을', 가: '이', 이: '이', 와: '과', 과: '과' } : { 는: '는', 은: '는', 를: '를', 을: '를', 가: '가', 이: '가', 와: '와', 과: '와' })[j] : '')); }
  return s;
}

// ── 미얀마 문자로 적힌 빠알리 → 로마자 (운영자 요청, 2026-12-05 '미얀마 빨리어 표기도 정확하게 음역해줘') ──
// 미얀마 문자 빠알리 표기 규칙대로 글자를 로마자로 바꾸고(ရေဝတ → revata, ဥပတိဿ → upatissa, သစ္စာ → saccā),
// 미얀마어 글 속에서 빠알리 낱말인지는 DPD 낱말 목록(dict — 점·막대 뺀 꼴)으로 가림. 미얀마어에만 쓰는 성조 표시(း ့)·ဲ·ို 가 든 음절은 빠알리가 아님.
const MY_C = { 'က': 'k', 'ခ': 'kh', 'ဂ': 'g', 'ဃ': 'gh', 'င': 'ṅ', 'စ': 'c', 'ဆ': 'ch', 'ဇ': 'j', 'ဈ': 'jh', 'ဉ': 'ñ', 'ည': 'ññ', 'ဋ': 'ṭ', 'ဌ': 'ṭh', 'ဍ': 'ḍ', 'ဎ': 'ḍh', 'ဏ': 'ṇ', 'တ': 't', 'ထ': 'th', 'ဒ': 'd', 'ဓ': 'dh', 'န': 'n', 'ပ': 'p', 'ဖ': 'ph', 'ဗ': 'b', 'ဘ': 'bh', 'မ': 'm', 'ယ': 'y', 'ရ': 'r', 'လ': 'l', 'ဝ': 'v', 'သ': 's', 'ဟ': 'h', 'ဠ': 'ḷ', 'အ': '', 'ဿ': 'ss' };
const MY_IV = { 'ဣ': 'i', 'ဤ': 'ī', 'ဥ': 'u', 'ဦ': 'ū', 'ဧ': 'e', 'ဩ': 'o' };
const MY_MED = { 'ျ': 'y', 'ြ': 'r', 'ွ': 'v', 'ှ': 'h' };
const MY_MARK = /[ဋဌဍဎဏဠဿညဣဤဥဦဧဩ္]/;   // 빠알리에서 흔하고 미얀마 고유어에는 드문 글자 (겹자음 ္ 등)
// 음절(글자 묶음) 나누기 — [{r 로마자, bad 미얀마어 표시, mk 빠알리 표시, dead 끝 자음만(် ), s 원글}]
function myUnits(run) {
  const U = []; const ch = [...run]; let i = 0;
  while (i < ch.length) {
    const c = ch[i];
    if (MY_C[c] === undefined && !MY_IV[c]) { U.push({ r: '', bad: 1, s: c }); i++; continue; }
    let u = { r: '', bad: 0, mk: MY_MARK.test(c) ? 1 : 0, dead: 0, s: c }, cons = MY_IV[c] ? '' : MY_C[c], vow = MY_IV[c] || 'a';
    i++;
    // 겹낱자 앞 자음 (C ္) 와 kinzi (င ် ္) 는 앞 음절 받침
    if (ch[i] === '္' || (c === 'င' && ch[i] === '်' && ch[i + 1] === '္')) {
      const n = c === 'င' && ch[i] === '်' ? 2 : 1;
      const prev = U[U.length - 1]; const code = cons;
      if (prev && !prev.bad) { prev.r += code; prev.s += c + ch.slice(i, i + n).join(''); prev.mk = 1; } else U.push({ r: code, bad: 0, mk: 1, dead: 1, s: c });
      i += n; continue;
    }
    let med = '';
    while (MY_MED[ch[i]]) { med += MY_MED[ch[i]]; u.s += ch[i]; i++; }
    let e = 0;
    for (; i < ch.length; i++) {
      const m = ch[i];
      if (m === 'ေ') { e = 1; vow = 'e'; }
      else if (m === 'ာ' || m === 'ါ') vow = e ? 'o' : (vow === 'a' && !MY_IV[c] ? 'ā' : vow === 'a' ? 'ā' : vow);
      else if (m === 'ိ') vow = 'i'; else if (m === 'ီ') vow = 'ī'; else if (m === 'ု') vow = vow === 'i' ? (u.bad = 1, 'o') : 'u'; else if (m === 'ူ') vow = 'ū';
      else if (m === 'ံ') { u.nas = 1; }
      else if (m === '်') { if (e && vow === 'o') u.bad = 1; else { u.dead = 1; vow = ''; } }
      else if (m === 'း' || m === '့' || m === 'ဲ' || m === 'ၚ') u.bad = 1;
      else break;
      u.s += m;
    }
    if (MY_IV[c] && vow === 'a') vow = MY_IV[c];
    u.r = cons + med + vow + (u.nas ? 'ṃ' : '');
    U.push(u);
  }
  // ṃ 뒤 자음에 따라 ṅ·ñ·ṇ·n·m (saṃgha 처럼 적어도 빠알리는 saṅgha)
  for (let k = 0; k < U.length - 1; k++) if (/ṃ$/.test(U[k].r)) {
    const f = U[k + 1].r[0] || '', to = /[kg]/.test(f) ? 'ṅ' : /[cj]/.test(f) ? 'ñ' : /[ṭḍ]/.test(f) ? 'ṇ' : /[td]/.test(f) ? 'n' : '';
    if (to) U[k].r = U[k].r.slice(0, -1) + to;
  }
  return U;
}
const myFold = w => w.normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[ṅñṇ]/g, 'n').replace(/[ṭ]/g, 't').replace(/[ḍ]/g, 'd').replace(/[ḷ]/g, 'l').replace(/ṃ/g, 'm');
export function myToRoman(s) { return myUnits(String(s || '').normalize('NFC')).map(u => u.r).join(''); }
// 미얀마 문자 글에서 빠알리 낱말 찾기 — 같은 음절 줄에서 DPD 에 있는 가장 긴 낱말(3음절 넘게, 또는 2음절이라도 겹자음 등 빠알리 표시가 있으면)
export function myPali(text, dict) {
  const out = new Map(); if (!dict || !dict.size) return [];
  const has = w => dict.has(myFold(w));
  for (const m of String(text || '').normalize('NFC').matchAll(/[က-၏‌​]+/g)) {
    const U = myUnits(m[0].replace(/[​‌]/g, ''));
    for (let i = 0; i < U.length;) {
      if (U[i].bad || !U[i].r || (U[i].dead && !U[i].mk)) { i++; continue; }
      let best = null;
      for (let j = Math.min(U.length, i + 12); j > i + 1; j--) {
        const seg = U.slice(i, j); if (seg.some(u => u.bad)) continue;
        let w = seg.map(u => u.r).join(''); const mk = seg.some(u => u.mk);
        if (seg.length < (mk ? 2 : 3) || myFold(w).length < 4) continue;
        if (seg[seg.length - 1].dead && !seg[seg.length - 1].mk) { const t = /ṅ$/.test(w) ? 'ga' : 'a'; if (has(w + t)) w += t; else continue; }   // မဂ္ဂင် → maggaṅga   // နိဗ္ဗာန် → nibbāna (미얀마식 끝 자음)
        else if (!has(w)) continue;
        const en = /^(.{4,})(ca|va|pi)$/.exec(w); if (en && j < U.length && has(en[1])) w = en[1];   // dhamma+ca (ဓမ္မစကြာ) → dhamma
        best = { w, j }; break;
      }
      if (best) { if (!out.has(best.w)) out.set(best.w, best.w); i = best.j; } else i++;
    }
  }
  return [...out.keys()].slice(0, 60);
}
