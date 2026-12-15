# 최종 교정 목록 — DL-0072 (2026-12-15)

교정 목록 파일(tools/<id>_fixes.json) 없이 본문을 직접 고친 책이라, 교정 전 커밋과 지금 본문을 쪽마다 맞대어 뽑음(DL-0055 방식).

1. `git show 55172d9:content/texts/DL-0072.json > /tmp/d72fin/55172d9.json` (교정 커밋 c1b0e1a·ab27fb8·b4d3ee3·6aac92f 도 같은 이름으로)
2. build.py — 쪽마다 바뀐 자리(156곳)를 뽑아 반떼 교정 번호(검토 문서 https://claude.ai/artifact/NY25Nh9FtKpXZjqfMHNZEC 의 번호, U = 같은 꼴 통일)와 묶음을 붙임 → rows2.json(150줄). 뽑은 자리를 교정 전 본문에 다시 넣으면 사이트 본문과 같음을 확인. spans.py 는 처음 훑어본 것(회차 추정).
3. xlsx.py — 엑셀(한 곳씩 + 묶음별 합계 시트), md.py — Docs 묶음별 표(같은 고침은 한 줄로).
