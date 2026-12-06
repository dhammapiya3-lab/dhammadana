# 글상자 테두리 지워짐 찾기·고치기 (2026-12-06, 라사와히니)

원본 그림 = /home/claude/rv/<책>/<이야기>/NN.jpg (storybooks-review 가지 sparse), 번역 = /home/claude/sb/ko/.

- `lines2.py 책 [이야기]` — 원본의 곧은 선(40px 넘는 가는 가로·세로 선)이 한글 그림에서 사라진 곳을 상자별로. 가로+세로 100 넘으면 진짜일 때가 많음
- `bash pipeline.sh 책` — 아래를 차례로: (ko 를 HEAD 로 되돌린 뒤)
  1. `cardfit.py` — 상자를 원본 카드 맨바탕(덮개 색) 안으로 줄임. 줄이면 영어 조각이 드러나는 변, 테두리가 고르지 않은 변은 그대로
  2. `revert_small.py` — 글씨가 14 아래로(또는 3 넘게) 작아지는 상자는 되돌림
  3. `fixall.py`(edgefix) — 그래도 사라진 가는 겹선은 상자를 조금 줄이고 `keepline` 으로 덮은 뒤 되살림(render.py)
  4. 다시 revert_small, 마지막에 lines2 로 남은 수
- 확인: `pairs.py 책 목록 태그`(지금|고친 뒤 4쪽씩), `triple.py`(원본|지금|고친 뒤 잘라 보기), `sizes.py`(글자 크기 전후)
- render.py `keepline`: true 또는 {"t":7,"l":5} — 그 변의 안쪽 N px(800 기준) 띠에서, 변 길이 절반 넘게 이어진 원본 선만 되살림. 깊은 선(5px 넘게)이면 글 자리도 그만큼 안쪽으로.
