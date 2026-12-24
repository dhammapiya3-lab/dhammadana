# DL-0087 최종 교정 목록 만들기 (2026-12-24)
1. `git show e967e1ec:content/texts/DL-0087.json > /tmp/orig.json` (교정 전 본문 — 화면용 PDF 쪽)
2. `python3 rows.py /tmp/orig.json /tmp/rows.json` — tools/dl0087_fixes.json 을 차례로 적용, 결과가 사이트 본문과 다르면 멈춤. 쪽은 종이책 쪽(3~42)
3. `python3 xlsx.py /tmp/rows.json 결과.xlsx` → xlsx 스킬의 recalc.py — '검토해볼 부분'(CHECK)도 여기에
4. `python3 md.py /tmp/rows.json` — Docs 용 표(같은 고침은 한 줄로 모음)
