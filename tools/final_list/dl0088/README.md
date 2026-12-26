# DL-0088 최종 교정 목록 만들기 (2026-12-26)
1. `python3 rows.py /tmp/rows.json` — 교정 전 본문(커밋 62975ab5)과 교정 커밋들을 차례로 견주어 고친 곳을 뽑음. 지금 사이트 본문과 다르면 멈춤(더 고쳤으면 C 에 커밋을 더함)
2. `python3 xlsx.py /tmp/rows.json 결과.xlsx docs.md` → xlsx 스킬의 recalc.py. docs.md 는 Docs 용 표
'무단 전재…' 문구를 뺀 것은 교정이 아니라 목록에 넣지 않음(운영자 요청 2026-12-25). 번호로 적은 근거(WHY·GRP)는 rows.py 가 낸 차례라 줄이 바뀌면 다시 맞춤.
