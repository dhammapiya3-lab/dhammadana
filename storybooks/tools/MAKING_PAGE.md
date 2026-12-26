# 그림책 '만든 방법 · 프롬프트 공개' 쪽 넣기 — 지침·매뉴얼

storybooks.dhammadana.kr 책 화면의 **'이 그림책을 만든 방법 · 프롬프트 공개 →'** 단추와 `/<책>/making/` 쪽을 넣는 방법입니다. (운영자 요청 2026-11-21·22, 정리 2026-12-06, 풀이 표준 표 2026-12-06)

## 1. 어떻게 움직이나

- `storybooks/data/making/<책 slug>.html` 파일이 **있으면** 빌드(`node build.mjs`)가 저절로
  - 책 화면에 단추를 붙이고,
  - `/<책>/making/` 쪽을 만든다 (제목 '만든 방법 — 책 제목', 위에 '처음 › 책' 길잡이).
- 파일이 없으면 단추도 쪽도 없다. 다른 곳은 고칠 필요 없다.
- **공개한 책만** 만들어진다(build.mjs 의 PUB — 한글 그림이 하나라도 있는 책). 아직 공개하지 않은 책에 미리 넣어 두면, 그 책이 공개되는 빌드 때 저절로 나타난다. (예: Jatakamala)
- 쪽에 쓰는 그림은 `storybooks/public/making/<책>/` 에 둔다. 원작 안내 화면 그림 11장은 `public/making/After-Awakening/Tutorial-01~11.jpg` 를 모든 책이 함께 쓴다.
- 모양(글꼴·상자)은 `public/sb.css` 의 `.making …` 규칙이 맡는다. 프롬프트는 `<pre>`, 풀이는 `<ul>`, 이 책 부분과 원작 안내 사이 구분선은 `<hr class="mk-sep">`.

## 2. 경우 나누기

| 경우 | 언제 | 하는 일 | 지금 책 |
|---|---|---|---|
| **가. 원작 안내 그대로** | 원작 안내의 예시 책 자체 | `After-Awakening.html` (안내 번역, 아난다조띠 스님, CC BY-SA 4.0) | After-Awakening |
| **나. 원작 안내 + 이 책 프롬프트 1개** | 운영자가 그 책의 프롬프트를 줌 (가장 흔함) | 스펙 파일 → `making_page.py new` | Jataka, Rasavahini, Way-Beyond, Pannasa, Jatakamala, Dhammapada, Dipavamsa, Manimekhalai, Light-of-Asia, Sanghamitta, Thupavamsa, Sasanavamsa, Asoka, Perfections, Mahasi, Ajahn-Lee, Dipa-Ma, Ajahn-Mun, Ajahn-Chah |
| **다. 원작 안내 + 프롬프트 여러 개** | 이야기를 여러 부분으로 나눠 만든 책 (첫 프롬프트 + 이어지는 프롬프트 2/2 …) | 스펙에 `note`(왜 그림이 많은지) + `prompt` 묶음 여러 개 | Foremost-Laywomen |
| **라. 다른 책 쪽을 그대로** | 운영자가 "○○ 쪽을 그대로 써" | `making_page.py copy <원본> <새 책>` | The-Great-Emancipation·Vinaya-Stories ← After-Awakening / Foremost-Monks·Nuns·Laymen·Four-Rich-Men ← Foremost-Laywomen |
| **마. 우리가 새로 그린 책** | 새로 그린 자따까(New-Jataka) | 우리 지침·프롬프트 전부 공개, 편마다 더함 — **jataka-picturebook-upload 스킬**의 `make_making.py` (STORIES 에 줄 추가 → `New-Jataka.html`) | New-Jataka |
| **바. 프롬프트를 모름** | 운영자가 프롬프트를 주지 않은 책 | **만들지 않는다.** 프롬프트를 지어내지 않는다. 필요하면 운영자에게 프롬프트를 달라고 하거나, '라'처럼 다른 책 쪽을 그대로 쓸지 묻는다 | (지금은 없음) |

'라'로 복사한 쪽은 글 속 책 이름이 원본 책 이름 그대로다(예: Foremost-Monks 쪽에 「으뜸 여자 재가 신자들의 생애」). 운영자가 그대로 쓰라고 한 것이므로 그대로 둔다. 책 이름을 바꾸고 싶다는 요청이 있으면 '나'처럼 그 책 스펙을 따로 만든다.

## 3. 원칙

1. **프롬프트 원문은 한 글자도 바꾸지 않는다.** 운영자가 준 그대로 `<pre>` 에 넣는다(오타·빈칸·`... etc.`까지). 글자는 도구가 HTML 로 안전하게 바꿔 넣는다.
2. 아래에 **'우리말로 옮기면:'** 목록을 붙인다. 한 줄 = 프롬프트 한 문장. 쉬운 우리말, '~할 것.'으로 끝냄.
   - 용어: 육계(uṣṇīṣa), 벽지불, 보살, 테라와다 비구·비구니, 겉가사, 닉가히따(niggahīta) — 이미 쓴 쪽들과 같게.
   - 그림 양식 이름은 풀어 준다: '마두바니 그림(인도 비하르 지방의 민화)', '란나 벽화', '깐디 시대 그림'.
   - 원문에 없는 내용은 더하지 않는다. 뜻이 애매하면 운영자에게 묻는다.
   - **자주 나오는 프롬프트 문장은 아래 표의 풀이를 그대로 쓴다** (2026-12-06, 법구경 쪽이 다른 말투로 풀려 있던 것을 맞추며 정함). 새 문장은 표의 말투('~할 것.')를 따르고, 새로 정한 풀이는 이 표에 더한다.

     | 프롬프트 문장 | 우리말 풀이 |
     |---|---|
     | The slides should be more figurative and less abstract. | 추상적이기보다 구체적인 그림으로 할 것. |
     | Keep text away from the edges. | 글은 가장자리에서 떨어뜨려 둘 것. |
     | Always add a patterned border to the slide, around 8% of canvas size, and keep text and text boxes away from the edges. | 슬라이드마다 화면 크기의 8% 안팎으로 무늬 테두리를 두르고, 글과 글 상자는 가장자리에서 떨어뜨려 둘 것. |
     | A maximum of N words on each slide. | 슬라이드마다 글은 많아야 N낱말. |
     | There should be consistency in the appearance of the characters. | 인물들의 생김새가 처음부터 끝까지 한결같을 것. |
     | Householders and others / everyone else should be Indians. | 재가자와 그 밖의 (모든) 사람은 인도 사람으로 그릴 것. |
     | Monks and nuns should dress like Theravāda monks and nuns, with shaved, uncovered heads, orange robes. | 비구와 비구니는 테라와다 비구·비구니처럼 입힐 것 — 머리를 깎아 가리지 않고, 주황색 가사. |
     | Nuns should also have their right shoulder covered by a blouse under their outer robe. | 비구니는 겉가사 안에 입은 웃옷으로 오른쪽 어깨도 가릴 것. |
     | The Buddha should always have his uṣṇiṣa. | 부처님께는 늘 육계(uṣṇīṣa)가 있을 것. |
     | The Buddha and Paccekabuddhas should always have a uṣṇiṣa and black curly hair. | 부처님과 벽지불께는 늘 육계(uṣṇīṣa)와 검은 곱슬머리가 있을 것. |
     | The Bodhisatta should look like an ordinary person/animal, he should not have Buddha markings yet. | 보살은 평범한 사람이나 동물로 그리고, 아직 부처님의 상호를 갖추지 않게 할 것. |
     | Use the correct diacritics only with fonts that support Sanskrit transliteration, unicode compliant. | 발음 기호는 산스끄리뜨 로마자 표기를 지원하는(유니코드에 맞는) 글꼴에서만 바르게 쓸 것. |
     | Use dot over m (ṁ) for niggahīta. | 닉가히따(niggahīta)는 점이 위에 찍힌 m(ṁ)으로 쓸 것. |
     | Monastics should never / not have any markers on their forehead(s). | 출가자의 이마에는 어떤 표시도 그리지 말 것. |
     | Use watercolour style. | 수채화 양식으로 그릴 것. |
     | Everyone in the slides should look like Indians. | 슬라이드 속 모든 사람은 인도 사람처럼 보이게 할 것. |
     | Make the text a little large and easily readable. | 글자는 조금 크게, 쉽게 읽을 수 있게 할 것. |
     | Make the slides like Central Kandyan period paintings and patterns in Sri Lanka, using their distinctive colors. | 슬라이드를 스리랑카 중부 깐디 시대의 그림과 무늬처럼, 그 특유의 색을 써서 만들 것. |
     | Make the slides like Madhubani / Thanjavur Painting with Bright Colours, using their distinctive colors. | 슬라이드를 밝은 색의 마두바니 그림(인도 비하르 지방의 민화) / 탄자부르 그림(남인도 타밀 지방의 금박 전통 회화)처럼, 그 그림 특유의 색을 써서 만들 것. (한 쪽에서 두 번째부터는 괄호 풀이 없이) |

     | Make the slides like Myanmar Temple Painting style. | 슬라이드를 미얀마 사원 그림 양식처럼 만들 것. |
     | Make the slides like Kalamkari Textile Painting from Andhra, using their distinctive colors and borders. | 슬라이드를 안드라 지방의 칼람카리 천 그림(손으로 그리고 물들인 인도 직물 그림)처럼, 그 특유의 색과 테두리를 써서 만들 것. |
     | Always add a border to the slide and keep text and text boxes away from the edges. | 슬라이드마다 늘 테두리를 두르고, 글과 글 상자는 가장자리에서 떨어뜨려 둘 것. |
     | Always add a border to the slide, around 8% of canvas size, and keep text and text boxes away from the edges. | 슬라이드마다 늘 화면 크기의 8% 안팎으로 테두리를 두르고, 글과 글 상자는 가장자리에서 떨어뜨려 둘 것. |
     | Keep the text a little large and easily readable on mobiles. | 글자는 조금 크게, 휴대폰에서도 쉽게 읽을 수 있게 할 것. |
     | Monks should dress like Theravāda monks, with shaved, uncovered heads, ochre robes. | 비구는 테라와다 비구처럼 입힐 것 — 머리를 깎아 가리지 않고, 황토색 가사. |
     | Nuns should look like Thai Mae Chee in white robes. | 여성 출가자는 흰옷을 입은 태국의 매치 모습으로 그릴 것. |
     | Focus of the biographical details, not on schematics. | 도식이 아니라 생애의 구체적인 이야기에 초점을 맞출 것. |
     | Make the slides like Pattachitra painting with Bright Colours, using their distinctive colors. | 슬라이드를 밝은 색의 파타치트라 그림(인도 오디샤 지방의 전통 그림)처럼, 그 그림 특유의 색을 써서 만들 것. |
     | Add a border and keep text away from the edges. | 테두리를 두르고, 글은 가장자리에서 떨어뜨려 둘 것. |

     원문의 'uṣṇiṣa'(i 위 줄 없음)는 프롬프트에서는 그대로 두고, 풀이에서는 바른 표기 uṣṇīṣa 로 쓴다. 맞춰 볼 때는 `making_page.py spec <책>` 으로 책마다 풀이를 뽑아 같은 문장끼리 비교한다.
3. 이 책 부분의 첫 문장은 늘 같은 틀: '「책」 역시 아래와 같은 방법으로 만들어졌으며, 프롬프트만 「책」에 맞게 바뀌었습니다. 「책」 프롬프트는 다음과 같습니다.' — 도구가 만든다. 책 이름은 `ko.json` 의 우리말 책 제목, 길면 `short:` 로 짧은 이름.
4. 원작 안내 부분(lead·노트북 사용법·그림 11장·원문 주소·라이선스)은 고치지 않는다. 안내 번역을 고쳐야 하면 `After-Awakening.html` 하나만 고치고 '나·다' 책은 스펙으로 다시 만든다('라' 책은 다시 복사).
5. 운영자가 준 원작자 설명 원문(영어)이 있으면 `after` 칸에 `<p class="muted">원문 설명: …</p>` 로 둔다(Foremost-Laywomen 처럼).

## 4. 순서 (나·다)

```bash
cd /home/claude/sbsite && git pull --rebase           # 가지: storybooks
cd storybooks
# 1) 스펙 파일 쓰기 (비슷한 책에서 뽑아 출발하면 편함)
python3 tools/making_page.py spec Way-Beyond > /tmp/<책>.txt   # 고쳐 쓰기
# 2) 쪽 만들기
python3 tools/making_page.py new <책 slug> /tmp/<책>.txt
# 3) 빌드·확인
node build.mjs            # 'pages … ready …' 확인
ls dist/<책>/making/index.html && grep -c 'making-link' dist/<책>/index.html
```

스펙 파일 모양:

```
title: 「피안으로 가는 길」
short: 「자따까말라」                 ← 없어도 됨
--- note                              ← 없어도 됨 (다: 그림이 많은 까닭 등, HTML)
<p>…</p>
--- prompt 그래서 첫 번째 프롬프트는 이렇게 쓸 수 있습니다.   ← 뒤 글은 없어도 됨
(운영자가 준 프롬프트 원문 그대로)
--- ko
- 우리말 풀이 한 줄
--- after                             ← 없어도 됨 (HTML)
<p class="muted">원문 설명: …</p>
--- prompt 그리고 다음 프롬프트는 이렇게 씁니다.   ← 다: 되풀이
…
```

'라'는 `python3 tools/making_page.py copy <원본> <새 책> [<새 책> …]` 한 줄.

## 5. 확인과 마무리

1. 빌드 뒤 `dist/<책>/making/index.html` 을 화면으로 연다(로컬 서버 또는 운영자 크롬). 볼 것: 프롬프트 상자 줄바꿈, 풀이 목록, 구분선, 그림 11장이 모두 뜨는지, 휴대폰 너비에서 넘치지 않는지.
2. 책 화면(`/<책>/`)에 단추가 있는지.
3. 프롬프트 원문 대조: 스펙의 프롬프트와 운영자가 준 글이 같은지(`diff`).
4. 저장소 루트 `CLAUDE.md` 의 '이 그림책을 만든 방법' 줄에 그 책과 날짜·프롬프트 출처('운영자가 준 것, 날짜')를 더한다.
5. 커밋·푸시(가지 storybooks) → Cloudflare 가 배포. 배포 뒤 `https://storybooks.dhammadana.kr/<책>/making/` 확인.
6. 운영자에게 쉬운 말로 보고: 어느 책에 넣었는지, 프롬프트는 원문 그대로라는 것, 우리말 풀이에서 애매했던 곳.
